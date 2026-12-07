#!/usr/bin/env python3
"""Stage-dependent lexicographic rank search for the zero-tail dual on L_P.

Transition system: u in L_P (admissible prefix, in L) with k accepted dual
transitions u, D(u), ..., D^(k-1)(u); the scored transition is u -> D(u).
Feature class at every stage: the counts of every pattern of length <= m in
the boundary-padded word 3^(m-1) w 3^(m-1) (boundary letter 3), so factor
counts, prefix/suffix factors and run-lengths up to m-2 are all linear in it.

Stage loop (ADFG/LLRF, convention B): an LP over weights z (signed or >= 0)
and potentials asks for a z that is nonincreasing on every accepted path of
the current residual and strictly decreasing on at least one.  Success gives
a rational z, verified by exact integer longest paths, and the residual is
restricted to the edges on zero-total accepted paths.  Failure (optimum 0)
is a stall; the dual flow is rounded to rationals and verified exactly as a
Farkas certificate: a flow with full support on the residual, conserved from
the initial states to the terminals, whose feature-weighted total is zero.

Usage: rank_search.py <011|001> <k> <m> [signed|nonneg]
Writes rank-<schedule>-k<k>-m<m>-<class>.json.
"""

from __future__ import annotations

import json
import sys
import time
from collections import defaultdict, deque
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from census import L_TABLE, PREFIXES  # noqa: E402
from tp3_dual import RULE30, Dual, word_action  # noqa: E402

B = 3  # boundary letter
START = ("start",)


def cascade_init(dual: Dual, branches):
    """Layer states after the prefix cascade; layer j has read w_j (length 3j)."""
    k = len(branches)
    states = [dual.blocks[branches[j]] for j in range(k)]
    w = ()
    for j in range(1, k):
        w = dual.prefixes[branches[j - 1]] + (word_action(dual.rule, w, dual.blocks[branches[j - 1]])[1])
        # layer j-1 emitted on its own w_(j-1); layer j reads P_(d_(j-1)) + those emissions
        states[j], _ = word_action(dual.rule, w, dual.blocks[branches[j]])
    return tuple(states)


def new_factors(ctx, letter, m):
    """Patterns of length 1..m ending at ``letter`` given the last m-1 letters."""
    full = ctx + (letter,)
    return [full[-l:] for l in range(1, m + 1)]


def build_graph(dual: Dual, branches, m: int, admissible):
    """Product graph for one branch sequence; returns states, edges, terminals."""
    k = len(branches)
    trans = dual.trans
    pad = (B,) * (m - 1)
    init_layers = cascade_init(dual, branches)
    out_prefix = dual.prefixes[branches[0]]
    # output-side factors inside the padded prefix
    init_delta = defaultdict(int)
    ctx = pad
    for a in out_prefix:
        for f in new_factors(ctx, a, m):
            init_delta[f] += 1
        ctx = (ctx + (a,))[-(m - 1):]
    out_ctx0 = ctx
    edges = defaultdict(list)  # state -> list of (target, delta dict, input letter)
    init_state = (init_layers, pad, out_ctx0, ("pre", 0, None))
    edges[START].append((init_state, dict(init_delta), None))
    seen = {init_state}
    queue = deque([init_state])
    terminals = set()
    while queue:
        st = queue.popleft()
        layers, ictx, octx, ist = st
        # input automaton: admissible prefix then L
        if ist[0] == "pre":
            pos, which = ist[1], ist[2]
            options = []
            for idx, p in enumerate(admissible):
                if which is not None and idx != which:
                    continue
                options.append((p[pos], ("pre", pos + 1, idx) if pos + 1 < 3 else ("L", l_state_of(p))))
            # dedupe identical letters with different prefix index only when same continuation
            letter_opts = {}
            for a, nst in options:
                letter_opts.setdefault(a, set()).add(nst)
            options = [(a, s) for a, ss in letter_opts.items() for s in ss]
        else:
            lst = ist[1]
            options = [(a, ("L", nxt)) for a, nxt in enumerate(L_TABLE[lst]) if nxt is not None]
            if all(q == 0 for q in layers):
                terminals.add(st)
        for a, nist in options:
            # run the cascade
            new_layers = []
            x = a
            for j in range(k):
                q, e = trans[x][layers[j]]
                new_layers.append(q)
                x_next = e
                if j == 0:
                    e0 = e
                x = x_next
            delta = defaultdict(int)
            for f in new_factors(ictx, a, m):
                delta[f] -= 1
            for f in new_factors(octx, e0, m):
                delta[f] += 1
            nst = (tuple(new_layers), (ictx + (a,))[-(m - 1):], (octx + (e0,))[-(m - 1):], nist)
            edges[st].append((nst, dict(delta), a))
            if nst not in seen:
                seen.add(nst)
                queue.append(nst)
    # terminal end-edges: pad both words with boundary letters
    end_edges = {}
    for st in terminals:
        _, ictx, octx, _ = st
        delta = defaultdict(int)
        ic, oc = ictx, octx
        for _ in range(m - 1):
            for f in new_factors(ic, B, m):
                delta[f] -= 1
            for f in new_factors(oc, B, m):
                delta[f] += 1
            ic = (ic + (B,))[-(m - 1):]
            oc = (oc + (B,))[-(m - 1):]
        end_edges[st] = dict(delta)
    return {"branches": branches, "edges": dict(edges), "terminals": terminals, "end": end_edges,
            "states": seen | {START}}


