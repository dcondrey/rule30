"""Synthesize phase-aware repeat ranks on exact forward-image languages.

The default checks M_2 separately in both invariant sectors. No upper bound
on the initial rank is imposed. Z3 and SciPy are needed only for synthesis;
verify.py checks the resulting Farkas certificates using the standard library
and the frozen image-language implementation.

Every graph is trimmed to reachable, accepting-coreachable states before
shortest-path inequalities are introduced. Their feasibility is equivalent
to the requested inequalities for every word in the regular domain.
"""

import argparse
import json
import sys
import time
from collections import defaultdict, deque
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

import numpy as np
import z3
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, vstack

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ENGINE = HERE.parent / "image-dfa" / "image_dfa.py"
sys.path.insert(0, str(ENGINE.parent))
from image_dfa import image, legal_states, trans_step


def source_hashes():
    return {
        "../image-dfa/image_dfa.py": sha256(ENGINE.read_bytes()).hexdigest(),
        "synthesize.py": sha256((HERE / "synthesize.py").read_bytes()).hexdigest(),
        "verify.py": sha256((HERE / "verify.py").read_bytes()).hexdigest(),
    }


def synthesize(image_depth, sector, output_dir, timeout_ms, image_cap):
    IMAGE_DEPTH = image_depth
    SECTOR = sector
    FIRST_SYMS = (2 + sector,)
    DOMAIN = legal_states()
    for _ in range(IMAGE_DEPTH):
        DOMAIN = image(DOMAIN, cap=image_cap)
    START = time.monotonic()
    rows = []
    labels = []
    stats = []

    def plus(*xs):
        d = defaultdict(int)
        c = 0
        for row, co in xs:
            c += co
            for x, a in row.items():
                d[x] += a
        return {x: a for x, a in d.items() if a}, c

    def var(x, k=1):
        return ({x: k}, 0)

    def wc(q, h, x, k=1):
        return var(f"w_{q}_{h}_{x}", k)

    def tc(q, h, k=1):
        return var(f"tau_{q}_{h}", k)

    def cc(q, k=1):
        return var(f"C_{q}", k)

    def constant(n):
        return ({}, n)

    def add(label, expr):
        labels.append(label)
        rows.append(expr)

    def kstep(k, x, q):
        return 2 if k == 1 and x == 3 - q else (1 if x == 3 * q else 0)

    def graph(kind, q=None, s=None):
        tag = f"{kind}_{q}_{s}"

        def advance(v, x):
            hi, ho, k, dq = v
            y, hin = trans_step(hi, x)
            hon = trans_step(ho, y)[1] if kind != "nonnegative" else 0
            kn = kstep(k, x, q)
            vn = hin, hon, kn, DOMAIN.delta[dq][x]
            if kind == "nonnegative":
                cost = wc(q, hi, x)
            else:
                cost = plus(wc(q, hi, x), wc(s, ho, y, -1))
            return vn, cost

        def ending(v):
            hi, ho, k, dq = v
            if not DOMAIN.acc[dq]:
                return None
            if kind == "nonnegative":
                return plus(cc(q), tc(q, hi)) if k == 2 else None
            if (hi >> 1) != 3 * s or k != 2:
                return None
            app = 3 - s
            hf = trans_step(ho, app)[1]
            return plus(
                cc(q),
                cc(s, -1),
                tc(q, hi),
                wc(s, ho, app, -1),
                tc(s, hf, -1),
                constant(-int(q == s)),
            )

        first = [(x, *advance((0, 0, 0, DOMAIN.start), x)) for x in FIRST_SYMS]
        seen = {v for x, v, c in first}
        order = sorted(seen)
        queue = deque(order)
        edges = []
        ends = {}
        while queue:
            v = queue.popleft()
            last = ending(v)
            if last is not None:
                ends[v] = last
            for x in range(4):
                vn, c = advance(v, x)
                edges.append((v, x, vn, c))
                if vn not in seen:
                    seen.add(vn)
                    order.append(vn)
                    queue.append(vn)
        back = defaultdict(list)
        for v, x, vn, c in edges:
            back[vn].append(v)
        live = set(ends)
        queue = deque(live)
        while queue:
            v = queue.popleft()
            for u in back[v]:
                if u not in live:
                    live.add(u)
                    queue.append(u)
        ids = {v: i for i, v in enumerate(sorted(live))}

        def p(v, k=1):
            return var(f"p_{tag}_{ids[v]}", k)

        for x, v, c in first:
            if v in live:
                add([tag, "first", x, list(v)], plus(c, p(v, -1)))
        nedge = 0
        for v, x, vn, c in edges:
            if v in live and vn in live:
                nedge += 1
                add([tag, "edge", list(v), x, list(vn)], plus(c, p(v), p(vn, -1)))
        for v, c in ends.items():
            add([tag, "last", list(v)], plus(p(v), c))
        stats.append(
            {
                "kind": kind,
                "preceding_phase": q,
                "emitted_phase": s,
                "reachable": len(seen),
                "coreachable": len(live),
                "edges": nedge,
                "accepting": len(ends),
            }
        )

    for q in (0, 1):
        graph("nonnegative", q=q)
    for q in (0, 1):
        for s in (0, 1):
            graph("descent", q=q, s=s)
    variables = sorted({x for d, c in rows for x in d})
    idx = {x: i for i, x in enumerate(variables)}
    ri = []
    ci = []
    av = []
    b = []
    for i, (d, c) in enumerate(rows):
        for x, a in d.items():
            ri.append(i)
            ci.append(idx[x])
            av.append(a)
        b.append(-c)
    A = csr_matrix((av, (ri, ci)), shape=(len(rows), len(variables)), dtype=float)
    b = np.array(b, dtype=float)
    solver = z3.Solver()
    solver.set(timeout=timeout_ms)
    zz = {x: z3.Real(x) for x in variables}
    for d, c in rows:
        solver.add(sum(a * zz[x] for x, a in d.items()) + c >= 0)
    verdict = str(solver.check())
    print(
        "PRIMAL",
        verdict,
        "depth",
        IMAGE_DEPTH,
        "sector",
        SECTOR,
        "constraints",
        len(rows),
        "variables",
        len(variables),
        "seconds",
        time.monotonic() - START,
        flush=True,
    )
    out = {
        "sector": SECTOR,
        "image_depth": IMAGE_DEPTH,
        "domain_dfa_states": len(DOMAIN),
        "with_initial_cap": False,
        "template": "Phi_q(w)=C_q+sum_i omega(q,h_i,x_i)+tau(q,h_final); eight Rule 30 scan memory states",
        "domain": f"M_{IMAGE_DEPTH}=Z^{IMAGE_DEPTH}(all legal frontiers), intersect birth suffix (3q,3-q) and sector {SECTOR}",
        "requirements": [
            "Phi_q(w) >= 0 on D_q",
            "Phi_q(w) - Phi_s(Zw) >= [q=s] on surviving D_q with emitted scalar s",
        ],
        "graphs": stats,
        "constraints": len(rows),
        "variables": len(variables),
        "z3_verdict": verdict,
        "z3_version": z3.get_version_string(),
    }
    if verdict == "unsat":
        dual = linprog(
            np.ones(len(rows)),
            A_eq=vstack([A.T, csr_matrix(b.reshape(1, -1))]),
            b_eq=np.r_[np.zeros(len(variables)), 1.0],
            bounds=(0, None),
            method="highs",
        )
        out["farkas_lp_success"] = dual.success
        if dual.success:
            lam = [Fraction(float(x)).limit_denominator(1000000) for x in dual.x]
            test = defaultdict(Fraction)
            br = Fraction()
            for zzl, (dd, ccc) in zip(lam, rows):
                for xx, aa in dd.items():
                    test[xx] += zzl * aa
                br -= zzl * ccc
            rational_ok = (
                all(zzl >= 0 for zzl in lam)
                and all(z == 0 for z in test.values())
                and br == 1
            )
            if not rational_ok:
                support = [i for i, x in enumerate(dual.x) if x > 1e-8]
                certsolver = z3.Solver()
                certsolver.set(timeout=timeout_ms)
                lv = {i: z3.Real(f"lambda_{i}") for i in support}
                for x in lv.values():
                    certsolver.add(x >= 0)
                col = defaultdict(list)
                for i in support:
                    for x, a in rows[i][0].items():
                        col[x].append(a * lv[i])
                for terms in col.values():
                    certsolver.add(sum(terms) == 0)
                certsolver.add(sum(-rows[i][1] * lv[i] for i in support) == 1)
                exactverdict = str(certsolver.check())
                assert exactverdict == "sat", exactverdict
                cm = certsolver.model()
                lam = [Fraction(0) for _ in rows]
                for i in support:
                    z = cm.eval(lv[i], model_completion=True)
                    lam[i] = Fraction(z.numerator_as_long(), z.denominator_as_long())
            assert all(x >= 0 for x in lam)
            cancellation = defaultdict(Fraction)
            rhs = Fraction()
            for z, (d, c) in zip(lam, rows):
                for x, a in d.items():
                    cancellation[x] += z * a
                rhs -= z * c
            assert all(z == 0 for z in cancellation.values()) and rhs == 1, (
                rhs,
                {k: v for k, v in cancellation.items() if v},
            )
            out["farkas_terms"] = sum(x != 0 for x in lam)
            out["certificate"] = [
                {
                    "constraint": labels[i],
                    "multiplier": str(z),
                    "A": rows[i][0],
                    "b": -rows[i][1],
                }
                for i, z in enumerate(lam)
                if z
            ]
            out["exact_certificate_check"] = (
                "nonnegative rational multipliers cancel all variables and yield 0 >= 1"
            )
    elif verdict == "sat":
        model = solver.model()
        vals = {
            x: Fraction(str(model.eval(zz[x], model_completion=True)))
            for x in variables
        }
        assert all(
            sum(Fraction(a) * vals[x] for x, a in d.items()) + c >= 0 for d, c in rows
        )
        out["exact_primal_check"] = (
            "all finite inequalities pass exact rational arithmetic"
        )
        out["weights"] = {x: str(v) for x, v in vals.items() if not x.startswith("p_")}
        out["potentials"] = {x: str(v) for x, v in vals.items() if x.startswith("p_")}
    else:
        out["reason_unknown"] = solver.reason_unknown()
    out["seconds"] = time.monotonic() - START
    out["source_sha256"] = source_hashes()
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / f"sector{sector}.json").write_text(json.dumps(out, indent=2) + "\n")
    print(
        json.dumps(
            {
                k: v
                for k, v in out.items()
                if k not in ["certificate", "weights", "potentials"]
            },
            indent=2,
        )
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image-depth", type=int, default=2)
    parser.add_argument("--sector", type=int, choices=(0, 1))
    parser.add_argument("--output-dir", type=Path, default=HERE)
    parser.add_argument("--timeout-ms", type=int, default=30000)
    parser.add_argument("--image-cap", type=int, default=100000)
    args = parser.parse_args()
    if args.image_depth < 1:
        parser.error("--image-depth must be positive")
    sectors = (0, 1) if args.sector is None else (args.sector,)
    for sector in sectors:
        synthesize(
            args.image_depth, sector, args.output_dir, args.timeout_ms, args.image_cap
        )


if __name__ == "__main__":
    main()
