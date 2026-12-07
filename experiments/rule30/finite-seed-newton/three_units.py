"""Decide the exact shared cone for three admissible consecutive units."""

from __future__ import annotations

import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def main() -> None:
    import z3

    from quiet64_cone import least_witness
    from zero_suffix import DRIVE, cap_states

    initial = z3.BitVec("three_unit_initial", 47)
    row = z3.ZeroExt(12, initial)
    solver = z3.Solver()
    solver.add(z3.Extract(1, 0, initial) == 2)
    for k in range(4):
        for j in range(k):
            solver.add(z3.Extract(7 * j + 6, 7 * j, row) == 2)
        solver.add(z3.Extract(7 * k + 6, 7 * k, row) != 2)
        guard = z3.Extract(7 * k + 13, 7 * k, row)
        solver.add(*(guard != cap for cap in cap_states()))
        if k < 3:
            for wall in DRIVE:
                row = ((row << 1) | wall) ^ (row | z3.LShR(row, 1))
    status = solver.check()
    print(f"three-unit shared cone: {status}", flush=True)
    if status == z3.sat:
        seed = least_witness(solver, initial)
        report = {"substance": "producer SAT; independent replay and minimum pending",
                  "seed": seed, "input_cells": 47, "complete_physical_cells": 59}
        (HERE / "three-unit-decision.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report), flush=True)
    elif status != z3.unsat:
        raise RuntimeError("registered finite predicate undecided")


if __name__ == "__main__":
    main()
