#!/usr/bin/env python3
"""Construct finite witnesses from the interaction-width proof; no rank search."""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path


# A term (phase, offsets, coefficient) contributes at starts i=phase mod period.
# All examples are sparse monomial descriptions of arbitrary local densities.
Term = tuple[int, tuple[int, ...], int]


def residue(value: int, modulus: int) -> int:
    return value % modulus if modulus else value


def canonical(terms: list[Term], period: int, modulus: int) -> dict:
    out: dict[tuple[int, tuple[int, ...]], int] = {}
    for phase, offsets, coefficient in terms:
        assert offsets and len(set(offsets)) == len(offsets)
        lo = min(offsets)
        key = ((phase + lo) % period, tuple(sorted(j - lo for j in offsets)))
        out[key] = residue(out.get(key, 0) + coefficient, modulus)
    return {key: value for key, value in out.items() if value}


def energy(row: set[int], terms: list[Term], period: int, modulus: int) -> int:
    """Direct evaluation of the supplied, unnormalized density terms."""
    if not row:
        return 0
    value = 0
    for phase, offsets, coefficient in terms:
        for start in range(min(row) - min(offsets), max(row) - max(offsets) + 1):
            if start % period == phase % period and all(start + j in row for j in offsets):
                value += coefficient
    return residue(value, modulus)


def forward(row: set[int]) -> set[int]:
    if not row:
        return set()
    return {i for i in range(min(row) - 1, max(row) + 2)
            if (30 >> (4 * int(i - 1 in row) + 2 * int(i in row) + int(i + 1 in row))) & 1}


def witness(terms: list[Term], period: int = 1, modulus: int = 0,
            eigenvalue: int = 1) -> dict:
    coeffs = canonical(terms, period, modulus)
    if not coeffs:
        return {"trivial_after_spatial_cancellation": True}
    width = 1 + max(max(offsets) for _, offsets in coeffs)
    interior: set[int] = set()
    if width >= 2:
        phase = next(phase for phase, offsets in coeffs if max(offsets) + 1 == width)
        candidates = [offsets for p, offsets in coeffs if p == phase and max(offsets) + 1 == width]
        chosen = min(candidates, key=lambda s: (len(s), s))
        coefficient = coeffs[(phase, chosen)]
        target = [int(j in chosen) for j in range(1, width - 1)]
        middle = [0, 0]
        for bit in reversed(target):
            middle.insert(0, bit ^ (middle[0] | middle[1]))
        assert len(middle) == width
        interior = {phase + j for j, value in enumerate(middle) if value}
        left, right = phase - 1, phase + width
        expected = residue((-1 if middle[0] | middle[1] else 1) * coefficient, modulus)
        branch = "two_outer_sites"
    else:
        phase = next((p for (p, _), c in coeffs.items() if residue(2 * c, modulus)), None)
        if phase is not None:
            coefficient = coeffs[(phase, (0,))]
            left, right = phase - 1, phase + 1
            expected = residue(-2 * coefficient, modulus)
            branch = "width_one_non_torsion"
        else:
            phase = next(p for p, _ in coeffs)
            coefficient = coeffs[(phase, (0,))]
            left, right = phase, phase + 1
            expected = residue(-coefficient, modulus)
            branch = "width_one_order_two"
    assert expected != 0

    cases = []
    for a, b in itertools.product((0, 1), repeat=2):
        row = interior | ({left} if a else set()) | ({right} if b else set())
        image = forward(row)
        initial = energy(row, terms, period, modulus)
        final = energy(image, terms, period, modulus)
        defect = residue(final - eigenvalue * initial, modulus)
        cases.append({"outer_bits": [a, b], "input": sorted(row), "image": sorted(image),
                      "initial_value": initial, "final_value": final, "defect": defect})
    mixed_input = residue(cases[3]["initial_value"] - cases[2]["initial_value"] -
                          cases[1]["initial_value"] + cases[0]["initial_value"], modulus)
    mixed_defect = residue(cases[3]["defect"] - cases[2]["defect"] -
                           cases[1]["defect"] + cases[0]["defect"], modulus)
    assert mixed_input == 0
    assert mixed_defect == expected
    failing = next(i for i, case in enumerate(cases) if case["defect"] != 0)
    return {"trivial_after_spatial_cancellation": False, "canonical_width": width,
            "branch": branch, "period": period, "modulus": modulus, "eigenvalue": eigenvalue,
            "expected_mixed_defect": expected, "actual_mixed_defect": mixed_defect,
            "violating_case": failing, "cases": cases}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    cases = [
        ("spatial_coboundary", [(0, (0,), 1), (0, (1,), -1)], 1, 0, 1),
        ("canceled_leading_pair", [(0, (0, 1), 1), (0, (1, 2), -1), (0, (0,), 1)], 1, 0, 1),
        ("order_two_mass", [(0, (0,), 1)], 1, 2, 1),
        ("order_two_in_z4", [(0, (0,), 2)], 1, 4, 1),
        ("phase_dependent_pair_z5", [(0, (0, 4), 2), (1, (1, 5), 3), (2, (0, 1, 4), 1)], 3, 5, 2),
        ("width37_sparse_density", [(0, (0, 5, 17, 36), 1), (0, (0, 1, 5, 17, 36), -1),
                                     (0, (0, 36), 3), (0, (2,), 7)], 1, 0, -1),
    ]
    result = {}
    for name, terms, period, modulus, eigenvalue in cases:
        result[name] = witness(terms, period, modulus, eigenvalue)
    assert result["spatial_coboundary"]["trivial_after_spatial_cancellation"]
    assert result["canceled_leading_pair"]["canonical_width"] == 1
    assert result["width37_sparse_density"]["canonical_width"] == 37
    payload = {"examples": result,
               "scope": "Constructive checks of the proof mechanism; no conservation-rank or seed-orbit census.",
               "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    args.output.write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps({name: {k: v for k, v in value.items() if k != "cases"}
                      for name, value in result.items()}, indent=2))


if __name__ == "__main__":
    main()
