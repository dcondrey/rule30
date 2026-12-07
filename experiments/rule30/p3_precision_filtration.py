"""Exact finite-precision power identities for the A/B/C section group.

Local activity identities imply an all-length exponent bound. Finite controls
check full small quotient permutations, without enumerating a group closure.
Lowercase letters denote inverses; words act in chronological order.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import time

PARITY = dict(A=0, B=1, C=1, a=0, b=1, c=1)
CHILD = dict(A="AC", B="AC", C="BC", a="ac", b="ca", c="cb")


def action(letter, x, h):
    result = 0
    for j in range(h):
        bit = (x >> j) & 1
        result |= (bit ^ PARITY[letter]) << j
        letter = CHILD[letter][bit]
    return result


def compose(first, second):
    return tuple(second[first[x]] for x in range(len(first)))


def power(permutation, n):
    result = tuple(range(len(permutation)))
    while n:
        if n & 1:
            result = compose(result, permutation)
        n >>= 1
        if n:
            permutation = compose(permutation, permutation)
    return result


def legacy_exponent_bits(h):
    if h < 0:
        raise ValueError("negative precision")
    return h-h//4


def exponent_bits(h, *, even_degree=False, fixed_bits=0):
    """Certified 2/3 exponent bound; optional premises must be proved.

    even_degree means chi(g) is even. fixed_bits is a uniform prefix
    fixed by g on ALL inputs, not just its valuation at zero.
    """
    if h < 0 or fixed_bits < 0:
        raise ValueError("negative precision or fixed-prefix length")
    remaining = max(h-fixed_bits, 0)
    if remaining == 0:
        return 0
    return (remaining-remaining//3 if even_degree else
            remaining-(remaining-1)//3)


def reduce_power(n, h, *, even_degree=False, fixed_bits=0):
    """Signed remainder without allocating an h-bit modulus unnecessarily."""
    e = exponent_bits(h, even_degree=even_degree, fixed_bits=fixed_bits)
    magnitude = abs(n)
    if e >= magnitude.bit_length():
        return n
    reduced = magnitude & ((1 << e)-1)
    return reduced if n >= 0 else -reduced


def degree(word):
    return sum(1 if letter.isupper() else -1 for letter in word)


def depth_three_portrait_action(portrait, x):
    """Complete local binary-tree action; heap indexes select input paths."""
    node = out = 0
    for j in range(3):
        bit = (x >> j) & 1
        out |= (bit ^ ((portrait >> node) & 1)) << j
        node = 2*node+1+bit
    return out


def audit():
    started = time.monotonic()
    activity = PARITY.copy()
    activities = [activity]
    for _ in range(6):
        activity = {letter: activity[children[0]] ^ activity[children[1]]
                    for letter, children in CHILD.items()}
        activities.append(activity)
    assert [[row[s] for s in "ABC"] for row in activities[:4]] == [
        [0, 1, 1], [1, 1, 0], [1, 1, 1], [0, 0, 0]]
    assert all(not any(row.values()) for row in activities[3:])
    # Each signed child has the same degree as its signed parent. Thus
    # section closure of even degree is an all-word induction, not sampling.
    signed_child_checks = 0
    for letter, children in CHILD.items():
        for child in children:
            assert degree(child) == degree(letter)
            signed_child_checks += 1
    assert all(activities[2][letter] == 1 for letter in PARITY)
    # Complete FIXED depth-three local lemma: s2=0 rules out an8cycle.
    even_portraits = 0
    for portrait in range(128):
        permutation = tuple(depth_three_portrait_action(portrait, x) for x in range(8))
        if sum((portrait >> j) & 1 for j in range(3, 7)) % 2 == 0:
            assert power(permutation, 4) == tuple(range(8))
            even_portraits += 1
    assert even_portraits == 64
    words = ("A", "B", "C", "ABC", "ABac", "ABab", "ACac", "AABBCC", "abCBAc")
    records = []
    relators = ("aBaB", "aCaCaCaC", "aBaCaBaC")
    local_controls = 0
    inverse_controls = 0
    for h in range(1, 9):
        size = 1 << h
        mask = size-1
        perms = {s: tuple(action(s, x, h) for x in range(size)) for s in PARITY}
        identity = tuple(range(size))
        for s in "ABC":
            assert compose(perms[s], perms[s.lower()]) == identity
            assert compose(perms[s.lower()], perms[s]) == identity
            inverse_controls += 2
        for x in range(size):
            g = x ^ ((x << 1) | (x << 2))
            assert perms["A"][x] == g & mask
            assert perms["B"][x] == (g ^ 1) & mask
            assert perms["C"][x] == (g ^ (3-2*(x & 1))) & mask
            local_controls += 3
        for word in words+relators:
            p = identity
            for letter in word:
                p = compose(p, perms[letter])
            if word in relators:
                assert p == identity
                continue
            exponent = 1 << exponent_bits(h)
            legacy_exponent = 1 << legacy_exponent_bits(h)
            assert power(p, exponent) == identity
            assert power(p, legacy_exponent) == identity
            even = degree(word) % 2 == 0
            conditional = 1 << exponent_bits(h, even_degree=even)
            assert power(p, conditional) == identity
            fixed = h
            for x, output in enumerate(p):
                difference = x ^ output
                if difference:
                    fixed = min(fixed, (difference & -difference).bit_length()-1)
            with_prefix = 1 << exponent_bits(h, even_degree=even, fixed_bits=fixed)
            assert power(p, with_prefix) == identity
            for n in (0, 1, 7, 19, 12345, -7, -19):
                assert power(p, abs(n)) == power(p, abs(reduce_power(n, h)))
                assert power(p, abs(n)) == power(p, abs(reduce_power(
                    n, h, even_degree=even, fixed_bits=fixed)))
            records.append({"precision_bits": h, "word": word,
                            "certified_exponent": exponent,
                            "legacy_certified_exponent": legacy_exponent,
                            "signed_degree": degree(word),
                            "degree_conditional_exponent": conditional,
                            "certified_uniform_fixed_bits": fixed,
                            "degree_and_prefix_exponent": with_prefix,
                            "all_quotient_inputs_checked": size})
    # A fourfold power is insufficient even at three bits.
    b3 = tuple(action("B", x, 3) for x in range(8))
    assert power(b3, 4)[0] == 4 and power(b3, 8) == tuple(range(8))
    # Modulus construction is bypassed when it would dwarf the given power.
    enormous_h = 1 << 4096
    for n in (0, 1, -1, 12345, -12345):
        assert reduce_power(n, enormous_h) == n
        assert reduce_power(n, enormous_h, even_degree=True) == n
        assert reduce_power(n, enormous_h, fixed_bits=enormous_h) == 0
    assert exponent_bits(0) == exponent_bits(0, even_degree=True) == 0
    assert exponent_bits(7) == 5 < legacy_exponent_bits(7)
    assert exponent_bits(3, even_degree=True) == 2 < exponent_bits(3)
    # One exact marked-query control for a proposed dyadic norm shuffle.
    # Products below use ordinary composition, evaluated rightmost first.
    def conjugated_tau(j, x):
        for _ in range(j):
            x = action("a", x, 8)
        x ^= 1
        for _ in range(j):
            x = action("A", x, 8)
        return x
    def norm_at_zero(indices):
        x = 0
        for j in reversed(indices):
            x = conjugated_tau(j, x)
        return x
    ordered = norm_at_zero((0, 1, 2, 3))
    shuffled = norm_at_zero((0, 2, 1, 3))
    direct = 0
    for _ in range(4):
        direct ^= ((direct << 1) | (direct << 2)) ^ 1
    assert ordered == direct == 100 and shuffled == 96
    h_ordered = (ordered >> 2) ^ ((ordered >> 1) | ordered)
    h_shuffled = (shuffled >> 2) ^ ((shuffled >> 1) | shuffled)
    assert (h_ordered >> 1) & 1 == 1 and (h_shuffled >> 1) & 1 == 0
    return {"schema": "rule30.p3-precision-filtration.v1",
            "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "report_sha256": hashlib.sha256((Path(__file__).resolve().parents[2] /
                "docs/rule30/RESULTS-p3-precision-filtration.md").read_bytes()).hexdigest(),
            "activities": activities,
            "all_length_identity": "For h>=1, g^(2^(h-floor((h-1)/3))) is identity modulo2^h; h=0 uses exponent1. Every g in <A,B,C> is covered.",
            "legacy_all_length_identity": "g^(2^(h-floor(h/4))) is identity modulo2^h for every g in <A,B,C> and every h>=0",
            "even_degree_identity": "If chi(g) is even, g^(2^(h-floor(h/3))) is identity modulo2^h. A proved uniform fixed prefix nu permits replacing h by max(h-nu,0).",
            "signed_child_degree_checks": signed_child_checks,
            "complete_depth_three_portraits": 128,
            "even_activity_portraits_with_fourth_power_identity": even_portraits,
            "exact_full_map_relators": list(relators),
            "boundary_formula_controls": local_controls,
            "inverse_composition_controls": inverse_controls,
            "finite_quotient_controls": records,
            "strict_stronger_claim_falsifier": {"B4_at_zero_mod8": 4},
            "unnecessarily_huge_modulus_avoided_controls": 5,
            "conditional_large_precision_controls": 10,
            "actual_marked_norm_shuffle_falsifier": {
                "ordinary_ordered_indices": [0, 1, 2, 3],
                "ordinary_shuffled_indices": [0, 2, 1, 3],
                "original_B_power": 4, "ordered_original_zero": ordered,
                "shuffled_original_zero": shuffled,
                "H_ordered": h_ordered, "H_shuffled": h_shuffled,
                "itinerary_digit": 1, "requested_bit": 1,
                "singleton_center_index": 5,
                "actual_bit": 1, "shuffled_bit": 0,
                "no_shuffle_correction_impossibility_claim": True},
            "scope": "Sound finite-precision rewrites, not a sublinear query algorithm. Universal conclusion follows from the activity and self-similarity proof, not finite quotient sampling.",
            "seconds": time.monotonic()-started}


if __name__ == "__main__":
    result = audit()
    Path(__file__).with_name("p3-precision-filtration.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"verified": True, "quotient_controls": len(result["finite_quotient_controls"]),
                      "seconds": result["seconds"]}))
