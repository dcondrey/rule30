from __future__ import annotations

import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path

import z3

from coupled_birth_rank import cones, exact_feasible
from coupled_image_rank import image_domain, necessary_model
from signed_refinement import save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--residue", type=int, choices=range(4), required=True)
    residue = parser.parse_args().residue
    state = json.loads((HERE / f"front_rank_state_{residue}.json").read_text())
    stable, pred, edges = image_domain(cones())
    model = necessary_model(state["basis"], stable, pred, edges, state["live_cycles"])
    assert model.digest() == state["model_sha256"]
    variables = [z3.Real(f"v_{i}") for i in range(len(model.variables))]
    solver = z3.SolverFor("QF_LRA")
    for row, rhs in zip(model.rows, model.rhs):
        expression = z3.Sum([a * variables[i] for i, a in row.items()]) if row else z3.RealVal(0)
        solver.add(expression <= rhs)
    print(json.dumps({"residue": residue, "variables": len(variables), "inequalities": len(model.rows)}), flush=True)
    answer = solver.check()
    data = {"residue": residue, "model_sha256": model.digest(), "solver_result": str(answer),
            "status": "unresolved", "all_onset_exclusion_proved": False, "representatives_closed": []}
    if answer == z3.sat:
        point = solver.model()
        values = []
        for variable in variables:
            value = point.eval(variable, model_completion=True)
            assert z3.is_rational_value(value)
            values.append(Fraction(value.numerator_as_long(), value.denominator_as_long()))
        exact_feasible(model, values)
        data.update(status="exact_feasible", values=[str(x) for x in values], original_inequalities_verified=len(model.rows))
    sources = (Path(__file__), HERE / "coupled_birth_rank.py", HERE / "coupled_image_rank.py", HERE / "PREREGISTRATION.md")
    data["source_sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    save(HERE / f"front_rank_exact_{residue}.json", data)
    print(json.dumps({"residue": residue, "status": data["status"], "solver_result": str(answer)}), flush=True)


if __name__ == "__main__":
    main()
