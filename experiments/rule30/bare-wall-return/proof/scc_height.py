"""Condensation height of K_20 (exact). height(s) = 0 on S20; otherwise the length of the longest
path in the condensation DAG of K_20 from s's SCC to S20, counting one per SCC change. Along any
block (any exterior) height is non-increasing, and strictly decreasing unless s and its image lie
in the same SCC (only the two nontrivial SCCs A, B qualify). Writes K20_height.npy (int32 per
20-prefix) and K20_height.json (depth, labels of A and B)."""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
L = 20; N = 1 << L
S = np.load(HERE.parents[1] / "safe-invariant" / "safe_L20.npy").astype(bool)
lab = np.load(HERE / "K20_scc_labels.npy").astype(np.int64)


def Gv(y):
    for c in (0, 1, 1, 1):
        y = ((y << 1) | c) ^ (y | (y >> 1))
    return y


s = np.arange(N, dtype=np.int64)
succ = np.stack([Gv(s | (e << L)) & (N - 1) for e in range(16)])
cross = (lab[succ] != lab[None, :]) & ~S[succ]   # K -> K edges leaving the SCC
h = np.zeros(N, dtype=np.int64)
h[~S] = 1
it = 0
while True:
    it += 1
    cand = np.where(cross, h[succ] + 1, 0).max(axis=0)
    cand = np.where(S, 0, np.maximum(cand, 1))
    # SCC-constant: take max over the SCC
    m = np.zeros(lab.max() + 1, dtype=np.int64)
    np.maximum.at(m, lab[~S], cand[~S])
    new = np.where(S, 0, m[lab])
    if (new == h).all():
        break
    h = new
cnt = np.bincount(lab[~S])
A = int(np.argmax(cnt)); B = [c for c in np.flatnonzero(cnt > 1) if c != A][0]
# verify monotonicity on every edge
hs = h[succ]
assert (hs <= h[None, :]).all()
same = lab[succ] == lab[None, :]
assert ((hs < h[None, :]) | same | S[None, :]).all()
np.save(HERE / "K20_height.npy", h.astype(np.int32))
out = dict(iterations=it, max_height=int(h.max()), height_A=int(h[lab == A][0]), height_B=int(h[lab == B][0]),
           label_A=A, label_B=int(B), size_A=int(cnt[A]), size_B=int(cnt[B]))
print(out)
(HERE / "K20_height.json").write_text(json.dumps(out) + "\n")
