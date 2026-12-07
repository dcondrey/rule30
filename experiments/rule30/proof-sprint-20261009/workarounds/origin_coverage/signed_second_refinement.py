from __future__ import annotations

import hashlib
import json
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
from first_image_rank import graph, validate
from second_image_rank import reverse_machine
from signed_second_image import lower_image
from signed_refinement import save
from potential_face import recover as recover_face

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def build(words, cases, stable, pred, edges, graphs, lowers):
    model = necessary_model(words, stable, pred, edges)
    keep = [i for i, label in enumerate(model.labels) if label[0] != "nonnegative"]
    model.rows, model.rhs, model.labels = [[items[i] for i in keep] for items in (model.rows, model.rhs, model.labels)]
    for f, s, p in cases:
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
    return model


def solve(model, iteration):
    exact_path = HERE / "signed_second_z3_probe.json"
    if exact_path.exists():
        saved = json.loads(exact_path.read_text())
        if saved["model_sha256"] == model.digest():
            if saved["status"] == "exact_finite_feasible":
                values = list(map(Fraction, saved["values"]))
                exact_feasible(model, values)
                return {"status": "exact_finite_feasible", "values": values}
            if saved["status"] == "exact_infeasible":
                support = [(x["row"], Fraction(x["weight"])) for x in saved["witness"]]
                assert all(json.loads(json.dumps(model.labels[x["row"]])) == x["label"] for x in saved["witness"])
                assert str(exact_certificate(model, support)) == saved["bound"]
                return {k: saved[k] for k in ("status", "bound", "witness")}
    final_path = HERE / "signed_second_refinement.json"
    if final_path.exists():
        cached = json.loads(final_path.read_text())
        if cached.get("status") == "exact_infeasible" and cached.get("model_sha256") == model.digest():
            support = [(x["row"], Fraction(x["weight"])) for x in cached["witness"]]
            assert all(json.loads(json.dumps(model.labels[x["row"]])) == x["label"] for x in cached["witness"])
            assert str(exact_certificate(model, support)) == cached["bound"]
            return {k: cached[k] for k in ("status", "bound", "witness")}
    numeric_path = HERE / f"signed_second_numeric_{iteration}.json"
    recovered_path = HERE / f"signed_second_face_{iteration}.json"
    if recovered_path.exists():
        saved = json.loads(recovered_path.read_text())
        if saved["model_sha256"] == model.digest():
            values = list(map(Fraction, saved["values"]))
            exact_feasible(model, values)
            return {"status": "exact_finite_feasible", "values": values}
    if numeric_path.exists():
        saved = json.loads(numeric_path.read_text())
        if saved["model_sha256"] == model.digest() and saved.get("status") == "rational_rounding_failed":
            values, details = recover_face(model, [float(x) for x in saved["floating_values"]])
            save(recovered_path, {"model_sha256": model.digest(), "values": [str(x) for x in values], "details": details,
                                  "recovery_source_sha256": hashlib.sha256((HERE / "potential_face.py").read_bytes()).hexdigest()})
            return {"status": "exact_finite_feasible", "values": values}
    A, rhs = model.sparse(), np.array(model.rhs, dtype=float)
    options = {"primal_feasibility_tolerance": 1e-9, "dual_feasibility_tolerance": 1e-9,
               "ipm_optimality_tolerance": 1e-10}
    primal = linprog(np.zeros(len(model.variables)), A_ub=A, b_ub=rhs,
                     bounds=[(None, None)] * len(model.variables), method="highs-ipm", options=options)
    data = {"model_sha256": model.digest(), "solver_status": primal.status, "solver_message": primal.message,
            "status": "unresolved"}
    if primal.success:
        data["floating_values"] = [repr(float(x)) for x in primal.x]
        values = [Fraction(float(x)).limit_denominator(10 ** 8) for x in primal.x]
        try:
            exact_feasible(model, values)
        except AssertionError:
            data["status"] = "rational_rounding_failed"
            save(numeric_path, data)
            values, details = recover_face(model, list(primal.x))
            save(recovered_path, {"model_sha256": model.digest(), "values": [str(x) for x in values], "details": details,
                                  "recovery_source_sha256": hashlib.sha256((HERE / "potential_face.py").read_bytes()).hexdigest()})
            data.update(status="exact_finite_feasible", values=values)
        else:
            data.update(status="exact_finite_feasible", values=values)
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
    save(HERE / f"signed_second_numeric_{iteration}.json", {k: v for k, v in data.items() if k != "values"})
    return data


