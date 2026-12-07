"""Decide the registered source21 superset empty-row constructor."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from pysat.solvers import Cadical153

from defect_rank import assemble, normalize
from entry_budget_cnf import extract_proof
from raw_parent_reduction import raw_orbit
from support_charge_sat import Encoding
from support_stop_cylinders import audit_witness
from unit_deletion_signature import analyze, independent
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states, stopping_witness


HERE = Path(__file__).resolve().parent
INPUT_WIDTH = 403
SOURCE = 21
ENDPOINT = SOURCE + 1
SHIELD = ENDPOINT + 1
BASE = 33674
LAST_COLUMN = 395


class PlateauEncoding(Encoding):
    def __init__(self, input_width: int = INPUT_WIDTH, base_mask: int = BASE,
                 zero_positions: tuple[int, ...] = (0,),
                 enforce_head_unit: bool = True,
                 record_original_units: bool = False) -> None:
        self.input_width = input_width
        self.variables = 0
        self.clauses = []
        self.initial = [self.new() for _ in range(input_width)]
        self.world_order = []
        self.fixture_rows = {}
        self.world_units = {}
        self.record_original_units = record_original_units
        self.original_exacts = []
        self.original_units = []
        for bit in zero_positions:
            self.clause(-self.initial[bit])
        for bit in range(base_mask.bit_length()):
            if base_mask >> bit & 1:
                self.clause(self.initial[bit])
        self.add_world(None)
        self.add_world(1, enforce_unit=enforce_head_unit)

    def relay(self, row: list, start: int) -> int | bool:
        return self.conjunction([self.at(row, start + j) if j == 1
                                 else self.neg(self.at(row, start + j)) for j in range(7)])

    def add_world(self, removed: int | None, enforce_unit: bool = True) -> None:
        assert removed not in self.world_order
        self.world_order.append(removed)
        row = [j % 7 == 1 for j in range(7 * SHIELD)]
        row += [False if j == removed else bit for j, bit in enumerate(self.initial)]
        if removed in (None, 1):
            self.fixture_rows[removed] = [tuple(row)]
        at_source = None
        at_end = None
        for time in range(4 * ENDPOINT + 1):
            if time % 4 == 0 and (removed is None or time // 4 >= SOURCE):
                maximum = (len(row) + 5) // 7
                prefixes = [True]
                for layer in range(maximum):
                    prefixes.append(self.conjunction([prefixes[-1], self.relay(row, 7 * layer)]))
                prefixes.append(False)
                exact = [self.conjunction([prefixes[layer], self.neg(prefixes[layer + 1])])
                         for layer in range(maximum + 1)]
                if removed is None:
                    if self.record_original_units:
                        self.original_exacts.append(exact)
                    self.clause(prefixes[SHIELD])
                    for layer in range(SHIELD, maximum + 1):
                        for cap in sorted(cap_states()):
                            mismatch = [self.neg(self.at(row, 7 * layer + j))
                                        if cap >> j & 1 else self.at(row, 7 * layer + j)
                                        for j in range(14)]
                            self.clause(self.neg(exact[layer]), *mismatch)
                if time // 4 == SOURCE:
                    at_source = exact
                elif time // 4 == ENDPOINT:
                    at_end = exact
            if time == 4 * ENDPOINT:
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
            if removed in (None, 1):
                self.fixture_rows[removed].append(tuple(row))
        assert len(row) == self.input_width + 7 * SHIELD + 4 * ENDPOINT
        assert at_source is not None and at_end is not None
        pairs = [self.conjunction([literal, at_end[layer + 1]])
                 for layer, literal in enumerate(at_source) if layer + 1 < len(at_end)]
        unit = self.neg(self.conjunction([self.neg(pair) for pair in pairs]))
        self.world_units[removed] = unit
        if enforce_unit:
            if removed is None:
                self.clause(unit)
            else:
                self.clause(-self.initial[removed], unit)
        if removed is None and self.record_original_units:
            for k in range(ENDPOINT):
                if k == SOURCE:
                    self.original_units.append(unit)
                    continue
                before, after = self.original_exacts[k:k + 2]
                pairs = [self.conjunction([literal, after[layer + 1]])
                         for layer, literal in enumerate(before) if layer + 1 < len(after)]
                self.original_units.append(self.neg(self.conjunction([self.neg(pair) for pair in pairs])))

    def write_cnf(self, path: Path) -> None:
        with path.open("w") as output:
            output.write(f"p cnf {self.variables} {len(self.clauses)}\n")
            for clause in self.clauses:
                output.write(" ".join(map(str, clause)) + " 0\n")


def neighbors(seed: int) -> list[int] | None:
    if seed & 3 != 2:
        return None
    original = raw_orbit(seed, ENDPOINT)
    if not all(debt >= 0 and core & 16383 not in cap_states() for debt, core in original):
        return None
    if original[-1][0] - original[-2][0] != 1:
        return None
    result = []
    for bit in range(seed.bit_length()):
        if seed >> bit & 1:
            probe = raw_orbit(seed ^ (1 << bit), ENDPOINT)
            if probe[-1][0] - probe[-2][0] != 1:
                result.append(bit)
    return result


def check_base(encoding: PlateauEncoding) -> dict:
    fixed = [literal if BASE >> j & 1 else -literal for j, literal in enumerate(encoding.initial)]
    counts = {}
    with Cadical153(bootstrap_with=encoding.clauses) as solver:
        assert solver.solve(assumptions=fixed), "known concrete base is missing from the encoding"
        values = set(solver.get_model())
        for removed in (None, 1):
            seed = BASE if removed is None else BASE ^ 2
            recorded = encoding.fixture_rows[removed]
            checked_cells = 0
            for time, cells in enumerate(numbered_rows(assemble(SHIELD, seed), 4 * ENDPOINT, DRIVE)):
                literals = recorded[time]
                encoded = sum(int(literal if type(literal) is bool else literal in values) << j
                              for j, literal in enumerate(literals))
                expected = sum(bit << j for j, bit in enumerate(cells))
                assert encoded == expected, (removed, time)
                if time == 1:
                    assert not (encoded >> 3 & 1)
                checked_cells += len(literals)
            assert len(recorded) == 4 * ENDPOINT + 1
            counts[str(removed)] = checked_cells
    return {"base": BASE, "head_probe": BASE ^ 2, "microsteps": 4 * ENDPOINT,
            "numbered_cells_compared": counts, "first_microstep_cell3": 0}


def minimize(seed: int) -> int:
    while True:
        for bit in range(seed.bit_length() - 1, 1, -1):
            if seed >> bit & 1 and neighbors(seed ^ (1 << bit)) == []:
                seed ^= 1 << bit
                break
        else:
            return seed


def checked_witness(seed: int, producer: int, require_normalized: bool = False) -> dict:
    assert neighbors(seed) == []
    assert not require_normalized or normalize(seed)[0] == 0
    original = independent(seed, ENDPOINT)
    probes = []
    guard = max(seed.bit_length(), 7 * normalize(seed)[0] + 7,
                *[18 + 7 * debt + 4 * k for k, (debt, _) in enumerate(original[:-1])],
                *[14 + 7 * debt + 4 * k for k, (debt, _) in enumerate(original)])
    for bit in range(seed.bit_length()):
        if seed >> bit & 1:
            modified = seed ^ (1 << bit)
            states = independent(modified, ENDPOINT)
            assert states[-1][0] - states[-2][0] == 1
            sigma = normalize(modified)[0]
            guard = max(guard, 7 * sigma + 7,
                        *[18 + 7 * debt + 4 * k for k, (debt, _) in enumerate(states[:-1])])
            probes.append({"removed_bit": bit, "initial_sigma": sigma,
                           "states": [[debt, str(core)] for debt, core in states]})
            if bit != 1 and (not require_normalized or normalize(modified)[0] == 0):
                assert neighbors(modified) != []
    history = analyze(seed, 100)
    exit_endpoint = history["first_game_exit"]
    independent(seed, 100 if exit_endpoint is None else exit_endpoint)
    stop = None
    if exit_endpoint is not None:
        stop = audit_witness(stopping_witness(seed, 100))
        guard = max(guard, stop["initial_guard"])
    return {"substance": "certified finite empty deletion row; counterexample to Hall, not an infinite escape",
            "producer_seed": str(producer), "minimized_seed": str(seed),
            "minimality": ("no normalized head01 one-bit deletion retains the source21 empty row and original admissibility"
                           if require_normalized else
                           "no head01 one-bit deletion retains the source21 empty row and original admissibility"),
            "unit_source": SOURCE, "initial_ones": seed.bit_count(),
            "initial_sigma": normalize(seed)[0],
            "original_states": [[debt, str(core)] for debt, core in original],
            "deletion_worlds": probes, "first_game_exit": exit_endpoint,
            "physical_stop": stop, "historical_guard": guard,
            "history": history}


def main() -> None:
    encoding = PlateauEncoding()
    fixture = check_base(encoding)
    (HERE / "plateau-unit-row-fixture-verification.json").write_text(json.dumps(fixture, indent=2) + "\n")
    print(json.dumps({"fixture": fixture}), flush=True)
    print(json.dumps({"status": "deciding", "worlds": encoding.world_order,
                      "variables": encoding.variables, "clauses": len(encoding.clauses)}), flush=True)
    with Cadical153(bootstrap_with=encoding.clauses, with_proof=True) as solver:
        iteration = 0
        while True:
            iteration += 1
            sat = solver.solve()
            if not sat:
                formula = HERE / "plateau-unit-row-formula.cnf"
                encoding.write_cnf(formula)
                proof = HERE / "plateau-unit-row-proof.drat"
                proof.write_text("\n".join(extract_proof(solver)) + "\n")
                result = {"substance": "producer finite UNSAT; independent verification pending",
                          "satisfiable": False, "input_width": INPUT_WIDTH, "source": SOURCE,
                          "world_order": encoding.world_order, "iterations": iteration,
                          "variables": encoding.variables, "clauses": len(encoding.clauses),
                          "formula_sha256": hashlib.sha256(formula.read_bytes()).hexdigest(),
                          "proof_sha256": hashlib.sha256(proof.read_bytes()).hexdigest()}
                (HERE / "plateau-unit-row-decision.json").write_text(json.dumps(result, indent=2) + "\n")
                print(json.dumps(result), flush=True)
                return
            values = set(solver.get_model())
            seed = sum(1 << j for j, literal in enumerate(encoding.initial) if literal in values)
            assert seed & BASE == BASE and seed & 1 == 0
            violations = neighbors(seed)
            assert violations is not None
            print(json.dumps({"iteration": iteration, "worlds": len(encoding.world_order),
                              "candidate_ones": seed.bit_count(), "violating_columns": violations}), flush=True)
            if not violations:
                (HERE / "plateau-unit-row-candidate.json").write_text(json.dumps({
                    "producer_seed": str(seed), "source": SOURCE,
                    "substance": "packed empty-row witness; minimization and independent replay pending"}, indent=2) + "\n")
                minimized = minimize(seed)
                result = checked_witness(minimized, seed)
                (HERE / "plateau-unit-row-verification.json").write_text(json.dumps(result, indent=2) + "\n")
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
