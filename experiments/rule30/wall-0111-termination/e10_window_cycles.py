"""E10: lengths of closed walks through bad states (x_1 = 1) in the window-20 graph.

Usage: uv run --offline --no-project --with numpy --with scipy python -B e10_window_cycles.py [NMAX=18]
Nodes are 20-cell prefixes outside S20 (../safe-invariant/safe_L20.npy); for each of the 16 exteriors
(cells 21..24) one block of four updates, U_b vectorised over all 2^24 rows, gives the next prefix.
A closed walk lies inside one strongly connected component; for every nontrivial component and every
bad state in it, reachability after exactly n steps (n <= NMAX) inside the component is propagated by
sparse matrix products, and n is recorded when some bad state returns to itself. Writes e10_window_cycles.json.
"""
import json
import sys

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 18
L = 20
S20 = np.load("../safe-invariant/safe_L20.npy")


def U(y, b):
    return ((y << np.uint64(1)) | np.uint64(b)) ^ (y | (y >> np.uint64(1)))


rows = np.arange(1 << (L + 4), dtype=np.uint64)
z = U(U(U(U(rows, 0), 1), 1), 1)
nxt = (z & np.uint64((1 << L) - 1)).astype(np.int64)
src = (rows & np.uint64((1 << L) - 1)).astype(np.int64)
del rows, z
keep = ~S20[src] & ~S20[nxt]
src, nxt = src[keep], nxt[keep]
N = 1 << L
g = csr_matrix((np.ones(len(src), np.int8), (src, nxt)), shape=(N, N))
g.data[:] = 1
ncomp, lab = connected_components(g, directed=True, connection="strong")
sizes = np.bincount(lab, minlength=ncomp)
selfloop = np.zeros(ncomp, bool)
sl = src == nxt
selfloop[lab[src[sl]]] = True
nontriv = [c for c in range(ncomp) if (sizes[c] > 1 or selfloop[c]) and not S20[np.flatnonzero(lab == c)[0]]]
out = {"L": L, "states_outside_S20": int(N - S20.sum()), "nontrivial_components": []}
for c in nontriv:
    nodes = np.flatnonzero(lab == c)
    idx = -np.ones(N, np.int64)
    idx[nodes] = np.arange(len(nodes))
    m = (lab[src] == c) & (lab[nxt] == c)
    A = csr_matrix((np.ones(int(m.sum()), np.float32), (idx[src[m]], idx[nxt[m]])), shape=(len(nodes),) * 2)
    A.data[:] = 1
    bad = np.flatnonzero(nodes & 1)
    lengths = []
    if len(bad):
        X = np.zeros((len(bad), len(nodes)), np.float32)
        X[np.arange(len(bad)), bad] = 1
        for n in range(1, NMAX + 1):
            X = np.asarray((A.T @ X.T).T)
            X = (X > 0).astype(np.float32)
            if X[np.arange(len(bad)), bad].any():
                lengths.append(n)
    out["nontrivial_components"].append({"size": int(len(nodes)), "bad_states": int(len(bad)),
                                         "bad_closed_walk_lengths_le_NMAX": lengths})
    print(len(nodes), len(bad), lengths, flush=True)
pred_absent = [1, 2, 4, 5, 7, 8]
seen = sorted({n for c in out["nontrivial_components"] for n in c["bad_closed_walk_lengths_le_NMAX"]})
out["lengths_present"] = seen
out["P10_violations"] = [n for n in seen if n in pred_absent]
json.dump(out, open("e10_window_cycles.json", "w"), indent=1)
print("present", seen, "violations", out["P10_violations"])
