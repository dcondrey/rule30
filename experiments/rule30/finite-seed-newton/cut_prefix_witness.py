"""Produce the remaining registered noncaptured suffix-cut prefix."""

from __future__ import annotations

import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def main() -> None:
    import z3

    from quiet64_cone import least_witness
    from zero_suffix import DRIVE, cap_states

    width = 100
    low = z3.BitVec("cut_prefix_initial73", 73)
    row = z3.ZeroExt(width - 73, low) | (1 << 75)
    rows = [row]
    for _ in range(6):
        for wall in DRIVE:
            row = ((row << 1) | wall) ^ (row | z3.LShR(row, 1))
        rows.append(row)
    alternatives = []
    for zeros in range(3):
        changes = [0, 1] + [0] * zeros + [2, 2]
        debts = [0]
        for change in changes:
            debts.append(debts[-1] + change)
        clauses = []
        for k, debt in enumerate(debts):
            prefix = sum(2 << (7 * j) for j in range(debt))
            clauses.append(rows[k] & ((1 << (7 * debt)) - 1) == prefix)
            core = z3.LShR(rows[k], 7 * debt)
            clauses.append(z3.Extract(6, 0, core) != 2)
            if k < len(changes):
                clauses.append(z3.Extract(1, 0, rows[k]) == 2)
            else:
                clauses.append(z3.Extract(1, 0, core) == 2)
                clauses.extend(z3.Extract(13, 0, core) != cap for cap in cap_states())
        alternatives.append(z3.And(*clauses))
    solver = z3.Solver()
    solver.add(z3.Or(*alternatives))
    status = solver.check()
    print(f"noncaptured cut prefix: {status}", flush=True)
    if status == z3.sat:
        seed = (1 << 75) | least_witness(solver, low)
        saved = {"seed": seed, "input_cells": 76, "full_physical_cells": 100,
                 "guard_cells": 73,
                 "substance": "producer SAT; complete independent replay pending"}
        (HERE / "cut-prefix-witness-producer.json").write_text(json.dumps(saved, indent=2) + "\n")
        print(json.dumps(saved), flush=True)
    elif status != z3.unsat:
        raise RuntimeError("finite prefix check returned neither SAT nor UNSAT")


if __name__ == "__main__":
    main()
