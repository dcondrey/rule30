from __future__ import annotations

import argparse
import hashlib
import json
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, vstack

from colored_graph_refinement import add_graph
from coupled_birth_rank import cones, exact_feasible, full_control
from coupled_image_rank import image_domain, necessary_model
from coupled_universal_rank import exact_certificate, recover_dual
from first_image_rank import graph
from front_rank_refinement import validate
from front_word_rank import recognizer, front_graph
from potential_face import recover
from second_image_rank import reverse_machine
from signed_refinement import save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def solve(model, residue, count):
    saved_path = HERE / f"front_graph_result_{residue}.json"
    saved = json.loads(saved_path.read_text()) if saved_path.exists() else {}
    if saved.get("status") == "exact_infeasible" and saved.get("model_sha256") == model.digest():
        support = [(c["row"], Fraction(c["weight"])) for c in saved["witness"]]
        assert all(json.loads(json.dumps(model.labels[c["row"]])) == c["label"] for c in saved["witness"])
        assert str(exact_certificate(model, support)) == saved["bound"]
        return {k: saved[k] for k in ("status", "bound", "witness")}
    A, rhs = model.sparse(), np.array(model.rhs, dtype=float)
    options = {"primal_feasibility_tolerance": 1e-9, "dual_feasibility_tolerance": 1e-9, "ipm_optimality_tolerance": 1e-10}
    primal = linprog(np.zeros(len(model.variables)), A_ub=A, b_ub=rhs, bounds=[(None, None)] * len(model.variables), method="highs-ipm", options=options)
    data = {"status": "unresolved", "model_sha256": model.digest(), "solver_status": primal.status, "solver_message": primal.message}
    if primal.success:
        values = [Fraction(float(x)).limit_denominator(10 ** 8) for x in primal.x]
        try:
            exact_feasible(model, values)
        except AssertionError:
            data["floating_values"] = [repr(float(x)) for x in primal.x]
            save(HERE / f"front_graph_numeric_{residue}_{count}.json", data)
            try:
                values, details = recover(model, primal.x)
            except AssertionError as error:
                data["reconstruction_error"] = str(error)
                return data
            data["recovery_details"] = details
        data.update(status="exact_feasible", values=values)
    elif primal.status == 2:
        eq = vstack([A.transpose(), csr_matrix(rhs.reshape(1, -1))], format="csr")
        target = np.zeros(len(model.variables) + 1)
        target[-1] = -1
        dual = linprog(np.ones(len(model.rows)), A_eq=eq, b_eq=target, bounds=(0, None), method="highs-ipm", options=options)
        data.update(dual_status=dual.status, dual_message=dual.message)
        if dual.success:
            chosen = [i for i, x in enumerate(dual.x) if x > 1e-10]
            floating = [dual.x[i] for i in chosen]
            support = [(i, Fraction(float(x)).limit_denominator(10 ** 8)) for i, x in zip(chosen, floating)]
            try:
                bound = exact_certificate(model, support)
            except AssertionError:
                support = recover_dual(model, chosen, floating)
                bound = exact_certificate(model, support)
            data.update(status="exact_infeasible", bound=str(bound), witness=[{"row": i, "weight": str(x), "label": model.labels[i]} for i, x in support])
    save(HERE / f"front_graph_numeric_{residue}_{count}.json", {k: v for k, v in data.items() if k != "values"})
    return data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--residue", type=int, choices=range(4), required=True)
    residue = parser.parse_args().residue
    cone_rows = cones()
    stable, pred, edges = image_domain(cone_rows)
    D, M = recognizer(residue), reverse_machine()
    graphs = {case: front_graph(graph(*case, M), D, case[0]) for case in product(range(2), repeat=3)}
    state_path = HERE / f"front_graph_state_{residue}.json"
    if state_path.exists():
        state = json.loads(state_path.read_text())
        words, cycles, history, cases = [state[k] for k in ("basis", "live_cycles", "refinements", "complete_cases")]
    else:
        state = json.loads((HERE / f"front_rank_state_{residue}.json").read_text())
        words, cycles, history = [state[k] for k in ("basis", "live_cycles", "refinements")]
        cases = [list(case) for case in sorted({tuple(c[k] for k in ("f", "s", "p")) for c in history})]
    while True:
        model = necessary_model(words, stable, pred, edges, cycles)
        for f, s, p in cases:
            add_graph(model, graphs[f, s & 1, p & 1], f, s, p)
        save(state_path, {"residue": residue, "basis": words, "live_cycles": cycles, "refinements": history,
                          "complete_cases": cases, "model_sha256": model.digest()})
        print(json.dumps({"residue": residue, "variables": len(model.variables), "inequalities": len(model.rows), "cases": len(cases)}), flush=True)
        answer = solve(model, residue, len(cases))
        certs, counter = [], None
        if answer["status"] != "exact_feasible":
            break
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
        history.append({**counter, "candidate_rank_values": [str(x) for x in answer["values"][:2156]],
                        "complete_coupled_control": full_control(counter, counter["s"], counter["r"])})
        cases.append(case)
        print(json.dumps({"residue": residue, "new_complete_case": case, "gain": counter["difference"]}), flush=True)
    data = {"residue": residue, "color": 1 if residue & 1 else 2, "status": answer["status"], "basis": words, "live_cycles": cycles,
            "refinements": history, "complete_cases": cases, "recognizer": D, "variables": len(model.variables),
            "inequalities": len(model.rows), "model_sha256": model.digest(), "right_cones": cone_rows,
            "stable_controls": sorted(stable), "predecessor_heads": [[s, sorted(pred[s])] for s in sorted(stable)],
            "all_word_rank_proved": False, "all_onset_exclusion_proved": False, "representatives_closed": [],
            "prefix_edges_are_one_orbit": False, "producer_all_word_descent": answer["status"] == "exact_feasible" and counter is None}
    if answer["status"] == "exact_infeasible":
        data.update(bound=answer["bound"], witness=answer["witness"])
        required = {(c["label"][1], c["label"][3], c["label"][5]) for c in answer["witness"] if c["label"][0] == "transition"}
        data["complete_coupled_controls"] = [full_control(words[i], s, r) for i, s, r in sorted(required)]
    elif answer["status"] == "exact_feasible":
        data.update(rank_values=[str(x) for x in answer["values"][:2156]], descent_certificates=certs)
    else:
        data["numerical_outcome"] = {k: v for k, v in answer.items() if k != "floating_values"}
    sources = (Path(__file__), HERE / "front_rank_refinement.py", HERE / "front_word_rank.py", HERE / "moving_front.py",
               HERE / "colored_graph_refinement.py", HERE / "potential_face.py", HERE / "first_image_rank.py",
               HERE / "second_image_rank.py", HERE / "second_origin_image.py", HERE / "coupled_image_rank.py",
               HERE / "coupled_birth_rank.py", HERE / "left_rank.py", HERE / "PREREGISTRATION.md")
    data["source_sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    save(HERE / f"front_graph_result_{residue}.json", data)
    print(json.dumps({"residue": residue, "status": data["status"], "bound": data.get("bound")}), flush=True)


if __name__ == "__main__":
    main()
