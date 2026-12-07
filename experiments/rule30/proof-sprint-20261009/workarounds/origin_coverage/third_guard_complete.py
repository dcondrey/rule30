from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, vstack

from colored_graph_refinement import add_graph
from coupled_birth_rank import cones, exact_feasible
from coupled_image_rank import image_domain
from coupled_universal_rank import exact_certificate, recover_dual
from finite_bridge import block
from first_image_rank import graph
from front_word_rank import recognizer, front_graph
from potential_face import recover
from second_image_rank import reverse_machine
from signed_refinement import save
from third_guard_fit import model_for
from third_guard_rank import augment

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def main():
    state = json.loads((HERE / "third_guard_complete_input_1.json").read_text())
    retired = json.loads((HERE / "third_guard_cut_superseded.json").read_text())
    assert hashlib.sha256((HERE / "third_guard_complete_input_1.json").read_bytes()).hexdigest() == retired["checkpoint_sha256"]
    f, s, p = retired["most_frequent_cases"][0][0]
    cone_rows = cones()
    stable, pred, controls = image_domain(cone_rows)
    model = model_for(state["basis"], state["live_cycles"], stable, pred, controls)
    D, M = recognizer(1), reverse_machine()
    base = front_graph(graph(f, s & 1, p & 1, M), D, f)
    g = augment(base, f, s & 1, p & 1, block(p & 31) & 1)
    add_graph(model, g, f, s, p)
    metadata = {"residue": 1, "basis": state["basis"], "live_cycles": state["live_cycles"],
                "complete_case": [f, s, p], "variables": len(model.variables), "inequalities": len(model.rows),
                "model_sha256": model.digest(), "right_cones": cone_rows, "stable_controls": sorted(stable),
                "predecessor_heads": [[z, sorted(pred[z])] for z in sorted(stable)],
                "all_word_rank_proved": False, "all_onset_exclusion_proved": False, "representatives_closed": []}
    save(HERE / "third_guard_complete_model_1.json", metadata)
    print(json.dumps({k: metadata[k] for k in ("variables", "inequalities", "complete_case")}), flush=True)
    A, rhs = model.sparse(), np.array(model.rhs, dtype=float)
    options = {"primal_feasibility_tolerance": 1e-9, "dual_feasibility_tolerance": 1e-9, "ipm_optimality_tolerance": 1e-10}
    primal = linprog(np.zeros(len(model.variables)), A_ub=A, b_ub=rhs, bounds=[(None, None)] * len(model.variables), method="highs-ipm", options=options)
    answer = {"status": "unresolved", "solver_status": primal.status, "solver_message": primal.message}
    if primal.success:
        values = [Fraction(float(x)).limit_denominator(10**8) for x in primal.x]
        try:
            exact_feasible(model, values)
        except AssertionError:
            save(HERE / "third_guard_complete_numeric_1.json", {"model_sha256": model.digest(), "floating_values": [repr(float(x)) for x in primal.x]})
            try:
                values, details = recover(model, primal.x)
            except AssertionError as error:
                answer["reconstruction_error"] = str(error)
            else:
                exact_feasible(model, values)
                answer.update(status="exact_finite_candidate", recovery_details=details, values=[str(v) for v in values])
        else:
            answer.update(status="exact_finite_candidate", values=[str(v) for v in values])
    elif primal.status == 2:
        target = np.zeros(len(model.variables) + 1)
        target[-1] = -1
        eq = vstack([A.transpose(), csr_matrix(rhs.reshape(1, -1))], format="csr")
        dual = linprog(np.ones(len(model.rows)), A_eq=eq, b_eq=target, bounds=(0, None), method="highs-ipm", options=options)
        answer.update(dual_status=dual.status, dual_message=dual.message)
        if dual.success:
            selected = [i for i, v in enumerate(dual.x) if v > 1e-10]
            floating = [dual.x[i] for i in selected]
            support = [(i, Fraction(float(v)).limit_denominator(10**8)) for i, v in zip(selected, floating)]
            try:
                bound = exact_certificate(model, support)
            except AssertionError:
                support = recover_dual(model, selected, floating)
                bound = exact_certificate(model, support)
            answer.update(status="exact_infeasible", bound=str(bound), witness=[{"row": i, "weight": str(v), "label": model.labels[i]} for i, v in support])
    sources = (Path(__file__), HERE / "third_guard_fit.py", HERE / "third_guard_rank.py", HERE / "colored_graph_refinement.py",
               HERE / "potential_face.py", HERE / "THREE_GUARD_COMPLETE_PREREGISTRATION.md")
    save(HERE / "third_guard_complete_result_1.json", {**metadata, **answer,
         "source_sha256": {str(q.relative_to(ROOT)): hashlib.sha256(q.read_bytes()).hexdigest() for q in sources}})
    print(json.dumps({k: v for k, v in answer.items() if k not in ("values", "witness")}), flush=True)


if __name__ == "__main__":
    main()
