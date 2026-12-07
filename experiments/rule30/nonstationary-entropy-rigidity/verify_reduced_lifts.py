#!/usr/bin/env python3
"""Independent signed-Mealy controls for the chosen reduced section lifts."""

from __future__ import annotations

from collections import deque
from fractions import Fraction
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SECTIONS = {"A": ("A", "C"), "B": ("A", "C"), "C": ("B", "C")}
FLIPS = {"A": 0, "B": 1, "C": 1}
MACROS = {"A": "A", "a": "a", "t": "Ba", "r": "BaCa", "s": "Ac"}
SUBSTITUTION = {"A": "A", "a": "a", "t": "r", "r": "sAta", "s": "Atat"}
RIGHT_SECTIONS = {"A": "C", "a": "c", "t": "", "r": "Ac", "s": "Ca"}


def inverse(word):
    return word[::-1].swapcase()


def reduce_inverse_pairs(word):
    stack = []
    for letter in word:
        if stack and stack[-1] == letter.swapcase():
            stack.pop()
        else:
            stack.append(letter)
    return "".join(stack)


def mealy_step(word, bit):
    sections = []
    for letter in reversed(word):
        state = letter.upper()
        if letter.isupper():
            sections.append(SECTIONS[state][bit])
            bit ^= FLIPS[state]
        else:
            bit ^= FLIPS[state]
            sections.append(SECTIONS[state][bit].lower())
    return bit, reduce_inverse_pairs("".join(reversed(sections)))


def identity_certificate(word):
    initial = reduce_inverse_pairs(word)
    pending = deque([(initial, "")])
    seen = {initial}
    transitions = []
    while pending:
        current, prefix = pending.popleft()
        row = {"states": current, "edges": []}
        for bit in (0, 1):
            emitted, section = mealy_step(current, bit)
            if emitted != bit:
                return {"is_identity": False, "witness": prefix + str(bit),
                        "states_checked": len(seen)}
            row["edges"].append({"input": bit, "section": section})
            if section not in seen:
                seen.add(section)
                pending.append((section, prefix + str(bit)))
        transitions.append(row)
    return {"is_identity": True, "states_checked": len(seen),
            "closed_transition_graph": transitions}


def equivalence_certificate(first, second):
    return identity_certificate(first + inverse(second))


def expand(word):
    return "".join(MACROS[letter] for letter in word)


def degree(word):
    return sum(1 if letter.isupper() else -1 for letter in word)


def scalar_action(word, value, width):
    result = 0
    for index in range(width):
        emitted, word = mealy_step(word, (value >> index) & 1)
        result |= emitted << index
    return result


