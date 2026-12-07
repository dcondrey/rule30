from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, vstack

from coupled_birth_rank import CONTROLS, Model, action_graph, cones, features, full_control, basis, universal
from left_rank import PREFIXES, generator_action

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def unique_cones(cone_rows):
    edges = {}
    for c in cone_rows:
        edges.setdefault((c["s"], c["p"]), c["r"])
    return edges


def make_model(cone_rows):
    model = Model()
    for s in CONTROLS:
        model.var(("offset", s))
        for q, a in product(range(16), range(3)):
            model.var(("weight", s, q, a))
    graphs = {case: action_graph(*case) for case in product(range(2), repeat=2)}
    for (s, p), r in sorted(unique_cones(cone_rows).items()):
        d, e = s & 1, p & 1
        g = graphs[d, e]
        h = lambda state: ("potential", s, p, state)
        terms = [(("offset", p), 1), (("offset", s), -1), (h(g["start"]), -1)]
        q = 15*e
        for a in PREFIXES[d]:
            terms.append((("weight", p, q, a), 1))
            q, _ = generator_action(a, q, 4)
        model.row(terms, 0, ("initial", s, p, r))
        for state in sorted(g["live"]):
            for target, a, b in g["edges"][state]:
                if target in g["live"]:
                    model.row([(h(state), 1), (h(target), -1),
                               (("weight", p, state[1], b), 1),
                               (("weight", s, state[0], a), -1)],
                              0, ("edge", s, p, r, state, a, target, b))
        for state in sorted(g["terminals"]):
            model.row([(h(state), 1), (("weight", p, 0, 0), -2)],
                      -int(d == 0 and e == 1), ("terminal", s, p, r, state))
    for s in CONTROLS:
        for q, a in product(range(16), range(3)):
            model.row([(("weight", s, q, a), -1)], 0, ("nonnegative", s, q, a))
    return model, graphs


def exact_certificate(model, support):
    total, bound = {}, Fraction(0)
    for i, weight in support:
        assert weight > 0
        for j, c in model.rows[i].items():
            total[j] = total.get(j, Fraction(0))+weight*c
        bound += weight*model.rhs[i]
    assert all(v == 0 for v in total.values()) and bound < 0
    return bound


def recover_dual(model, selected, floats):
    equations = {}
    for k, i in enumerate(selected):
        for j, c in model.rows[i].items():
            equations.setdefault(j, {})[k] = Fraction(c)
    rows = [(dict(row), Fraction(0)) for row in equations.values()]
    rows.append(({k: Fraction(model.rhs[i]) for k, i in enumerate(selected) if model.rhs[i]}, Fraction(-1)))
    pivots = {}
    for row, b in sorted(rows, key=lambda item: len(item[0])):
        while row:
            pivot = min(row)
            factor = row[pivot]
            if pivot not in pivots:
                pivots[pivot] = ({j: x/factor for j, x in row.items()}, b/factor)
                break
            previous, rhs = pivots[pivot]
            for j, x in previous.items():
                following = row.get(j, Fraction(0))-factor*x
                if following:
                    row[j] = following
                else:
                    row.pop(j, None)
            b -= factor*rhs
        if not row:
            assert b == 0
    values = [Fraction(float(x)).limit_denominator(10**6) for x in floats]
    for pivot in sorted(pivots, reverse=True):
        row, b = pivots[pivot]
        values[pivot] = b-sum(x*values[j] for j, x in row.items() if j != pivot)
    support = [(i, x) for i, x in zip(selected, values)]
    exact_certificate(model, support)
    return support


def main():
    cone_rows = cones()
    model, graphs = make_model(cone_rows)
    print(json.dumps({"variables": len(model.variables), "inequalities": len(model.rows),
                      "right_prefix_edges": len(unique_cones(cone_rows))}), flush=True)
    digest = model.digest()
    A = model.sparse()
    b = np.asarray(model.rhs, dtype=float)
    objective = np.array([float(key[0] == "weight") for key in model.variables])
    primal = linprog(objective, A_ub=A, b_ub=b, bounds=[(None, None)]*len(model.variables),
                     method="highs", options={"dual_feasibility_tolerance": 1e-9,
                                               "primal_feasibility_tolerance": 1e-9})
    print(json.dumps({"primal_status": primal.status, "message": primal.message}), flush=True)
    data = {"variables": len(model.variables), "inequalities": len(model.rows), "model_sha256": digest,
            "right_cones": cone_rows, "graph_counts": [[list(case), len(g["live"]),
                 sum(t in g["live"] for s in g["live"] for t,a,b in g["edges"][s]),len(g["terminals"])]
                for case,g in graphs.items()],
            "rank_formula": "psi_s+sum_i W_(s,q_i,a_i), W>=0; drop at least one per birth",
            "all_onset_exclusion_proved": False, "representatives_closed": [],
            "selected_cones_are_one_orbit": False, "independent_verification_required": True}
    if primal.success:
        values = [str(Fraction(float(x)).limit_denominator(10**6)) for x in primal.x[:4704]]
        proof, counter = universal(model, {"values": values}, cone_rows)
        data.update(status="producer_universal_feasible" if counter is None else "rounded_primal_unverified",
                    rank_values=values, universal_validation=proof)
    else:
        assert primal.status == 2, "optimizer returned no mathematical resolution"
        eq = vstack([A.transpose(), csr_matrix(b.reshape(1, -1))], format="csr")
        target = np.zeros(len(model.variables)+1)
        target[-1] = -1
        dual = linprog(np.ones(len(model.rows)), A_eq=eq, b_eq=target,
                       bounds=(0, None), method="highs")
        print(json.dumps({"dual_status": dual.status, "message": dual.message}), flush=True)
        assert dual.success
        selected = [i for i, x in enumerate(dual.x) if abs(x) > 1e-8]
        support = [(i, Fraction(float(dual.x[i])).limit_denominator(10**6)) for i in selected]
        try:
            bound = exact_certificate(model, support)
        except AssertionError:
            support = recover_dual(model, selected, [dual.x[i] for i in selected])
            bound = exact_certificate(model, support)
        data.update(status="exact_infeasible", bound=str(bound),
                    witness=[{"row": i, "weight": str(x), "label": model.labels[i]} for i, x in support])
        pairs = {(item["label"][1], item["label"][2], item["label"][3])
                 for item in data["witness"] if item["label"][0] != "nonnegative"}
        seeds = {}
        for case in basis():
            seeds.setdefault(tuple(case["branches"]), case)
        data["complete_coupled_controls"] = [full_control(seeds[s & 1, p & 1], s, r) for s, p, r in sorted(pairs)]
    sources = [Path(__file__), HERE / "coupled_birth_rank.py", HERE / "left_rank.py", HERE / "left_guard.py",
               HERE / "origin_defects.py", HERE / "PREREGISTRATION.md",
               ROOT / "experiments/rule30/tp3-action-rank/action_rank.py",
               ROOT / "experiments/rule30/period3_011_zero_tail_dual.py"]
    data["source_sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    (HERE / "coupled_universal_rank.json").write_text(json.dumps(data, indent=2)+"\n")
    print(json.dumps({key: data.get(key) for key in ("status", "variables", "inequalities", "bound")}), flush=True)


if __name__ == "__main__":
    main()
