"""Exploratory (not pre-registered): ancestor cost of every tape edge.

For a tape prefix alpha and next scalar s, the edge cost is
log2(|C_r(alpha)| / |C_r(alpha s)|). (C) says the total cost of a tape is at least
its repeat count D. This reports, per r, the most zero-cost repeat edges on one
tape, the longest run of consecutive zero-cost edges, the cheapest repeat and
alternating edges, and the smallest (total cost - D) over tapes with D>=1.
Usage: uv run --no-project python edge_costs.py R_MAX
"""
import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from analyze_tapes import load, prefix_counts  # noqa: E402


def main():
    out = {}
    for r in range(3, int(sys.argv[1]) + 1):
        C = prefix_counts(load(r))
        free_rep = free_run = 0
        cheapest = {"repeat": math.inf, "alternate": math.inf}
        best_margin = (math.inf, "")
        for a in C:
            if len(a) < 2:
                continue
            z = run = d = 0
            for n in range(1, len(a)):
                cost = math.log2(C[a[:n]] / C[a[:n + 1]])
                kind = "repeat" if a[n] == a[n - 1] else "alternate"
                cheapest[kind] = min(cheapest[kind], cost)
                if kind == "repeat":
                    d += 1
                    z += cost == 0
                run = run + 1 if cost == 0 else 0
                free_run = max(free_run, run)
            free_rep = max(free_rep, z)
            if d:
                margin = (2 * r - 1) - math.log2(C[a]) - d
                best_margin = min(best_margin, (round(margin, 4), "".join(map(str, a))))
        out[r] = dict(max_zero_cost_repeats=free_rep, longest_zero_cost_run=free_run,
                      cheapest_repeat_bits=round(cheapest["repeat"], 4),
                      cheapest_alternate_bits=round(cheapest["alternate"], 4),
                      min_margin_D_ge_1=best_margin[0], min_margin_tape=best_margin[1])
        print(r, json.dumps(out[r]))
    json.dump(out, open(HERE / "edge-costs.json", "w"), indent=1)


if __name__ == "__main__":
    main()
