#!/usr/bin/env python3
"""Exact Mealy-cycle controls for the periodic-ray growth transfer."""

from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SECTIONS = {"A": ("A", "C"), "B": ("A", "C"), "C": ("B", "C")}
FLIPS = {"A": 0, "B": 1, "C": 1}


def mealy_step(states, bit):
    next_states = []
    for state in states:
        next_states.append(SECTIONS[state][bit])
        bit ^= FLIPS[state]
    return "".join(next_states), bit


def periodic_certificate(word, input_period):
    states = word
    seen = {}
    output = []
    trace = []
    index = 0
    while (states, index % len(input_period)) not in seen:
        key = (states, index % len(input_period))
        seen[key] = index
        trace.append({"index": index, "states": states, "input_phase": key[1]})
        states, bit = mealy_step(states, input_period[key[1]])
        output.append(bit)
        index += 1
    entry = seen[states, index % len(input_period)]
    return {
        "word": word,
        "input_period": input_period,
        "preperiod": entry,
        "period": index - entry,
        "output_prefix": output[:entry],
        "output_cycle": output[entry:],
        "repeated_states": states,
        "repeated_input_phase": index % len(input_period),
        "transition_trace": trace,
    }


def certificate_bit(certificate, index):
    prefix = certificate["output_prefix"]
    if index < len(prefix):
        return prefix[index]
    cycle = certificate["output_cycle"]
    return cycle[(index - len(prefix)) % len(cycle)]


def packed_generator(state, value):
    output = value ^ ((value << 1) | (value << 2))
    if state == "B":
        return output ^ 1
    if state == "C":
        return (output & ~3) | ((output - 1) & 3)
    return output


def packed_word(word, value, width=None):
    for state in word:
        value = packed_generator(state, value)
        if width is not None:
            value &= (1 << width) - 1
    return value


def scalar_word(word, bits):
    states = word
    output = []
    for bit in bits:
        states, emitted = mealy_step(states, bit)
        output.append(emitted)
    return sum(bit << index for index, bit in enumerate(output))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def controlled_guard_certificate():
    driver = "CBCACAABCCABCBCBCCAA"
    background = 193
    transitions = []
    for state in driver:
        rotate_one = ((background << 1) | (background >> 7)) & 255
        rotate_two = ((background << 2) | (background >> 6)) & 255
        expected = background ^ (rotate_one | rotate_two)
        certificate = periodic_certificate(state, [(background >> j) & 1 for j in range(8)])
        assert certificate["preperiod"] == 0 and certificate["period"] == 8
        assert certificate["output_cycle"] == [(expected >> j) & 1 for j in range(8)]
        transitions.append({"generator": state, "input": background, "output": expected,
                            "certificate": certificate})
        background = expected
    assert background == 193

    width = 8
    background = 193
    common = background ^ 1
    second = None
    rows = []
    for time in range(7):
        if time == 4:
            second = common ^ 1
        if time >= 4:
            rows.append({"time": time, "background": background, "common": common,
                         "second_pulse_disagreement": common ^ second})
        if time == 6:
            break
        state = driver[time]
        values = [background, common] + ([] if second is None else [second])
        updated = []
        for value in values:
            literal = scalar_word(state, [(value >> j) & 1 for j in range(width)])
            packed = packed_word(state, value, width)
            assert literal == packed
            updated.append(literal)
        background, common = updated[:2]
        if second is not None:
            second = updated[2]
    assert rows == [
        {"time": 4, "background": 252, "common": 137, "second_pulse_disagreement": 1},
        {"time": 5, "background": 7, "common": 190, "second_pulse_disagreement": 5},
        {"time": 6, "background": 25, "common": 66, "second_pulse_disagreement": 7},
    ]
    assert ((rows[0]["common"] >> 1) & 1) == 0
    assert ((rows[1]["common"] >> 3) & 1) == 1
    assert ((rows[1]["background"] >> 3) & 1) == 0
    return {"driver": driver, "periodic_background_transitions": transitions, "pulse_rows": rows,
            "scope": "Spacing-four uniform-guard argument refuted; no code collision asserted."}


