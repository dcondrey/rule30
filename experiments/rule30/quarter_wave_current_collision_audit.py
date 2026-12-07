"""Two exact lone-seed obstructions to a bounded local current correction.

Stdlib only. Prints JSON; --output additionally writes the same record.
No asymptotic statement or search beyond the two specified witnesses.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


# Indexed by the binary neighborhood 4*left + 2*center + right.
TRUTH_TABLE = (0, 1, 1, 1, 1, 0, 0, 0)
LAST_TIME = 42


def scalar_step(cells: set[int], time: int) -> set[int]:
    return {
        j for j in range(-time - 1, time + 2)
        if TRUTH_TABLE[
            4 * int(j - 1 in cells)
            + 2 * int(j in cells)
            + int(j + 1 in cells)
        ]
    }


def potential(cells: set[int]) -> int:
    return sum(
        1 if j % 4 == 1 else -1
        for j in cells if j > 0 and j % 2
    )


def current_charge(cells: set[int]) -> int:
    def q(j: int) -> int:
        return (
            2 * int(j in cells) * int(j + 1 in cells or j + 2 in cells)
            + int(j + 1 in cells) * int(j + 2 in cells)
        )

    return sum(
        q(j) - q(j + 2) for j in range(0, max(cells, default=0) + 1, 4)
    )


def current_polynomial(cells: set[int]) -> int:
    total = 0
    for j in range(1, max(cells, default=0) + 2, 2):
        left, center, right = (int(i in cells) for i in (j - 1, j, j + 1))
        defect = (
            center * right + 2 * left * center + 2 * left * right
            - 2 * left * center * right
        )
        total += (1 if j % 4 == 1 else -1) * defect
    return total


def window(cells: set[int], radius: int) -> str:
    return "".join(str(int(j in cells)) for j in range(-radius, radius + 1))


def audit() -> dict:
    rows = [{0}]
    packed = 1
    packed_rows = []
    for t in range(LAST_TIME + 1):
        cells = rows[t]
        assert packed == sum(1 << (j + t) for j in cells)
        assert current_charge(cells) == current_polynomial(cells)
        packed_rows.append(packed)
        if t < LAST_TIME:
            rows.append(scalar_step(cells, t))
            packed = (packed << 2) ^ ((packed << 1) | packed)

    for t in range(LAST_TIME):
        assert int(0 in rows[t]) == (
            potential(rows[t + 1]) - potential(rows[t])
            + current_charge(rows[t])
        )

    witnesses = []
    specifications = (
        (5, None, 20, 31, "11000001111", "00100011000", (-1, 1)),
        (2, 4, 29, 41, "00101", "11101", (-1, -4)),
    )
    for radius, clock, first, second, before, after, currents in specifications:
        endpoints = []
        for t, expected_current in zip((first, second), currents):
            assert window(rows[t], radius) == before
            assert window(rows[t + 1], radius) == after
            assert current_charge(rows[t]) == expected_current
            endpoints.append({
                "time": t,
                "clock_phase": None if clock is None else t % clock,
                "current": current_charge(rows[t]),
                "potential_before": potential(rows[t]),
                "potential_after": potential(rows[t + 1]),
                "center": int(0 in rows[t]),
                "packed_row_hex": hex(packed_rows[t]),
                "packed_next_row_hex": hex(packed_rows[t + 1]),
            })
        if clock is not None:
            assert first % clock == second % clock
        assert currents[0] != currents[1]
        witnesses.append({
            "radius": radius,
            "clock_period": clock,
            "window_before": before,
            "window_after": after,
            "endpoints": endpoints,
            "absolute_current_difference": abs(currents[0] - currents[1]),
            "minimum_maximum_residual": abs(currents[0] - currents[1]) / 2,
        })

    return {
        "status": "PASS",
        "scope": "Two finite actual-seed transition collisions; no asymptotic claim",
        "last_time": LAST_TIME,
        "scalar_vs_packed_rows_checked": LAST_TIME + 1,
        "direct_current_formula_agreements": LAST_TIME + 1,
        "potential_current_identities_checked": LAST_TIME,
        "center_prefix": "".join(str(int(0 in row)) for row in rows),
        "witnesses": witnesses,
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = json.dumps(audit(), indent=2, sort_keys=True) + "\n"
    if args.output is not None:
        args.output.write_text(result, encoding="utf-8")
    print(result, end="")


if __name__ == "__main__":
    main()
