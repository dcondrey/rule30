"""Decide the registered capture extension without a preceding zero."""

from __future__ import annotations

import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def main() -> None:
    import z3

    from quiet64_cone import least_witness
    from zero_suffix import DRIVE, cap_states

    initial = z3.BitVec("immediate_unit_pair_initial", 71)
    row = z3.ZeroExt(20, initial)
    rows = [row]
    for _ in range(5):
        for wall in DRIVE:
            row = ((row << 1) | wall) ^ (row | z3.LShR(row, 1))
        rows.append(row)
    alternatives = []
    for zeros in range(3):
        changes = [1] + [0] * zeros + [2, 2]
        debts = [0]
        for change in changes:
            debts.append(debts[-1] + change)
        clauses = []
        for k, debt in enumerate(debts):
            prefix = sum(2 << (7 * j) for j in range(debt))
            clauses.append(rows[k] & ((1 << (7 * debt)) - 1) == prefix)
            core = z3.LShR(rows[k], 7 * debt)
            clauses.append(z3.Extract(6, 0, core) != 2)
            clauses.extend(z3.Extract(13, 0, core) != cap for cap in cap_states())
            if k < len(changes):
                clauses.append(z3.Extract(1, 0, rows[k]) == 2)
        alternatives.append(z3.And(*clauses))
    solver = z3.Solver()
    solver.add(z3.Or(*(z3.And(z3.UGE(initial, 1 << (width - 1)),
                             z3.ULE(initial, (1 << width) - 1))
                       for width in range(3, 72, 4))), z3.Or(*alternatives))
    status = solver.check()
    print(f"immediate-unit double pair: {status}", flush=True)
    if status == z3.sat:
        seed = least_witness(solver, initial)
        saved = {"seed": seed, "initial_allocation": 71, "physical_allocation": 91,
                 "guard_cells": 69, "initial_width_residue": 3,
                 "substance": "producer-minimized SAT; independent replay pending"}
        (HERE / "immediate-unit-pair-producer.json").write_text(json.dumps(saved, indent=2) + "\n")
        print(json.dumps(saved), flush=True)
    elif status != z3.unsat:
        raise RuntimeError("registered word undecided")


if __name__ == "__main__":
    main()
