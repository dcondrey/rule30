"""Strongly connected components of the window graph outside the determined safe set D_L.

Usage: uv run --offline --no-project --with numpy --with scipy python scc_outside_D.py WORD L [L ...]
Nodes: L-prefixes not in D_L (from D_<WORD>_L<L>.npz); one edge per exterior (2^p) whose image is also outside.
If this graph were acyclic, every row would enter D_L, a proof of settling for every seed. Reports the number
of nontrivial SCCs, the largest sizes and how many nodes lie on or can reach a cycle. Appends scc_outside_D.jsonl.
"""
import sys, json
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
U64 = np.uint64
word = sys.argv[1]; w = [int(c) for c in word]; p = len(w)
for L in map(int, sys.argv[2:]):
    lab = np.load(f"D_{word}_L{L}.npz")["lab"]
    n = 1 << L
    out = lab < 0
    nodes = np.nonzero(out)[0]; idx = -np.ones(n, np.int64); idx[nodes] = np.arange(len(nodes))
    src = []; dst = []
    u = nodes.astype(U64); mask = U64((1 << (L + p)) - 1)
    for z in range(1 << p):
        row = u | (U64(z) << U64(L))
        for b in w:
            row = (((row << U64(1)) | U64(b)) ^ (row | (row >> U64(1)))) & mask
        v = (row & U64(n - 1)).astype(np.int64)
        keep = out[v]
        src.append(np.arange(len(nodes))[keep]); dst.append(idx[v[keep]])
    src = np.concatenate(src); dst = np.concatenate(dst); N = len(nodes)
    G = csr_matrix((np.ones(len(src), np.int8), (src, dst)), shape=(N, N))
    nc, cl = connected_components(G, directed=True, connection="strong")
    sizes = np.bincount(cl, minlength=nc)
    loop = np.zeros(nc, bool); loop[cl[src[src == dst]]] = True
    nontriv = np.nonzero((sizes > 1) | loop)[0]
    oncyc = np.isin(cl, nontriv)
    # nodes that can reach a cycle: reverse BFS from cycle nodes
    R = csr_matrix((np.ones(len(src), np.int8), (dst, src)), shape=(N, N))
    reach = oncyc.copy(); frontier = np.nonzero(oncyc)[0]
    while len(frontier):
        nb = R[frontier].indices
        nb = nb[~reach[nb]]
        nb = np.unique(nb); reach[nb] = True; frontier = nb
    res = dict(word=word, L=L, outside=int(N), nontrivial_scc=int(len(nontriv)),
               largest=sorted(sizes[nontriv].tolist(), reverse=True)[:8], nodes_on_cycles=int(oncyc.sum()),
               nodes_reaching_cycle=int(reach.sum()))
    print(json.dumps(res), flush=True)
    with open("scc_outside_D.jsonl", "a") as f: f.write(json.dumps(res) + "\n")
