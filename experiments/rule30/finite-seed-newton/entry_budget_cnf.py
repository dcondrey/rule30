"""Decide the existing horizon53 entry falsifier with numbered Boolean gates."""

from __future__ import annotations

import ctypes
import hashlib
import json
from pathlib import Path

from pysat.card import CardEnc
from pysat.solvers import Cadical153

from defect_rank import normalize
from raw_parent_reduction import numbered_raw_orbit, raw_orbit
from successive_gap_word import entry_bound_53
from support_charge_sat import Encoding
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
HORIZON = 53
INPUT_WIDTH = 59
MAX_ENTRIES = 15


def extract_proof(solver: Cadical153) -> list[str]:
    # CaDiCaL writes through C stdio; Python's file seek does not flush it.
    libc = ctypes.CDLL(None)
    libc.fflush.argtypes = [ctypes.c_void_p]
    libc.fflush.restype = ctypes.c_int
    assert libc.fflush(None) == 0
    return solver.get_proof() or []


class EntryEncoding(Encoding):
    def __init__(self) -> None:
        bound = entry_bound_53()
        assert bound["horizon"] == HORIZON and bound["maximum_entries_by_53"] == MAX_ENTRIES
        assert bound["maximum_counterexample_width_by_53"] == INPUT_WIDTH
        self.variables = 0
        self.clauses = []
        self.initial = [self.new() for _ in range(INPUT_WIDTH)]
        self.active = [True] + [self.new() for _ in range(HORIZON)]
        self.entries = []
        self.clause(-self.initial[0])
        self.clause(self.initial[1])
        self.clause(self.neg(self.relay(self.initial, 0)))
        self.clause(self.active[2])
        for k in range(HORIZON):
            self.clause(self.neg(self.active[k + 1]), self.active[k])
        row = list(self.initial)
        previous_one = False
        caps = sorted(cap_states())
        assert all(cap & 127 != 2 for cap in caps)
        for time in range(4 * HORIZON + 1):
            if time % 4 == 0:
                k = time // 4
                first = self.relay(row, 0)
                zero = self.neg(first)
                one = self.conjunction([first, self.neg(self.relay(row, 7))])
                if k:
                    self.entries.append(self.conjunction([self.active[k], previous_one, zero]))
                previous_one = one
                if k < HORIZON:
                    self.clause(self.neg(self.active[k + 1]), self.neg(row[0]))
                    self.clause(self.neg(self.active[k + 1]), row[1])
                maximum = min(2 * k, (len(row) + 5) // 7)
                leading = True
                for layer in range(maximum + 1):
                    for cap in caps:
                        mismatch = [self.neg(self.at(row, 7 * layer + j))
                                    if cap >> j & 1 else self.at(row, 7 * layer + j)
                                    for j in range(14)]
                        self.clause(self.neg(self.active[k]), self.neg(leading), *mismatch)
                    leading = self.conjunction([leading, self.relay(row, 7 * layer)])
            if time == 4 * HORIZON:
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
        assert len(row) == INPUT_WIDTH + 4 * HORIZON == 271
        assert len(self.entries) == HORIZON

    def relay(self, row: list, start: int) -> int | bool:
        return self.conjunction([self.at(row, start + j) if j == 1
                                 else self.neg(self.at(row, start + j)) for j in range(7)])

    def add_budget(self) -> None:
        selectors = []
        for amount in range(1, MAX_ENTRIES + 1):
            selector = self.new()
            selectors.append(selector)
            for j in range(4 * amount - 1, INPUT_WIDTH):
                self.clause(-selector, -self.initial[j])
            cardinality = CardEnc.atleast(self.entries, bound=amount, top_id=self.variables)
            self.variables = cardinality.nv
            for clause in cardinality.clauses:
                self.clause(-selector, *clause)
        self.clause(*selectors)


def replay(seed: int) -> dict:
    assert normalize(seed) == (0, seed) and seed & 3 == 2
    states = raw_orbit(seed, HORIZON)
    stop = next((k for k, (debt, core) in enumerate(states)
                 if debt < 0 or core & 16383 in cap_states()), None)
    end = HORIZON if stop is None else stop
    assert numbered_raw_orbit(seed, end) == states[:end + 1]
    last = HORIZON if stop is None else stop - 1
    entries = units = 0
    first_positive = None
    first_failure = None
    bank = []
    for k in range(last + 1):
        if k:
            change = states[k][0] - states[k - 1][0]
            if change > 0 and first_positive is None:
                first_positive = change
            units += int(change == 1)
            entries += int(states[k - 1][0] == 1 and states[k][0] == 0)
        budget = seed.bit_length() // 4
        initial_double = int(first_positive == 2)
        assert entries <= units + initial_double
        if entries > budget and first_failure is None:
            classification = "unit-bank failure" if units > budget else "initial-double exception"
            if units <= budget:
                assert entries == budget + 1 and units == budget and initial_double == 1
            first_failure = {"endpoint": k, "entries": entries, "units": units,
                             "budget": budget, "initial_double": initial_double,
                             "classification": classification}
        bank.append({"endpoint": k, "entries": entries, "units": units})
    return {"seed": seed, "initial_width": seed.bit_length(), "first_game_exit": stop,
            "last_admissible_endpoint": last, "first_entry_failure": first_failure,
            "entry_endpoints": [k for k in range(1, last + 1)
                                if states[k - 1][0] == 1 and states[k][0] == 0],
            "bank": bank, "complete_numbered_replay": True,
            "states": [[debt, str(core)] for debt, core in states[:end + 1]]}


def check_switches(encoding: EntryEncoding) -> list[dict]:
    result = []
    with Cadical153(bootstrap_with=encoding.clauses) as solver:
        for seed in (18, 138, 4454, 3814, 9626, 33674, 1942037642):
            report = replay(seed)
            end = report["last_admissible_endpoint"]
            assumptions = [bit if seed >> j & 1 else -bit for j, bit in enumerate(encoding.initial)]
            assumptions.extend(bit if k <= end else -bit
                               for k, bit in enumerate(encoding.active) if k)
            sat = solver.solve(assumptions=assumptions)
            assert sat == (end >= 2), (seed, end)
            if sat:
                model = set(solver.get_model())
                observed = [k + 1 for k, bit in enumerate(encoding.entries) if bit in model]
                assert observed == report["entry_endpoints"], (seed, observed, report["entry_endpoints"])
            result.append({key: value for key, value in report.items() if key not in ("bank", "states")})
    return result


def model_seed(encoding: EntryEncoding, model: list[int]) -> int:
    values = set(model)
    return sum(1 << j for j, bit in enumerate(encoding.initial) if bit in values)


def main() -> None:
    encoding = EntryEncoding()
    switches = check_switches(encoding)
    print(json.dumps({"switches_checked": len(switches), "status": "base encoding checked"}), flush=True)
    encoding.add_budget()
    print(json.dumps({"status": "deciding", "input_width": INPUT_WIDTH, "horizon": HORIZON,
                      "full_final_width": 271, "variables": encoding.variables,
                      "clauses": len(encoding.clauses)}), flush=True)
    with Cadical153(bootstrap_with=encoding.clauses, with_proof=True) as solver:
        sat = solver.solve()
        print(json.dumps({"satisfiable": sat}), flush=True)
        if not sat:
            proof = HERE / "initial-width-entry-cnf-proof.drat"
            proof.write_text("\n".join(extract_proof(solver)) + "\n")
            report = {"substance": "producer finite UNSAT decision; proof not independently checked",
                      "satisfiable": False, "input_width": INPUT_WIDTH, "horizon": HORIZON,
                      "variables": encoding.variables, "clauses": len(encoding.clauses),
                      "proof_sha256": hashlib.sha256(proof.read_bytes()).hexdigest(), "switches": switches}
            (HERE / "initial-width-entry-cnf-decision.json").write_text(json.dumps(report, indent=2) + "\n")
            return
        seed = model_seed(encoding, solver.get_model())
        candidate = replay(seed)
        assert candidate["first_entry_failure"] is not None
        (HERE / "initial-width-entry-cnf-candidate.json").write_text(json.dumps(candidate, indent=2) + "\n")
        print(json.dumps({"candidate": seed, "first_entry_failure": candidate["first_entry_failure"]}), flush=True)
        fixed = []
        for bit in reversed(encoding.initial):
            zero = solver.solve(assumptions=[*fixed, -bit])
            fixed.append(-bit if zero else bit)
        assert solver.solve(assumptions=fixed)
        seed = model_seed(encoding, solver.get_model())
        report = replay(seed)
        assert report["first_entry_failure"] is not None
        report.update(substance="certified finite witness; numeric minimum within the registered formula",
                      registered_input_width=INPUT_WIDTH, registered_horizon=HORIZON,
                      switches=switches)
        (HERE / "initial-width-entry-cnf-counterexample.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps({"minimum_seed": seed, "first_entry_failure": report["first_entry_failure"]}), flush=True)


if __name__ == "__main__":
    main()
