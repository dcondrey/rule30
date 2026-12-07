"""Decide the section112 finite falsifier of the original-support charge."""

from __future__ import annotations

import json
from pathlib import Path

from pysat.card import CardEnc
from pysat.solvers import Cadical153

from defect_rank import normalize
from raw_parent_reduction import numbered_raw_orbit, raw_orbit
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
INPUT_WIDTH = 59
HORIZON = 96
MAX_ONES = 8


class Encoding:
    def __init__(self) -> None:
        self.variables = 0
        self.clauses: list[list[int]] = []
        self.initial = [self.new() for _ in range(INPUT_WIDTH)]
        self.active: list[int | bool] = [True] + [self.new() for _ in range(HORIZON)]
        self.exact: list[list[int | bool]] = []
        self.units: list[int | bool] = []
        self.clause(-self.initial[0])
        self.clause(self.initial[1])
        for k in range(HORIZON):
            self.clause(self.neg(self.active[k + 1]), self.active[k])
        row: list[int | bool] = list(self.initial)
        caps = sorted(cap_states())
        for time in range(4 * HORIZON + 1):
            if time % 4 == 0:
                k = time // 4
                self.clause(self.neg(self.active[k]), self.neg(row[0]))
                self.clause(self.neg(self.active[k]), row[1])
                maximum = (len(row) + 5) // 7
                prefixes: list[int | bool] = [True]
                for layer in range(maximum):
                    matches = [self.at(row, 7 * layer + j)
                               if j == 1 else self.neg(self.at(row, 7 * layer + j))
                               for j in range(7)]
                    prefixes.append(self.conjunction([prefixes[-1], *matches]))
                prefixes.append(False)
                exact = [self.conjunction([prefixes[layer], self.neg(prefixes[layer + 1])])
                         for layer in range(maximum + 1)]
                self.exact.append(exact)
                for layer, normalized in enumerate(exact):
                    for cap in caps:
                        mismatch = [self.neg(self.at(row, 7 * layer + j))
                                    if cap >> j & 1 else self.at(row, 7 * layer + j)
                                    for j in range(14)]
                        self.clause(self.neg(self.active[k]), self.neg(normalized), *mismatch)
                if k:
                    pairs = [self.conjunction([before, exact[layer + 1]])
                             for layer, before in enumerate(self.exact[k - 1])
                             if layer + 1 < len(exact)]
                    is_unit = self.neg(self.conjunction([self.neg(pair) for pair in pairs]))
                    self.units.append(self.conjunction([self.active[k], is_unit]))
            if time < 4 * HORIZON:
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
        assert len(row) == INPUT_WIDTH + 4 * HORIZON == 443

    def new(self) -> int:
        self.variables += 1
        return self.variables

    @staticmethod
    def neg(literal: int | bool) -> int | bool:
        return not literal if type(literal) is bool else -literal

    @staticmethod
    def at(row: list[int | bool], position: int) -> int | bool:
        return row[position] if position < len(row) else False

    def clause(self, *literals: int | bool) -> None:
        if any(literal is True for literal in literals):
            return
        self.clauses.append(list(dict.fromkeys(literal for literal in literals if literal is not False)))

    def conjunction(self, literals: list[int | bool]) -> int | bool:
        if any(literal is False for literal in literals):
            return False
        remaining = list(dict.fromkeys(literal for literal in literals if literal is not True))
        if not remaining:
            return True
        if len(remaining) == 1:
            return remaining[0]
        result = self.new()
        for literal in remaining:
            self.clause(-result, literal)
        self.clause(result, *[self.neg(literal) for literal in remaining])
        return result

    def charge_clauses(self) -> list[list[int]]:
        sparse = CardEnc.atmost(self.initial, bound=MAX_ONES, top_id=self.variables)
        self.variables = sparse.nv
        assert all(type(unit) is int for unit in self.units)
        failed = CardEnc.atleast([*self.units, *[-bit for bit in self.initial]],
                                bound=INPUT_WIDTH + 1, top_id=self.variables)
        self.variables = failed.nv
        return sparse.clauses + failed.clauses


