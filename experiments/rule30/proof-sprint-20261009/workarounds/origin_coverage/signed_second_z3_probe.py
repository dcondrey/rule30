from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np
import z3
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, vstack

from colored_image_rank import colored_graph
from coupled_birth_rank import cones, exact_feasible
from coupled_image_rank import image_domain
from coupled_universal_rank import exact_certificate, recover_dual
from first_image_rank import graph
from second_image_rank import reverse_machine
from signed_second_image import lower_image
from signed_second_refinement import build
from signed_refinement import save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def main():
    state = json.loads((HERE / "signed_second_refinement_state.json").read_text())
    stable, pred, edges = image_domain(cones())
    M = reverse_machine()
    graphs = {case: colored_graph(graph(*case, M), 1) for case in product(range(2), repeat=3)}
    lowers = {(f, d): lower_image(f, d, 1, M) for f, d in product(range(2), repeat=2)}
    model = build(state["basis"], state["complete_cases"], stable, pred, edges, graphs, lowers)
    assert model.digest() == state["model_sha256"]
    variables = [z3.Real(f"v_{j}") for j in range(len(model.variables))]
    solver = z3.SolverFor("QF_LRA")
    solver.set(unsat_core=True)
    for i, (row, bound) in enumerate(zip(model.rows, model.rhs)):
        expression = z3.Sum([a * variables[j] for j, a in row.items()]) if row else z3.RealVal(0)
        solver.assert_and_track(expression <= bound, z3.Bool(f"r_{i}"))
    print(json.dumps({"variables": len(model.variables), "inequalities": len(model.rows), "solver": z3.get_version_string()}), flush=True)
    answer = solver.check()
    data = {"model_sha256": model.digest(), "state": state, "solver_result": str(answer),
            "solver_version": z3.get_version_string(), "status": "unresolved", "all_onset_exclusion_proved": False,
            "representatives_closed": []}
    if answer == z3.sat:
        result = solver.model()
        values = []
        for variable in variables:
            value = result.eval(variable, model_completion=True)
            assert z3.is_rational_value(value)
            values.append(Fraction(value.numerator_as_long(), value.denominator_as_long()))
        exact_feasible(model, values)
        data.update(status="exact_finite_feasible", values=[str(x) for x in values])
    elif answer == z3.unsat:
        core = sorted(int(str(x)[2:]) for x in solver.unsat_core())
        data["unsat_core_rows"] = core
        save(HERE / "signed_second_z3_core.json", data)
        A = model.sparse()
        rhs = np.array([model.rhs[i] for i in core], dtype=float)
        used = sorted({j for i in core for j in model.rows[i]})
        reduced = A[core, :][:, used]
        eq = vstack([reduced.transpose(), csr_matrix(rhs.reshape(1, -1))], format="csr")
        target = np.zeros(len(used) + 1)
        target[-1] = -1
        dual = linprog(np.ones(len(core)), A_eq=eq, b_eq=target, bounds=(0, None), method="highs-ipm",
                       options={"primal_feasibility_tolerance": 1e-9, "dual_feasibility_tolerance": 1e-9,
                                "ipm_optimality_tolerance": 1e-10})
        data.update(dual_status=dual.status, dual_message=dual.message)
        assert dual.success, "UNSAT core has no independently reconstructed rational contradiction yet"
        selected = [core[j] for j, x in enumerate(dual.x) if x > 1e-10]
        floats = [float(x) for x in dual.x if x > 1e-10]
        support = [(i, Fraction(x).limit_denominator(10 ** 8)) for i, x in zip(selected, floats)]
        try:
            bound = exact_certificate(model, support)
        except AssertionError:
            support = recover_dual(model, selected, floats)
            bound = exact_certificate(model, support)
        data.update(status="exact_infeasible", bound=str(bound),
                    witness=[{"row": i, "weight": str(x), "label": model.labels[i]} for i, x in support])
    else:
        data["reason_unknown"] = solver.reason_unknown()
    sources = (Path(__file__), HERE / "signed_second_refinement.py", HERE / "potential_face.py",
               HERE / "signed_second_image.py", HERE / "second_image_rank.py", HERE / "second_origin_image.py",
               HERE / "colored_image_rank.py", HERE / "colored_graph_refinement.py", HERE / "first_image_rank.py",
               HERE / "coupled_image_rank.py", HERE / "coupled_birth_rank.py", HERE / "left_rank.py", HERE / "PREREGISTRATION.md")
    data["source_sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    save(HERE / "signed_second_z3_probe.json", data)
    print(json.dumps({"solver_result": str(answer), "status": data["status"], "bound": data.get("bound")}), flush=True)


if __name__ == "__main__":
    main()