def l_state_of(word):
    st = None
    for a in word:
        st = (1 if a in (0, 1) else 2) if st is None else L_TABLE[st][a]
    return st


# ----------------------------------------------------------------- residual

class Residual:
    """Edges (graph, source, target, idx) still live, per graph."""

    def __init__(self, graphs):
        self.graphs = graphs
        self.live = []  # per graph: dict source -> list of edge indices
        self.live_end = []
        for g in graphs:
            self.live.append({s: list(range(len(es))) for s, es in g["edges"].items()})
            self.live_end.append(set(g["terminals"]))
        self.prune_unreachable()

    def prune_unreachable(self):
        """Keep only edges on some START -> terminal(end) path."""
        for gi, g in enumerate(self.graphs):
            live = self.live[gi]
            fwd = {START}
            q = deque([START])
            while q:
                s = q.popleft()
                for ei in live.get(s, []):
                    t = g["edges"][s][ei][0]
                    if t not in fwd:
                        fwd.add(t)
                        q.append(t)
            rev = defaultdict(list)
            for s, eis in live.items():
                for ei in eis:
                    rev[g["edges"][s][ei][0]].append(s)
            ends = {t for t in self.live_end[gi] if t in fwd}
            bwd = set(ends)
            q = deque(ends)
            while q:
                t = q.popleft()
                for s in rev[t]:
                    if s not in bwd:
                        bwd.add(s)
                        q.append(s)
            useful = fwd & bwd
            self.live[gi] = {s: [ei for ei in eis if g["edges"][s][ei][0] in useful]
                             for s, eis in live.items() if s in useful}
            self.live_end[gi] = ends

    def size(self):
        return sum(sum(len(v) for v in live.values()) for live in self.live), sum(len(e) for e in self.live_end)

    def feature_index(self):
        feats = {}
        for gi, g in enumerate(self.graphs):
            for s, eis in self.live[gi].items():
                for ei in eis:
                    for f in g["edges"][s][ei][1]:
                        feats.setdefault(f, len(feats))
            for t in self.live_end[gi]:
                for f in g["end"][t]:
                    feats.setdefault(f, len(feats))
        return feats


