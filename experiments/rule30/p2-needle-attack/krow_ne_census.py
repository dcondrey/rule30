#!/usr/bin/env python3
"""Exhaustive NEAR-EXTREMAL null census for krow_PREREG.md.

`estate_census.json` stores only a 1500-state sample of the typical population,
which yields 1-45 near-extremal states per cell -- far too few for a stable p95
and therefore useless as a null that could kill a signal.

This enumerates EVERY live state per cell (same BFS as estate_family_census.py)
and stores, for each state whose hard-core survival is at least
`max_survival - 3`, its live state at its own K0/K1/K2 anchor row.  Output:
krow_ne_census.json.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

from estate_family_census import enumerate_leaves  # noqa: E402
from krow_analysis import BOUNDARY, force_live, hc_run  # noqa: E402

NS = list(range(10, 21))
ARMS = ("all", "hardcore")
CS = (2, 3)
BAND = 3    # preregistered band [m-BAND, m-1]; exhaustively too small to use
TOPK = 400  # declared deviation: the TOPK longest-surviving NON-extremal states


def cell(n, c, arm):
    """Two passes: the first only histograms survival (no state storage), the
    second re-forces and keeps the states above the threshold the histogram
    picks.  This keeps memory flat on the 131k-state cells."""
    t0 = time.perf_counter()
    rows = n + 4
    leaves, _ = enumerate_leaves(n, arm)
    survs = {}
    for val in leaves.values():
        live = val["edge"][:-1]
        cont, _ = force_live(live, c, rows)
        survs[hc_run(BOUNDARY[live[0]], cont)] = survs.get(
            hc_run(BOUNDARY[live[0]], cont), 0) + 1
    m = max(survs)
    # threshold: lowest survival T < m such that |{T <= s < m}| >= TOPK
    running = 0
    threshold = m - 1
    for s in range(m - 1, -1, -1):
        running += survs.get(s, 0)
        threshold = s
        if running >= TOPK:
            break
    keep = {}
    for key, val in leaves.items():
        live = val["edge"][:-1]
        cont, states = force_live(live, c, rows)
        s = hc_run(BOUNDARY[live[0]], cont)
        if threshold <= s < m:
            keep[key] = (s, states)
    out = {"n": n, "c": c, "arm": arm, "max_survival": m,
           "survival_histogram": {str(k): v for k, v in sorted(survs.items())},
           "distinct_live_states": len(leaves), "band": BAND,
           "topk": TOPK, "threshold": threshold,
           "pool_survivals": sorted({s for s, _ in keep.values()}, reverse=True)}
    for anchor, back in (("K0", 0), ("K1", 1), ("K2", 2)):
        pool = []
        for s, states in keep.values():
            t = s - back
            if t < 0 or t >= len(states):
                continue
            pool.append(list(states[t]))
        out[f"ne_{anchor}"] = pool
    out["ne_counts"] = {a: len(out[f"ne_{a}"]) for a in ("K0", "K1", "K2")}
    out["seconds"] = time.perf_counter() - t0
    return out


def main():
    path = HERE / "krow_ne_census.json"
    cells = json.loads(path.read_text()) if path.exists() else {}
    for n in NS:
        for arm in ARMS:
            for c in CS:
                k = f"n{n}_c{c}_{arm}"
                if k in cells:
                    print("skip", k, flush=True)
                    continue
                out = cell(n, c, arm)
                print(f"{k}: max_surv={out['max_survival']} "
                      f"thr={out['threshold']} pool_surv={out['pool_survivals']} "
                      f"states={out['distinct_live_states']} "
                      f"ne={out['ne_counts']} t={out['seconds']:.1f}s",
                      flush=True)
                cells[k] = out
                path.write_text(json.dumps(cells))


if __name__ == "__main__":
    main()
