#!/usr/bin/env python3
"""Class (d), additive part: window potentials on the binary signature, with exact refutations.

Usage:
  uv run --offline --no-project -p 3.13 --with numpy --with scipy python -B sig_window_lp.py \
      SCHEDULE M [--k K] [--sample-bits N] [--sign signed|nonneg] [--cegis ITER] [--out FILE]

SCHEDULE is rule30-011, rule30-001-forced or rule210-011 (signature.py).  Rank class:
Phi(x) = sum over the length-M windows W of 3^(M-1) b_0 b_1 ... 0 0 0 ... of w[W], where b_j is bit j of x
(least significant first), 3 is a pad below bit 0 and w[0^M] = 0, so that Phi is finite and invariant under
zero padding.  This contains c * bitlength(x) plus any bounded-window correction (a window ending in its
last nonzero bit marks the top of x).  Required: Phi(macro(x)) <= Phi(x) - 1 whenever K macros from
phase 0 survive their pins, and Phi bounded below.

Rows (all necessary conditions, as in factor_lp.py): word rows from x < 2^N; pump rows from loops of the
macro transducer x window graph (families A x^r C); floor rows from loops of the window graph (families
A x^r C must keep Phi bounded below).  CEGIS against all-input longest/shortest path checks; exact
Farkas certificates in Fraction arithmetic when infeasible.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from itertools import product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import signature  # noqa: E402
from factor_lp import (CtxGraph, all_rows, exact_certificate, extract_cycle, farkas, longest_paths,  # noqa: E402
                       path_to, pumped_witness, solve_rows, diff)

PAD = 3


def window_types(m):
    out = []
    for W in product((0, 1, PAD), repeat=m):
        k = 0
        while k < m and W[k] == PAD:
            k += 1
        if k == m or any(x == PAD for x in W[k:]):
            continue
        if all(x == 0 for x in W):
            continue
        out.append(W)
    return out


def cnt(bits, m, index):
    seq = (PAD,) * (m - 1) + tuple(bits) + (0,) * (m - 1)
    v = {}
    for i in range(len(seq) - m + 1):
        W = seq[i:i + m]
        if all(x == 0 for x in W):
            continue
        v[index[W]] = v.get(index[W], 0) + 1
    return v


def cyc_cnt(x, m, index):
    L = len(x)
    xx = tuple(x) * (m // L + 2)
    v = {}
    for i in range(L):
        W = xx[i:i + m]
        if all(c == 0 for c in W):
            continue
        v[index[W]] = v.get(index[W], 0) + 1
    return v


def bits_of(x):
    b = []
    while x:
        b.append(x & 1)
        x >>= 1
    return b


def word_rows(name, m, k, nbits, index):
    rows = []
    for x in range(1, 1 << nbits):
        if signature.macro_direct(name, x, k) is None:
            continue
        z = signature.macro_direct(name, x, 1)
        rows.append(("word", "".join(map(str, bits_of(x))), diff(cnt(bits_of(z), m, index), cnt(bits_of(x), m, index)),
                     -1))
    return rows


def build_graphs(prob, m, index):
    out = {}
    for (p, s, e, q) in prob.edges:
        out.setdefault(p, []).append((s, e, q))
    G = CtxGraph()
    pad = (PAD,) * (m - 1)
    starts = [(G.node((p0, pad, pad)), []) for _, p0 in prob.starts]
    stack = [n for n, _ in starts]
    seen = set(stack)
    win_out_none = []
    while stack:
        n = stack.pop()
        p, ci, co = G.keys[n]
        for (s, e, q) in out.get(p, []):
            Wi = ci + (s,)
            if e:
                Wo = co + (e[0],)
                co2 = Wo[1:]
                wo = index.get(Wo)  # None for the all-zero window (weight 0)
            else:
                co2, wo = co, None
            n2 = G.node((q, Wi[1:], co2))
            G.src.append(n)
            G.dst.append(n2)
            G.win_in.append(index.get(Wi))
            G.win_out.append(wo)
            G.lin.append(s)
            G.lout.append(e[0] if e else None)
            if n2 not in seen:
                seen.add(n2)
                stack.append(n2)
    finals = []
    for n, (p, ci, co) in enumerate(G.keys):
        if p in prob.accepting:
            tin, tout = [], []
            for _ in range(m - 1):
                Wi, Wo = ci + (0,), co + (0,)
                if index.get(Wi) is not None:
                    tin.append(index[Wi])
                if index.get(Wo) is not None:
                    tout.append(index[Wo])
                ci, co = Wi[1:], Wo[1:]
            finals.append((n, tin, tout))
    F = CtxGraph()
    f0 = F.node(pad)
    stack, seenf = [f0], {f0}
    while stack:
        n = stack.pop()
        c = F.keys[n]
        for s in (0, 1):
            W = c + (s,)
            n2 = F.node(W[1:])
            F.src.append(n)
            F.dst.append(n2)
            F.win_in.append(index.get(W))
            F.win_out.append(None)
            F.lin.append(s)
            F.lout.append(None)
            if n2 not in seenf:
                seenf.add(n2)
                stack.append(n2)
    return G, starts, finals, F, f0


def wv(w, j):
    return 0.0 if j is None else w[j]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("schedule")
    ap.add_argument("m", type=int)
    ap.add_argument("--k", type=int, default=1)
    ap.add_argument("--sample-bits", type=int, default=14)
    ap.add_argument("--sign", default="signed", choices=["signed", "nonneg"])
    ap.add_argument("--cegis", type=int, default=300)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    t0 = time.time()
    types = window_types(args.m)
    index = {W: i for i, W in enumerate(types)}
    nvar = len(types)
    prob = signature.get_problem("sig-" + args.schedule, args.k)
    rows = word_rows(args.schedule, args.m, args.k, args.sample_bits, index)
    G, starts, finals, F, f0 = build_graphs(prob, args.m, index)
    report = {"dual": "sig-" + args.schedule, "m": args.m, "k": args.k, "domain": "naturals", "sign": args.sign,
              "window_types": nvar, "sample_len": args.sample_bits, "initial_word_rows": len(rows),
              "decrease_graph_nodes": len(G.keys)}
    verdict, history = None, []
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
        wt = [wv(w, o) - wv(w, i) for i, o in zip(G.win_in, G.win_out)]
        dist, pred, cyc = longest_paths(len(G.keys), G.src, G.dst, wt, {n: 0.0 for n, _ in starts})
        if cyc is not None:
            ce = extract_cycle(pred, G.src, cyc)
            xin = tuple(G.lin[e] for e in ce)
            xout = tuple(G.lout[e] for e in ce if G.lout[e] is not None)
            if len(xout) != len(xin):
                verdict = {"verdict": "internal error: pump loop with unequal emission"}
                break
            r = diff(cyc_cnt(xout, args.m, index), cyc_cnt(xin, args.m, index))
            rows.append(("pump", pumped_witness(G, [n for n, _ in starts], {n for n, _, _ in finals}, ce), r, 0))
            added = True
        else:
            best, arg = -np.inf, None
            for n, tin, tout in finals:
                v = dist[n] + sum(w[j] for j in tout) - sum(w[j] for j in tin)
                if v > best:
                    best, arg = v, n
            if best > -1 + 1e-7:
                edges, _ = path_to(pred, G.src, arg)
                bits = [G.lin[e] for e in edges]
                xval = sum(b << j for j, b in enumerate(bits))
                z = signature.macro_direct(args.schedule, xval, 1)
                if z is None or signature.macro_direct(args.schedule, xval, args.k) is None:
                    verdict = {"verdict": "internal error: witness rejected", "x": xval}
                    break
                rows.append(("word", "".join(map(str, bits_of(xval))),
                             diff(cnt(bits_of(z), args.m, index), cnt(bits_of(xval), args.m, index)), -1))
                added = True
        if args.sign == "signed":
            wt = [-wv(w, i) for i in F.win_in]
            dist, pred, cyc = longest_paths(len(F.keys), F.src, F.dst, wt, {f0: 0.0})
            if cyc is not None:
                ce = extract_cycle(pred, F.src, cyc)
                x_ = tuple(F.lin[e] for e in ce)
                rows.append(("floor", pumped_witness(F, [f0], set(range(len(F.keys))), ce),
                             cyc_cnt(x_, args.m, index), 0))
                added = True
        history.append(it)
        if not added:
            verdict = {"verdict": "candidate passes both all-input graph checks (floating point)",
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
