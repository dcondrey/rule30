"""Exact quarter-wave potential/current checks on the actual Rule 30 seed.

No asymptotic estimate is inferred from the finite diagnostics.
Run with uv run python experiments/rule30/quarter_wave_current_audit.py.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def scalar_step(cells: set[int]) -> set[int]:
    if not cells:
        return set()
    return {i for i in range(min(cells) - 1, max(cells) + 2)
            if ((i - 1 in cells) ^ ((i in cells) or (i + 1 in cells)))}


def scalar_potential(cells: set[int]) -> int:
    return sum(1 if i % 4 == 1 else -1 if i % 4 == 3 else 0
               for i in cells if i > 0)


def scalar_charge(cells: set[int], i: int) -> int:
    return (2 * int(i in cells) * int(i + 1 in cells or i + 2 in cells)
            + int(i + 1 in cells) * int(i + 2 in cells))


def scalar_current(cells: set[int]) -> int:
    return sum(scalar_charge(cells, i) - scalar_charge(cells, i + 2)
               for i in range(0, max(cells, default=0) + 1, 4))


def finite_checks() -> dict[str, int]:
    checked = cutoff_checked = 0
    for width in range(1, 11):
        for word in range(1 << width):
            for origin in (-width, -(width // 2), 0):
                cells = {origin + i for i in range(width) if (word >> i) & 1}
                new = scalar_step(cells)
                assert int(0 in cells) == (scalar_potential(new)
                                          - scalar_potential(cells)
                                          + scalar_current(cells))
                checked += 1
                for cutoff in (4, 8, 12):
                    p = scalar_potential({i for i in cells if i < cutoff})
                    new_p = scalar_potential({i for i in new if i < cutoff})
                    current = sum(scalar_charge(cells, i)
                                  - scalar_charge(cells, i + 2)
                                  for i in range(0, cutoff, 4))
                    assert int(0 in cells) - int(cutoff in cells) == new_p - p + current
                    assert abs(p) <= cutoff // 4
                    cutoff_checked += 1
    return {"finite_rows_and_placements_checked": checked,
            "finite_cutoff_cases_checked": cutoff_checked}


def periodic_controls() -> dict[str, list[str]]:
    def step(word: str) -> str:
        n = len(word)
        return "".join(str(int(word[(i - 1) % n])
                           ^ (int(word[i]) | int(word[(i + 1) % n])))
                       for i in range(n))

    cycles = {
        "arbitrary_predecessor_depth": ["0010", "0111", "0100", "1110",
                                       "1000", "1101", "0001", "1011"],
        "nonzero_time_average_phase_bias": ["100111110000", "111100001001",
                                            "000010011111"],
    }
    for cycle in cycles.values():
        for i, word in enumerate(cycle):
            assert step(word) == cycle[(i + 1) % len(cycle)]
    for word in cycles["nonzero_time_average_phase_bias"]:
        assert scalar_potential({i for i, bit in enumerate(word) if bit == "1"}) == -1
    return cycles


def seed_audit(horizon: int) -> list[dict]:
    # Four residue masks, all with a fixed physical origin at cell zero.
    copies = (horizon + 4) // 4
    base = ((1 << (4 * copies)) - 1) // 15
    masks = [base << r for r in range(4)]

    def count_residues(word: int) -> list[int]:
        return [(word & mask).bit_count() for mask in masks]

    row = 1
    scalar = {0}
    total_ones = total_current = 0
    maximum_p = maximum_current_discrepancy = maximum_center_discrepancy = 0
    previous = None
    results = []
    for t in range(horizon + 1):
        right = row >> t
        counts = count_residues(right)
        p = counts[1] - counts[3]
        assert abs(p) <= (t + 3) // 4
        pairs = count_residues(right & (right >> 1))
        gaps = count_residues(right & ~(right >> 1) & (right >> 2))
        current = (pairs[1] - pairs[3]
                   + 2 * (pairs[0] - pairs[2] + gaps[0] - gaps[2]))
        center = right & 1
        if previous is not None:
            old_p, old_current, old_center = previous
            assert old_center == p - old_p + old_current
        if t <= 128:
            assert p == scalar_potential(scalar)
            assert current == scalar_current(scalar)
            assert center == int(0 in scalar)
            assert row == sum(1 << (i + t) for i in scalar)
            scalar = scalar_step(scalar)

        center_discrepancy = 2 * total_ones - t
        current_discrepancy = 2 * total_current - t
        assert center_discrepancy == 2 * p + current_discrepancy
        maximum_p = max(maximum_p, abs(p))
        maximum_center_discrepancy = max(maximum_center_discrepancy,
                                         abs(center_discrepancy))
        maximum_current_discrepancy = max(maximum_current_discrepancy,
                                          abs(current_discrepancy))
        if t >= 16 and t & (t - 1) == 0:
            results.append({
                "T": t,
                "potential": p,
                "center_discrepancy_2A_minus_T": center_discrepancy,
                "current_discrepancy_2sumK_minus_T": current_discrepancy,
                "max_potential_through_T": maximum_p,
                "max_center_discrepancy_through_T": maximum_center_discrepancy,
                "max_current_discrepancy_through_T": maximum_current_discrepancy,
            })
        total_ones += center
        total_current += current
        previous = p, current, center
        row = (row << 2) ^ ((row << 1) | row)
    return results


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--horizon", type=int, default=131072)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.horizon < 16:
        parser.error("horizon must be at least 16")
    result = {"status": "PASS",
              "scope": "Exact identities and finite seed maxima; no asymptotic claim",
              **finite_checks(),
              "periodic_controls": periodic_controls(),
              "horizon": args.horizon,
              "seed_records": seed_audit(args.horizon)}
    encoded = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(encoded)
    print(encoded, end="")


if __name__ == "__main__":
    main()
