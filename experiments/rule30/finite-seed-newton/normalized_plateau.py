"""Decide the registered complete normalized source21 empty-row predicate."""

from __future__ import annotations

import hashlib
import json

from pysat.solvers import Cadical153

from defect_rank import normalize
from entry_budget_cnf import extract_proof
from plateau_unit_row import (HERE, SOURCE, PlateauEncoding, check_base,
                              checked_witness, neighbors)


INPUT_WIDTH = 431
LAST_COLUMN = 395
PREFIX = "normalized-plateau"


def build() -> PlateauEncoding:
    encoding = PlateauEncoding(INPUT_WIDTH, 2, (0,))
    encoding.clause(encoding.neg(encoding.relay(encoding.initial, 0)))
    return encoding


def certify_static(encoding: PlateauEncoding) -> list[str]:
    with Cadical153(bootstrap_with=encoding.clauses, with_proof=True) as solver:
        assert not solver.solve(), "static formula disagrees with the incremental decision"
        return extract_proof(solver)


def main() -> None:
    encoding = build()
    fixture = check_base(encoding)
    (HERE / f"{PREFIX}-fixture-verification.json").write_text(json.dumps(fixture, indent=2) + "\n")
    print(json.dumps({"fixture": fixture, "status": "deciding",
                      "variables": encoding.variables, "clauses": len(encoding.clauses)}), flush=True)
    with Cadical153(bootstrap_with=encoding.clauses, with_proof=True) as solver:
        iteration = 0
        while True:
            iteration += 1
            sat = solver.solve()
            if not sat:
                formula, proof = HERE / f"{PREFIX}-formula.cnf", HERE / f"{PREFIX}-proof.drat"
                encoding.write_cnf(formula)
                proof.write_text("\n".join(certify_static(encoding)) + "\n")
                result = {"substance": "producer finite UNSAT; independent verification pending",
                          "satisfiable": False, "input_width": INPUT_WIDTH, "source": SOURCE,
                          "world_order": encoding.world_order, "iterations": iteration,
                          "variables": encoding.variables, "clauses": len(encoding.clauses),
                          "formula_sha256": hashlib.sha256(formula.read_bytes()).hexdigest(),
                          "proof_sha256": hashlib.sha256(proof.read_bytes()).hexdigest()}
                (HERE / f"{PREFIX}-decision.json").write_text(json.dumps(result, indent=2) + "\n")
                print(json.dumps(result), flush=True)
                return
            values = set(solver.get_model())
            seed = sum(1 << j for j, literal in enumerate(encoding.initial) if literal in values)
            assert normalize(seed)[0] == 0 and seed & 3 == 2
            violations = neighbors(seed)
            assert violations is not None
            assert all(normalize(seed ^ (1 << bit))[0] <= 5
                       for bit in range(seed.bit_length()) if seed >> bit & 1)
            print(json.dumps({"iteration": iteration, "worlds": len(encoding.world_order),
                              "candidate_ones": seed.bit_count(), "violating_columns": violations}), flush=True)
            if not violations:
                producer = seed
                (HERE / f"{PREFIX}-candidate.json").write_text(json.dumps({
                    "producer_seed": str(seed), "source": SOURCE,
                    "substance": "packed normalized empty-row witness; minimization pending"}, indent=2) + "\n")
                while True:
                    for bit in range(seed.bit_length() - 1, 1, -1):
                        modified = seed ^ (1 << bit)
                        if seed >> bit & 1 and normalize(modified)[0] == 0 and neighbors(modified) == []:
                            seed = modified
                            break
                    else:
                        break
                result = checked_witness(seed, producer, require_normalized=True)
                (HERE / f"{PREFIX}-verification.json").write_text(json.dumps(result, indent=2) + "\n")
                print(json.dumps({"minimized_seed": str(seed), "initial_ones": seed.bit_count(),
                                  "first_game_exit": result["first_game_exit"],
                                  "historical_guard": result["historical_guard"]}), flush=True)
                return
            column = min(violations)
            assert column <= LAST_COLUMN and column not in encoding.world_order
            start = len(encoding.clauses)
            encoding.add_world(column)
            for clause in encoding.clauses[start:]:
                solver.add_clause(clause)
            print(json.dumps({"status": "refining", "added_column": column,
                              "variables": encoding.variables, "clauses": len(encoding.clauses)}), flush=True)


if __name__ == "__main__":
    main()
