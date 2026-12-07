"""Diagnostic: split the quarter-wave potential P_t into a near-seed half
(positions 0..h) and a near-edge half (positions h..t, h = t // 2) on the
actual lone-seed orbit, to see which half drives the growth of max|P_t|.

This is a diagnostic, not a proof. It answers: does the empirical sublinear
growth of max|P_t| come from the near-edge region (where Rule 30's left
wake is known to be linear/XOR-periodic, hence potentially tractable) or
from the near-seed region (deep in the chaotic bulk, hence not obviously
tractable by the same route)?

Run with uv run python experiments/rule30/phase_potential_edge_split.py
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
    records: list[dict] = []
    max_p = max_near = max_far = 0
    start = time.time()
    for t in range(horizon + 1):
        right = row >> t
        h = t // 2
        near_word = right & ((1 << h) - 1)
        far_word = right ^ near_word
        total_counts = count_residues(right, masks)
        near_counts = count_residues(near_word, masks)
        far_counts = [tc - nc for tc, nc in zip(total_counts, near_counts)]
        p = total_counts[1] - total_counts[3]
        p_near = near_counts[1] - near_counts[3]
        p_far = far_counts[1] - far_counts[3]
        assert p == p_near + p_far
        max_p = max(max_p, abs(p))
        max_near = max(max_near, abs(p_near))
        max_far = max(max_far, abs(p_far))
        if t >= 16 and t & (t - 1) == 0:
            records.append({
                "T": t,
                "potential": p,
                "potential_near": p_near,
                "potential_far": p_far,
                "max_potential_through_T": max_p,
                "max_near_through_T": max_near,
                "max_far_through_T": max_far,
                "elapsed_sec": time.time() - start,
            })
            output.write_text(json.dumps({
                "status": "IN_PROGRESS" if t < horizon else "DONE",
                "scope": "Diagnostic split of P_t into near-seed/near-edge halves; no asymptotic claim",
                "horizon_target": horizon,
                "horizon_reached": t,
                "records": records,
            }, indent=2) + "\n")
        row = (row << 2) ^ ((row << 1) | row)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--horizon", type=int, default=1 << 24)
    parser.add_argument("--output", type=Path,
                         default=Path("experiments/rule30/phase-potential-edge-split.json"))
    args = parser.parse_args()
    run(args.horizon, args.output)


if __name__ == "__main__":
    main()
