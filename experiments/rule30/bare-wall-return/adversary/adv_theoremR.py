"""Independent attack on the developer's Theorem R (no ../proof code imported; only safe_L20.npy).

Window-L graph: state = L-prefix s of a row at a zero-phase time; one block maps (s, e) to the
L-prefix of G(s + 2^L e), e = cells L+1..L+4 (cell j after four updates reads cells <= j+4, so this
covers every real row, finite or not). K20 = prefixes outside S20; edges into S20 dropped (S20 is
closed, nothing returns). Bad state: s & 1 = x_1 at that zero-phase time, i.e. the sample of that block.

Checks: (R1) SCCs of K20 (scipy strong components, cross-checked by forward/backward BFS for the
nontrivial ones), condensation height by my own topological pass, monotone on all 16M edges;
(R2) window-32 graph on states whose 20-prefix is in B, Kahn peel, longest stay and most bad;
(R3) max bad states at trivial SCCs over all K20 paths (DAG longest weighted path), and the
H-visit corollary; (R4) Core_32 rebuilt from scratch with S20 only (S24 states cannot lie in a bad
cycle, so the core is the same set either way). Writes adv_theoremR.json."""
import json
import time
from collections import deque
from pathlib import Path

import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components

HERE = Path(__file__).resolve().parent
S20 = np.load(HERE.parents[1] / "safe-invariant" / "safe_L20.npy").astype(bool)
out, T0 = {}, time.time()


def Gv(y):
    for c in (0, 1, 1, 1):
        y = ((y << np.int64(1)) | np.int64(c)) ^ (y | (y >> np.int64(1)))
    return y


def succ_table(states, L):
    M = np.int64((1 << L) - 1)
    return np.stack([Gv(states | (np.int64(e) << np.int64(L))) & M for e in range(16)])


# ---------------- R1
N = 1 << 20
s = np.arange(N, dtype=np.int64)
succ = succ_table(s, 20)                                  # (16, N)
assert not S20[(s & 1) == 1].any() and S20[succ[:, S20]].all(), "S20 not closed/zero-safe"
K = ~S20
src = np.broadcast_to(s, succ.shape)
m = K[src] & K[succ]
g = sp.csr_matrix((np.ones(int(m.sum()), np.int8), (src[m], succ[m])), shape=(N, N))
nc, lab = connected_components(g, directed=True, connection="strong")
lab = np.where(K, lab, -1)
size = np.bincount(lab[K], minlength=nc)
selfloop = np.zeros(nc, bool)
sl = m & (src == succ)
selfloop[lab[src[sl]]] = True
nontriv = np.flatnonzero((size >= 2) | selfloop)
info = []
for c in nontriv:
    mem = np.flatnonzero(lab == c)
    info.append(dict(label=int(c), size=int(len(mem)), bad=int((mem & 1).sum()), selfloop=bool(selfloop[c])))
info.sort(key=lambda d: -d["size"])
out["K20_states"] = int(K.sum())
out["nontrivial_sccs"] = info

# BFS cross-check of the nontrivial SCCs: forward set intersect backward set from one member
adj = [succ[e] for e in range(16)]
pred_g = g.T.tocsr()
def bfs(start, fwd):
    seen = np.zeros(N, bool); seen[start] = True; q = deque([start])
    while q:
        u = q.popleft()
        nb = g.indices[g.indptr[u]:g.indptr[u + 1]] if fwd else pred_g.indices[pred_g.indptr[u]:pred_g.indptr[u + 1]]
        for v in nb:
            if not seen[v]:
                seen[v] = True; q.append(v)
    return seen
for d in info:
    m0 = int(np.flatnonzero(lab == d["label"])[0])
    both = bfs(m0, True) & bfs(m0, False)
    d["bfs_agrees"] = bool((both == (lab == d["label"])).all())
A, B = info[0]["label"], info[1]["label"]

