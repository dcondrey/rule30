from __future__ import annotations

import hashlib
import json
from collections import deque
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, vstack

from colored_image_rank import colored_graph
from colored_graph_refinement import add_graph
from coupled_birth_rank import cones, exact_feasible, full_control
from coupled_image_rank import image_domain, necessary_model
from coupled_universal_rank import exact_certificate, recover_dual
from first_image_rank import graph, closure, advance, validate
from second_image_rank import reverse_machine
from signed_coupled_rank import lower_graph
from left_rank import PREFIXES, generator_action
from signed_refinement import save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def lower_image(f, d, b, M):
    base = lower_graph(d)
    mask = closure(M, 1 << M["initial"])
    for a in PREFIXES[f]:
        mask = advance(M, mask, a)
    start = base["starts"][f] + (mask,)
    reached, todo, edges, reverse = {start}, deque([start]), {}, {}
    while todo:
        source = todo.popleft()
        outgoing = []
        for t, a in base["edges"][source[:3]]:
            target_mask = advance(M, source[3], a)
            if t not in base["live"] or not target_mask:
                continue
            target = t + (target_mask,)
            outgoing.append((target, a))
            reverse.setdefault(target, []).append(source)
            if target not in reached:
                reached.add(target)
                todo.append(target)
        edges[source] = outgoing
    terminals = {s for s in reached if s[:3] in base["terminals"] and s[2] == b and s[3] >> M["terminal"] & 1}
    live, todo = set(terminals), deque(terminals)
    while todo:
        for s in reverse.get(todo.popleft(), ()):
            if s not in live:
                live.add(s)
                todo.append(s)
    assert start in live
    return {"start": start, "edges": edges, "live": live, "terminals": terminals}


def main():
    original = json.loads((HERE / "second_image_ipm_probe.json").read_text())["state"]
    b = original["color"]
    cone_rows = cones()
    stable, pred, edges = image_domain(cone_rows)
    M = reverse_machine()
    graphs = {case: colored_graph(graph(*case, M), b) for case in product(range(2), repeat=3)}
    lowers = {(f, d): lower_image(f, d, b, M) for f, d in product(range(2), repeat=2)}
    model = necessary_model(original["basis"], stable, pred, edges)
    keep = [i for i, label in enumerate(model.labels) if label[0] != "nonnegative"]
    model.rows, model.rhs, model.labels = [[items[i] for i in keep] for items in (model.rows, model.rhs, model.labels)]
    for f, s, p in original["complete_cases"]:
        add_graph(model, graphs[f, s & 1, p & 1], f, s, p)
    for s in sorted(stable):
        for f in sorted(pred[s]):
            g = lowers[f, s & 1]
            h = lambda state: ("lower_image", s, f, tuple(state))
            for state in sorted(g["live"]):
                model.var(h(state))
            for state in sorted(g["live"]):
                for target, a in g["edges"][state]:
                    if target in g["live"]:
                        model.row([(h(target), 1), (h(state), -1), (("weight", s, state[0], a), -1)],
                                  0, ("image_lower_edge", s, f, state, a, target))
    data = {"color": b, "basis": original["basis"], "live_cycles": [], "complete_cases": original["complete_cases"],
            "right_cones": cone_rows, "stable_controls": sorted(stable),
            "predecessor_heads": [[s, sorted(pred[s])] for s in sorted(stable)],
            "variables": len(model.variables), "inequalities": len(model.rows), "model_sha256": model.digest(),
            "lower_graph_counts": [[list(case), len(g["live"]),
                                    sum(t in g["live"] for s in g["live"] for t, a in g["edges"][s]),
                                    len(g["terminals"])] for case, g in lowers.items()],
            "all_onset_exclusion_proved": False, "representatives_closed": [], "prefix_edges_are_one_orbit": False,
            "all_word_rank_proved": False, "status": "unresolved"}
    print(json.dumps({k: data[k] for k in ("variables", "inequalities", "lower_graph_counts")}), flush=True)
    A, rhs = model.sparse(), np.array(model.rhs, dtype=float)
    options = {"primal_feasibility_tolerance": 1e-9, "dual_feasibility_tolerance": 1e-9,
               "ipm_optimality_tolerance": 1e-10}
    primal = linprog(np.zeros(len(model.variables)), A_ub=A, b_ub=rhs,
                     bounds=[(None, None)] * len(model.variables), method="highs-ipm", options=options)
    data.update(solver_status=primal.status, solver_message=primal.message)
    if primal.success:
        data["floating_values"] = [repr(float(x)) for x in primal.x]
        values = [Fraction(float(x)).limit_denominator(10 ** 8) for x in primal.x]
        try:
            exact_feasible(model, values)
        except AssertionError:
            data["status"] = "rational_rounding_failed"
        else:
            data.update(status="exact_finite_feasible", primal_values=[[key, str(x)] for key, x in zip(model.variables, values)])
            certs, counter = [], None
            for (s, p), r in sorted(edges.items()):
                for f in sorted(pred[s]):
                    cert, word = validate(model, values, graphs[f, s & 1, p & 1], f, s, p, r)
                    if word is not None:
                        counter = cert
                        break
                    certs.append(cert)
                if counter is not None:
                    break
            data.update(descent_certificates=certs, counterexample=counter,
                        complete_coupled_control=None if counter is None else full_control(counter, counter["s"], counter["r"]),
                        producer_all_word_descent=counter is None)
    elif primal.status == 2:
        eq = vstack([A.transpose(), csr_matrix(rhs.reshape(1, -1))], format="csr")
        target = np.zeros(len(model.variables) + 1)
        target[-1] = -1
        dual = linprog(np.ones(len(model.rows)), A_eq=eq, b_eq=target, bounds=(0, None), method="highs-ipm", options=options)
        data.update(dual_status=dual.status, dual_message=dual.message)
        assert dual.success
        selected = [i for i, x in enumerate(dual.x) if x > 1e-10]
        support = [(i, Fraction(float(dual.x[i])).limit_denominator(10 ** 8)) for i in selected]
        try:
            bound = exact_certificate(model, support)
        except AssertionError:
            support = recover_dual(model, selected, [dual.x[i] for i in selected])
            bound = exact_certificate(model, support)
        data.update(status="exact_infeasible", bound=str(bound),
                    witness=[{"row": i, "weight": str(x), "label": model.labels[i]} for i, x in support])
    sources = (Path(__file__), HERE / "second_image_rank.py", HERE / "second_origin_image.py", HERE / "colored_image_rank.py",
               HERE / "colored_graph_refinement.py", HERE / "first_image_rank.py", HERE / "signed_coupled_rank.py",
               HERE / "coupled_image_rank.py", HERE / "coupled_birth_rank.py", HERE / "left_rank.py", HERE / "PREREGISTRATION.md")
    data["source_sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    save(HERE / "signed_second_image.json", data)
    print(json.dumps({"status": data["status"], "counter": data.get("counterexample"), "bound": data.get("bound")}), flush=True)


if __name__ == "__main__":
    main()