def prefix(seed: int) -> dict:
    states = raw_orbit(seed, HORIZON)
    caps = cap_states()
    stop = next((k for k, (debt, core) in enumerate(states)
                 if debt < 0 or core & 16383 in caps), None)
    last = HORIZON if stop is None else stop - 1
    unit_indices = [k for k in range(last)
                    if states[k + 1][0] - states[k][0] == 1]
    allowance = seed.bit_count()
    first = unit_indices[allowance] + 1 if len(unit_indices) > allowance else None
    return {"raw_row": seed, "sigma": normalize(seed)[0], "initial_ones": allowance,
            "first_failed_endpoint": first, "unit_indices": unit_indices,
            "first_game_exit": stop,
            "exit_kind": None if stop is None else "D<0" if states[stop][0] < 0 else "X",
            "last_admissible_endpoint": last,
            "states": [[debt, str(core)] for debt, core in states[:(last + 2 if stop is not None else HORIZON + 1)]]}


def switches(encoding: Encoding) -> list[dict]:
    reports = []
    with Cadical153(bootstrap_with=encoding.clauses) as solver:
        for seed in (130, 1154, 18907394, 4454, 3814):
            report = prefix(seed)
            last = report["last_admissible_endpoint"]
            end = report["first_game_exit"]
            end = HORIZON if end is None else end
            states = raw_orbit(seed, end)
            assert numbered_raw_orbit(seed, end) == states
            while last >= 0 and states[last][0] == 0 and states[last][1] & 3 != 2:
                last -= 1
            assert last >= 0
            assumptions = [variable if seed >> j & 1 else -variable
                           for j, variable in enumerate(encoding.initial)]
            assumptions.extend(variable if k <= last else -variable
                               for k, variable in enumerate(encoding.active) if k)
            assert solver.solve(assumptions=assumptions), seed
            model = set(solver.get_model())
            encoded_units = [k for k, unit in enumerate(encoding.units) if unit in model]
            assert encoded_units == report["unit_indices"], (seed, encoded_units, report["unit_indices"])
            for k in range(last + 1):
                exact = encoding.exact[k]
                assert [layer for layer, literal in enumerate(exact)
                        if literal is True or type(literal) is int and literal in model] == [states[k][0]]
            if seed in (1154, 18907394):
                assert states[6][0] == states[21][0]
                assert states[7][0] == states[22][0]
                report["repeated_intervals"] = [[states[k][0], states[k + 1][0]] for k in (6, 21)]
            report["encoded_last_endpoint"] = last
            reports.append(report)
    return reports


def main() -> None:
    encoding = Encoding()
    checked = switches(encoding)
    print(json.dumps({"switches_checked": len(checked), "full_final_width": 443,
                      "variables_before_charge": encoding.variables,
                      "clauses_before_charge": len(encoding.clauses)}), flush=True)
    charge = encoding.charge_clauses()
    with Cadical153(bootstrap_with=[*encoding.clauses, *charge]) as solver:
        print(json.dumps({"status": "deciding", "input_width": INPUT_WIDTH,
                          "horizon": HORIZON, "maximum_initial_ones": MAX_ONES,
                          "variables": encoding.variables,
                          "clauses": len(encoding.clauses) + len(charge)}), flush=True)
        sat = solver.solve()
        print(json.dumps({"satisfiable": sat}), flush=True)
        if not sat:
            (HERE / "support-charge-sat-decision.json").write_text(json.dumps({
                "substance": "producer finite UNSAT decision; no universal support sign",
                "input_width": INPUT_WIDTH, "horizon": HORIZON,
                "maximum_initial_ones": MAX_ONES, "satisfiable": False}, indent=2) + "\n")
            return
        model = set(solver.get_model())
        seed = sum(1 << j for j, bit in enumerate(encoding.initial) if bit in model)
    original = seed
    minimal = None
    submask = seed
    while submask:
        if submask & 3 == 2:
            report = prefix(submask)
            if report["first_failed_endpoint"] is not None:
                if minimal is None or (submask.bit_count(), submask) < (minimal.bit_count(), minimal):
                    minimal = submask
        submask = (submask - 1) & seed
    assert minimal is not None, original
    report = prefix(minimal)
    end = report["first_game_exit"]
    end = HORIZON if end is None else end
    assert numbered_raw_orbit(minimal, end) == raw_orbit(minimal, end)
    report.update(substance="certified finite computation; support-charge counter, not an escape",
                  producer_seed=original, minimality="fewest ones, then least integer among producer submasks",
                  registered_horizon=HORIZON, registered_input_width=INPUT_WIDTH,
                  complete_numbered_replay=True, kill_switches=checked)
    (HERE / "support-charge-sat-counterexample.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ("states", "kill_switches")}), flush=True)


if __name__ == "__main__":
    main()