def packed_action(state, value, width):
    mask = (1 << width) - 1
    result = value ^ ((value << 1) | (value << 2))
    if state == "B":
        result ^= 1
    elif state == "C":
        result = (result & ~3) | ((result - 1) & 3)
    return result & mask


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    local_checks = 0
    for state in "ABC":
        for value in range(32):
            expected = packed_action(state, value, 7)
            assert scalar_action(state, value, 7) == expected
            assert scalar_action(state.lower(), expected, 7) == value
            local_checks += 2

    macros = {}
    for symbol, replacement in SUBSTITUTION.items():
        literal = expand(replacement)
        assert degree(literal) == degree(MACROS[symbol])
        certificates = []
        for bit, expected in enumerate((MACROS[symbol], RIGHT_SECTIONS[symbol])):
            emitted, section = mealy_step(literal, bit)
            assert emitted == bit
            certificate = equivalence_certificate(section, expected)
            assert certificate["is_identity"]
            certificates.append({"input": bit, "literal_section": section,
                                 "expected_section": expected, "equivalence": certificate})
        macros[symbol] = {"substitution": replacement, "expanded_word": literal,
                          "expanded_cost": len(literal), "degree": degree(literal),
                          "sections": certificates}

    relator = "BaCaBaCa"
    assert identity_certificate(relator)["is_identity"]
    lifted_relator = expand(SUBSTITUTION["r"] * 2)
    relator_sections = []
    for bit, expected in enumerate(("", "CaCa")):
        emitted, section = mealy_step(lifted_relator, bit)
        assert emitted == bit
        certificate = equivalence_certificate(section, expected)
        assert certificate["is_identity"]
        relator_sections.append(certificate)
    relator_nonidentity = identity_certificate(lifted_relator)
    assert not relator_nonidentity["is_identity"]

    changed_lift = expand("sAta".replace("s", "t", 1))
    emitted, section = mealy_step(changed_lift, 0)
    changed_certificate = equivalence_certificate(section, MACROS["r"])
    assert emitted != 0 or not changed_certificate["is_identity"]

    counts = (1, 0, 0, 0)
    word = "t"
    directed = []
    lengths = []
    for depth in range(13):
        literal = expand(word)
        total_t, total_r, total_s, total_a = counts
        expected_cost = 2 * total_t + 4 * total_r + 2 * total_s + total_a
        assert len(literal) == expected_cost
        assert degree(literal) == 0
        assert (word.count("t"), word.count("r"), word.count("s"),
                word.count("A") + word.count("a")) == counts
        assert scalar_action(literal, 0, depth + 1) == 1 << depth
        assert scalar_action(literal, 1 << depth, depth + 1) == 0
        lengths.append(expected_cost)
        directed.append({"depth": depth, "macro_counts": list(counts),
                         "expanded_cost": expected_cost, "degree": 0,
                         "zero_prefix_output": 1 << depth,
                         "opposite_child_output": 0})
        counts = (total_r + 2 * total_s, total_t, total_r,
                  total_a + 2 * total_r + 2 * total_s)
        word = "".join(SUBSTITUTION[letter] for letter in word)
    assert lengths[:3] == [2, 4, 6]
    assert all(lengths[n + 3] == lengths[n + 1] + 2 * lengths[n] + 4
               for n in range(len(lengths) - 3))

    beta_low = Fraction(15213797068, 10**10)
    beta_high = Fraction(15213797069, 10**10)
    assert beta_low**3 - beta_low - 2 < 0 < beta_high**3 - beta_high - 2
    assert Fraction(3, 2) < beta_low < beta_high < 2
    assert beta_low**2 > 2
    sources = [HERE / "RESULTS-REDUCED-LIFTS.md", HERE / "RESULTS.md",
               ROOT / "docs/rule30/RESULTS-p3/RESULTS-p3-automaton-group-identification.md",
               ROOT / "experiments/rule30/finite-origin-kernel-rigidity/RESULTS.md"]
    receipt = {
        "status": "passed",
        "scope": "Exact macro sections and charged recurrence; the all-depth diameter and measure implication are written proofs. No singleton regularity or polynomial bound asserted.",
        "composition_convention": "ordinary composition, rightmost factor first",
        "local_generator_and_inverse_checks": local_checks,
        "macro_certificates": macros,
        "non_endomorphism_control": {"boundary_relator": relator,
                                     "lifted_relator": lifted_relator,
                                     "section_equivalences": relator_sections,
                                     "nonidentity": relator_nonidentity},
        "changed_macro_rejected": {"root_output": emitted,
                                   "section_equivalence": changed_certificate},
        "directed_expanded_word_controls": directed,
        "cost_recurrence": "L[n+3] = L[n+1] + 2 L[n] + 4; L[0:3] = [2,4,6]",
        "diameter_bound": "D_n^0 <= 8*(beta^n-1)/(beta-1)-4*n",
        "beta_rational_bracket": [str(beta_low), str(beta_high)],
        "source_hashes": {str(path.relative_to(ROOT)): sha(path) for path in sources},
        "checker_sha256": sha(Path(__file__)),
    }
    output = HERE / "reduced_lifts_verification.json"
    output.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"status": "passed", "macro_identities": len(macros),
                      "directed_depths": len(directed),
                      "maximum_expanded_control_length": max(lengths),
                      "receipt": str(output.relative_to(ROOT))}, sort_keys=True))


if __name__ == "__main__":
    main()
