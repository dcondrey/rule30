"""Recurrent structure of the drive-01 window graph, and where real orbits end in it.

Nodes: windows of D cells at zero-phase times; edges: the four successors under one block
(safe01.successors), one per value of cells D+1, D+2. Every actual right row, finite or infinite,
follows a path in this graph, so its window eventually stays forever in one nontrivial strongly
connected component (SCC). For each nontrivial SCC this reports its size, its graph period d (gcd of
cycle lengths) and whether cell 1 is constant on each of the d cyclic classes. If it is, every path
that stays in the SCC has an eventually periodic visible response with period dividing d.

Optionally maps the window at block K-32 of every census01 record to its SCC.

usage: uv run --offline --no-project --with numpy --with scipy python scc01.py D NPYDIR [REC.bin ...]
       writes scc01_D{D}.json here and NPYDIR/scc01_D{D}_labels.npy (NPYDIR must hold
       safe01_D{D}_union.npy)
"""
import json
import math
import sys
from collections import deque

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

from safe01 import successors


def cyclic_structure(nodes, succ, n):
    inC = np.zeros(n, bool)
    inC[nodes] = True
    lvl = np.full(n, -1, np.int64)
    lvl[nodes[0]] = 0
    q, d = deque([int(nodes[0])]), 0
    while q:
        u = q.popleft()
        for s in succ:
            v = int(s[u])
            if not inC[v]:
                continue
            if lvl[v] < 0:
                lvl[v] = lvl[u] + 1
                q.append(v)
            else:
                d = math.gcd(d, abs(int(lvl[u]) + 1 - int(lvl[v])))
    cls = lvl[nodes] % d
    b0 = nodes & 1
    pat = "".join(str(int(b0[cls == r][0])) if len(set(b0[cls == r].tolist())) == 1 else "*" for r in range(d))
    return d, pat


def main():
    D, npydir = int(sys.argv[1]), sys.argv[2]
    succ = [s.astype(np.int64) for s in successors(D)]
    n = 1 << D
    union = np.load(f"{npydir}/safe01_D{D}_union.npy")
    src = np.concatenate([np.arange(n, dtype=np.int64)] * 4)
    dst = np.concatenate(succ)
    g = csr_matrix((np.ones(len(src), np.int8), (src, dst)), shape=(n, n))
    _, lab = connected_components(g, directed=True, connection="strong")
    sz = np.bincount(lab)
    loops = np.zeros(n, bool)
    for s in succ:
        loops |= s == np.arange(n)
    nontriv = [int(c) for c in np.flatnonzero(sz > 1)] + [int(lab[v]) for v in np.flatnonzero(loops) if sz[lab[v]] == 1]
    comps = []
    for c in sorted(set(nontriv), key=lambda c: -sz[c]):
        nodes = np.flatnonzero(lab == c)
        d, pat = cyclic_structure(nodes, succ, n)
        comps.append({"label": c, "size": int(sz[c]), "graph_period": d, "cell1_by_cyclic_class": pat,
                      "response_forced_periodic": "*" not in pat,
                      "safe_windows_inside": int((union[nodes] > 0).sum()),
                      "cell1_density": float((nodes & 1).mean())})
    labels = [c["label"] for c in comps]
    for c in comps:
        seen = lab == c["label"]
        front = seen.copy()
        while front.any():
            nxt = np.zeros(n, bool)
            idx = np.flatnonzero(front)
            for s in succ:
                nxt[s[idx]] = True
            front = nxt & ~seen
            seen |= nxt
        c["reaches_other_nontrivial_sccs"] = [m for m in labels if m != c["label"] and seen[lab == m].any()]
    np.save(f"{npydir}/scc01_D{D}_labels.npy", lab.astype(np.int32))
    res = {"D": D, "windows": n, "nontrivial_sccs": comps,
           "windows_in_nontrivial_sccs": int(sum(c["size"] for c in comps))}
    if len(sys.argv) > 3:
        from records01 import load
        r = np.concatenate([load(f) for f in sys.argv[3:]])
        per = r["period"].astype(np.int64)
        final = lab[(r["win"][:, 5] & np.uint32(n - 1)).astype(np.int64)]
        tally = {}
        for c in comps:
            m = final == c["label"]
            tally[str(c["label"])] = {"size": c["size"], "pattern": c["cell1_by_cyclic_class"],
                                      "seeds": int(m.sum()), "of_which_determined": int((m & (per > 0)).sum())}
        inside = np.isin(final, [c["label"] for c in comps])
        tally["not_in_a_nontrivial_scc"] = int((~inside).sum())
        res["final_window_component_of_census_seeds"] = tally
        res["census_records"] = len(r)
    here = __file__.rsplit("/", 1)[0]
    json.dump(res, open(f"{here}/scc01_D{D}.json", "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
