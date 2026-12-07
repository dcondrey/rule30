#!/usr/bin/env python3
"""Class (a): additive ranks over padded length-m windows, with exact refutation certificates.

Usage:
  uv run --offline --no-project -p 3.13 --with numpy --with scipy python -B factor_lp.py \
      DUAL M [--k K] [--domain image|image2|LP] [--sample-len N] [--sign signed|nonneg]
      [--cegis ITER] [--out FILE]

Rank class: Phi(u) = c0 + sum over the length-M windows W of 3^(M-1) u 3^(M-1) of w[W] (letter 3 is a
boundary pad).  Every linear function of the counts of factors of length <= M, plus any function of the
first and last M-1 letters, has this form.  Required: Phi(D(u)) <= Phi(u) - 1 for every u in the domain
with D, ..., D^K defined (lookahead K), and Phi bounded below on the domain.

Necessary conditions, each from an explicit object:
  * word rows    (cnt(D(u)) - cnt(u)) . w <= -1            u a domain word with lookahead K;
  * pump rows    (cyc(x') - cyc(x)) . w <= 0               x a loop of the product graph read in the input,
                                                            x' its emitted loop (else Phi(D u)-Phi(u) is
                                                            unbounded on the pumped family);
  * floor rows   cyc(x) . w >= 0                            x a loop of the domain-window graph (signed
                                                            class; else Phi is unbounded below);
  * sign rows    -w_j <= 0                                  (nonneg class).
The LP over the current rows is solved.  If feasible, its solution is checked against every word at once
by longest/shortest-path on the finite product graphs; a violated word or loop is added (CEGIS).  If
infeasible, Farkas multipliers are rationalised and checked in exact integer arithmetic.  A checked
certificate refutes the class for words of every length, because every row is a necessary condition.
A solution that passes both graph checks is an all-word rank (decrease by longest path, floor by
shortest path), reported for exact re-verification.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from fractions import Fraction
from itertools import product
from math import gcd
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import duals  # noqa: E402
from duals import get_domain, get_spec  # noqa: E402

PAD = 3


def window_types(m):
    types = []
    for W in product(range(4), repeat=m):
        if all(x == PAD for x in W):
            continue
        inner = [i for i, x in enumerate(W) if x != PAD]
        if any(x == PAD for x in W[inner[0]:inner[-1] + 1]):
            continue
        types.append(W)
    return types


def count_vec(word, m, index):
    padded = (PAD,) * (m - 1) + tuple(word) + (PAD,) * (m - 1)
    v = {}
    for i in range(len(padded) - m + 1):
        j = index[padded[i:i + m]]
        v[j] = v.get(j, 0) + 1
    return v


def cyc_vec(x, m, index):
    L = len(x)
    xx = tuple(x) * (m // L + 2)
    v = {}
    for i in range(L):
        j = index[xx[i:i + m]]
        v[j] = v.get(j, 0) + 1
    return v


def diff(a, b):
    return {j: a.get(j, 0) - b.get(j, 0) for j in set(a) | set(b) if a.get(j, 0) != b.get(j, 0)}


def domain_words(domain, n_max):
    out = []
    stack = [(domain.start, ())]
    while stack:
        a, w = stack.pop()
        if a in domain.accept:
            out.append(w)
        if len(w) < n_max:
            for s, b in domain.delta[a].items():
                stack.append((b, w + (s,)))
    return out


def word_rows(spec, domain, m, k, n_max, index):
    rows = []
    for u in domain_words(domain, n_max):
        w, ok = u, True
        for _ in range(k):
            st = spec.step(w)
            if st is None:
                ok = False
                break
            w = st[1]
        if ok:
            r = diff(count_vec(spec.step(u)[1], m, index), count_vec(u, m, index))
            rows.append(("word", "".join(map(str, u)), r, -1))
    return rows


# ------------------------------------------------------------------ graphs with window contexts

class CtxGraph:
    """Explicit graph; edges carry (in_window, out_window or None, letter_in, letter_out)."""

    def __init__(self):
        self.idx = {}
        self.keys = []
        self.src, self.dst, self.win_in, self.win_out, self.lin, self.lout = [], [], [], [], [], []

    def node(self, key):
        if key not in self.idx:
            self.idx[key] = len(self.keys)
            self.keys.append(key)
        return self.idx[key]


def build_decrease_graph(spec, domain, m, k, index):
    """Nodes (p, ctx_in, ctx_out); start offsets from the output prefix; final tails from pads."""
    g = duals.build_product(spec, domain, k)
    out = {}
    for (a, s, e, b) in g.edges:
        out.setdefault(a, []).append((s, e, b))
    G = CtxGraph()
    starts = []
    pad = (PAD,) * (m - 1)
    for br, p0 in g.starts:
        co = pad
        wins = []
        for e in spec.prefixes[br[0]]:
            W = co + (e,)
            wins.append(index[W])
            co = W[1:]
        starts.append((G.node((p0, pad, co)), wins))
    stack = [n for n, _ in starts]
    seen = set(stack)
    while stack:
        n = stack.pop()
        p, ci, co = G.keys[n]
        for (s, e, b) in out.get(p, []):
            Wi, Wo = ci + (s,), co + (e,)
            n2 = G.node((b, Wi[1:], Wo[1:]))
            G.src.append(n)
            G.dst.append(n2)
            G.win_in.append(index[Wi])
            G.win_out.append(index[Wo])
            G.lin.append(s)
            G.lout.append(e)
            if n2 not in seen:
                seen.add(n2)
                stack.append(n2)
    finals = []
    for n, (p, ci, co) in enumerate(G.keys):
        if p in g.accepting:
            tin, tout = [], []
            for _ in range(m - 1):
                Wi, Wo = ci + (PAD,), co + (PAD,)
                tin.append(index[Wi])
                tout.append(index[Wo])
                ci, co = Wi[1:], Wo[1:]
            finals.append((n, tin, tout))
    return G, starts, finals


def build_floor_graph(domain, m, index):
    G = CtxGraph()
    pad = (PAD,) * (m - 1)
    s0 = G.node((domain.start, pad))
    stack, seen = [s0], {s0}
    while stack:
        n = stack.pop()
        a, c = G.keys[n]
        for s, b in domain.delta[a].items():
            W = c + (s,)
            n2 = G.node((b, W[1:]))
            G.src.append(n)
            G.dst.append(n2)
            G.win_in.append(index[W])
            G.win_out.append(None)
            G.lin.append(s)
            G.lout.append(None)
            if n2 not in seen:
                seen.add(n2)
                stack.append(n2)
    return G, s0


def longest_paths(nn, src, dst, wt, init):
    """Vectorised Bellman-Ford (max).  Returns dist, pred_edge, and a node on a positive cycle or None."""
    dist = np.full(nn, -np.inf)
    pred = np.full(nn, -1, dtype=np.int64)
    for n, v in init.items():
        dist[n] = max(dist[n], v)
    src = np.asarray(src)
    dst = np.asarray(dst)
    wt = np.asarray(wt, dtype=float)
    for it in range(nn + 1):
        cand = dist[src] + wt
        order = np.argsort(cand, kind="stable")
        best = np.full(nn, -np.inf)
        best_e = np.full(nn, -1, dtype=np.int64)
        best[dst[order]] = cand[order]
        best_e[dst[order]] = order
        upd = best > dist + 1e-9
        if not upd.any():
            return dist, pred, None
        dist[upd] = best[upd]
        pred[upd] = best_e[upd]
        last = np.nonzero(upd)[0][0]
    return dist, pred, int(last)


def extract_cycle(pred, src, node):
    """Walk predecessor edges from a node that relaxed after nn rounds; return the cycle's edges."""
    n = node
    for _ in range(len(pred) + 1):
        n = src[pred[n]]
    start = n
    edges = []
    while True:
        e = pred[n]
        edges.append(int(e))
        n = src[e]
        if n == start:
            break
    return list(reversed(edges))


