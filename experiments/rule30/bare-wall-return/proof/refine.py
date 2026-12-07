"""Window refinement of the bad recurrent core (exact, finite).

Core_L: the union of the strongly connected components of the window-L graph (off the closed
zero-safe set) that contain a cycle and a state with x_1 = 1. A row with infinitely many bad
samples has, for every L, its L-prefix eventually inside one such component (finitely many
states, prefix trajectory is a path, heights strictly drop outside components; components with no
bad state allow only finitely many further bad samples). Since the L-prefix of an (L+4)-path is an
L-path, Core_(L+4) only needs states whose L-prefix lies in Core_L.

Safe sets used: S20 at L=20, S24 at L>=24 (lifted). Usage: refine.py LMAX
Writes refine.json: per window, the number of states examined, core size, number of bad core
components with sizes and bad-state counts, and the distinct short prefixes of core states.
"""
import json
import sys
from pathlib import Path

import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components

HERE = Path(__file__).resolve().parent
SI = HERE.parents[1] / "safe-invariant"
S20 = np.load(SI / "safe_L20.npy").astype(bool)
S24 = np.load(SI / "safe_L24.npy").astype(bool)


def Gv(y):
    for c in (0, 1, 1, 1):
        y = ((y << 1) | c) ^ (y | (y >> 1))
    return y


def safe(states, L):
    return S20[states & ((1 << 20) - 1)] if L < 24 else S24[states & ((1 << 24) - 1)]


def core(L, states):
    states = np.unique(states)
    states = states[~safe(states, L)]
    n = len(states)
    M = (1 << L) - 1
    rows, cols = [], []
    for e in range(16):
        t = Gv(states | (e << L)) & M
        j = np.searchsorted(states, t)
        j[j >= n] = 0
        ok = states[j] == t
        rows.append(np.flatnonzero(ok)); cols.append(j[ok])
    r = np.concatenate(rows); c = np.concatenate(cols)
    A = sp.csr_matrix((np.ones(len(r), np.int8), (r, c)), shape=(n, n))
    nc, lab = connected_components(A, directed=True, connection="strong")
    size = np.bincount(lab, minlength=nc)
    loop = np.zeros(nc, bool); loop[lab[r[r == c]]] = True
    bad = np.zeros(nc, bool); bad[lab[(states & 1) == 1]] = True
    keep = ((size >= 2) | loop) & bad
    comps = [dict(size=int(size[k]), bad=int(((states[lab == k] & 1) == 1).sum())) for k in np.flatnonzero(keep)]
    cs = states[keep[lab]]
    return cs, dict(L=L, examined=n, core=int(len(cs)), components=sorted(comps, key=lambda d: -d["size"]),
                    prefixes9=sorted({int(x & 511) for x in cs})[:50],
                    n_prefixes9=len({int(x & 511) for x in cs}))


def main():
    LMAX = int(sys.argv[1])
    L = 20
    cs, info = core(L, np.arange(1 << 20, dtype=np.int64))
    log = [info]; print(json.dumps({k: v for k, v in info.items() if k != "prefixes9"}), flush=True)
    while L + 4 <= LMAX and len(cs):
        ext = (cs[:, None] | (np.arange(16, dtype=np.int64)[None, :] << L)).ravel()
        L += 4
        cs, info = core(L, ext)
        log.append(info); print(json.dumps({k: v for k, v in info.items() if k != "prefixes9"}), flush=True)
        np.save(HERE / ("core_L%d.npy" % L), cs)
    (HERE / "refine.json").write_text(json.dumps(log) + "\n")


if __name__ == "__main__":
    main()
