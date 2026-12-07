"""Decide the registered bounded-buffer branch of early Hall allocation."""

from __future__ import annotations

import hashlib
import json

from early_deletion_hall import EarlyHallEncoding, HERE, check_switches, deficient_subsets
from entry_budget_cnf import extract_proof
from pysat.solvers import Cadical153
from unit_deletion_signature import analyze, independent


INPUT_WIDTH = 117
MAX_INITIAL_RELAYS = 4


def main() -> None:
    encoding = EarlyHallEncoding(INPUT_WIDTH, MAX_INITIAL_RELAYS)
    switches = check_switches(encoding, (1154, 18907394))
    encoding.add_deficiency()
    formula = HERE / "raw-early-deletion-hall-formula.cnf"
    encoding.write_cnf(formula)
    print(json.dumps({"switches": switches, "variables": encoding.variables,
                      "clauses": len(encoding.clauses), "status": "deciding"}), flush=True)
    with Cadical153(bootstrap_with=encoding.clauses, with_proof=True) as solver:
        sat = solver.solve()
        print(json.dumps({"satisfiable": sat}), flush=True)
        if not sat:
            proof = HERE / "raw-early-deletion-hall-proof.drat"
            proof.write_text("\n".join(extract_proof(solver)) + "\n")
            result = {"substance": "producer finite UNSAT; independent verification pending",
                      "satisfiable": False, "variables": encoding.variables,
                      "clauses": len(encoding.clauses), "input_width": INPUT_WIDTH,
                      "max_initial_relays": MAX_INITIAL_RELAYS,
                      "formula_sha256": hashlib.sha256(formula.read_bytes()).hexdigest(),
                      "proof_sha256": hashlib.sha256(proof.read_bytes()).hexdigest(), "switches": switches}
            (HERE / "raw-early-deletion-hall-decision.json").write_text(json.dumps(result, indent=2) + "\n")
            return
        def model_seed() -> int:
            model = set(solver.get_model())
            return sum(1 << j for j, bit in enumerate(encoding.initial) if bit in model)
        producer = model_seed()
        candidate = deficient_subsets(producer)
        assert candidate["deficient_subsets"]
        (HERE / "raw-early-deletion-hall-candidate.json").write_text(json.dumps(candidate, indent=2) + "\n")
        fixed = []
        for bit in reversed(encoding.initial):
            zero = solver.solve(assumptions=[*fixed, -bit])
            fixed.append(-bit if zero else bit)
        assert solver.solve(assumptions=fixed)
        seed = model_seed()
    result = deficient_subsets(seed)
    assert result["deficient_subsets"]
    history = analyze(seed, 100)
    endpoint = history["first_game_exit"]
    independent(seed, 100 if endpoint is None else endpoint)
    result.update(substance="certified finite witness against Hall allocation",
                  producer_seed=str(producer), minimum="least integer in the registered predicate",
                  history=history, switches=switches)
    (HERE / "raw-early-deletion-hall-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"minimum_seed": str(seed), "failures": result["deficient_subsets"],
                      "first_game_exit": endpoint}), flush=True)


if __name__ == "__main__":
    main()
