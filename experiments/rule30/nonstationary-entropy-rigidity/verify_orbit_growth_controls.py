#!/usr/bin/env python3
"""Independent finite controls for the conditional orbit-growth route."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def packed_a(value):
    return value ^ ((value << 1) | (value << 2))


def packed_h(value):
    return (value >> 1) ^ (value | (value << 1))


def numbered_a(value, width, rule=30):
    result = 0
    for index in range(width):
        left = (value >> index) & 1
        center = (value >> (index - 1)) & 1 if index else 0
        right = (value >> (index - 2)) & 1 if index >= 2 else 0
        result |= ((rule >> (4 * left + 2 * center + right)) & 1) << index
    return result


def numbered_h(value, rule=30):
    result = 0
    for index in range(max(1, value.bit_length() + 1)):
        left = (value >> (index + 1)) & 1
        center = (value >> index) & 1
        right = (value >> (index - 1)) & 1 if index else 0
        result |= ((rule >> (4 * left + 2 * center + right)) & 1) << index
    return result


def inverse_mealy(value, width):
    state = 0
    result = 0
    flip = (0, 1, 1)
    sections = ((0, 2), (2, 0), (2, 1))
    for index in range(width):
        bit = (value >> index) & 1
        result |= (bit ^ flip[state]) << index
        state = sections[state][bit]
    return result


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    width = 6
    modulus = 1 << width
    inverse = {}
    for value in range(modulus):
        output = numbered_a(value, width)
        assert output == packed_a(value) % modulus
        assert output not in inverse
        inverse[output] = value
    assert set(inverse) == set(range(modulus))
    for value in range(modulus):
        assert inverse[value] == inverse_mealy(value, width)

    inverse_twice = inverse[inverse[1]]
    assert inverse_twice == 9
    conjugated_orbit = []
    table = []
    for low_pair in range(4):
        intermediate = (inverse_twice & ~3) | low_pair
        output = numbered_a(numbered_a(intermediate, width), width)
        assert output == packed_a(packed_a(intermediate)) % modulus
        conjugated_orbit.append(output)
        table.append({"intermediate": intermediate, "output_mod64": output})
    assert set(conjugated_orbit) == {1, 8, 10, 11}
    assert all(value >> 4 == 0 for value in conjugated_orbit)

    update_pairs = ((83, 222), (100, 222), (101, 221), (102, 221),
                    (222, 401), (221, 401))
    for value, expected in update_pairs:
        assert packed_h(value) == numbered_h(value) == expected
    assert {packed_h(packed_h(value)) for value in (83, 100, 101, 102)} == {401}
    assert max(value.bit_length() for value in (83, 100, 101, 102)) == 7
    assert 102 >= 1 << 2

    expected_sizes = (2, 4, 6, 11, 17, 28)
    expected_maxima = (1, 1, 3, 3, 7, 7)
    diagonal = []
    for m in range(1, 7):
        fibers = Counter()
        for value in range(1 << m):
            packed = numbered = value
            for _ in range(m):
                packed = packed_h(packed)
                numbered = numbered_h(numbered)
                assert packed == numbered
            fibers[packed] += 1
        energy = sum(count * count for count in fibers.values())
        maximum = max(fibers.values())
        assert sum(fibers.values()) == 1 << m
        assert len(fibers) == expected_sizes[m - 1]
        assert maximum == expected_maxima[m - 1]
        assert (1 << (2 * m)) <= len(fibers) * energy
        assert energy <= (1 << m) * maximum
        diagonal.append({"width_and_time": m, "image_size": len(fibers),
                         "max_fiber": maximum, "collision_energy": energy})

    changed_rule_rejected = any(numbered_h(value, 28) != expected
                                for value, expected in update_pairs)
    assert changed_rule_rejected
    sources = [
        HERE / "RESULTS-ORBIT-GROWTH-CONTROLS.md",
        HERE / "RESULTS.md",
        ROOT / "experiments/rule30/tp3-image-rank/RESULTS-CORE-DUALITY.md",
        ROOT / "experiments/rule30/tp3-image-rank/RESULTS-SIGNED-GEODESIC.md",
        ROOT / "docs/rule30/RESULTS-p3/RESULTS-p3-automaton-group-identification.md",
    ]
    receipt = {
        "status": "passed",
        "scope": "Two exact controls and finite width=time calibrations; the all-width collision-energy premise is unproved.",
        "conjugate_control": {
            "point": 1, "power": 2, "localization_bits": 6,
            "inverse_twice_mod64": inverse_twice, "table": table,
            "full_orbit": sorted(conjugated_orbit),
        },
        "inverse_branch_control": {
            "updates": update_pairs, "initial_width": 7, "time": 2,
            "refutes_diagonal_premise": False,
        },
        "diagonal_calibration_only": diagonal,
        "negative_controls": {
            "universal_fresh_high_pair_refuted": True,
            "no_consecutive_inverse_splits_refuted": True,
            "changed_numbered_rule_rejected": changed_rule_rejected,
        },
        "source_hashes": {str(path.relative_to(ROOT)): sha(path) for path in sources},
        "checker_sha256": sha(Path(__file__)),
    }
    output = HERE / "orbit_growth_controls_verification.json"
    output.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"status": "passed", "prefix_permutation_size": 64,
                      "conjugate_orbit": sorted(conjugated_orbit),
                      "exact_wall_updates": len(update_pairs),
                      "diagonal_widths": [1, 6],
                      "receipt": str(output.relative_to(ROOT))}, sort_keys=True))


if __name__ == "__main__":
    main()
