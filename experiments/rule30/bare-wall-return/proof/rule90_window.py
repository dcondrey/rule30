"""Rule 90 control for the window reduction: greatest closed zero-safe set at window L (same
drive 0111, same block, 16 exteriors), and the SCC count of its complement. Writes rule90_window.json."""
import json
from pathlib import Path

import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components

L = 20; N = 1 << L


def G90(y):
    for c in (0, 1, 1, 1):
        y = ((y << 1) | c) ^ (y >> 1)
    return y


s = np.arange(N, dtype=np.int64)
succ = np.stack([G90(s | (e << L)) & (N - 1) for e in range(16)])
A = (s & 1) == 0
rounds = 0
while True:
    rounds += 1
    nA = A & A[succ].all(axis=0)
    if (nA == A).all():
        break
    A = nA
K = ~A
idx = np.flatnonzero(K)
r = np.repeat(s[None, :], 16, 0)[:, K].ravel(); c = succ[:, K].ravel()
keep = K[c]
M = sp.csr_matrix((np.ones(int(keep.sum()), np.int8), (r[keep], c[keep])), shape=(N, N))
nc, lab = connected_components(M, directed=True, connection="strong")
sizes = np.bincount(lab[idx])
out = dict(L=L, greatest_closed_zero_safe=int(A.sum()), rounds=rounds, complement=int(K.sum()),
           largest_scc=int(sizes.max()), nontrivial_sccs=int((sizes >= 2).sum()))
print(out)
Path(__file__).with_suffix(".json").write_text(json.dumps(out) + "\n")
