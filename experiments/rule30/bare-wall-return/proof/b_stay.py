"""Uniform bound on a stay in B (exact, all rows, any tail).
Graph: window-L states whose 20-prefix lies in B (the 44-state SCC of K_20), edges for all 16
exteriors that keep the 20-prefix in B. A stay in B of length n blocks is a path of n states in
this graph. If the graph is acyclic its longest path bounds every stay. Tries L = 24, 28, 32.
Writes b_stay.json."""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
lab = np.load(HERE / "K20_scc_labels.npy")
info = json.loads((HERE / "K20_height.json").read_text())
S = np.load(HERE.parents[1] / "safe-invariant" / "safe_L20.npy").astype(bool)
Bm = np.flatnonzero((lab == info["label_B"]) & ~S).astype(np.int64)
M20 = (1 << 20) - 1


def Gv(y):
    for c in (0, 1, 1, 1):
        y = ((y << 1) | c) ^ (y | (y >> 1))
    return y


out = {}
for L in (24, 28, 32):
    st = (Bm[:, None] | (np.arange(1 << (L - 20), dtype=np.int64)[None, :] << 20)).ravel()
    st.sort()
    n = len(st)
    succ = []
    for e in range(16):
        t = Gv(st | (e << L)) & ((1 << L) - 1)
        j = np.searchsorted(st, t); j[j >= n] = 0
        succ.append(np.where(st[j] == t, j, -1))
    succ = np.stack(succ)          # (16, n), -1 = leaves B
    # longest path by iterated relaxation; acyclic iff it converges within n rounds
    lp = np.ones(n, np.int64); badc = (st & 1).astype(np.int64)
    lb = badc.copy()
    conv = False
    for it in range(n + 1):
        nxt = np.where(succ >= 0, lp[np.maximum(succ, 0)], 0).max(axis=0) + 1
        nb = np.where(succ >= 0, lb[np.maximum(succ, 0)], 0).max(axis=0) + badc
        if (nxt == lp).all() and (nb == lb).all():
            conv = True
            break
        lp, lb = nxt, nb
    acyclic = conv
    out[L] = dict(states=int(n), acyclic=acyclic, longest_stay_blocks=int(lp.max()) if acyclic else None,
                  most_bad_in_stay=int(lb.max()) if acyclic else None, rounds=it)
    print(L, out[L], flush=True)
    if acyclic:
        break
(HERE / "b_stay.json").write_text(json.dumps(out) + "\n")
