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
from first_image_rank import graph
from second_image_rank import reverse_machine
from signed_refinement import save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def main():
    saved = json.loads((HERE / "second_image_rank_state_1.json").read_text())
    cone_rows = cones()
    stable, pred, edges = image_domain(cone_rows)
    M = reverse_machine()
    graphs = {case: colored_graph(graph(*case, M), 1) for case in product(range(2), repeat=3)}
    model = necessary_model(saved["basis"], stable, pred, edges)
    for f, s, p in saved["complete_cases"]:
        add_graph(model, graphs[f, s & 1, p & 1], f, s, p)
    assert model.digest() == saved["model_sha256"]
    A, b = model.sparse(), np.array(model.rhs, dtype=float)
    objective = np.array([float(k[0] == "weight") for k in model.variables])
    options = {"primal_feasibility_tolerance": 1e-9, "dual_feasibility_tolerance": 1e-9,
               "ipm_optimality_tolerance": 1e-10}
    cached_path = HERE / "second_image_ipm_probe.json"
    cached = json.loads(cached_path.read_text()) if cached_path.exists() else {}
    replay = cached.get("exact_status") == "exact_infeasible" and cached.get("model_sha256") == model.digest()
    primal = None if replay else linprog(objective, A_ub=A, b_ub=b, bounds=[(None, None)] * len(objective), method="highs-ipm", options=options)
    data = {"model_sha256": model.digest(), "state": saved,
            "solver_status": cached["solver_status"] if replay else primal.status,
            "solver_message": cached["solver_message"] if replay else primal.message,
            "variables": len(model.variables), "inequalities": len(model.rows),
            "exact_status": "unresolved", "all_onset_exclusion_proved": False, "representatives_closed": []}
    if replay:
        support = [(x["row"], Fraction(x["weight"])) for x in cached["witness"]]
        assert all(json.loads(json.dumps(model.labels[x["row"]])) == x["label"] for x in cached["witness"])
        assert str(exact_certificate(model, support)) == cached["bound"]
        data.update(exact_status="exact_infeasible", bound=cached["bound"], witness=cached["witness"], cached_exact_certificate_replayed=True)
    elif primal.success:
        data["floating_values"] = [repr(float(x)) for x in primal.x]
        values = [Fraction(float(x)).limit_denominator(10 ** 8) for x in primal.x]
        try:
            exact_feasible(model, values)
        except AssertionError:
            data["exact_status"] = "rational_rounding_failed"
        else:
            data.update(exact_status="exact_feasible", rank_values=[str(x) for x in values[:49 * len(stable)]])
    elif primal.status == 2:
        eq = vstack([A.transpose(), csr_matrix(b.reshape(1, -1))], format="csr")
        target = np.zeros(len(objective) + 1)
        target[-1] = -1
        answer = linprog(np.ones(len(model.rows)), A_eq=eq, b_eq=target, bounds=(0, None), method="highs-ipm", options=options)
        data.update(dual_status=answer.status, dual_message=answer.message)
        save(HERE / "second_image_ipm_numeric.json", data)
        assert answer.success
        selected = [i for i, x in enumerate(answer.x) if x > 1e-10]
        support = [(i, Fraction(float(answer.x[i])).limit_denominator(10 ** 8)) for i in selected]
        try:
            bound = exact_certificate(model, support)
        except AssertionError:
            support = recover_dual(model, selected, [answer.x[i] for i in selected])
            bound = exact_certificate(model, support)
        data.update(exact_status="exact_infeasible", bound=str(bound),
                    witness=[{"row": i, "weight": str(x), "label": model.labels[i]} for i, x in support])
    data.update(right_cones=cone_rows, stable_controls=sorted(stable),
                predecessor_heads=[[s, sorted(pred[s])] for s in sorted(stable)],
                all_word_rank_proved=False, prefix_edges_are_one_orbit=False)
    if data["exact_status"] == "exact_infeasible":
        controls = {(x["label"][1], x["label"][3], x["label"][5]) for x in data["witness"] if x["label"][0] == "transition"}
        data["complete_coupled_controls"] = [full_control(saved["basis"][i], s, r) for i, s, r in sorted(controls)]
    sources = (Path(__file__), HERE / "second_image_rank.py", HERE / "second_origin_image.py",
               HERE / "colored_image_rank.py", HERE / "colored_graph_refinement.py", HERE / "first_image_rank.py",
               HERE / "coupled_image_rank.py", HERE / "coupled_birth_rank.py", HERE / "left_rank.py", HERE / "PREREGISTRATION.md")
    data["source_sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    save(HERE / "second_image_ipm_probe.json", data)
    print(json.dumps({k: data[k] for k in ("solver_status", "exact_status", "variables", "inequalities")}), flush=True)


if __name__ == "__main__":
    main()
