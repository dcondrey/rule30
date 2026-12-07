"""Decide the registered critical one-buffer source21 constructor."""

from __future__ import annotations

import hashlib
import json

from pysat.solvers import Cadical153

from defect_rank import normalize
from entry_budget_cnf import extract_proof
from plateau_unit_row import (HERE, SOURCE, PlateauEncoding, check_base,
                              checked_witness, minimize, neighbors)
from raw_parent_reduction import raw_orbit


INPUT_WIDTH = 410
BASE_MASK = 4310786
ZERO_POSITIONS = (0, 2, 3, 4, 5, 6, 7)
LAST_COLUMN = 402
PREFIX = "one-buffer-plateau"


def main() -> None:
    fixture = check_base(PlateauEncoding(INPUT_WIDTH))
    (HERE / f"{PREFIX}-fixture-verification.json").write_text(json.dumps(fixture, indent=2) + "\n")
    print(json.dumps({"fixture": fixture}), flush=True)
    encoding = PlateauEncoding(INPUT_WIDTH, BASE_MASK, ZERO_POSITIONS)
    print(json.dumps({"status": "deciding", "worlds": encoding.world_order,
                      "variables": encoding.variables, "clauses": len(encoding.clauses)}), flush=True)
    with Cadical153(bootstrap_with=encoding.clauses, with_proof=True) as solver:
        iteration = 0
        while True:
            iteration += 1
            sat = solver.solve()
            if not sat:
                formula = HERE / f"{PREFIX}-formula.cnf"
                encoding.write_cnf(formula)
                proof = HERE / f"{PREFIX}-proof.drat"
                proof.write_text("\n".join(extract_proof(solver)) + "\n")
                result = {"substance": "producer finite UNSAT; independent verification pending",
                          "satisfiable": False, "input_width": INPUT_WIDTH, "source": SOURCE,
                          "base_mask": BASE_MASK, "zero_positions": list(ZERO_POSITIONS),
                          "world_order": encoding.world_order, "iterations": iteration,
                          "variables": encoding.variables, "clauses": len(encoding.clauses),
                          "formula_sha256": hashlib.sha256(formula.read_bytes()).hexdigest(),
                          "proof_sha256": hashlib.sha256(proof.read_bytes()).hexdigest()}
                (HERE / f"{PREFIX}-decision.json").write_text(json.dumps(result, indent=2) + "\n")
                print(json.dumps(result), flush=True)
                return
            values = set(solver.get_model())
            seed = sum(1 << j for j, literal in enumerate(encoding.initial) if literal in values)
            assert seed & BASE_MASK == BASE_MASK and seed & 255 == 2
            assert normalize(seed)[0] == 1
            original = raw_orbit(seed, SOURCE + 1)
            assert [d for d, _ in original[:3]] == [1, 1, 0]
            violations = neighbors(seed)
            assert violations is not None
            print(json.dumps({"iteration": iteration, "worlds": len(encoding.world_order),
                              "candidate_ones": seed.bit_count(), "violating_columns": violations}), flush=True)
            if not violations:
                (HERE / f"{PREFIX}-candidate.json").write_text(json.dumps({
                    "producer_seed": str(seed), "source": SOURCE,
                    "substance": "packed empty-row witness; independent replay pending"}, indent=2) + "\n")
                minimized = minimize(seed)
                result = checked_witness(minimized, seed)
                (HERE / f"{PREFIX}-verification.json").write_text(json.dumps(result, indent=2) + "\n")
                print(json.dumps({"minimized_seed": str(minimized), "initial_ones": minimized.bit_count(),
                                  "first_game_exit": result["first_game_exit"],
                                  "historical_guard": result["historical_guard"]}), flush=True)
                return
            column = min(violations)
            assert column not in encoding.world_order and column <= LAST_COLUMN
            start = len(encoding.clauses)
            encoding.add_world(column)
            for clause in encoding.clauses[start:]:
                solver.add_clause(clause)
            print(json.dumps({"status": "refining", "added_column": column,
                              "variables": encoding.variables, "clauses": len(encoding.clauses)}), flush=True)


if __name__ == "__main__":
    main()
