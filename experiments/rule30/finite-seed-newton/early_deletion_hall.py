"""Decide Hall deficiency at sources zero through two under section117's bound."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from pysat.card import CardEnc
from pysat.solvers import Cadical153

from defect_rank import assemble, normalize
from entry_budget_cnf import extract_proof
from support_charge_sat import Encoding
from unit_deletion_signature import analyze, independent
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
INPUT_WIDTH = 89
SHIELD = 4


class EarlyHallEncoding(Encoding):
    def __init__(self, input_width: int = INPUT_WIDTH, max_initial_relays: int = 0) -> None:
        self.input_width = input_width
        self.max_initial_relays = max_initial_relays
        self.variables = 0
        self.clauses = []
        self.initial = [self.new() for _ in range(input_width)]
        self.selected = [self.new() for _ in range(3)]
        self.clause(-self.initial[0])
        self.clause(self.initial[1])
        self.clause(self.neg(self.conjunction([
            self.relay(self.initial, 7 * layer) for layer in range(max_initial_relays + 1)])))
        self.units = []
        self.exact = []
        for removed in [None, *range(1, input_width)]:
            row = [j % 7 == 1 for j in range(7 * SHIELD)]
            row += [False if j == removed else bit for j, bit in enumerate(self.initial)]
            exacts = []
            units = []
            for time in range(13):
                if time % 4 == 0:
                    block = time // 4
                    maximum = (len(row) + 5) // 7
                    prefixes = [True]
                    for layer in range(maximum):
                        prefixes.append(self.conjunction([
                            prefixes[-1], self.relay(row, 7 * layer)]))
                    prefixes.append(False)
                    exact = [self.conjunction([prefixes[layer], self.neg(prefixes[layer + 1])])
                             for layer in range(maximum + 1)]
                    if removed is None:
                        active = True if block == 0 else self.disjunction(self.selected[block - 1:])
                        self.clause(self.neg(active), prefixes[SHIELD])
                        for layer, normalized in enumerate(exact):
                            for cap in sorted(cap_states()):
                                mismatch = [self.neg(self.at(row, 7 * layer + j))
                                            if cap >> j & 1 else self.at(row, 7 * layer + j)
                                            for j in range(14)]
                                self.clause(self.neg(active), self.neg(normalized), *mismatch)
                    if block:
                        units.append(self.disjunction([
                            self.conjunction([before, exact[layer + 1]])
                            for layer, before in enumerate(exacts[-1]) if layer + 1 < len(exact)]))
                    exacts.append(exact)
                if time == 12:
                    break
                successor = []
                for j in range(len(row) + 1):
                    inputs = [bool(DRIVE[time % 4]) if j == 0 else row[j - 1],
                              self.at(row, j), self.at(row, j + 1)]
                    output = self.new()
                    successor.append(output)
                    for assignment in range(8):
                        bits = (assignment >> 2, assignment >> 1 & 1, assignment & 1)
                        clause = [self.neg(variable) if bit else variable
                                  for variable, bit in zip(inputs, bits)]
                        clause.append(output if 30 >> assignment & 1 else -output)
                        self.clause(*clause)
                row = successor
            assert len(row) == input_width + 40
            self.units.append(units)
            self.exact.append(exacts)
        for source in range(3):
            self.clause(-self.selected[source], self.units[0][source])

    def relay(self, row: list, start: int) -> int | bool:
        return self.conjunction([self.at(row, start + j) if j == 1
                                 else self.neg(self.at(row, start + j)) for j in range(7)])

    def disjunction(self, literals: list) -> int | bool:
        return self.neg(self.conjunction([self.neg(literal) for literal in literals]))

    def add_deficiency(self) -> None:
        neighbors = []
        for bit in range(1, self.input_width):
            changed = self.disjunction([self.conjunction([
                self.selected[source], self.neg(self.units[bit][source])]) for source in range(3)])
            neighbors.append(self.conjunction([self.initial[bit], changed]))
        assert all(type(literal) is int for literal in neighbors)
        constraint = CardEnc.atmost([*neighbors, *[-literal for literal in self.selected]],
                                   bound=2, top_id=self.variables)
        self.variables = constraint.nv
        self.clauses.extend(constraint.clauses)

    def write_cnf(self, path: Path) -> None:
        with path.open("w") as output:
            output.write(f"p cnf {self.variables} {len(self.clauses)}\n")
            for clause in self.clauses:
                output.write(" ".join(map(str, clause)) + " 0\n")


def value(literal: int | bool, model: set[int]) -> bool:
    return literal if type(literal) is bool else literal in model


def check_switches(encoding: EarlyHallEncoding, extra_seeds: tuple[int, ...] = ()) -> list[dict]:
    result = []
    with Cadical153(bootstrap_with=encoding.clauses) as solver:
        for seed in (18, 138, 4454, 3814, 4386, 130954, assemble(10, 130954) + 8, *extra_seeds):
            original = independent(seed, 3)
            assumptions = [bit if seed >> j & 1 else -bit for j, bit in enumerate(encoding.initial)]
            assumptions.extend(-bit for bit in encoding.selected)
            expected = (normalize(seed)[0] <= encoding.max_initial_relays
                        and original[0][1] & 16383 not in cap_states())
            sat = solver.solve(assumptions=assumptions)
            assert sat == expected, (seed, sat, expected)
            checked = 0
            if sat:
                model = set(solver.get_model())
                for removed in [None, *range(1, encoding.input_width)]:
                    modified = seed if removed is None else seed & ~(1 << removed)
                    states = independent(modified, 3) if modified != seed else original
                    world = 0 if removed is None else removed
                    encoded = [value(literal, model) for literal in encoding.units[world]]
                    observed = [states[k + 1][0] - states[k][0] == 1 for k in range(3)]
                    assert encoded == observed, (seed, removed, encoded, observed)
                    for block, exact in enumerate(encoding.exact[world]):
                        assert [layer for layer, literal in enumerate(exact) if value(literal, model)] == [
                            states[block][0] + SHIELD]
                    checked += 1
            result.append({"seed": str(seed), "accepted_initial_state": sat,
                           "complete_worlds_checked": checked})
    return result


def deficient_subsets(seed: int) -> dict:
    states = independent(seed, 3)
    ones = [j for j in range(seed.bit_length()) if seed >> j & 1]
    probes = {j: independent(seed ^ (1 << j), 3) for j in ones}
    rows = {}
    for source in range(3):
        if states[source + 1][0] - states[source][0] == 1 and all(
                debt >= 0 and core & 16383 not in cap_states() for debt, core in states[:source + 2]):
            rows[source] = [j for j in ones if probes[j][source + 1][0] - probes[j][source][0] != 1]
    failures = []
    for mask in range(1, 8):
        sources = [source for source in range(3) if mask >> source & 1]
        if not all(source in rows for source in sources):
            continue
        neighbors = sorted({j for source in sources for j in rows[source]})
        if len(neighbors) < len(sources):
            failures.append({"sources": sources, "neighbors": neighbors,
                             "failed_inequality": [len(sources), len(neighbors)],
                             "endpoint": max(sources) + 1})
    failures.sort(key=lambda record: (record["endpoint"], len(record["sources"]), record["sources"]))
    return {"seed": str(seed), "initial_one_indices": ones, "early_unit_rows": rows,
            "deficient_subsets": failures, "original_states": [[d, str(c)] for d, c in states],
            "deletion_states": {str(j): [[d, str(c)] for d, c in probe] for j, probe in probes.items()}}


def main() -> None:
    encoding = EarlyHallEncoding()
    switches = check_switches(encoding)
    print(json.dumps({"switches": switches}), flush=True)
    encoding.add_deficiency()
    formula = HERE / "early-deletion-hall-formula.cnf"
    encoding.write_cnf(formula)
    print(json.dumps({"variables": encoding.variables, "clauses": len(encoding.clauses),
                      "status": "deciding"}), flush=True)
    with Cadical153(bootstrap_with=encoding.clauses, with_proof=True) as solver:
        sat = solver.solve()
        print(json.dumps({"satisfiable": sat}), flush=True)
        if not sat:
            proof = HERE / "early-deletion-hall-proof.drat"
            proof.write_text("\n".join(extract_proof(solver)) + "\n")
            result = {"substance": "producer finite UNSAT; independent verification pending",
                      "satisfiable": False, "variables": encoding.variables,
                      "clauses": len(encoding.clauses), "input_width": INPUT_WIDTH,
                      "formula_sha256": hashlib.sha256(formula.read_bytes()).hexdigest(),
                      "proof_sha256": hashlib.sha256(proof.read_bytes()).hexdigest(), "switches": switches}
            (HERE / "early-deletion-hall-decision.json").write_text(json.dumps(result, indent=2) + "\n")
            return
        def model_seed() -> int:
            model = set(solver.get_model())
            return sum(1 << j for j, bit in enumerate(encoding.initial) if bit in model)
        producer = model_seed()
        candidate = deficient_subsets(producer)
        assert candidate["deficient_subsets"]
        (HERE / "early-deletion-hall-candidate.json").write_text(json.dumps(candidate, indent=2) + "\n")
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
    (HERE / "early-deletion-hall-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"minimum_seed": str(seed), "failures": result["deficient_subsets"],
                      "first_game_exit": endpoint}), flush=True)


if __name__ == "__main__":
    main()