def main():
    local_checks = 0
    for state in "ABC":
        for value in range(16):
            bits = [(value >> index) & 1 for index in range(6)]
            assert scalar_word(state, bits) == packed_word(state, value)
            local_checks += 1

    phase_certificates = [periodic_certificate("C", [0, 1]),
                          periodic_certificate("B", [1, 0])]
    for certificate, expected in zip(phase_certificates, ([1, 0], [0, 1])):
        assert certificate["preperiod"] == 0
        assert certificate["period"] == 2
        assert certificate["output_cycle"] == expected

    words = ("CBCBBCBCBC", "BCCBBCBCCB")
    certificates = [periodic_certificate(word, [0, 1]) for word in words]
    for certificate, entry in zip(certificates, (5, 9)):
        assert certificate["preperiod"] == entry
        assert certificate["period"] == 2
        assert certificate["repeated_states"] == "BCBCBCBCBC"
        assert certificate["repeated_input_phase"] == 1
        assert certificate["output_cycle"] == [1, 0]
        for index in range(entry + 2):
            assert certificate_bit(certificate, index) == ((index % 2) ^ ((22 >> index) & 1))

    width = 22
    ray_prefix = sum(1 << index for index in range(1, width, 2))
    for word in words:
        assert packed_word(word, ray_prefix, width) == ray_prefix ^ 22
        assert scalar_word(word, [index % 2 for index in range(width)]) == ray_prefix ^ 22

    zero_images = [packed_word(word, 0) for word in words]
    assert zero_images == [822906, 456378]
    for word, value in zip(words, zero_images):
        assert scalar_word(word, [0] * 22) == value
    assert zero_images[0] != zero_images[1]

    code_counts = []
    for pairs in range(1, 5):
        word_length = 2 * pairs
        precision = 2 * word_length + 2
        source = sum(1 << index for index in range(1, precision, 2))
        images = set()
        for code in itertools.product((0, 1), repeat=pairs):
            word = "".join("BC" if bit else "CB" for bit in code)
            value = packed_word(word, source, precision)
            assert value == scalar_word(word, [index % 2 for index in range(precision)])
            images.add(value)
        assert len(images) == 1 << pairs
        code_counts.append({"pairs": pairs, "words": 1 << pairs, "distinct_images": len(images)})

    sources = [HERE / "RESULTS-PERIODIC-RAY-GROWTH.md",
               HERE / "RESULTS-ORBIT-GROWTH-CONTROLS.md",
               HERE / "RESULTS.md",
               ROOT / "docs/rule30/RESULTS-r1/RESULTS-r1-ether-separators.md",
               ROOT / "docs/rule30/RESULTS-p3/RESULTS-p3-automaton-group-identification.md"]
    receipt = {
        "status": "passed",
        "scope": "Exact phase maps, infinite-ray collision, and spacing-four guard counterexample; the orbital-growth and actual-limit premises remain unproved.",
        "local_generator_checks": local_checks,
        "phase_certificates": phase_certificates,
        "collision_certificates": certificates,
        "collision_xor_mask": 22,
        "complete_zero_images": dict(zip(words, zero_images)),
        "pair_code_counts_before_collision": code_counts,
        "controlled_guard_certificate": controlled_guard_certificate(),
        "negative_controls": {
            "pair_code_injectivity_refuted_at_five_pairs": True,
            "equality_of_transformations_rejected": zero_images[0] != zero_images[1],
            "output_equals_original_ray_rejected": (ray_prefix ^ 22) != ray_prefix,
        },
        "source_hashes": {str(path.relative_to(ROOT)): sha(path) for path in sources},
        "checker_sha256": sha(Path(__file__)),
    }
    output = HERE / "periodic_ray_growth_verification.json"
    output.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"status": "passed", "local_generator_checks": local_checks,
                      "collision_preperiods": [item["preperiod"] for item in certificates],
                      "collision_periods": [item["period"] for item in certificates],
                      "zero_images": zero_images,
                      "receipt": str(output.relative_to(ROOT))}, sort_keys=True))


if __name__ == "__main__":
    main()