def solve_stage(res: Residual, signed: bool):
    """LP: max sum_t -pi(end_t) s.t. pi(v) >= pi(u) + z.delta(e), pi(START)=0, pi(end_t) <= 0."""
    feats = res.feature_index()
    F = len(feats)
    # variables: z (F), then pi per (graph, state), then pi_end per (graph, terminal)
    var = {}
    for gi in range(len(res.graphs)):
        for s in res.live[gi]:
            var[(gi, s)] = F + len(var)
        for t in res.live_end[gi]:
            var[(gi, t, "end")] = F + len(var)
    for gi, g in enumerate(res.graphs):
        for s, eis in res.live[gi].items():
            for ei in eis:
                t = g["edges"][s][ei][0]
                if (gi, t) not in var:
                    var[(gi, t)] = F + len(var)
    n = F + len(var)
    rows, cols, vals, b = [], [], [], []
    r = 0
    lb_rows_seen = set()
    # pi(u) - pi(v) + z.delta <= 0
    for gi, g in enumerate(res.graphs):
        for s, eis in res.live[gi].items():
            for ei in eis:
                t, delta, _ = g["edges"][s][ei]
                rows.append(r); cols.append(var[(gi, s)]); vals.append(1.0)
                rows.append(r); cols.append(var[(gi, t)]); vals.append(-1.0)
                for f, c in delta.items():
                    rows.append(r); cols.append(feats[f]); vals.append(float(c))
                b.append(0.0); r += 1
        for t in res.live_end[gi]:
            rows.append(r); cols.append(var[(gi, t)]); vals.append(1.0)
            rows.append(r); cols.append(var[(gi, t, "end")]); vals.append(-1.0)
            for f, c in g["end"][t].items():
                rows.append(r); cols.append(feats[f]); vals.append(float(c))
            b.append(0.0); r += 1
    n_trans_rows = r
    # lower-bound rows (signed class only): phi(t) - phi(s) - z.f_in(e) <= 0 on the
    # input projection of the residual, so z.f_in has no negative cycle there and
    # every component is bounded below on the residual source words.
    lb_rows = []
    if signed:
        phi = {}
        for gi, g in enumerate(res.graphs):
            for s, eis in res.live[gi].items():
                for ei in eis:
                    t, delta, a = g["edges"][s][ei]
                    ps, pt = (s[1], s[3]) if s != START else START, (t[1], t[3])
                    fin = {f: -cc for f, cc in delta.items() if cc < 0}
                    key = (ps, pt, tuple(sorted(fin.items())))
                    if key in lb_rows_seen:
                        continue
                    lb_rows_seen.add(key)
                    for q in (ps, pt):
                        if q not in phi:
                            phi[q] = n + len(phi)
                    rows.append(r); cols.append(phi[pt]); vals.append(1.0)
                    rows.append(r); cols.append(phi[ps]); vals.append(-1.0)
                    for f, cc in fin.items():
                        rows.append(r); cols.append(feats[f]); vals.append(-float(cc))
                    b.append(0.0); lb_rows.append(key); r += 1
        n_total = n + len(phi)
    else:
        n_total = n
    A = coo_matrix((vals, (rows, cols)), shape=(r, n_total)).tocsr()
    c = np.zeros(n_total)
    bounds = [(-1.0, 1.0) if signed else (0.0, 1.0)] * F
    for key, idx in var.items():
        if key[1] == START:
            bounds.append((0.0, 0.0))
        elif len(key) == 3:
            bounds.append((None, 0.0))
            c[idx] = 1.0  # minimise sum pi_end  == maximise sum -pi_end
        else:
            bounds.append((None, None))
    bounds += [(None, None)] * (n_total - n)
    t0 = time.time()
    sol = linprog(c, A_ub=A, b_ub=np.array(b), bounds=bounds, method="highs")
    if sol.status != 0:
        raise RuntimeError(sol.message)
    z = {f: sol.x[i] for f, i in feats.items()}
    opt = -sol.fun
    duals = sol.ineqlin.marginals  # <= 0 for minimisation with A_ub
    return {"opt": opt, "z": z, "feats": feats, "dual": -duals, "rows": r, "vars": n_total,
            "n_trans_rows": n_trans_rows, "lb_rows": lb_rows, "seconds": round(time.time() - t0, 1),
            "matrix": (rows, cols, vals), "c": c, "bounds": bounds}


def rationalise(z, max_den):
    zr = {f: Fraction(v).limit_denominator(max_den) for f, v in z.items()}
    zr = {f: v for f, v in zr.items() if v != 0}
    if not zr:
        return {}
    den = 1
    for v in zr.values():
        den = den * v.denominator // np.gcd(den, v.denominator)
    return {f: int(v * den) for f, v in zr.items()}


def longest_paths(res: Residual, zint):
    """Exact integer longest path START -> end on each residual graph; None if positive cycle."""
    result = []
    for gi, g in enumerate(res.graphs):
        live = res.live[gi]
        dist = {START: 0}
        order = list(live.keys())
        for s in order:
            for ei in live[s]:
                dist.setdefault(g["edges"][s][ei][0], None)
        changed = True
        iters = 0
        while changed:
            changed = False
            iters += 1
            if iters > len(dist) + 2:
                return None
            for s in order:
                if dist.get(s) is None:
                    continue
                for ei in live[s]:
                    t, delta, _ = g["edges"][s][ei]
                    w = sum(zint.get(f, 0) * c for f, c in delta.items())
                    cand = dist[s] + w
                    if dist.get(t) is None or cand > dist[t]:
                        dist[t] = cand
                        changed = True
        ends = {}
        for t in res.live_end[gi]:
            if dist.get(t) is None:
                continue
            w = sum(zint.get(f, 0) * c for f, c in g["end"][t].items())
            ends[t] = dist[t] + w
        result.append((dist, ends))
    return result


def restrict(res: Residual, zint, lp):
    """Keep edges on zero-total accepted paths; return counts of strict ends."""
    strict = 0
    for gi, (dist, ends) in enumerate(lp):
        g = res.graphs[gi]
        live = res.live[gi]
        keep_end = {t for t, v in ends.items() if v == 0}
        strict += sum(1 for v in ends.values() if v < 0)
        # backward from zero ends along tight edges
        rev = defaultdict(list)
        for s, eis in live.items():
            for ei in eis:
                t, delta, _ = g["edges"][s][ei]
                w = sum(zint.get(f, 0) * c for f, c in delta.items())
                if dist.get(s) is not None and dist.get(t) == dist[s] + w:
                    rev[t].append((s, ei))
        useful = set(keep_end)
        q = deque(keep_end)
        tight = defaultdict(list)
        while q:
            t = q.popleft()
            for s, ei in rev[t]:
                tight[s].append(ei)
                if s not in useful:
                    useful.add(s)
                    q.append(s)
        res.live[gi] = {s: sorted(set(eis)) for s, eis in tight.items()}
        res.live_end[gi] = keep_end
    res.prune_unreachable()
    return strict


