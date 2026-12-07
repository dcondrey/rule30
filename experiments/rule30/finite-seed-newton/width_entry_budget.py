"""Decide the registered horizon-53 falsifier of the initial-width budget."""

from __future__ import annotations

import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
HORIZON = 53
MAX_ENTRIES = 15
INPUT_WIDTH = 4 * MAX_ENTRIES - 1
ROW_WIDTH = INPUT_WIDTH + 4 * HORIZON


def main() -> None:
    import z3

    from successive_gap_word import entry_bound_53
    from quiet64_cone import least_witness
    from zero_suffix import DRIVE, cap_states

    bound = entry_bound_53()
    assert HORIZON == bound["horizon"] == 53
    assert MAX_ENTRIES == bound["maximum_entries_by_53"] == 15
    assert INPUT_WIDTH == bound["maximum_counterexample_width_by_53"] == 59
    initial = z3.BitVec("width_budget_initial", INPUT_WIDTH)
    row = z3.ZeroExt(ROW_WIDTH - INPUT_WIDTH, initial)
    end = z3.Int("width_budget_prefix_end")
    solver = z3.Solver()
    solver.add(end >= 2, end <= HORIZON, z3.Extract(1, 0, initial) == 2,
               z3.Extract(6, 0, initial) != 2)
    caps = sorted(cap_states())
    entries = []
    previous_one = z3.BoolVal(False)
    for block in range(HORIZON + 1):
        active = end >= block
        zero = z3.Extract(6, 0, row) != 2
        one = z3.And(z3.Not(zero), z3.Extract(13, 7, row) != 2)
        solver.add(z3.Implies(end > block, z3.Extract(1, 0, row) == 2))
        leading = z3.BoolVal(True)
        maximum_layers = min(2 * block, (INPUT_WIDTH + 4 * block + 5) // 7)
        for layers in range(maximum_layers + 1):
            shifted = z3.LShR(row, 7 * layers)
            guard = z3.Extract(13, 0, shifted)
            solver.add(z3.Implies(z3.And(active, leading),
                                  z3.And(*(guard != cap for cap in caps))))
            leading = z3.And(leading, z3.Extract(6, 0, shifted) == 2)
        if block:
            entries.append(z3.If(z3.And(active, previous_one, zero), 1, 0))
        previous_one = one
        if block < HORIZON:
            for wall in DRIVE:
                row = ((row << 1) | wall) ^ (row | z3.LShR(row, 1))
    count = z3.Sum(entries)
    solver.add(z3.Or(*(z3.And(count >= amount,
                             z3.ULE(initial, (1 << (4 * amount - 1)) - 1))
                       for amount in range(1, MAX_ENTRIES + 1))))
    result = solver.check()
    print(f"width-budget horizon {HORIZON}: {result}; input {INPUT_WIDTH}; full row {ROW_WIDTH}", flush=True)
    if result == z3.sat:
        seed = least_witness(solver, initial)
        report = {"seed": seed, "registered_horizon": HORIZON,
                  "proved_input_width_bound": INPUT_WIDTH, "allocated_width": ROW_WIDTH,
                  "substance": "producer SAT; independent complete replay pending"}
        (HERE / "initial-width-entry-counterexample.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report), flush=True)
    elif result != z3.unsat:
        raise RuntimeError("registered finite claim undecided")


if __name__ == "__main__":
    main()