def path_to(pred, src, node):
    edges = []
    n = node
    seen = set()
    while pred[n] >= 0 and n not in seen:
        seen.add(n)
        e = pred[n]
        edges.append(int(e))
        n = src[e]
    return list(reversed(edges)), n


def bfs_word(G, sources, targets):
    """Shortest input-letter word along graph edges from any source node to any target node."""
    from collections import deque
    out = {}
    for e, a in enumerate(G.src):
        out.setdefault(a, []).append(e)
    prev = {s: None for s in sources}
    dq = deque(sources)
    while dq:
        n = dq.popleft()
        if n in targets:
            word = []
            while prev[n] is not None:
                e = prev[n]
                word.append(G.lin[e])
                n = G.src[e]
            return tuple(reversed(word))
        for e in out.get(n, []):
            b = G.dst[e]
            if b not in prev:
                prev[b] = e
                dq.append(b)
    return None


def pumped_witness(G, sources, targets, ce):
    c = G.src[ce[0]]
    A = bfs_word(G, sources, {c})
    C = bfs_word(G, [c], targets)
    x = tuple(G.lin[e] for e in ce)
    return "".join(map(str, A)) + "|" + "".join(map(str, x)) + "|" + "".join(map(str, C))


# ------------------------------------------------------------------ LP and certificates

