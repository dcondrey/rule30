"""Produce the registered finite word separating two counter-cut criteria."""

from __future__ import annotations

import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def main() -> None:
    import z3

    from quiet64_cone import least_witness
    from zero_suffix import DRIVE

    width = 92
    low = z3.BitVec("suffix_word_initial61", 61)
    row = z3.ZeroExt(width - 61, low) | (1 << 63)
    rows = [row]
    for _ in range(7):
        for wall in DRIVE:
            row = ((row << 1) | wall) ^ (row | z3.LShR(row, 1))
        rows.append(row)
    alternatives = []
    for zeros in range(3):
        changes = [0, 1] + [0] * zeros + [2, 2, -1]
        debts = [0]
        for change in changes:
            debts.append(debts[-1] + change)
        clauses = []
        for k, debt in enumerate(debts):
            relay_bits = 7 * debt
            prefix = sum(2 << (7 * j) for j in range(debt))
            clauses.append(rows[k] & ((1 << relay_bits) - 1) == prefix)
            clauses.append(z3.Extract(6, 0, z3.LShR(rows[k], relay_bits)) != 2)
            if k < len(changes):
                clauses.append(z3.Extract(1, 0, rows[k]) == 2)
        alternatives.append(z3.And(*clauses))
    solver = z3.Solver()
    solver.add(z3.Or(*alternatives))
    result = solver.check()
    print(f"suffix cut word: {result}", flush=True)
    if result == z3.sat:
        seed = (1 << 63) | least_witness(solver, low)
        report = {"seed": seed, "input_cells": 64, "physical_cells": width,
                  "registered_guard_cells": 61,
                  "substance": "producer SAT; independent complete replay pending"}
        (HERE / "suffix-cut-word-producer.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report), flush=True)
    elif result != z3.unsat:
        raise RuntimeError("finite word decider returned neither SAT nor UNSAT")


if __name__ == "__main__":
    main()
