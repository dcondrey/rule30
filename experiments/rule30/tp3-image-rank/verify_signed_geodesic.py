#!/usr/bin/env python3
"""Finite controls for the written signed carry-word height theorem."""

from __future__ import annotations

import hashlib
import json
from itertools import product
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
FLIP = (0, 1, 1)
FORWARD = ((0, 2), (0, 2), (1, 2))
INVERSE = ((0, 2), (2, 0), (2, 1))
LETTERS = tuple((sign, state) for sign in (1, -1) for state in range(3))
PREFIX = ((2, 0, 0), (2, 0, 2))


def step(word, bit):
    following = []
    for sign, state in word:
        old = bit
        bit ^= FLIP[state]
        following.append((sign, (FORWARD if sign == 1 else INVERSE)[state][old]))
    return bit, tuple(following)


def finite_value(word):
    seen = {}
    bits = []
    while word not in seen:
        seen[word] = len(bits)
        bit, word = step(word, 0)
        bits.append(bit)
    start = seen[word]
    if any(bits[start:]):
        return None
    return sum(bit << index for index, bit in enumerate(bits[:start]))


def packed_generator(state, value):
    result = value ^ ((value << 1) | (value << 2))
    return result ^ int(state != 0) ^ (2 * int(state == 2 and not (value & 1)))


def signature(core):
    value = 0
    for state in core:
        value = packed_generator(state, value)
    return value


def inverse_action(word, value, bits=3):
    current = tuple((-1, state) for state in word)
    output = 0
    for index in range(bits):
        bit, current = step(current, (value >> index) & 1)
        output |= bit << index
    return output, tuple(state for sign, state in current)


def dual(word):
    accepted = []
    for branch, block in enumerate((0, 7)):
        output, section = inverse_action(word, block)
        if output == 0:
            accepted.append((branch, PREFIX[branch] + section))
    assert len(accepted) <= 1
    return accepted[0] if accepted else None


def numbered_wall(value, boundary):
    result = 0
    for index in range(max(1, value.bit_length() + 1)):
        left = (value >> (index + 1)) & 1
        center = (value >> index) & 1
        right = boundary if index == 0 else (value >> (index - 1)) & 1
        result |= ((30 >> (4 * left + 2 * center + right)) & 1) << index
    return result


def macro(value):
    schedule = (0, 1, 1)
    for time, boundary in enumerate(schedule):
        if boundary and (value & 1) != 1 - schedule[(time + 1) % 3]:
            return None
        value = numbered_wall(value, boundary)
    return value


