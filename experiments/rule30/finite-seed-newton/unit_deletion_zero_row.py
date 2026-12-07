"""Decide the registered empty deletion row at the first eligible unit source."""

from __future__ import annotations

import json
from pathlib import Path

import z3

from quiet64_cone import least_witness
from unit_deletion_signature import analyze, independent
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
INPUT_WIDTH = 68
SHIELD = 4
ROW_WIDTH = INPUT_WIDTH + 7 * SHIELD + 12


def relays(layers: int) -> int:
    return sum(2 << (7 * j) for j in range(layers))


def prefix(row, layers: int):
    return z3.BoolVal(True) if not layers else z3.Extract(7 * layers - 1, 0, row) == relays(layers)


def exact(row, layers: int):
    return z3.And(prefix(row, layers), z3.Extract(7 * layers + 6, 7 * layers, row) != 2)


def formula():
    initial = z3.BitVec("empty_deletion_initial", INPUT_WIDTH)
    solver = z3.SolverFor("QF_BV")
    solver.add(z3.Extract(1, 0, initial) == 2)
    extra = [z3.Extract(j, j, initial) == 1 for j in range(2, 7)]
    for skipped in range(5):
        solver.add(z3.Or(*(literal for j, literal in enumerate(extra) if j != skipped)))
    caps = sorted(cap_states())
    for removed in [None, *range(1, 54)]:
        seed = initial if removed is None else initial & ~(1 << removed)
        row = (z3.ZeroExt(ROW_WIDTH - INPUT_WIDTH, seed) << (7 * SHIELD)) | relays(SHIELD)
        at_two = None
        for block in range(4):
            if removed is None:
                solver.add(prefix(row, SHIELD))
                for layer in range(SHIELD, SHIELD + 2 * block + 1):
                    head = z3.Extract(7 * layer + 13, 7 * layer, row)
                    solver.add(z3.Implies(prefix(row, layer),
                                          z3.And(*(head != cap for cap in caps))))
            if block == 2:
                at_two = row
            elif block == 3:
                solver.add(z3.Or(*(z3.And(exact(at_two, layer), exact(row, layer + 1))
                                   for layer in range(SHIELD - 2, SHIELD + 5))))
            if block < 3:
                for wall in DRIVE:
                    row = ((row << 1) | wall) ^ (row | z3.LShR(row, 1))
    return solver, initial


def empty_row(seed: int) -> bool:
    if seed & 3 != 2:
        return False
    report = analyze(seed, 3)
    return 2 in report["unit_source_indices"] and report["signatures"][report["unit_source_indices"].index(2)] == 0


def minimize_deletions(seed: int) -> int:
    while True:
        for j in range(seed.bit_length() - 1, 1, -1):
            if seed >> j & 1:
                candidate = seed ^ (1 << j)
                if empty_row(candidate):
                    seed = candidate
                    break
        else:
            return seed


def main() -> None:
    solver, initial = formula()
    result = solver.check()
    print(f"source2 empty deletion row: {result}; initial68; complete shielded row108", flush=True)
    if result == z3.unsat:
        (HERE / "unit-deletion-zero-row-decision.json").write_text(json.dumps({
            "substance": "producer finite UNSAT; no global matching sign",
            "input_width": INPUT_WIDTH, "source_index": 2, "satisfiable": False}, indent=2) + "\n")
        return
    if result != z3.sat:
        raise RuntimeError("registered finite predicate undecided")
    candidate = solver.model().eval(initial).as_long()
    assert empty_row(candidate)
    (HERE / "unit-deletion-zero-row-candidate.json").write_text(json.dumps({
        "seed": candidate, "source_index": 2, "substance": "SAT model; minimization pending"}, indent=2) + "\n")
    print(f"candidate {candidate}", flush=True)
    least = least_witness(solver, initial)
    seed = minimize_deletions(least)
    assert empty_row(seed)
    record = analyze(seed, 100)
    stop = record["first_game_exit"]
    endpoint = 100 if stop is None else stop
    independent(seed, endpoint)
    deletions = []
    for bit in record["initial_one_indices"]:
        states = independent(seed ^ (1 << bit), 3)
        assert states[3][0] - states[2][0] == 1
        deletions.append({"bit": bit, "modified_seed": seed ^ (1 << bit),
                          "states": [[debt, str(core)] for debt, core in states]})
    report = {"substance": "certified finite witness; zero deletion row, not a bank counter",
              "solver_minimum_in_robust_class": least, "minimized_seed": seed,
              "minimality": "no head01 one-bit deletion retains the same source2 failure",
              "history": record, "deletions": deletions,
              "first_game_exit": stop, "checked_endpoint": endpoint,
              "complete_numbered_replay": True}
    (HERE / "unit-deletion-zero-row-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key not in ("history", "deletions")}), flush=True)


if __name__ == "__main__":
    main()
