"""v(l): distinct composite states visited by the actual query (step 2b of SCOPE.md).

The zero-input path of the exact product machine K_B^l at digit position j is
the tuple (sigma(l', j))_{l' <= l}.  Each coordinate is eventually periodic in
j (its column of the left frame), so the tuple path is eventually periodic
with preperiod max_l' pre(l') and period lcm_l' per(l') (all periods found are
powers of two, so the lcm is the max), and the number of distinct tuples is
v(l) = preperiod + period.  Inputs: columns_<tag>.npz from nonaffine_reads.py,
whose per-column `onset` is lastfail + 1 for the column's minimal period p, so
the exact preperiod in t is onset - p, and in j it is that minus l - 1.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def visited(tag: str) -> dict:
    z = np.load(HERE / f"columns_{tag}.npz")
    onset, period = z["onset"], z["period"]
    L = (onset.size - 2) // 2 + 1
    pre_j = np.zeros(L + 1, dtype=np.int64)
    per_l = np.zeros(L + 1, dtype=np.int64)
    known = np.ones(L + 1, dtype=bool)
    for l in range(2, L + 1):
        u = 2 * l - 3
        p0, p1 = int(period[u]), int(period[u + 1])
        if p0 == 0 or p1 == 0:
            known[l] = False
            continue
        pre_t = max(int(onset[u]) - p0, int(onset[u + 1]) - p1)
        pre_j[l] = max(0, pre_t - l + 1)
        per_l[l] = max(p0, p1)
    # pass 1 is B then A forever: preperiod 2 (positions 0,1), period 1
    pre_j[1] = 2
    per_l[1] = 1
    rows = []
    run_pre, run_per = 0, 1
    ok = True
    dyadic = {1 << k for k in range(0, 20)}
    for l in range(1, L + 1):
        if not known[l]:
            ok = False
        if ok:
            run_pre = max(run_pre, int(pre_j[l]))
            run_per = max(run_per, int(per_l[l]))
        if l in dyadic or l == L:
            rows.append({"l": l, "known": ok, "preperiod_j": run_pre if ok else None,
                         "period": run_per if ok else None, "v": (run_pre + run_per) if ok else None,
                         "v_over_l": ((run_pre + run_per) / l) if ok else None})
    last_known = int(np.max(np.nonzero(known)[0])) if known.any() else 0
    first_unknown = int(np.min(np.nonzero(~known)[0])) if (~known).any() else None
    return {"tag": tag, "L": L, "first_l_with_unknown_period": first_unknown, "rows": rows,
            "preperiod_j_at_dyadic_l": {str(l): int(pre_j[l]) for l in sorted(dyadic) if l <= L and known[l]},
            "period_at_dyadic_l": {str(l): int(per_l[l]) for l in sorted(dyadic) if l <= L and known[l]}}


if __name__ == "__main__":
    tags = sys.argv[1:] or ["r30"]
    out = {t: visited(t) for t in tags}
    (HERE / "visited_states.json").write_text(json.dumps(out, indent=1) + "\n")
    for t, r in out.items():
        print(t, "first unknown l", r["first_l_with_unknown_period"])
        for row in r["rows"]:
            print("  ", row)
