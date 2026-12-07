"""Do any purely periodic points of R contain a word of F? A sound all-period test at the row level.

R is the trace language of the right half-line under the centre driven to 0101...: rho_k = x_1(2k).
Its points have no factor 11 or 00000 (exact minimal forbidden factors of R), so between consecutive
ones the number of zeros, the gap, lies in {1, 2, 3, 4}. Berzai's set
    F = {0001010001, 0001010100, 0010100010, 0010101000}
in gap form: a word of F occurs in a point of R exactly when its gap sequence contains
    (a, 1, 3) with a >= 2,  or  (a, 1, 1, b) with a >= 3, b >= 2,  or  (a, 1, 1, b) with a >= 2, b >= 3,
where a is the gap ending at the word's first one and b the gap starting at its last one.

Row graph. A node is the content of columns 1..W at an even time whose column-1 cell is 1 (a one of
rho; the centre is 0 there). An edge labelled g in {1,2,3,4} joins r to r' when r' can follow r after
2(g+1) Rule 30 steps with the centre alternating 0,1,0,1,..., column 1 equal to 0 at the g intermediate
even times and 1 at the end, and the cell in column W+1 free at every step. The real right half-line
projects onto a walk in this graph, so every realizable trace is the label of an infinite walk, and a
realizable purely periodic trace, having finitely many (node, phase) pairs, is the label of a closed
walk. Hence: if no closed walk carries one of the gap patterns above, no purely periodic point of R
contains a word of F, for every period. A closed walk through a pattern path r0 -a-> r1 -1-> r2 -3-> r3
exists iff r0 and r3 lie in the same strongly connected component, so the test is an SCC computation.

The converse fails (the graph over-approximates), so a surviving pattern path proves nothing.

usage: periodic_fset.py W [W ...]     writes periodic-fset-W<W>.json per width
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

HERE = Path(__file__).resolve().parent


def step(rows, c, e, W):
    """One Rule 30 step on columns 1..W with x_0 = c and x_{W+1} = e. bit i-1 holds column i."""
    mask = (1 << W) - 1
    left = ((rows << 1) | c) & mask
    right = (rows >> 1) | (e << (W - 1))
    return left ^ (rows | right)


def gap_edges(W, g):
    """All (start, end) node pairs for gap g. Nodes are rows with bit 0 set, numbered row >> 1."""
    n = 1 << (W - 1)
    start = np.arange(n, dtype=np.int64)
    rows = (start << 1) | 1
    t = 0
    for j in range(g + 1):
        for _ in range(2):
            c = t & 1
            nxt = np.concatenate([step(rows, c, 0, W), step(rows, c, 1, W)])
            start = np.concatenate([start, start])
            key = np.unique((start << W) | nxt)
            start, rows = key >> W, key & ((1 << W) - 1)
            t += 1
        want = 1 if j == g else 0
        keep = (rows & 1) == want
        start, rows = start[keep], rows[keep]
    return start, rows >> 1


def analyse(W):
    t0 = time.time()
    n = 1 << (W - 1)
    E = {}
    for g in (1, 2, 3, 4):
        s, d = gap_edges(W, g)
        E[g] = csr_matrix((np.ones(len(s), dtype=np.int8), (s, d)), shape=(n, n))
    union = (E[1] + E[2] + E[3] + E[4]).tocsr()
    ncomp, comp = connected_components(union, directed=True, connection="strong")
    sizes = np.bincount(comp)
    selfloop = set(np.nonzero(union.diagonal())[0].tolist())
    # Edges that can lie on a closed walk: both ends in one SCC (a size-1 SCC needs a self-loop).
    def intra(A):
        A = A.tocoo()
        keep = (comp[A.row] == comp[A.col]) & ((sizes[comp[A.row]] > 1) | (A.row == A.col))
        return csr_matrix((np.ones(keep.sum(), dtype=np.int32), (A.row[keep], A.col[keep])), shape=(n, n))
    intra_edges = {g: intra(E[g]) for g in (1, 2, 3, 4)}
    cyc_nodes = int(((sizes[comp] > 1) | np.isin(np.arange(n), list(selfloop))).sum())

    def closes(path_mats):
        P = path_mats[0]
        for M in path_mats[1:]:
            P = (P @ M)
            P.data[:] = 1
        P = P.tocoo()
        hit = comp[P.row] == comp[P.col]
        return int(hit.sum()), [(int(P.row[i]), int(P.col[i])) for i in np.nonzero(hit)[0][:5]]

    res = {"W": W, "nodes": n, "edges": {str(g): int(E[g].nnz) for g in E}, "sccs": int(ncomp),
           "nodes_on_cycles": cyc_nodes, "largest_scc": int(sizes.max()),
           "patterns": {}, "controls": {}}
    # F in gap form
    pats = {"(a,1,3) a>=2": [(a, 1, 3) for a in (2, 3, 4)],
            "(a,1,1,b) a>=3,b>=2": [(a, 1, 1, b) for a in (3, 4) for b in (2, 3, 4)],
            "(a,1,1,b) a>=2,b>=3": [(a, 1, 1, b) for a in (2, 3, 4) for b in (3, 4)]}
    for name, seqs in pats.items():
        tot, ex = 0, []
        for seq in seqs:
            k, e = closes([intra_edges[g] for g in seq])
            tot += k
            ex += [(seq, p) for p in e]
        res["patterns"][name] = {"closing_pairs": tot, "examples": ex[:3]}
    # Positive controls: cyclic gap words (1), (2), (4), (4,1) carry realizable traces at every width,
    # so each must close; and (1,2) is a pattern-free gap word whose status is simply reported.
    for name, seq in {"(1)": (1,), "(2)": (2,), "(4)": (4,), "(4,1)": (4, 1), "(1,2)": (1, 2), "(1,3)": (1, 3), "(1,1)": (1, 1)}.items():
        k, _ = closes([intra_edges[g] for g in seq])
        res["controls"][name] = int(k)
    res["seconds"] = round(time.time() - t0, 1)
    res["verdict"] = ("no pattern path closes: no purely periodic point of R contains a word of F, at any period"
                      if all(v["closing_pairs"] == 0 for v in res["patterns"].values())
                      else "a pattern path closes at this width: inconclusive")
    return res


if __name__ == "__main__":
    for W in map(int, sys.argv[1:]):
        r = analyse(W)
        (HERE / f"periodic-fset-W{W}.json").write_text(json.dumps(r, indent=1) + "\n")
        print(json.dumps({k: r[k] for k in ("W", "nodes", "edges", "sccs", "nodes_on_cycles", "largest_scc", "controls", "seconds", "verdict")}))
        print("  patterns:", {k: v["closing_pairs"] for k, v in r["patterns"].items()}, flush=True)
