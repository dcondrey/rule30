"""Inverse pair automaton, ambiguity core and short-return graphs for the four
control-family rules F(x)_i = x_(i-1) XOR g(x_i, x_(i+1)).

Replays the finite objects behind r30-short-return-entropy-gradient and
r30-entropy-profile-right-threshold (entropy-return-gap/RESULTS.md sections 2-3,
conditional-entropy-rigidity/RESULTS-ENTROPY-PROFILE.md section 3) and the reset
word of finite-origin-kernel-rigidity/RESULTS.md (4), for Rules 30, 90, 150, 210.

Run: uv run --no-project python experiments/rule30/rule90-filter/energy_ambiguity_core.py
"""
from __future__ import annotations

import itertools
import math
from collections import deque

import numpy as np

G = {
    30: lambda b, c: b | c,
    90: lambda b, c: c,
    150: lambda b, c: b ^ c,
    210: lambda b, c: (1 - b) & c,
}


def pair_maps(g):
    # state s = 2b + c is the right input pair (b, c); T_y(b,c) = (y XOR g(b,c), b)
    T = {}
    for y in (0, 1):
        T[y] = tuple(2 * (y ^ g(s >> 1, s & 1)) + (s >> 1) for s in range(4))
    return T


def shortest_reset(T):
    start = frozenset(range(4))
    seen = {start: ""}
    q = deque([start])
    while q:
        S = q.popleft()
        if len(S) == 1:
            return seen[S]
        for y in (0, 1):
            S2 = frozenset(T[y][s] for s in S)
            if S2 not in seen:
                seen[S2] = seen[S] + str(y)
                q.append(S2)
    return None


def sccs(nodes, adj):
    index = {}
    low = {}
    stack = []
    on = set()
    out = []
    counter = [0]

    def strong(v):
        index[v] = low[v] = counter[0]
        counter[0] += 1
        stack.append(v)
        on.add(v)
        for w in adj[v]:
            if w not in index:
                strong(w)
                low[v] = min(low[v], low[w])
            elif w in on:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = []
            while True:
                w = stack.pop()
                on.discard(w)
                comp.append(w)
                if w == v:
                    break
            out.append(comp)

    import sys
    sys.setrecursionlimit(10000)
    for v in nodes:
        if v not in index:
            strong(v)
    return out


def recurrent_k_subsets(T, k):
    """k distinct preimage tracks: sets S' of k pair states at position j+1 whose
    image T_y(S') at position j still has k elements. Return whether such a set
    graph has a cycle, and the labels usable on cycles."""
    nodes = [frozenset(c) for c in itertools.combinations(range(4), k)]
    adj = {v: [] for v in nodes}
    lab = {}
    for v in nodes:
        for y in (0, 1):
            img = frozenset(T[y][s] for s in v)
            if len(img) == k:
                adj[v].append(img)
                lab[(v, img, y)] = True
    comps = sccs(nodes, adj)
    rec = set()
    for c in comps:
        if len(c) > 1 or (c[0] in adj[c[0]]):
            rec.update(c)
    labels = set()
    for (v, img, y) in lab:
        if v in rec and img in rec:
            labels.add(y)
    return bool(rec), sorted(labels), sorted(tuple(sorted(s)) for s in rec)


def pair_core(T):
    """Off-diagonal pair graph: edge u -> v labelled y iff T_y maps both entries of
    v onto u (u at position j, v at position j+1). Returns the recurrent core edges."""
    nodes = [frozenset(c) for c in itertools.combinations(range(4), 2)]
    edges = []  # (u, y, v)
    for v in nodes:
        for y in (0, 1):
            img = frozenset(T[y][s] for s in v)
            if len(img) == 2:
                edges.append((img, y, v))
    adj = {v: [] for v in nodes}
    for u, y, v in edges:
        adj[u].append(v)
    comps = sccs(nodes, adj)
    rec = set()
    for c in comps:
        if len(c) > 1 or (c[0] in adj[c[0]]):
            rec.update(c)
    core_edges = [(u, y, v) for (u, y, v) in edges if u in rec and v in rec]
    return sorted(rec, key=sorted), core_edges


def spectral_radius(nodes, edges):
    idx = {v: i for i, v in enumerate(nodes)}
    A = np.zeros((len(nodes), len(nodes)))
    for u, _y, v in edges:
        A[idx[u], idx[v]] += 1
    if len(nodes) == 0:
        return 0.0
    return float(max(abs(np.linalg.eigvals(A))))