def solve_rows(rows, nvar, sign):
    """Rows a . w <= b (floor rows are stored as r . w >= 0).  The nonneg class adds rows -w_j <= 0."""
    A, b = [], []
    for kind, _, r, rhs in rows:
        a = np.zeros(nvar)
        for j, c in r.items():
            a[j] = c
        if kind == "floor":
            a = -a
        A.append(a)
        b.append(rhs)
    if not A:
        A, b = [np.zeros(nvar)], [0.0]
    bounds = [(0, 1000)] * nvar if sign == "nonneg" else [(-1000, 1000)] * nvar
    return linprog(np.zeros(nvar), A_ub=np.array(A), b_ub=np.array(b), bounds=bounds, method="highs")


def all_rows(rows, nvar, sign):
    """Rows of the final system; the nonneg class appends sign rows -w_j <= 0."""
    if sign == "nonneg":
        return rows + [("sign", str(j), {j: -1}, 0) for j in range(nvar)]
    return rows


def farkas(rows, nvar):
    """Basic y >= 0 with sum_i y_i a_i = 0 and sum_i y_i b_i = -1 (rows a_i . w <= b_i)."""
    n = len(rows)
    cols = np.zeros((nvar, n))
    bvec = np.zeros(n)
    for i, (kind, _, r, rhs) in enumerate(rows):
        sgn = -1 if kind == "floor" else 1
        for j, c in r.items():
            cols[j, i] = sgn * c
        bvec[i] = rhs
    Aeq = np.vstack([bvec[None, :], cols])
    beq = np.concatenate([[-1.0], np.zeros(nvar)])
    res = linprog(np.ones(n), A_eq=Aeq, b_eq=beq, bounds=[(0, None)] * n, method="highs-ds")
    return res.x if res.status == 0 else None


def exact_check(rows, support, ys, nvar, sign):
    comb = {}
    rhs = Fraction(0)
    for i, y in zip(support, ys):
        kind, _, r, b = rows[i]
        sgn = -1 if kind == "floor" else 1
        for j, c in r.items():
            comb[j] = comb.get(j, Fraction(0)) + y * sgn * c
        rhs += y * b
    if rhs >= 0 or any(y < 0 for y in ys):
        return False
    return all(v == 0 for v in comb.values())


def exact_certificate(rows, x, nvar, sign):
    support = [i for i, v in enumerate(x) if v > 1e-10]
    for denom in (1, 2, 3, 4, 6, 8, 12, 24, 48, 120, 360, 720, 5040, 40320, 362880, 10**6, 10**8, 10**10):
        ys = [Fraction(round(x[i] * denom), denom) for i in support]
        if exact_check(rows, support, ys, nvar, sign):
            return support, ys
    ys = exact_vertex(rows, support, nvar, sign)
    if ys is not None and exact_check(rows, support, ys, nvar, sign):
        return support, ys
    return None


