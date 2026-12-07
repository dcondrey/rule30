"""E1: exhaustive H-visit budget B(r) and the first-return table.

Usage: uv run --offline --no-project --with numpy python -B e1_budget.py [R=24] [TABLE_BITS=22]
For every y < 2^R: visit blocks up to certified entry (wlib.orbit_visits). Writes e1_budget.json
(B(r), argmax seeds and their visit blocks per exact width r) and, for y < 2^TABLE_BITS,
scratch/e1_returns.npz (seed, k, tau of every first return h = G^k(y) -> G^(k+tau)(y)) and per-seed V.
"""
import json
import sys
from multiprocessing import Pool

import numpy as np
from pathlib import Path

from wlib import orbit_visits

R = int(sys.argv[1]) if len(sys.argv) > 1 else 24
TB = int(sys.argv[2]) if len(sys.argv) > 2 else 22
CH = 1 << 16


def work(lo):
    V = np.zeros(CH, np.uint16)
    E = np.zeros(CH, np.uint16)
    best = {}
    rs, rk, rt = [], [], []
    for i in range(CH):
        y = lo + i
        vis, e = orbit_visits(y)
        V[i], E[i] = len(vis), e
        w = y.bit_length()
        b = best.get(w)
        if b is None or len(vis) > b[0]:
            best[w] = [len(vis), [(y, vis)]]
        elif len(vis) == b[0] and len(b[1]) < 5:
            b[1].append((y, vis))
        if y < (1 << TB):
            for a, c in zip(vis, vis[1:]):
                rs.append(y); rk.append(a); rt.append(c - a)
    return lo, V, E, best, rs, rk, rt


if __name__ == "__main__":
    n = 1 << R
    Vt = np.zeros(1 << TB, np.uint16)
    Et = np.zeros(1 << TB, np.uint16)
    best, RS, RK, RT, maxent = {}, [], [], [], 0
    with Pool(10) as p:
        for lo, V, E, b, rs, rk, rt in p.imap_unordered(work, range(0, n, CH)):
            maxent = max(maxent, int(E.max()))
            if lo < (1 << TB):
                Vt[lo:lo + CH], Et[lo:lo + CH] = V, E
                RS += rs; RK += rk; RT += rt
            for w, (v, lst) in b.items():
                c = best.get(w)
                if c is None or v > c[0]:
                    best[w] = [v, lst]
                elif v == c[0]:
                    c[1] = sorted(c[1] + lst)[:5]
    out = {"R": R, "max_entry_block": maxent,
           "B_exact_width": {w: {"B": best[w][0], "argmax": [{"seed": y, "visits": vis} for y, vis in sorted(best[w][1])]}
                             for w in sorted(best)}}
    run = 0
    out["B_r"] = {}
    for w in sorted(best):
        run = max(run, best[w][0]); out["B_r"][w] = run
    json.dump(out, open("e1_budget.json", "w"), indent=1)
    o = np.argsort(np.array(RS, np.uint64) * 8192 + np.array(RK, np.uint64), kind="stable")
    Path("scratch").mkdir(exist_ok=True)
    np.savez_compressed("scratch/e1_returns.npz", seed=np.array(RS, np.uint32)[o], k=np.array(RK, np.uint16)[o],
                        tau=np.array(RT, np.uint16)[o], V=Vt, E=Et)
    print("B(r):", out["B_r"]); print("returns:", len(RS), "max entry", maxent)
