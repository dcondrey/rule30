#!/usr/bin/env python3
"""Iterated tight-edge lexicographic reduction for the M_2 additive scan rank.

Class of each component (6955b6a12d24974b, repeat-budget-rank/synthesize.py):
    Phi_q(w) = C_q + sum_i omega(q,h_i,w_i) + tau(q,h_final),  per sector.
Component k must be nonincreasing, Phi_q(w) - Phi_s(Zw) >= 0, on every
still-unranked transition, and bounded below, Phi_q >= 0, on
  conv A : all of D_q (the original requirement);
  conv B : only the words that are sources of still-unranked transitions.
Target: every q = s transition must eventually be strict.

The descent graphs are deterministic automata on input words (vertex
(hi, ho, k, dq)), so the unranked words at each stage form a regular language:
the accepted paths of the TIGHT subgraph, i.e. rows with zero reduced cost
under exact shortest-path potentials.  Conv B bound rows are shortest-path
rows on the product of the nonnegativity graph with the two tight descent
automata of the same phase.

Each stage: LP maximising the number of strictly slack descent rows, then
exact verification.  The LP weights are rationalised, and exact Bellman-Ford
in Fractions checks nonincreasing descent on the tight graphs and the bound
on the bound graph.  The next tight graph is recomputed from exact potentials
and never taken from LP slacks.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections import defaultdict, deque
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "image-dfa"))
from image_dfa import image, legal_states, trans_step  # noqa: E402

WVARS = ([f"w_{q}_{h}_{x}" for q in (0, 1) for h in range(8) for x in range(4)]
         + [f"tau_{q}_{h}" for q in (0, 1) for h in range(8)] + ["C_0", "C_1"])


def kstep(k, x, q):
    return 2 if k == 1 and x == 3 - q else (1 if x == 3 * q else 0)


def build_graphs(sector, image_cap=100000):
    dom = legal_states()
    for _ in range(2):
        dom = image(dom, cap=image_cap)
    first_syms = (2 + sector,)
    graphs = {}
    for kind, q, s in [("nonnegative", 0, None), ("nonnegative", 1, None),
                       ("descent", 0, 0), ("descent", 0, 1), ("descent", 1, 0), ("descent", 1, 1)]:
        def advance(v, x):
            hi, ho, k, dq = v
            y, hin = trans_step(hi, x)
            hon = trans_step(ho, y)[1] if kind != "nonnegative" else 0
            vn = (hin, hon, kstep(k, x, q), dom.delta[dq][x])
            if kind == "nonnegative":
                cost = {f"w_{q}_{hi}_{x}": 1}
            else:
                cost = defaultdict(int)
                cost[f"w_{q}_{hi}_{x}"] += 1
                cost[f"w_{s}_{ho}_{y}"] -= 1
                cost = {a: b for a, b in cost.items() if b}
            return vn, cost

        def ending(v):
            hi, ho, k, dq = v
            if not dom.acc[dq]:
                return None
            if kind == "nonnegative":
                return {"C_%d" % q: 1, f"tau_{q}_{hi}": 1} if k == 2 else None
            if (hi >> 1) != 3 * s or k != 2:
                return None
            app = 3 - s
            hf = trans_step(ho, app)[1]
            c = defaultdict(int)
            for a, b in ((f"C_{q}", 1), (f"C_{s}", -1), (f"tau_{q}_{hi}", 1),
                         (f"w_{s}_{ho}_{app}", -1), (f"tau_{s}_{hf}", -1)):
                c[a] += b
            return {a: b for a, b in c.items() if b}   # homogeneous: -[q=s] dropped

        first = {}
        for x in first_syms:
            v, c = advance((0, 0, 0, dom.start), x)
            first[(x, v)] = c
        seen = {v for (_, v) in first}
        queue = deque(seen)
        edges, ends = {}, {}
        while queue:
            v = queue.popleft()
            e = ending(v)
            if e is not None:
                ends[v] = e
            for x in range(4):
                vn, c = advance(v, x)
                edges[(v, x)] = (vn, c)
                if vn not in seen:
                    seen.add(vn)
                    queue.append(vn)
        g = {"kind": kind, "q": q, "s": s, "first": first, "edges": edges, "ends": ends}
        graphs[(kind, q, s)] = trim(g)
    return graphs


def trim(g):
    """Keep vertices reachable from a first row and co-reachable to an end."""
    succ, pred = defaultdict(set), defaultdict(set)
    for (v, x), (vn, _) in g["edges"].items():
        succ[v].add(vn)
        pred[vn].add(v)
    fw = {v for (_, v) in g["first"]}
    st = list(fw)
    while st:
        u = st.pop()
        for w in succ[u]:
            if w not in fw:
                fw.add(w)
                st.append(w)
    bw = set(g["ends"])
    st = list(bw)
    while st:
        u = st.pop()
        for w in pred[u]:
            if w not in bw:
                bw.add(w)
                st.append(w)
    live = fw & bw
    return {**g,
            "first": {k: c for k, c in g["first"].items() if k[1] in live},
            "edges": {k: val for k, val in g["edges"].items() if k[0] in live and val[0] in live},
            "ends": {v: c for v, c in g["ends"].items() if v in live}}


def product_bound(nn, t0, t1):
    """Nonnegativity graph of phase q restricted to words accepted by t0 or t1.

    All three automata are deterministic on input symbols.  A component of a
    product vertex is None once that automaton has left its tight subgraph.
    """
    def step_t(t, v, x):
        if t is None or v is None:
            return None
        e = t["edges"].get((v, x))
        return e[0] if e else None

    first = {}
    for (x, v), c in nn["first"].items():
        a = next((w for (y, w) in t0["first"] if y == x), None) if t0 else None
        b = next((w for (y, w) in t1["first"] if y == x), None) if t1 else None
        if a is not None or b is not None:
            first[(x, (v, a, b))] = c
    seen = {v for (_, v) in first}
    queue = deque(seen)
    edges, ends = {}, {}
    while queue:
        pv = queue.popleft()
        v, a, b = pv
        if v in nn["ends"] and ((t0 and a in t0["ends"]) or (t1 and b in t1["ends"])):
            ends[pv] = nn["ends"][v]
        for x in range(4):
            e = nn["edges"].get((v, x))
            if e is None:
                continue
            a2, b2 = step_t(t0, a, x), step_t(t1, b, x)
            if a2 is None and b2 is None:
                continue
            pn = (e[0], a2, b2)
            edges[(pv, x)] = (pn, e[1])
            if pn not in seen:
                seen.add(pn)
                queue.append(pn)
    return trim({"kind": "bound", "first": first, "edges": edges, "ends": ends})


def rows_of(tag, g, strict_ok):
    """Rows as (label, coef dict incl. potentials, slack-eligible)."""
    ids = {}
    def p(v):
        ids.setdefault(v, len(ids))
        return f"p_{tag}_{ids[v]}"
    out = []
    for (x, v), c in g["first"].items():
        d = dict(c)
        d[p(v)] = d.get(p(v), 0) - 1
        out.append(((tag, "first", x, v), d, strict_ok))
    for (v, x), (vn, c) in g["edges"].items():
        d = dict(c)
        d[p(v)] = d.get(p(v), 0) + 1
        d[p(vn)] = d.get(p(vn), 0) - 1
        out.append(((tag, "edge", v, x, vn), d, strict_ok))
    for v, c in g["ends"].items():
        d = dict(c)
        d[p(v)] = d.get(p(v), 0) + 1
        out.append(((tag, "last", v), d, strict_ok))
    return out


def stage_lp(tight, bounds):
    rows = []
    for key, g in tight.items():
        rows += rows_of("d%d%d" % (key[1], key[2]), g, True)
    for q, g in bounds.items():
        rows += rows_of("b%d" % q, g, False)
    variables = list(WVARS) + sorted({x for _, d, _ in rows for x in d if x.startswith("p_")})
    idx = {x: i for i, x in enumerate(variables)}
    sl = [i for i, r in enumerate(rows) if r[2]]
    nv, ns = len(variables), len(sl)
    ri, ci, av = [], [], []
    for i, (_, d, _) in enumerate(rows):
        for x, a in d.items():
            ri.append(i); ci.append(idx[x]); av.append(-a)
    for j, i in enumerate(sl):
        ri.append(i); ci.append(nv + j); av.append(1.0)
    A = csr_matrix((av, (ri, ci)), shape=(len(rows), nv + ns))
    res = linprog(np.concatenate([np.zeros(nv), -np.ones(ns)]), A_ub=A, b_ub=np.zeros(len(rows)),
                  bounds=[(-100, 100)] * len(WVARS) + [(None, None)] * (nv - len(WVARS))
                  + [(0, 1)] * ns, method="highs")
    assert res.success, res.message
    nstrict = int(sum(res.x[nv:] > 0.5))
    z = {x: res.x[idx[x]] for x in WVARS}
    return nstrict, z, len(rows)


def stall_certificate(tight, bounds):
    """Exact y >= 0, y^T A = 0, y_r >= 1 on every descent row of the tight graphs.

    Given such y, any component nonincreasing on the residual and bounded below
    on its sources has every descent row tight, so no residual word is ever
    strict: the residual is the fixpoint for every order of stage choices.
    """
    rows = []
    for key, g in tight.items():
        rows += rows_of("d%d%d" % (key[1], key[2]), g, True)
    for q, g in bounds.items():
        rows += rows_of("b%d" % q, g, False)
    variables = sorted({x for _, d, _ in rows for x in d})
    idx = {x: i for i, x in enumerate(variables)}
    ri, ci, av = [], [], []
    for i, (_, d, _) in enumerate(rows):
        for x, a in d.items():
            ri.append(idx[x]); ci.append(i); av.append(a)
    Aeq = csr_matrix((av, (ri, ci)), shape=(len(variables), len(rows)))
    lb = [1.0 if r[2] else 0.0 for r in rows]
    for integral in (False, True):
        res = linprog(np.ones(len(rows)), A_eq=Aeq, b_eq=np.zeros(len(variables)),
                      bounds=[(l, 10**6) for l in lb], method="highs",
                      integrality=np.ones(len(rows)) if integral else None,
                      options={"time_limit": 600})
        if not res.success:
            continue
        for den in (1, 2, 4, 8, 16, 60, 720, 10**4, 10**6):
            y = [Fraction(v).limit_denominator(den) for v in res.x]
            if any(yv < l for yv, l in zip(y, lb)):
                continue
            agg = defaultdict(Fraction)
            for yv, (_, d, _) in zip(y, rows):
                if yv:
                    for x, a in d.items():
                        agg[x] += yv * a
            if all(v == 0 for v in agg.values()):
                return {"verified_exact": True, "rows": len(rows),
                        "descent_rows": int(sum(lb)), "support": sum(1 for v in y if v),
                        "bound_rows_in_support": sum(1 for v, r in zip(y, rows) if v and not r[2]),
                        "denominator_cap": den, "integral_solve": integral,
                        "mass": str(sum(y)),
                        "y": {repr(r[0]): str(yv) for yv, r in zip(y, rows) if yv}}
    return {"verified_exact": False, "rows": len(rows)}


def cost(c, z):
    return sum(Fraction(a) * z[x] for x, a in c.items())


def exact_distances(g, z):
    """Exact Bellman-Ford from the first rows.  None if a negative cycle is live."""
    dist = {}
    for (x, v), c in g["first"].items():
        val = cost(c, z)
        if v not in dist or val < dist[v]:
            dist[v] = val
    E = [(v, vn, cost(c, z)) for (v, x), (vn, c) in g["edges"].items()]
    nvert = len({v for v, _, _ in E} | {vn for _, vn, _ in E} | set(dist))
    for it in range(nvert + 1):
        changed = False
        for v, vn, c in E:
            if v in dist and (vn not in dist or dist[v] + c < dist[vn]):
                dist[vn] = dist[v] + c
                changed = True
        if not changed:
            return dist
    return None


def exact_stage(tight, bounds, z):
    """Verify z exactly; return (ok, new tight graphs, strict q=s words exist?)."""
    new = {}
    for key, g in tight.items():
        dist = exact_distances(g, z)
        if dist is None:
            return False, None
        if any(dist[v] + cost(c, z) < 0 for v, c in g["ends"].items()):
            return False, None
        first = {k: c for k, c in g["first"].items() if cost(c, z) == dist[k[1]]}
        edges = {k: val for k, val in g["edges"].items()
                 if dist[k[0]] + cost(val[1], z) == dist[val[0]]}
        ends = {v: c for v, c in g["ends"].items() if dist[v] + cost(c, z) == 0}
        new[key] = trim({**g, "first": first, "edges": edges, "ends": ends})
    for q, g in bounds.items():
        dist = exact_distances(g, z)
        if dist is None or any(dist[v] + cost(c, z) < 0 for v, c in g["ends"].items()):
            return False, None
    return True, new


def rationalise(zf, den):
    return {x: Fraction(v).limit_denominator(den) for x, v in zf.items()}


def size(g):
    return {"first": len(g["first"]), "edges": len(g["edges"]), "ends": len(g["ends"]),
            "vertices": len({k[0] for k in g["edges"]} | {v[0] for v in g["edges"].values()})}


def run(sector, conv, max_stages):
    graphs = build_graphs(sector)
    tight = {k: g for k, g in graphs.items() if k[0] == "descent"}
    log = []
    for stage in range(max_stages):
        if conv == "A":
            bounds = {0: graphs[("nonnegative", 0, None)], 1: graphs[("nonnegative", 1, None)]}
        else:
            bounds = {}
            for q in (0, 1):
                t0 = tight[("descent", q, 0)] if tight[("descent", q, 0)]["ends"] else None
                t1 = tight[("descent", q, 1)] if tight[("descent", q, 1)]["ends"] else None
                if t0 or t1:
                    bounds[q] = product_bound(graphs[("nonnegative", q, None)], t0, t1)
        nstrict, zf, nrows = stage_lp(tight, bounds)
        entry = {"stage": stage, "rows": nrows,
                 "bound_graph_sizes": {q: size(g) for q, g in bounds.items()},
                 "tight_sizes": {f"{k[1]}{k[2]}": size(g) for k, g in tight.items()},
                 "lp_strict_rows": nstrict}
        if nstrict == 0:
            entry["stall"] = True
            entry["stall_certificate"] = stall_certificate(tight, bounds)
            log.append(entry)
            break
        ok, new = False, None
        for den in (1, 2, 4, 8, 12, 16, 24, 60, 120, 720, 5040, 10**6):
            z = rationalise(zf, den)
            ok, new = exact_stage(tight, bounds, z)
            if ok:
                break
        entry["exact_component_ok"] = ok
        if not ok:
            log.append(entry)
            break
        entry["component"] = {x: str(v) for x, v in z.items() if v}
        removed = sum(len(tight[k]["edges"]) + len(tight[k]["ends"]) - len(new[k]["edges"]) - len(new[k]["ends"])
                      for k in tight)
        entry["rows_removed_exact"] = removed
        log.append(entry)
        tight = new
        if removed == 0:
            entry["note"] = "LP-strict rows did not survive rationalisation as strict"
            break
    final = {f"{k[1]}{k[2]}": size(g) for k, g in tight.items()}
    target_left = any(tight[("descent", q, q)]["ends"] for q in (0, 1))
    final_ends = {f"{k[1]}{k[2]}": sorted(map(list, g["ends"])) for k, g in tight.items()}
    initial_ends = {f"{k[1]}{k[2]}": sorted(map(list, g["ends"])) for k, g in graphs.items()
                    if k[0] == "descent"}
    return {"sector": sector, "conv": conv, "stages": log, "final_tight": final,
            "initial_ends": initial_ends, "final_ends": final_ends,
            "target_transitions_remain": target_left}, tight


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sectors", type=int, nargs="+", default=[0, 1])
    ap.add_argument("--convs", nargs="+", default=["A", "B"])
    ap.add_argument("--max-stages", type=int, default=30)
    ap.add_argument("--out", default=str(HERE / "m2-lex-reduction.json"))
    args = ap.parse_args()
    results = []
    for sector in args.sectors:
        for conv in args.convs:
            t0 = time.time()
            r, _ = run(sector, conv, args.max_stages)
            r["seconds"] = round(time.time() - t0, 1)
            print(json.dumps({k: v for k, v in r.items() if k not in ("stages", "initial_ends")}),
                  [(s["stage"], s["lp_strict_rows"], s.get("rows_removed_exact"), s.get("exact_component_ok"),
                    {k: v for k, v in (s.get("stall_certificate") or {}).items() if k != "y"})
                   for s in r["stages"]], flush=True)
            results.append(r)
    Path(args.out).write_text(json.dumps(results, default=str))


if __name__ == "__main__":
    main()