def main():
    cone_rows = cones()
    stable, pred, edges = image_domain(cone_rows)
    M = reverse_machine()
    graphs = {case: colored_graph(graph(*case, M), 1) for case in product(range(2), repeat=3)}
    lowers = {(f, d): lower_image(f, d, 1, M) for f, d in product(range(2), repeat=2)}
    state_path = HERE / "signed_second_refinement_state.json"
    if state_path.exists():
        state = json.loads(state_path.read_text())
        words, cases, history = [state[k] for k in ("basis", "complete_cases", "refinements")]
    else:
        probe = json.loads((HERE / "signed_second_image.json").read_text())
        words, cases = probe["basis"], probe["complete_cases"]
        counter = probe["counterexample"]
        rank_values = [v for key, v in probe["primal_values"] if key[0] in ("offset", "weight")]
        history = [{**counter, "candidate_rank_values": rank_values,
                    "complete_coupled_control": probe["complete_coupled_control"]}]
        cases.append([counter[k] for k in ("f", "s", "p")])
    while True:
        model = build(words, cases, stable, pred, edges, graphs, lowers)
        save(state_path, {"color": 1, "basis": words, "live_cycles": [], "complete_cases": cases,
                          "refinements": history, "model_sha256": model.digest()})
        print(json.dumps({"refinement": len(history), "complete_cases": len(cases),
                          "variables": len(model.variables), "inequalities": len(model.rows)}), flush=True)
        answer = solve(model, len(history))
        if answer["status"] != "exact_finite_feasible":
            break
        certs, counter = [], None
        for (s, p), r in sorted(edges.items()):
            for f in sorted(pred[s]):
                cert, word = validate(model, answer["values"], graphs[f, s & 1, p & 1], f, s, p, r)
                if word is not None:
                    counter = cert
                    break
                certs.append(cert)
            if counter is not None:
                break
        if counter is None:
            break
        case = [counter[k] for k in ("f", "s", "p")]
        assert case not in cases
        history.append({**counter, "candidate_rank_values": [str(x) for x in answer["values"][:49 * len(stable)]],
                        "complete_coupled_control": full_control(counter, counter["s"], counter["r"])})
        cases.append(case)
        print(json.dumps({"new_complete_case": case, "gain": counter["difference"], "bound": counter["bound"]}), flush=True)
    data = {"color": 1, "status": answer["status"], "basis": words, "live_cycles": [], "complete_cases": cases,
            "refinements": history, "variables": len(model.variables), "inequalities": len(model.rows),
            "model_sha256": model.digest(), "right_cones": cone_rows, "stable_controls": sorted(stable),
            "predecessor_heads": [[s, sorted(pred[s])] for s in sorted(stable)],
            "all_word_rank_proved": False, "all_onset_exclusion_proved": False, "representatives_closed": [],
            "prefix_edges_are_one_orbit": False, "color2_tested": False}
    if answer["status"] == "exact_infeasible":
        data.update(bound=answer["bound"], witness=answer["witness"])
        controls = {(x["label"][1], x["label"][3], x["label"][5]) for x in answer["witness"] if x["label"][0] == "transition"}
        data["complete_coupled_controls"] = [full_control(words[i], s, r) for i, s, r in sorted(controls)]
    elif answer["status"] == "exact_finite_feasible":
        data.update(primal_values=[[key, str(x)] for key, x in zip(model.variables, answer["values"])],
                    descent_certificates=certs, producer_all_word_descent=True, counterexample=None,
                    complete_coupled_control=None,
                    lower_graph_counts=[[list(case), len(g["live"]),
                                         sum(t in g["live"] for s in g["live"] for t, a in g["edges"][s]),
                                         len(g["terminals"])] for case, g in lowers.items()])
    else:
        data["numeric_outcome"] = {k: v for k, v in answer.items() if k != "floating_values"}
    sources = (Path(__file__), HERE / "potential_face.py", HERE / "signed_second_image.py", HERE / "second_image_rank.py", HERE / "second_origin_image.py",
               HERE / "colored_image_rank.py", HERE / "colored_graph_refinement.py", HERE / "first_image_rank.py",
               HERE / "signed_coupled_rank.py", HERE / "coupled_image_rank.py", HERE / "coupled_birth_rank.py",
               HERE / "left_rank.py", HERE / "PREREGISTRATION.md")
    data["source_sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    save(HERE / "signed_second_refinement.json", data)
    print(json.dumps({"status": data["status"], "refinements": len(history), "bound": data.get("bound")}), flush=True)


if __name__ == "__main__":
    main()
