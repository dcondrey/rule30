"""Can a row stay outside a closed set forever? Window graph outside lift(A) for A a small closed set.

Usage: uv run --offline --no-project --with numpy --with scipy python entry_graph.py WORD AFILE_SPEC L [L ...]
AFILE_SPEC is a comma list of x_1-first bit strings of one common length m (the members of A). The graph has the
L-prefixes (L >= m) whose first m cells are not in A, with an edge u -> v for each of the 2^p exteriors. If it
is acyclic, every row (finite or infinite) enters lift(A) within (longest path + 1) blocks. Otherwise prints
the nontrivial strongly connected components (count, sizes) and one shortest cycle.
"""
import sys, json
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
U64 = np.uint64
word = sys.argv[1]; w = [int(c) for c in word]; p = len(w)
A = [sum(int(c) << i for i, c in enumerate(s)) for s in sys.argv[2].split(",")]
m = len(sys.argv[2].split(",")[0])
for L in map(int, sys.argv[3:]):
    n = 1 << L
    u = np.arange(n, dtype=U64); mask = U64((1 << (L + p)) - 1)
    inA = np.isin(u & U64((1 << m) - 1), np.array(A, dtype=U64))
    out = ~inA
    nodes = np.nonzero(out)[0]; idx = -np.ones(n, np.int64); idx[nodes] = np.arange(len(nodes))
    src = []; dst = []
    for z in range(1 << p):
        row = u[nodes] | (U64(z) << U64(L))
        for b in w:
            row = (((row << U64(1)) | U64(b)) ^ (row | (row >> U64(1)))) & mask
        v = (row & U64(n - 1)).astype(np.int64)
        keep = out[v]
        src.append(np.arange(len(nodes))[keep]); dst.append(idx[v[keep]])
    src = np.concatenate(src); dst = np.concatenate(dst)
    N = len(nodes)
    G = csr_matrix((np.ones(len(src), np.int8), (src, dst)), shape=(N, N))
    ncomp, lab = connected_components(G, directed=True, connection="strong")
    sizes = np.bincount(lab)
    selfloop = np.zeros(N, bool); selfloop[src[src == dst]] = True
    nontriv = [c for c in range(ncomp) if sizes[c] > 1 or selfloop[np.nonzero(lab == c)[0][0]]] if N else []
    res = dict(word=word, A=sys.argv[2], L=L, outside=int(N), nontrivial_scc=len(nontriv),
               scc_sizes=sorted((int(sizes[c]) for c in nontriv), reverse=True)[:10])
    if not nontriv and N:
        # longest path in DAG
        order = []
        indeg = np.bincount(dst, minlength=N)
        adj = [[] for _ in range(N)]
        for a, b in zip(src.tolist(), dst.tolist()):
            if a != b: adj[a].append(b)
        from collections import deque
        q = deque(np.nonzero(indeg == 0)[0].tolist()); depth = np.zeros(N, np.int64)
        while q:
            a = q.popleft()
            for b in adj[a]:
                depth[b] = max(depth[b], depth[a] + 1); indeg[b] -= 1
                if indeg[b] == 0: q.append(b)
        res["longest_path_blocks"] = int(depth.max()) + 1
    elif nontriv:
        c = nontriv[0] if sizes[nontriv[0]] < 200 else min(nontriv, key=lambda c: sizes[c])
        mem = set(np.nonzero(lab == c)[0].tolist())
        adj = {}
        for a, b in zip(src.tolist(), dst.tolist()):
            if a in mem and b in mem: adj.setdefault(a, []).append(b)
        s0 = min(mem)
        from collections import deque
        prev = {s0: None}; q = deque([s0]); cyc = None
        while q and cyc is None:
            a = q.popleft()
            for b in adj.get(a, []):
                if b == s0: cyc = a; break
                if b not in prev: prev[b] = a; q.append(b)
        path = []; x = cyc
        while x is not None: path.append(x); x = prev[x]
        path = path[::-1]
        res["example_cycle_x1_first"] = [format(int(nodes[x]), f"0{L}b")[::-1] for x in path]
    print(json.dumps(res), flush=True)
    with open("entry_graph.jsonl", "a") as f: f.write(json.dumps(res) + "\n")
