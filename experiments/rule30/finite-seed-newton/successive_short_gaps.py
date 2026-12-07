"""Decide successive minimum zero-entry gaps after an arbitrary consumption."""

from __future__ import annotations

import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
DEBTS = (1, 0, 0, 1, 0, 0, 1, 0)


def main() -> None:
    import z3

    from quiet64_cone import least_witness
    from zero_suffix import DRIVE, cap_states

    initial = z3.BitVec("successive_short_gaps_initial", 45)
    row = z3.ZeroExt(28, initial)
    solver = z3.Solver()
    solver.add(z3.Extract(8, 7, initial) != 2)
    for k, debt in enumerate(DEBTS):
        for layer in range(debt):
            solver.add(z3.Extract(7 * layer + 6, 7 * layer, row) == 2)
        solver.add(z3.Extract(7 * debt + 6, 7 * debt, row) != 2)
        guard = z3.Extract(7 * debt + 13, 7 * debt, row)
        solver.add(*(guard != cap for cap in cap_states()))
        if k < len(DEBTS) - 1:
            solver.add(z3.Extract(1, 0, row) == 2)
            for wall in DRIVE:
                row = ((row << 1) | wall) ^ (row | z3.LShR(row, 1))
    status = solver.check()
    print(f"arbitrary consumption and two minimum gaps: {status}", flush=True)
    if status == z3.sat:
        seed = least_witness(solver, initial)
        report = {"substance": "producer SAT; independent replay pending", "raw_seed": seed,
                  "sigma": 1, "initial_core": seed >> 7, "debts": list(DEBTS),
                  "input_cells": 45, "complete_physical_cells": 73}
        (HERE / "successive-short-gaps-decision.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report), flush=True)
    elif status != z3.unsat:
        raise RuntimeError("registered short-gap word undecided")


if __name__ == "__main__":
    main()