def defect_indices(word):
    degrees = [0]
    for sign, state in word:
        degrees.append(degrees[-1] + sign)
    return [
        degrees[-1] - degrees[index + int(sign == 1)]
        for index, (sign, state) in enumerate(word)
        if state != 0
    ]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    inverse_edges = 0
    for state in range(3):
        for bit in range(2):
            output = bit ^ FLIP[state]
            assert INVERSE[state][output] == FORWARD[state][bit]
            inverse_edges += 1

    counts = {"signed_words": 0, "finite_outputs": 0, "nonzero_finite_outputs": 0}
    maxima = {}
    shortest = {}
    for length in range(5):
        for word in product(LETTERS, repeat=length):
            counts["signed_words"] += 1
            positive = sum(sign == 1 for sign, state in word)
            indices = defect_indices(word)
            assert all(index <= positive - 1 for index in indices)
            value = finite_value(word)
            if value is None:
                continue
            counts["finite_outputs"] += 1
            counts["nonzero_finite_outputs"] += int(value != 0)
            assert value.bit_length() <= 2 * positive, (word, value)
            maxima[positive] = max(maxima.get(positive, 0), value.bit_length())
            shortest[value] = min(shortest.get(value, length), length)

    positive_words = 0
    accepted = 0
    nonzero_macros = 0
    growth_witnesses = {}
    for length in range(5):
        for core in product(range(3), repeat=length):
            positive_words += 1
            value = signature(core)
            assert value == finite_value(tuple((1, state) for state in core))
            normalized = core
            while normalized and normalized[0] == 0:
                normalized = normalized[1:]
            distance = (value.bit_length() + 1) // 2
            assert distance == len(normalized)
            assert shortest[value] == distance
            word = core[::-1]
            transition = dual(word)
            next_value = macro(value)
            assert (transition is None) == (next_value is None)
            assert (transition is not None) == (value % 8 in (0, 7))
            if transition is None:
                continue
            accepted += 1
            branch, following = transition
            assert branch == int(value % 8 == 7)
            assert signature(following[::-1]) == next_value
            if value:
                nonzero_macros += 1
                assert next_value.bit_length() == value.bit_length() + 3
                change = (next_value.bit_length() + 1) // 2 - distance
                assert change == (1 if value.bit_length() % 2 else 2)
                growth_witnesses.setdefault(
                    change,
                    {"dual_word": "".join(map(str, word)), "signature": value,
                     "next_signature": next_value, "distance_before": distance,
                     "distance_after": distance + change},
                )
            else:
                assert next_value == 3 and macro(next_value) is None
    assert set(growth_witnesses) == {1, 2}

    sharp = []
    for positive in range(1, 7):
        word = ((1, 2),) + ((1, 0),) * (positive - 1)
        value = finite_value(word)
        assert value is not None and value.bit_length() == 2 * positive
        sharp.append({"forward_letters": positive, "value": value,
                      "bit_length": value.bit_length()})

    intermediate_word = ((-1, 1), (1, 0))
    assert step(((-1, 1),), 0) == (1, ((-1, 2),))
    assert step(((-1, 2),), 0) == (1, ((-1, 2),))
    assert finite_value(intermediate_word[:1]) is None
    assert finite_value(intermediate_word) == 1
    negative_p_word = ((1, 1), (1, 1), (-1, 1))
    assert defect_indices(negative_p_word) == [0, -1, -1]
    assert finite_value(negative_p_word) == 1
    negative_q_word = ((-1, 1),)
    assert defect_indices(negative_q_word) == [-1]
    assert finite_value(negative_q_word) is None
    assert finite_value(()) == 0

    wrong_strict_bound_rejected = sharp[0]["bit_length"] > 2 * sharp[0]["forward_letters"] - 1
    # A zero signed degree can still move zero to a positive finite integer.
    assert finite_value(intermediate_word) == 1
    assert sum(sign for sign, state in intermediate_word) == 0
    changed_inverse = [list(pair) for pair in INVERSE]
    changed_inverse[1][0] = 0
    mutation_rejected = any(
        changed_inverse[state][bit ^ FLIP[state]] != FORWARD[state][bit]
        for state in range(3) for bit in range(2)
    )
    assert wrong_strict_bound_rejected and mutation_rejected

    sources = [
        HERE / "RESULTS-SIGNED-GEODESIC.md",
        ROOT / "docs/rule30/RESULTS-p3/RESULTS-p3-automaton-group-identification.md",
        ROOT / "experiments/rule30/signature-wall-audit/RESULTS.md",
        HERE / "RESULTS-CORE-DUALITY.md",
        ROOT / "experiments/rule30/tp3-run-energy/RESULTS.md",
    ]
    receipt = {
        "status": "passed",
        "scope": "Finite independent controls for a written all-word signed-generator height bound; no mortality or general P3 lower bound.",
        "proof_source": "experiments/rule30/tp3-image-rank/RESULTS-SIGNED-GEODESIC.md",
        "inverse_local_edges": inverse_edges,
        "counts": counts,
        "max_height_by_forward_count": maxima,
        "positive_word_controls": positive_words,
        "accepted_macro_controls": accepted,
        "nonzero_macro_height_controls": nonzero_macros,
        "macro_growth_witnesses": growth_witnesses,
        "sharp_examples": sharp,
        "exceptional_controls": {
            "negative_intermediate": {"word": intermediate_word, "output": 1},
            "negative_p": {"word": negative_p_word, "indices": [0, -1, -1], "output": 1},
            "negative_q_nonfinite": {"word": negative_q_word, "indices": [-1]},
            "zero_macro": [0, 3, None],
        },
        "negative_controls": {
            "strictly_smaller_height_bound_rejected": wrong_strict_bound_rejected,
            "degree_as_point_bound_rejected": True,
            "changed_inverse_section_rejected": mutation_rejected,
        },
        "source_hashes": {str(path.relative_to(ROOT)): sha(path) for path in sources},
        "checker_sha256": sha(Path(__file__)),
    }
    output = HERE / "signed_geodesic_verification.json"
    output.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"status": "passed", **counts, "positive_words": positive_words,
                      "accepted_macros": accepted, "nonzero_macros": nonzero_macros,
                      "receipt": str(output.relative_to(ROOT))}, sort_keys=True))


if __name__ == "__main__":
    main()
