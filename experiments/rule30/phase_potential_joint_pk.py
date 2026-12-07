"""Diagnostic: track P_t and the nonlinear current term K_t jointly on the
actual lone-seed orbit, to check empirically whether the telescoping
identity's permitted cancellation between the two terms (2b-ii) is actually
exploited by the real seed, versus each term needing an independent
sublinear bound (2a-i / 2b-i).

Reimplements the same validated seed evolution and P/K formulas as
quarter_wave_current_audit.py (not imported, to avoid touching that file
while it may be under concurrent edit elsewhere), with incremental
checkpoint writes for a long unattended run.

This is a diagnostic, not a proof.

Run with uv run python experiments/rule30/phase_potential_joint_pk.py
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path


def count_residues(word: int, masks: list[int]) -> list[int]:
    return [(word & mask).bit_count() for mask in masks]


def run(horizon: int, output: Path) -> None:
    copies = (horizon + 4) // 4
    base = ((1 << (4 * copies)) - 1) // 15
    masks = [base << r for r in range(4)]

    row = 1
    total_ones = total_current = 0
    max_p = max_current_discrepancy = max_center_discrepancy = 0
    records: list[dict] = []
    start = time.time()
    for t in range(horizon + 1):
        right = row >> t
        counts = count_residues(right, masks)
        p = counts[1] - counts[3]
        pairs = count_residues(right & (right >> 1), masks)
        gaps = count_residues(right & ~(right >> 1) & (right >> 2), masks)
        current = (pairs[1] - pairs[3]
                   + 2 * (pairs[0] - pairs[2] + gaps[0] - gaps[2]))
        center = right & 1
        center_discrepancy = 2 * total_ones - t
        current_discrepancy = 2 * total_current - t
        assert center_discrepancy == 2 * p + current_discrepancy
        max_p = max(max_p, abs(p))
        max_center_discrepancy = max(max_center_discrepancy, abs(center_discrepancy))
        max_current_discrepancy = max(max_current_discrepancy, abs(current_discrepancy))
        if t >= 16 and t & (t - 1) == 0:
            records.append({
                "T": t,
                "potential": p,
                "center_discrepancy_2A_minus_T": center_discrepancy,
                "current_discrepancy_2sumK_minus_T": current_discrepancy,
                "max_potential_through_T": max_p,
                "max_center_discrepancy_through_T": max_center_discrepancy,
                "max_current_discrepancy_through_T": max_current_discrepancy,
                "elapsed_sec": time.time() - start,
            })
            output.write_text(json.dumps({
                "status": "IN_PROGRESS" if t < horizon else "DONE",
                "scope": "Diagnostic joint P_t/current tracking; no asymptotic claim",
                "horizon_target": horizon,
                "horizon_reached": t,
                "records": records,
            }, indent=2) + "\n")
        total_ones += center
        total_current += current
        row = (row << 2) ^ ((row << 1) | row)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--horizon", type=int, default=1 << 24)
    parser.add_argument("--output", type=Path,
                         default=Path("experiments/rule30/phase-potential-joint-pk.json"))
    args = parser.parse_args()
    run(args.horizon, args.output)


if __name__ == "__main__":
    main()