def exact_dual_certificate(lp, max_den: int = 10 ** 6):
    """Exact weak-duality bound: with w >= 0 rounded from the LP marginals and
    v = c + A^T w, every feasible point has c.x >= sum_j min(v_j l_j, v_j u_j);
    the sign conditions below make that bound 0, so no admissible z is strict
    on any accepted path of the residual."""
    rows, cols, vals = lp["matrix"]
    w = [Fraction(float(x)).limit_denominator(max_den) for x in lp["dual"]]
    w = [x if x > 0 else Fraction(0) for x in w]
    v = defaultdict(Fraction)
    for rr, cc, vv in zip(rows, cols, vals):
        if w[rr]:
            v[cc] += w[rr] * int(vv)
    for j, cj in enumerate(lp["c"]):
        if cj:
            v[j] += int(cj)
    bad = 0
    for j, (lo, hi) in enumerate(lp["bounds"]):
        vj = v.get(j, Fraction(0))
        if lo is None and hi is None:
            ok = vj == 0
        elif lo is None:            # x <= hi (= 0): need vj <= 0
            ok = vj <= 0 and hi == 0
        elif hi is None:
            ok = vj >= 0 and lo == 0
        elif lo == hi == 0:
            ok = True
        elif lo == 0:               # [0, 1]: need vj >= 0
            ok = vj >= 0
        else:                       # [-1, 1]: need vj == 0
            ok = vj == 0
        bad += not ok
    return {"exact_dual_bound_zero": bad == 0, "violations": bad,
            "support": sum(1 for x in w if x > 0), "rows": len(w)}


def main():
    schedule = sys.argv[1]
    k = int(sys.argv[2])
    m = int(sys.argv[3])
    signed = (sys.argv[4] if len(sys.argv) > 4 else "signed") == "signed"
    period = tuple(int(c) for c in schedule)
    dual = Dual.build(RULE30, period)
    nb = len(dual.blocks)
    admissible = PREFIXES[period]
    t0 = time.time()
    from itertools import product
    graphs = [build_graph(dual, br, m, admissible) for br in product(range(nb), repeat=k)]
    res = Residual(graphs)
    report = {"schedule": schedule, "k": k, "m": m, "class": "signed" if signed else "nonneg",
              "graphs": len(graphs), "states": sum(len(g["states"]) for g in graphs),
              "initial_live": res.size(), "build_seconds": round(time.time() - t0, 1), "stages": []}
    print(json.dumps({kk: v for kk, v in report.items() if kk != "stages"}), flush=True)
    stage = 0
    while True:
        stage += 1
        lp = solve_stage(res, signed)
        entry = {"stage": stage, "live_before": res.size(), "lp_opt": lp["opt"], "lp_rows": lp["rows"],
                 "lp_vars": lp["vars"], "lp_seconds": lp["seconds"], "features": len(lp["feats"])}
        if lp["opt"] < 1e-7:
            fk = exact_dual_certificate(lp)
            entry["stall"] = True
            entry["farkas"] = fk
            report["stages"].append(entry)
            print(json.dumps(entry), flush=True)
            break
        zint = None
        for den in (10, 100, 1000, 10 ** 4, 10 ** 6):
            cand = rationalise(lp["z"], den)
            paths = longest_paths(res, cand)
            if paths is None:
                continue
            if all(v <= 0 for _, ends in paths for v in ends.values()) and any(
                    v < 0 for _, ends in paths for v in ends.values()):
                zint = cand
                break
        if zint is None:
            entry["stall"] = True
            entry["reason"] = "LP positive but no rational rounding verified exactly"
            report["stages"].append(entry)
            print(json.dumps(entry), flush=True)
            break
        strict = restrict(res, zint, paths)
        entry["stall"] = False
        entry["z"] = {"".join(map(str, f)): c for f, c in sorted(zint.items())}
        entry["strict_ends"] = strict
        entry["live_after"] = res.size()
        report["stages"].append(entry)
        print(json.dumps(entry), flush=True)
        if res.size()[1] == 0:
            report["ranked_everything"] = True
            break
    report["wall_seconds"] = round(time.time() - t0, 1)
    out = HERE / f"rank-{schedule}-k{k}-m{m}-{report['class']}.json"
    out.write_text(json.dumps(report, indent=1) + "\n")
    print("wrote", out, report["wall_seconds"], "s")


if __name__ == "__main__":
    main()
