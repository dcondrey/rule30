"""Diagnostic: split P_t into four quarter-regions by position (Q1..Q4,
each of width t/4) on the actual lone-seed orbit, to localize which region
of the causal cone drives the growth of max|P_t| more precisely than a
single near/far split.

This is a diagnostic, not a proof.

Run with uv run python experiments/rule30/phase_potential_quartile_split.py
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
    max_p = 0
    max_q = [0, 0, 0, 0]
    start = time.time()
    for t in range(horizon + 1):
        right = row >> t
        edges = [0, t // 4, t // 2, (3 * t) // 4, t + 1]
        p_q = []
        for k in range(4):
            lo, hi = edges[k], edges[k + 1]
            lo_mask = (1 << lo) - 1
            hi_mask = (1 << hi) - 1
            region_word = right & (hi_mask ^ lo_mask)
            counts = count_residues(region_word, masks)
            p_q.append(counts[1] - counts[3])
        p = sum(p_q)
        assert p == (count_residues(right, masks)[1] - count_residues(right, masks)[3])
        max_p = max(max_p, abs(p))
        max_q = [max(m, abs(v)) for m, v in zip(max_q, p_q)]
        if t >= 16 and t & (t - 1) == 0:
            records.append({
                "T": t,
                "potential": p,
                "potential_q1": p_q[0],
                "potential_q2": p_q[1],
                "potential_q3": p_q[2],
                "potential_q4": p_q[3],
                "max_potential_through_T": max_p,
                "max_q1_through_T": max_q[0],
                "max_q2_through_T": max_q[1],
                "max_q3_through_T": max_q[2],
                "max_q4_through_T": max_q[3],
                "elapsed_sec": time.time() - start,
            })
            output.write_text(json.dumps({
                "status": "IN_PROGRESS" if t < horizon else "DONE",
                "scope": "Diagnostic quartile split of P_t; no asymptotic claim",
                "horizon_target": horizon,
                "horizon_reached": t,
                "records": records,
            }, indent=2) + "\n")
        row = (row << 2) ^ ((row << 1) | row)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--horizon", type=int, default=1 << 24)
    parser.add_argument("--output", type=Path,
                         default=Path("experiments/rule30/phase-potential-quartile-split.json"))
    args = parser.parse_args()
    run(args.horizon, args.output)


if __name__ == "__main__":
    main()
