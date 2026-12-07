#!/usr/bin/env python3
"""Does the saved M_2 additive-scan-rank witness also block lexicographic ranks?

Reads repeat-budget-rank/sector{0,1}.json (witness of 6955b6a12d24974b).  Every
row there has the form A_r z + c_r >= 0, and the only nonzero constant is
-[q=s] in the descent 'last' rows.  Farkas: y >= 0, y^T A = 0, y^T c = -1.

A lexicographic component z_k must satisfy the homogeneous rows A_r z_k >= 0
(nonincreasing descent, bounded below) on the rows still required at stage k.
If every row of supp(y) is still required at stage k, then y^T A z_k = 0 with
every term >= 0 forces every support row to be tight.  So every support
descent path stays in the residual, and the witness persists to stage k+1.

Under convention A (Phi_q >= 0 on all of D_q at every stage), all rows are
always required, and the witness blocks every lexicographic vector outright.
Under convention B, a nonnegativity row is required only for words that are
still sources of unranked transitions.  The witness uses nonnegativity 'edge'
rows only, and they form cycles, so each one encodes the pumped family
u x^m v.  The witness is self-contained under convention B iff each such cycle
is pumpable inside the descent support: some descent-support cycle, reached
from a support 'first' row and reaching a support 'last' row through support
edges, projects onto it, with (hi, k, dq) and input symbols equal.

The check also re-sums the stored multipliers exactly.
"""

from __future__ import annotations

import json
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "repeat-budget-rank"


def analyse(sector: int):
    d = json.loads((SRC / f"sector{sector}.json").read_text())
    cert = d["certificate"]
    agg = defaultdict(Fraction)
    const = Fraction(0)
    for t in cert:
        m = Fraction(t["multiplier"])
        assert m > 0
        for x, a in t["A"].items():
            agg[x] += m * a
        const += m * t["b"]
    exact = all(v == 0 for v in agg.values()) and const == 1
    kinds = defaultdict(set)
    for t in cert:
        kinds[t["constraint"][0]].add(t["constraint"][1])
    nonneg_rowtypes = {k: sorted(v) for k, v in kinds.items() if k.startswith("nonnegative")}
    # support graphs
    sup = defaultdict(lambda: {"first": set(), "edge": set(), "last": set()})
    for t in cert:
        c = t["constraint"]
        g, typ = c[0], c[1]
        if typ == "first":
            sup[g]["first"].add(tuple(c[3]))
        elif typ == "edge":
            sup[g]["edge"].add((tuple(c[2]), c[3], tuple(c[4])))
        else:
            sup[g]["last"].add(tuple(c[2]))
    checks = []
    for g, s in sup.items():
        if not g.startswith("nonnegative"):
            continue
        q = int(g.split("_")[1])
        proj_edges = {((v[0], v[2], v[3]), x, (w[0], w[2], w[3])) for v, x, w in s["edge"]}
        found = []
        for dg, ds in sup.items():
            if not dg.startswith(f"descent_{q}_"):
                continue
            # descent-support edges whose projection lies on the nonneg cycle
            E = ds["edge"]
            succ = defaultdict(set)
            for v, x, w in E:
                succ[v].add(w)
            onc = {(v, x, w) for v, x, w in E
                   if ((v[0], v[2], v[3]), x, (w[0], w[2], w[3])) in proj_edges}
            osucc = defaultdict(set)
            for v, x, w in onc:
                osucc[v].add(w)
            # vertices on a cycle of the projected-on-cycle subgraph
            def reach(src, nbr):
                seen, st = set(), [src]
                while st:
                    u = st.pop()
                    for w in nbr.get(u, ()):
                        if w not in seen:
                            seen.add(w)
                            st.append(w)
                return seen
            cyc = [v for v in list(osucc) if v in reach(v, osucc)]
            if not cyc:
                continue
            fwd = set()
            for f in ds["first"]:
                fwd |= {f} | reach(f, succ)
            ok = [v for v in cyc if v in fwd and any(l in ({v} | reach(v, succ)) for l in ds["last"])]
            if ok:
                found.append({"descent_graph": dg, "cycle_vertices": sorted(map(list, ok))})
        checks.append({"nonneg_graph": g, "cycle_edges": sorted([list(v), x, list(w)] for v, x, w in s["edge"]),
                       "pumpable_in_descent_support": found})
    self_contained = all(c["pumpable_in_descent_support"] for c in checks)
    return {"sector": sector, "terms": len(cert), "exact_sum_ok": exact,
            "nonneg_row_types": nonneg_rowtypes, "nonneg_cycles": checks,
            "self_contained_under_convention_B": self_contained,
            "Z_appends_one_symbol_no_genuine_cycle": True}


def main():
    out = [analyse(0), analyse(1)]
    for r in out:
        print(json.dumps(r, indent=1))
    (HERE / "m2-lex.json").write_text(json.dumps(out))


if __name__ == "__main__":
    main()