# condensation height: 0 on S20; = 1 + max over cross-SCC successors in K (1 if none)
cs, ct = lab[src[m]], lab[succ[m]]
cross = cs != ct
cs, ct = cs[cross], ct[cross]
dag = sp.csr_matrix((np.ones(len(cs), np.int8), (cs, ct)), shape=(nc, nc))
dag.sum_duplicates()
outdeg = np.diff(dag.indptr)
indeg_rev = outdeg.copy()  # peel from sinks of the condensation
predd = dag.T.tocsr()
hc = np.zeros(nc, np.int64)
q = deque(np.flatnonzero(outdeg == 0).tolist())
for c in q:
    hc[c] = 1
done = 0
rem = outdeg.copy()
while q:
    c = q.popleft(); done += 1
    for p in predd.indices[predd.indptr[c]:predd.indptr[c + 1]]:
        hc[p] = max(hc[p], hc[c] + 1)
        rem[p] -= 1
        if rem[p] == 0:
            q.append(p)
assert done == nc, "condensation not acyclic?"
h = np.where(K, hc[np.maximum(lab, 0)], 0)
hs = h[succ]
out["R1_height_max"] = int(h.max())
out["R1_height_A_B"] = [int(hc[A]), int(hc[B])]
out["R1_nonincreasing_all_edges"] = bool((hs <= h[None, :]).all())
same = (lab[succ] == lab[None, :]) & K[succ]
out["R1_strict_unless_same_scc_or_S20"] = bool(((hs < h[None, :]) | same | ~K[None, :]).all())
dev_h = np.load(HERE.parent / "proof" / "K20_height.npy")
out["R1_height_equals_dev_array"] = bool((dev_h == h).all())
print("R1", {k: v for k, v in out.items()}, round(time.time() - T0, 1), flush=True)

# ---------------- R3: max bad trivial-SCC states on any path (weights on condensation nodes)
wnode = np.zeros(nc, np.int64)
triv_bad = K & ((s & 1) == 1)
np.add.at(wnode, lab[triv_bad], 1)
wnode[A] = wnode[B] = 0
assert all(size[c] == 1 for c in np.flatnonzero(wnode > 0))
best = wnode.copy()
rem = outdeg.copy(); q = deque(np.flatnonzero(outdeg == 0).tolist())
while q:
    c = q.popleft()
    for p in predd.indices[predd.indptr[c]:predd.indptr[c + 1]]:
        best[p] = max(best[p], best[c] + wnode[p])
        rem[p] -= 1
        if rem[p] == 0:
            q.append(p)
out["R3_max_bad_trivial_on_any_path"] = int(best.max())
wc = int(np.argmax(best)); out["R3_worst_state"] = int(np.flatnonzero(lab == wc)[0])
# max bad trivial states before entering A (paths ending in A), and after leaving A
# after leaving A: max best over successors of A outside A
sA = np.flatnonzero(lab == A)
nbA = np.unique(succ[:, sA]); nbA = nbA[K[nbA] & (lab[nbA] != A)]
out["R3_max_bad_trivial_after_A"] = int(best[lab[nbA]].max()) if len(nbA) else 0
print("R3", out["R3_max_bad_trivial_on_any_path"], out["R3_max_bad_trivial_after_A"], flush=True)

# ---------------- R2: B stay at window 32
def stay_graph(L):
    Bm = np.flatnonzero(lab == B).astype(np.int64)
    st = np.sort((Bm[:, None] | (np.arange(1 << (L - 20), dtype=np.int64)[None, :] << 20)).ravel())
    n = len(st)
    sc = succ_table(st, L)
    j = np.searchsorted(st, sc); j[j >= n] = 0
    ok = st[j] == sc
    return st, np.where(ok, j, -1)
