#!/usr/bin/env python3
"""Independent finite controls for the written fixed-time saturation proof."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def gate(left, center, right, rule=30):
    return (rule >> (4 * left + 2 * center + right)) & 1


def numbered_h(value, rule=30):
    result = 0
    for index in range(max(1, value.bit_length() + 1)):
        left = (value >> (index + 1)) & 1
        center = (value >> index) & 1
        right = (value >> (index - 1)) & 1 if index else 0
        result |= gate(left, center, right, rule) << index
    return result


def packed_h(value):
    return (value >> 1) ^ (value | (value << 1))


def iterate(value, time, rule=30):
    for _ in range(time):
        value = numbered_h(value, rule)
    return value


def difference_step(state, letter, rule=30):
    previous, difference, previous_difference = state
    possible = set()
    for next_bit in range(2):
        output = gate(next_bit, letter, previous, rule)
        for other_next in range(2):
            if gate(other_next, letter ^ difference,
                    previous ^ previous_difference, rule) == output:
                possible.add((letter, next_bit ^ other_next, difference))
    assert len(possible) == 1
    return possible.pop()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    for value in range(128):
        assert packed_h(value) == numbered_h(value)

    initial_states = set(product(range(2), repeat=3))
    states = initial_states
    reset_table = []
    expected = (
        {(1, 0, 0), (1, 0, 1), (1, 1, 1)},
        {(1, 0, 0), (1, 1, 1)},
        {(0, 0, 0), (0, 0, 1)},
        {(1, 0, 0)},
    )
    for index, letter in enumerate((1, 1, 0, 1)):
        states = {difference_step(state, letter) for state in states}
        assert states == expected[index]
        reset_table.append({"letters_read": "1101"[:index + 1],
                            "states": sorted(states)})
    for state in initial_states:
        b, d, e = state
        for a in range(2):
            formula = (a, (a | b) ^ ((a ^ d) | (b ^ e)), d)
            assert difference_step(state, a) == formula

    bijections = []
    for time in range(4):
        for output_length in range(5):
            size = 1 << (time + output_length)
            pairs = {
                (value & ((1 << time) - 1),
                 iterate(value, time) & ((1 << output_length) - 1))
                for value in range(size)
            }
            assert len(pairs) == size
            bijections.append({"time": time, "output_bits": output_length,
                               "bijection_size": size})

    energies = []
    expected_energies = (1, 2, 4, 10, 22, 46, 98)
    protected_inputs = 0
    for width in range(7):
        fibers = Counter(numbered_h(value) for value in range(1 << width))
        energy = sum(count * count for count in fibers.values())
        singleton_inputs = sum(count == 1 for count in fibers.values())
        assert max(fibers.values()) <= 2
        assert energy == expected_energies[width]
        assert (1 << (width + 1)) - energy == singleton_inputs
        bound = (1 << width) * Fraction(15, 16) ** (width // 4)
        assert singleton_inputs <= bound
        for value in range(1 << width):
            word = "".join(str((value >> index) & 1) for index in range(width))
            if "1101" in word:
                assert fibers[numbered_h(value)] == 2
                protected_inputs += 1
        energies.append({"width": width, "time": 1,
                         "energy": energy, "singleton_inputs": singleton_inputs,
                         "defect_upper_bound": str(bound)})

    originals = (83, 100, 101, 102)
    inverse_time = 2
    cutoff = 7
    safe_width = cutoff + 2 * inverse_time
    common_exterior = (1 << 11) | (1 << 12) | (1 << 15)
    extended = tuple(value | common_exterior for value in originals)
    complete_outputs = {iterate(value, inverse_time) for value in extended}
    assert len(complete_outputs) == 1
    safe_outputs = {
        iterate(value & ((1 << safe_width) - 1), inverse_time) for value in extended
    }
    assert safe_outputs == {401}
    unsafe_outputs = {
        iterate(value & ((1 << 6) - 1), inverse_time) for value in extended
    }
    assert len(unsafe_outputs) > 1
    assert len({value & ((1 << safe_width) - 1) for value in extended}) == 4

    rule90_states = initial_states
    for letter in (1, 1, 0, 1):
        rule90_states = {
            difference_step(state, letter, 90) for state in rule90_states
        }
    assert len(rule90_states) > 1
    rule90_controls = []
    for time in range(1, 4):
        width = 6
        image = {iterate(value, time, 90) for value in range(1 << width)}
        assert len(image) == 1 << width
        rule90_controls.append({"width": width, "time": time,
                                "image_size": len(image),
                                "normalized_energy": str(Fraction(1, 1 << time))})

    sources = [
        HERE / "RESULTS-FIXED-TIME-FIBER-SATURATION.md",
        HERE / "RESULTS-ORBIT-GROWTH-CONTROLS.md",
        ROOT / "experiments/rule30/deep-finite-repair/RESULTS.md",
    ]
    receipt = {
        "status": "passed",
        "scope": "Finite controls for formulas, reset, branch indexing, and truncation; the fixed-time limit is proved in the report, and no diagonal rate is asserted.",
        "numbered_rule_comparisons": 128,
        "reset_table": reset_table,
        "prefix_bijections": bijections,
        "one_step_controls": energies,
        "reset_protected_inputs_checked": protected_inputs,
        "complete_output_truncation": {
            "time": inverse_time,
            "originals": originals, "agreement_cutoff": cutoff,
            "common_exterior": common_exterior, "extended_inputs": extended,
            "complete_output": next(iter(complete_outputs)),
            "safe_width": safe_width, "safe_output": 401,
            "unsafe_width": 6, "unsafe_outputs": sorted(unsafe_outputs),
        },
        "rule90_negative_control": {
            "reset_states_remaining": sorted(rule90_states),
            "finite_injectivity_controls": rule90_controls,
            "haar_preservation_alone_suffices": False,
        },
        "source_hashes": {str(path.relative_to(ROOT)): sha(path) for path in sources},
        "checker_sha256": sha(Path(__file__)),
    }
    output = HERE / "fixed_time_fiber_saturation_verification.json"
    output.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"status": "passed", "reset_states": 8,
                      "prefix_bijections": len(bijections),
                      "one_step_widths": [0, 6],
                      "safe_truncation_output": 401,
                      "receipt": str(output.relative_to(ROOT))}, sort_keys=True))


if __name__ == "__main__":
    main()
