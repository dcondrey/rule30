"""Exact local identification and signed-defect controls; no group census.

Uppercase tokens act forward, lowercase tokens act inversely. Input words
are chronological; the normal-form defect list uses ordinary composition.
All integer calculations below are explicitly modulo 2**width.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


TRANSITIONS = ((0, 2), (0, 2), (1, 2))
ROOT = (0, 1, 1)
STATE_NAMES = "ABC"


def catalogue_number(transitions, root):
    return 1 + sum(value * 3**j for j, value in enumerate(
        value for pair in transitions for value in pair)) + 729 * sum(
            value * 2**j for j, value in enumerate(root))


def raw_action(token, x, width):
    """Independent input-state binary Mealy scan, including inverse scans."""
    state = STATE_NAMES.index(token.upper())
    inverse = token.islower()
    out = 0
    for bit in range(width):
        incoming = (x >> bit) & 1
        emitted = incoming ^ ROOT[state]
        out |= emitted << bit
        state = TRANSITIONS[state][emitted if inverse else incoming]
    return out


def a_power(x, exponent, width):
    mask = (1 << width) - 1
    for _ in range(abs(exponent)):
        if exponent >= 0:
            x = (x ^ ((x << 1) | (x << 2))) & mask
        else:
            result = 0
            previous = older = 0
            for j in range(width):
                bit = ((x >> j) & 1) ^ (previous | older)
                result |= bit << j
                older, previous = previous, bit
            x = result
    return x


def defect(x, kind):
    if kind == "t":
        return x ^ 1
    if kind == "s":
        return (x & ~3) | ((x - 1) & 3)
    if kind == "S":
        return (x & ~3) | ((x + 1) & 3)
    raise ValueError(kind)


def conjugate_defect(x, index, kind, width):
    return a_power(defect(a_power(x, -index, width), kind), index, width)


def normalize(word):
    """Return k and an ordered expression for n in W=n composed with A**k."""
    degree, terms = 0, []
    for token in word:
        if token not in "ABCabc":
            raise ValueError(token)
        sign = 1 if token.isupper() else -1
        terms = [(index + sign, kind) for index, kind in terms]
        if token.upper() != "A":
            kind = "t" if token.upper() == "B" else "s" if sign == 1 else "S"
            terms.insert(0, (0 if sign == 1 else -1, kind))
        degree += sign
    return degree, terms


def evaluate_terms(terms, x, width):
    for index, kind in reversed(terms):
        x = conjugate_defect(x, index, kind, width)
    return x


def verify():
    assert catalogue_number(TRANSITIONS, ROOT) == 5002
    # Paper states (a,b,c) are repository states (C,B,A), with unchanged bits.
    order = (2, 1, 0)
    old_to_new = {old: new for new, old in enumerate(order)}
    renamed = tuple(tuple(old_to_new[s] for s in TRANSITIONS[old]) for old in order)
    roots = tuple(ROOT[old] for old in order)
    assert renamed == ((1, 0), (2, 0), (2, 0))
    assert roots == (1, 1, 0)
    assert catalogue_number(renamed, roots) == 2369
    reset_edges = []
    for state in range(3):
        for digit in range(4):
            current = state
            output = 0
            for j in range(2):
                bit = (digit >> j) & 1
                output |= (bit ^ ROOT[current]) << j
                current = TRANSITIONS[current][bit]
            assert current == (0, 1, 2, 2)[digit]
            reset_edges.append([STATE_NAMES[state], digit, output, STATE_NAMES[current]])
    # Complete two-bit boundary permutations, independently matched to raw states.
    for digit in range(4):
        image = raw_action("A", digit, 2)
        assert raw_action("B", digit, 2) == defect(image, "t")
        assert raw_action("C", digit, 2) == defect(image, "s")
    # The permutation (rotation^j)(reflection^e) explicitly lists D8; no search.
    boundary = {tuple(defect(x ^ e, "s") if j == 1 else
                      (x ^ e) if j == 0 else (((x ^ e) - j) & 3)
                      for x in range(4)) for j in range(4) for e in range(2)}
    assert len(boundary) == 8
    assert all(tuple(left[right[x]] for x in range(4)) in boundary
               for left in boundary for right in boundary)
    controls = []
    width = 12
    inputs = (0, 1, 3, 19, 85, 273)
    words = ("Ba", "aB", "ABab", "CbcA", "bACa", "ACbBac", "BCa", "aaBC")
    for word in words:
        degree, terms = normalize(word)
        span = None
        if terms:
            p = min(index for index, _ in terms)
            q = max(index for index, _ in terms)
            span = [p, q]
        for initial in inputs:
            direct = initial
            for token in word:
                direct = raw_action(token, direct, width)
            assert direct == evaluate_terms(terms, a_power(initial, degree, width), width)
            if degree == 0 and terms:
                # Ad_A**(-p) makes every correction's index nonnegative.
                localized = evaluate_terms([(j - p, kind) for j, kind in terms], initial, width)
                conjugated = a_power(evaluate_terms(terms, a_power(initial, p, width), width), -p, width)
                assert localized == conjugated
                bound = 2 + 2 * (q - p)
                assert bound < width
                assert (localized >> bound) == (initial >> bound)
        controls.append({"chronological_word": word, "signed_degree": degree,
                         "ordinary_ordered_defects": terms, "defect_index_interval": span,
                         "inputs_checked_modulo_2_power": width})
    return {"catalogue_number_in_ABC_order": 5002,
            "catalogue_number_in_CBA_order": 2369,
            "paper_generator_rename": {"a": "C0", "b": "B0", "c": "A0"},
            "complete_two_bit_reset_edges": reset_edges,
            "reset_by_low_first_numeric_digit": ["A0", "B0", "C0", "C0"],
            "boundary_group_size": len(boundary), "boundary_products_checked": 64,
            "directed_signed_word_controls": controls,
            "normal_form_comparisons": len(words) * len(inputs),
            "finite_controls_are_not_the_all_length_proof": True}


def main():
    here = Path(__file__).resolve()
    root = here.parents[2]
    report = root / "docs/rule30/RESULTS-p3-automaton-group-identification.md"
    sources = [here, report, root / "docs/rule30/RESULTS-p3-conjugated-defects.md"]
    result = {"schema": "rule30.p3-automaton-group-identification.v1",
              "verification": verify(),
              "prior_theory_specialization": "Locally finite 2-group by infinite cyclic; no new abstract group classification claimed.",
              "fast_marked_B_power_algorithm_proved": False,
              "primary_sources": ["https://arxiv.org/abs/0803.3555",
                                  "https://doi.org/10.1142/S0218196705002761"],
              "source_sha256": {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in sources}}
    here.with_name("p3-automaton-group-identification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "catalogue_number": 2369,
                      "reset_edges": 12, "signed_word_controls": 48}))


if __name__ == "__main__":
    main()