def exact_vertex(rows, support, nvar, sign):
    """Exact solve of the equality system on the support: sum y_i a_i = 0, sum y_i b_i = -1."""
    used = sorted({j for i in support for j in rows[i][2]})
    n = len(support)
    A = []
    for j in used:
        A.append([Fraction((-1 if rows[i][0] == "floor" else 1) * rows[i][2].get(j, 0)) for i in support]
                 + [Fraction(0)])
    A.append([Fraction(rows[i][3]) for i in support] + [Fraction(-1)])
    m = len(A)
    piv, r = [], 0
    for c in range(n):
        p = next((i for i in range(r, m) if A[i][c] != 0), None)
        if p is None:
            continue
        A[r], A[p] = A[p], A[r]
        inv = 1 / A[r][c]
        A[r] = [a * inv for a in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[r])]
        piv.append(c)
        r += 1
    if any(all(a == 0 for a in A[i][:n]) and A[i][n] != 0 for i in range(m)):
        return None
    y = [Fraction(0)] * n
    for i, c in enumerate(piv):
        y[c] = A[i][n]
    return y if all(v >= 0 for v in y) else None


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dual")
    ap.add_argument("m", type=int)
    ap.add_argument("--k", type=int, default=1)
    ap.add_argument("--domain", default="image")
    ap.add_argument("--sample-len", type=int, default=14)
    ap.add_argument("--sign", default="signed", choices=["signed", "nonneg"])
    ap.add_argument("--cegis", type=int, default=200)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    t0 = time.time()
    spec = get_spec(args.dual)
    domain = get_domain(spec, args.domain)
    types = window_types(args.m)
    index = {W: i for i, W in enumerate(types)}
    nvar = len(types)
    rows = word_rows(spec, domain, args.m, args.k, args.sample_len, index)
    G, starts, finals = build_decrease_graph(spec, domain, args.m, args.k, index)
    F, f0 = build_floor_graph(domain, args.m, index)
    report = {"dual": spec.name, "m": args.m, "k": args.k, "domain": args.domain, "sign": args.sign,
              "window_types": nvar, "sample_len": args.sample_len, "initial_word_rows": len(rows),
              "decrease_graph_nodes": len(G.keys), "decrease_graph_edges": len(G.src),
              "floor_graph_nodes": len(F.keys)}
    verdict = None
    history = []
    for it in range(args.cegis):
        res = solve_rows(rows, nvar, args.sign)
        if res.status == 2:
            full = all_rows(rows, nvar, args.sign)
            x = farkas(full, nvar)
            cert = exact_certificate(full, x, nvar, args.sign) if x is not None else None
            if cert:
                support, ys = cert
                verdict = {"verdict": "refuted: exact Farkas certificate",
                           "certificate": [{"kind": full[i][0], "object": full[i][1], "multiplier": str(y)}
                                           for i, y in zip(support, ys)]}
            else:
                verdict = {"verdict": "LP infeasible in floating point; no exact certificate"}
            break
        if res.status != 0:
            verdict = {"verdict": f"LP status {res.status}"}
            break
        w = res.x
        added = False
        # decrease check over all words: longest path of (out - in) window weights
        wt = [w[o] - w[i] for i, o in zip(G.win_in, G.win_out)]
        init = {n: sum(w[j] for j in wins) for n, wins in starts}
        dist, pred, cyc_node = longest_paths(len(G.keys), G.src, G.dst, wt, init)
        if cyc_node is not None:
            ce = extract_cycle(pred, G.src, cyc_node)
            xin = tuple(G.lin[e] for e in ce)
            xout = tuple(G.lout[e] for e in ce)
            r = diff(cyc_vec(xout, args.m, index), cyc_vec(xin, args.m, index))
            wit = pumped_witness(G, [n for n, _ in starts], {n for n, _, _ in finals}, ce)
            rows.append(("pump", wit, r, 0))
            added = True
            history.append(("pump", len(ce)))
        else:
            best, arg = -np.inf, None
            for n, tin, tout in finals:
                v = dist[n] + sum(w[j] for j in tout) - sum(w[j] for j in tin)
                if v > best:
                    best, arg = v, n
            if best > -1 + 1e-7:
                edges, _ = path_to(pred, G.src, arg)
                u = tuple(G.lin[e] for e in edges)
                st = spec.step(u)
                if st is None or not domain.accepts(u):
                    verdict = {"verdict": "internal error: witness word not accepted", "word": u}
                    break
                rows.append(("word", "".join(map(str, u)), diff(count_vec(st[1], args.m, index),
                                                                  count_vec(u, args.m, index)), -1))
                added = True
                history.append(("word", len(u), round(float(best), 3)))
        if args.sign == "signed":
            wt = [-w[i] for i in F.win_in]  # longest path of -Phi = shortest of Phi
            dist, pred, cyc_node = longest_paths(len(F.keys), F.src, F.dst, wt, {f0: 0.0})
            if cyc_node is not None:
                ce = extract_cycle(pred, F.src, cyc_node)
                x_ = tuple(F.lin[e] for e in ce)
                fin = {n for n, key in enumerate(F.keys) if key[0] in domain.accept}
                rows.append(("floor", pumped_witness(F, [f0], fin, ce), cyc_vec(x_, args.m, index), 0))
                added = True
                history.append(("floor", len(ce)))
        if not added:
            verdict = {"verdict": "candidate passes both all-word graph checks (floating point)",
                       "w": {"".join(map(str, t)).replace("3", "_"): float(w[i]) for i, t in enumerate(types)
                             if abs(w[i]) > 1e-9}}
            break
    report.update(verdict or {"verdict": "unknown at CEGIS budget"})
    report["cegis_iterations"] = len(history)
    report["rows_final"] = len(rows)
    report["seconds"] = round(time.time() - t0, 1)
    print(json.dumps({k: v for k, v in report.items() if k not in ("certificate", "w")}))
    if args.out:
        Path(args.out).write_text(json.dumps(report) + "\n")


if __name__ == "__main__":
    main()