def label_growth(nodes, edges, n=22):
    """Distinct label words of length n readable along core paths (any start)."""
    nodes = list(nodes)
    succ = {v: {} for v in nodes}
    for u, y, v in edges:
        succ[u].setdefault(y, set()).add(v)
    # determinize: state = frozenset of core nodes
    start = frozenset(nodes)
    counts = []
    layer = {start: 1}
    for _ in range(n):
        nxt = {}
        for S, c in layer.items():
            for y in (0, 1):
                S2 = set()
                for s in S:
                    S2 |= succ[s].get(y, set())
                if S2:
                    S2 = frozenset(S2)
                    nxt[S2] = nxt.get(S2, 0) + c
        layer = nxt
        counts.append(sum(layer.values()))
    return counts


def local_rule(g):
    return lambda a, b, c: a ^ g(b, c)


def f_m(word, m, cell):
    w = list(word)
    for _ in range(m):
        w = [cell(w[i], w[i + 1], w[i + 2]) for i in range(len(w) - 2)]
    assert len(w) == 1
    return w[0]


def return_graph(core_nodes, core_edges, m, cell):
    """Section 3 of entropy-return-gap/RESULTS.md: states (P, Q, w), P input core
    state, Q output core state, w the last 2m input bits."""
    out_edges = {}
    for u, y, v in core_edges:
        out_edges.setdefault((u, y), []).append(v)
    states = []
    for P in core_nodes:
        for Q in core_nodes:
            for w in itertools.product((0, 1), repeat=2 * m):
                states.append((P, Q, w))
    idx = {s: i for i, s in enumerate(states)}
    edges = []
    for (P, Q, w) in states:
        for (u, b, v) in core_edges:
            if u != P:
                continue
            wb = w + (b,)
            a = f_m(wb, m, cell)
            for Qp in out_edges.get((Q, a), []):
                edges.append(((P, Q, w), b, (v, Qp, wb[1:])))
    A = np.zeros((len(states), len(states)))
    for s, _b, t in edges:
        A[idx[s], idx[t]] += 1
    # trim to recurrent part for the spectral radius (same value)
    rho = float(max(abs(np.linalg.eigvals(A)))) if len(states) else 0.0
    return len(states), len(edges), rho


def main():
    for rule, g in G.items():
        T = pair_maps(g)
        print(f"\n=== Rule {rule}: g(0,0)={g(0,0)} g(0,1)={g(0,1)} g(1,0)={g(1,0)} g(1,1)={g(1,1)}")
        print(f"T_0={T[0]} T_1={T[1]}  injective: T_0 {len(set(T[0]))==4}, T_1 {len(set(T[1]))==4}")
        print(f"all-ones row maps to all-{1 ^ g(1,1)} row  (Q_1 -> Q_0 needs g(1,1)=1: {g(1,1)==1})")
        rs = shortest_reset(T)
        print(f"shortest synchronizing output word for the inverse pair map: {rs!r}")
        for k in (2, 3, 4):
            has, labels, rec = recurrent_k_subsets(T, k)
            print(f"  {k} distinct infinite preimages sustainable: {has}; cycle labels {labels}; recurrent sets {rec}")
        nodes, edges = pair_core(T)
        rho = spectral_radius(nodes, edges)
        counts = label_growth(nodes, edges)
        ratios = [counts[i + 1] / counts[i] for i in range(len(counts) - 6, len(counts) - 1)]
        print(f"off-diagonal recurrent core: {len(nodes)} states, {len(edges)} edges; path growth rho={rho:.6f}, log2={math.log2(rho) if rho>0 else float('-inf'):.6f}")
        print(f"  distinct label words length {len(counts)}: {counts[-1]}; last growth ratios {[round(r,4) for r in ratios]}; log2 of last ratio {math.log2(ratios[-1]):.4f}")
        edge_tab = sorted((tuple(sorted(u)), y, tuple(sorted(v))) for u, y, v in edges)
        print(f"  core edges (u -y-> v): {edge_tab}")
        cell = local_rule(g)
        for m in (1, 2):
            ns, ne, r = return_graph(nodes, edges, m, cell)
            print(f"  lag-{m} ambiguity-return graph J_{m}: {ns} states, {ne} edges, path growth {r:.6f} (log2 {math.log2(r) if r>0 else float('-inf'):.4f}); below 7/5: {r < 1.4}")


if __name__ == "__main__":
    main()
