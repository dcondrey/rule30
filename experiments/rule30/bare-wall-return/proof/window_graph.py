"""Window-L state graph off the terminal certificate (exact, finite).

State: the L-prefix s of a row at a zero-phase time. One block maps s and the four exterior cells
e (cells L+1..L+4) to the L-prefix of G(s + 2^L e), exactly (cell j after a block reads cells
<= j+4). K_L = states not in S_L (S_20 from ../../safe-invariant/safe_L20.npy). Since S_L is
closed for all exteriors, any row with infinitely many bad samples has its L-prefix in K_L at
every block, so its prefix trajectory is an infinite K_L-path and eventually stays in one strongly
connected component of K_L that contains a state with x_1 = 1 (bad SCC).

Writes window_graph_L20.json: SCC census of K_20, the bad SCCs, and for each the exterior words.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
L = 20
S = np.load(HERE.parents[1] / "safe-invariant" / "safe_L20.npy").astype(bool)
assert S.shape == (1 << L,)


def Gv(y):
    for c in (0, 1, 1, 1):
        y = ((y << 1) | c) ^ (y | (y >> 1))
    return y


def main():
    N = 1 << L
    s = np.arange(N, dtype=np.int64)
    succ = np.empty((16, N), dtype=np.int64)
    for e in range(16):
        succ[e] = Gv(s | (e << L)) & (N - 1)
    # closure sanity: S closed, zero-safe
    assert not (S & (s & 1).astype(bool)).any()
    assert S[succ[:, S]].all()
    K = ~S
    idx = np.flatnonzero(K)
    # restrict edges to K -> K
    import scipy.sparse as sp
    from scipy.sparse.csgraph import connected_components
    rows, cols = [], []
    for e in range(16):
        t = succ[e, idx]
        keep = K[t]
        rows.append(idx[keep]); cols.append(t[keep])
    r = np.concatenate(rows); c = np.concatenate(cols)
    A = sp.csr_matrix((np.ones(len(r), dtype=np.int8), (r, c)), shape=(N, N))
    ncomp, lab = connected_components(A, directed=True, connection="strong")
    # nontrivial: size >= 2 or self-loop
    labK = lab[idx]
    sizes = np.bincount(labK, minlength=ncomp)
    selfloop = np.zeros(ncomp, bool)
    sl = r[r == c]
    selfloop[lab[sl]] = True
    nontriv = (sizes >= 2) | selfloop
    bad = np.zeros(ncomp, bool)
    bad[lab[idx[(idx & 1) == 1]]] = True
    out = dict(L=L, K_states=int(K.sum()), S_states=int(S.sum()),
               nontrivial_sccs=int((nontriv & (sizes > 0)).sum()),
               bad_nontrivial_sccs=[])
    for comp in np.flatnonzero(nontriv & bad & (sizes > 0)):
        mem = idx[labK == comp]
        nb = int(((mem & 1) == 1).sum())
        out["bad_nontrivial_sccs"].append(dict(size=int(len(mem)), bad_states=nb,
                                               sample=[int(x) for x in mem[:8]]))
    goodtriv = nontriv & ~bad & (sizes > 0)
    out["badfree_nontrivial_sccs"] = int(goodtriv.sum())
    out["badfree_sizes"] = sorted(int(x) for x in sizes[goodtriv])[-10:]
    np.save(HERE / "K20_scc_labels.npy", lab.astype(np.int32))
    print(json.dumps(out, indent=1)[:4000])
    (HERE / "window_graph_L20.json").write_text(json.dumps(out) + "\n")


if __name__ == "__main__":
    main()
