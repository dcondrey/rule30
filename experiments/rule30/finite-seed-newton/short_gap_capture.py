"""Decide whether a minimum-gap zero return can avoid its next-step X."""

from __future__ import annotations

import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
DEBTS = (1, 0, 0, 1, 0, 0)


def audit_witness() -> dict:
    from defect_rank import assemble, normalize
    from relay_debt import debt_orbit
    from verify import numbered_rows
    from zero_suffix import DRIVE, cap_states

    eligible = 0
    for core in range(65):
        if core & 127 == 2 or core & 3 == 2:
            continue
        eligible += 1
        raw = assemble(1, core)
        blocks = []
        quiet = True
        for time, row in enumerate(numbered_rows(raw, 20, DRIVE)):
            if time % 4:
                continue
            packed = sum(bit << j for j, bit in enumerate(row))
            blocks.append(normalize(packed))
            if time < 20:
                quiet = quiet and packed & 3 == 2
        valid = quiet and tuple(d for d, _ in blocks) == DEBTS
        valid = valid and all(v & 16383 not in cap_states() for _, v in blocks)
        if valid:
            assert core == 64
            break
    else:
        raise AssertionError("numbered minimum not found")
    orbit = [(1 + d, v) for d, v in debt_orbit(core, 100)]
    stop = next(k for k, (d, v) in enumerate(orbit)
                if d < 0 or v & 16383 in cap_states())
    observed = orbit[:stop + 1]
    independent = []
    for time, row in enumerate(numbered_rows(assemble(3, core), 4 * stop, DRIVE)):
        if time % 4 == 0:
            layers, v = normalize(sum(bit << j for j, bit in enumerate(row)))
            independent.append((layers - 2, v))
    assert independent == observed
    assert tuple(d for d, _ in observed[:6]) == DEBTS
    return {"substance": "certified finite computation", "raw_seed": assemble(1, core),
            "sigma": 1, "initial_core": core, "eligible_cores_through_minimum": eligible,
            "orbit": [list(state) for state in observed], "first_exit": stop,
            "exit_kind": "negative" if observed[-1][0] < 0 else "X",
            "first_failed_capture_index": 5}


def main() -> None:
    import z3

    from quiet64_cone import least_witness
    from zero_suffix import DRIVE, cap_states

    initial = z3.BitVec("short_gap_capture_initial", 34)
    row = z3.ZeroExt(20, initial)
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
    print(f"next-step capture after minimum gap: {status}", flush=True)
    if status == z3.sat:
        seed = least_witness(solver, initial)
        report = {"substance": "producer SAT; independent replay pending", "raw_seed": seed,
                  "sigma": 1, "initial_core": seed >> 7, "debts": list(DEBTS),
                  "input_cells": 34, "complete_physical_cells": 54}
        (HERE / "short-gap-capture-decision.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report), flush=True)
    elif status != z3.unsat:
        raise RuntimeError("registered next-step claim undecided")


if __name__ == "__main__":
    main()