for L in (24, 28, 32):
    st, nx = stay_graph(L)
    n = len(st)
    indeg = np.zeros(n, np.int64)
    np.add.at(indeg, nx[nx >= 0], 1)
    # Kahn
    order = []
    q = deque(np.flatnonzero(indeg == 0).tolist())
    while q:
        u = q.popleft(); order.append(u)
        for v in nx[:, u]:
            if v >= 0:
                indeg[v] -= 1
                if indeg[v] == 0:
                    q.append(v)
    acyc = len(order) == n
    r = dict(states=n, acyclic=acyc)
    if acyc:
        lp = np.ones(n, np.int64); lb = (st & 1).astype(np.int64)
        for u in reversed(order):
            v = nx[:, u]; v = v[v >= 0]
            if len(v):
                lp[u] = 1 + lp[v].max(); lb[u] = (st[u] & 1) + lb[v].max()
        r.update(longest_stay=int(lp.max()), most_bad=int(lb.max()))
        # longest path witness of states (window 32), replayable as a window-graph path
        u = int(np.argmax(lp)); path = [int(st[u])]
        while True:
            v = nx[:, u]; v = v[v >= 0]
            if not len(v):
                break
            u = int(v[np.argmax(lp[v])]); path.append(int(st[u]))
        r["longest_path_prefixes32"] = path
    out["R2_L%d" % L] = r
    print("R2", L, {k: v for k, v in r.items() if k != "longest_path_prefixes32"}, flush=True)
    if acyc:
        break
# B 9-prefix cycle
Bm = np.flatnonzero(lab == B)
cyc = {}
for e in range(16):
    t = succ[e, Bm]
    keep = lab[t] == B
    for a, b in zip(Bm[keep], t[keep]):
        cyc.setdefault(format(int(a) & 511, "09b")[::-1], set()).add(format(int(b) & 511, "09b")[::-1])
out["R2_B_9prefix_successors"] = {k: sorted(v) for k, v in cyc.items()}

# ---------------- R4: Core_L from scratch (S20 only)
def core(states, L):
    states = np.unique(states)
    states = states[~S20[states & (N - 1)]]
    n = len(states)
    sc = succ_table(states, L)
    j = np.searchsorted(states, sc); j[j >= n] = 0
    ok = states[j] == sc
    rr = np.broadcast_to(np.arange(n), sc.shape)[ok]; cc = j[ok]
    G2 = sp.csr_matrix((np.ones(len(rr), np.int8), (rr, cc)), shape=(n, n))
    k, lb = connected_components(G2, directed=True, connection="strong")
    sz = np.bincount(lb, minlength=k)
    loop = np.zeros(k, bool); loop[lb[rr[rr == cc]]] = True
    bad = np.zeros(k, bool); bad[lb[(states & 1) == 1]] = True
    keep = ((sz >= 2) | loop) & bad
    comps = sorted([dict(size=int(sz[c]), bad=int(((states[lb == c] & 1) == 1).sum())) for c in np.flatnonzero(keep)],
                   key=lambda d: -d["size"])
    return states[keep[lb]], dict(L=L, examined=n, core=int(keep[lb].sum()), components=comps)
cur = np.flatnonzero((lab == A) | (lab == B)).astype(np.int64)
L = 20
for L2 in (24, 28, 32):
    ext = (cur[:, None] | (np.arange(16, dtype=np.int64)[None, :] << np.int64(L))).ravel()
    cur, inf = core(ext, L2)
    L = L2
    out["R4_core_L%d" % L2] = inf
    print("R4", inf, round(time.time() - T0, 1), flush=True)
p20 = np.unique(cur & (N - 1))
out["R4_core32_20prefixes"] = int(len(p20))
out["R4_core32_20prefixes_in_A"] = int((lab[p20] == A).sum())
dev32 = np.load(HERE.parent / "proof" / "core_L32.npy")
out["R4_core32_equals_dev_set"] = bool(len(dev32) == len(cur) and (np.sort(dev32) == cur).all())
out["seconds"] = round(time.time() - T0, 1)
np.save(HERE / "adv_K20_labels.npy", lab.astype(np.int32))
open(HERE / "adv_theoremR.json", "w").write(json.dumps(out, default=int) + "\n")
print(json.dumps({k: v for k, v in out.items() if "path" not in k and "9prefix" not in k}, default=int))
