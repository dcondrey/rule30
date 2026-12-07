#!/usr/bin/env python3
"""Extend the hard-core arm to n=21..25 so the near-extremal null exists.

At n<=20 the hard-core arm has only ~50-3000 live states, so the pool of
long-surviving NON-extremal states is 1-45 deep and its p95 is meaningless.
That is exactly the arm in which the killing-row prefix signal survived the
row-matched null, so the decisive control cannot be run there without more
states.  The hard-core word count is F(n+2), so n=25 is still cheap.

Writes krow_hc_extend.json in the same schema the analysis consumes:
extremal states, a typical sample, and the near-extremal pool per anchor.
"""
from __future__ import annotations

import json
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

from estate_family_census import enumerate_leaves  # noqa: E402
from krow_analysis import BOUNDARY, force_live, hc_run  # noqa: E402

NS = list(range(21, 31))
CS = (2, 3)
TOPK = 400
TYPICAL_SAMPLE = 1500


def cell(n, c, seed=0):
    """Two passes.  Pass 1 histograms survival and keeps only the O(1) extremal
    records; pass 2 re-forces and keeps only the states above the pool
    threshold.  Holding every state list at once is multiple GB by n=30.
    """
    t0 = time.perf_counter()
    rows = n + 4
    leaves, _ = enumerate_leaves(n, arm_name := "hardcore")
    survs = {}
    for val in leaves.values():
        live = val["edge"][:-1]
        cont, _ = force_live(live, c, rows)
        s = hc_run(BOUNDARY[live[0]], cont)
        assert s < n + 2, ("gamma<1!", n, c, val["word"], s)
        survs[s] = survs.get(s, 0) + 1
    m = max(survs)
    running = 0
    threshold = m - 1
    for s in range(m - 1, -1, -1):
        running += survs.get(s, 0)
        threshold = s
        if running >= TOPK:
            break

    extremal, typical, pool = [], [], []
    for val in leaves.values():
        live = val["edge"][:-1]
        cont, states = force_live(live, c, rows)
        s = hc_run(BOUNDARY[live[0]], cont)
        if s == m:
            extremal.append({
                "live_state": list(live),
                "full_edge": list(val["edge"]),
                "fiber": val["count"],
                "rep_word": list(val["word"]),
                "continuation": cont[:s + 2],
                "survival": s,
            })
        else:
            typical.append(list(live))
            if threshold <= s:
                pool.append((s, states))
    rng = random.Random(seed)
    if len(typical) > TYPICAL_SAMPLE:
        typical = rng.sample(typical, TYPICAL_SAMPLE)

    out = {"n": n, "c": c, "arm": arm_name, "rows": rows,
           "max_survival": m, "gamma": (n + 2) - m,
           "distinct_live_states": len(leaves),
           "num_extremal_states": len(extremal),
           "survival_histogram": {str(k): v for k, v in sorted(survs.items())},
           "threshold": threshold,
           "pool_survivals": sorted({s for s, _ in pool}, reverse=True),
           "extremal": extremal, "typical_sample": typical}
    for anchor, back in (("K0", 0), ("K1", 1), ("K2", 2)):
        got = []
        for s, states in pool:
            t = s - back
            if 0 <= t < len(states):
                got.append(list(states[t]))
        out[f"ne_{anchor}"] = got
    out["ne_counts"] = {a: len(out[f"ne_{a}"]) for a in ("K0", "K1", "K2")}
    out["seconds"] = time.perf_counter() - t0
    return out


def main():
    path = HERE / "krow_hc_extend.json"
    cells = json.loads(path.read_text()) if path.exists() else {}
    for n in NS:
        for c in CS:
            k = f"n{n}_c{c}_hardcore"
            if k in cells:
                print("skip", k, flush=True)
                continue
            out = cell(n, c)
            print(f"{k}: max_surv={out['max_survival']} gamma={out['gamma']} "
                  f"states={out['distinct_live_states']} "
                  f"extremal={out['num_extremal_states']} "
                  f"thr={out['threshold']} pool_surv={out['pool_survivals']} "
                  f"ne={out['ne_counts']} t={out['seconds']:.1f}s", flush=True)
            cells[k] = out
            path.write_text(json.dumps(cells))


if __name__ == "__main__":
    main()
