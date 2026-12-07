from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def step(row: set[int]) -> set[int]:
    if not row:
        return set()
    return {
        i
        for i in range(min(row) - 1, max(row) + 2)
        if rule_bit(30, int(i - 1 in row), int(i in row), int(i + 1 in row))
    }


def lag_one(row: set[int]) -> set[int]:
    return row ^ step(row)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for left, center, right in itertools.product((0, 1), repeat=3):
        defect = rule_bit(30, left, center, right) ^ center
        assert defect == rule_bit(210, left, center, right)
        assert defect == (left ^ right ^ (center & right))

    polarization_cases = 0
    gated_cases = 0
    for values in itertools.product((0, 1), repeat=6):
        xl, xc, xr, zl, zc, zr = values
        transported = rule_bit(30, xl ^ zl, xc ^ zc, xr ^ zr)
        transported ^= rule_bit(30, xl, xc, xr)
        polarized = rule_bit(30, zl, zc, zr) ^ (xc & zr) ^ (zc & xr)
        assert transported == polarized
        polarization_cases += 1
        if zc == 0:
            assert transported == (zl ^ ((1 ^ xc) & zr))
            gated_cases += 1

    cases = []
    x = {0}
    for m in (2, 3, 8):
        y = set(range(-2 * m, 2 * m + 1, 2)) - {0}
        zx, zy = lag_one(x), lag_one(y)
        assert zx == {-1, 1}
        assert zy == {-1, 1, -2 * m - 1, 2 * m + 1}
        assert zx & set(range(-2 * m, 2 * m + 1)) == zy & set(
            range(-2 * m, 2 * m + 1)
        )
        assert 0 not in zx and 0 not in zy
        fx, fy = step(x), step(y)
        assert [int(i in fx) for i in (-1, 0, 1)] == [1, 1, 1]
        assert [int(i in fy) for i in (-1, 0, 1)] == [1, 0, 1]
        outputs = [int(0 in lag_one(fx)), int(0 in lag_one(fy))]
        assert outputs == [1, 0]
        assert int(0 in x) == 1 and int(0 in y) == 0
        for row, defect, output in ((x, zx, outputs[0]), (y, zy, outputs[1])):
            gated = int(-1 in defect) ^ ((1 ^ int(0 in row)) & int(1 in defect))
            assert gated == output
        cases.append({
            "M": m,
            "agreement_radius": 2 * m,
            "x": sorted(x),
            "y": sorted(y),
            "lag_images": [sorted(zx), sorted(zy)],
            "next_center_outputs": outputs,
            "supplied_centers": [1, 0],
        })

    here = Path(__file__).resolve().parent
    source = here / "RESULTS.md"
    receipt = {
        "status": "passed",
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "checker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "numbered_rule210_cases": 8,
        "polarization_cases": polarization_cases,
        "gated_cases": gated_cases,
        "finite_family_controls": cases,
        "scope": "Finite controls and local identities; the all-radius statement is a written proof.",
    }
    rendered = json.dumps(receipt, indent=2) + "\n"
    if args.write:
        (here / "lag_coordinate_nonlocality_verification.json").write_text(rendered)
    print(rendered, end="")


if __name__ == "__main__":
    main()
