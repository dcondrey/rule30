from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

import z3

from coupled_birth_rank import cones, exact_feasible
from coupled_image_rank import image_domain
from signed_refinement import save
from third_guard_fit import model_for

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def main():
    state = json.loads((HERE / "third_guard_complete_input_1.json").read_text())
    stable, pred, edges = image_domain(cones())
    model = model_for(state["basis"], state["live_cycles"], stable, pred, edges)
    assert model.digest() == state["model_sha256"]
    variables = [z3.Real(f"r30_three_guard_rank_{i}") for i in range(len(model.variables))]
    solver = z3.SolverFor("QF_LRA")
    solver.set(timeout=60000)
    for row, bound in zip(model.rows, model.rhs):
        value = z3.Sum([coefficient * variables[i] for i, coefficient in row.items()]) if row else z3.RealVal(0)
        solver.add(value <= bound)
    data = {"model_sha256": model.digest(), "variables": len(model.variables), "inequalities": len(model.rows),
            "solver_budget_ms": 60000, "all_word_rank_proved": False, "all_onset_exclusion_proved": False,
            "representatives_closed": []}
    print(json.dumps(data), flush=True)
    answer = solver.check()
    data["solver_answer"] = str(answer)
    if answer == z3.sat:
        solution = solver.model()
        values = []
        for variable in variables:
            value = solution.eval(variable, model_completion=True)
            values.append(Fraction(value.numerator_as_long(), value.denominator_as_long()))
        exact_feasible(model, values)
        data.update(status="exact_finite_candidate", values=[str(v) for v in values])
    else:
        data["status"] = "unresolved"
        if answer == z3.unknown:
            data["reason_unknown"] = solver.reason_unknown()
        else:
            data["independent_farkas_certificate_available"] = False
    sources = (Path(__file__), HERE / "third_guard_fit.py", HERE / "THREE_GUARD_EXACT_PREREGISTRATION.md")
    data["source_sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    data["artifact_sha256"] = {"third_guard_complete_input_1.json": hashlib.sha256((HERE / "third_guard_complete_input_1.json").read_bytes()).hexdigest()}
    save(HERE / "third_guard_exact_1.json", data)
    print(json.dumps({k: v for k, v in data.items() if k not in ("values", "source_sha256", "artifact_sha256")}), flush=True)


if __name__ == "__main__":
    main()
