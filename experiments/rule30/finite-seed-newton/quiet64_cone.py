"""Decide the registered quiet-through-64 finite-cone claim."""

from __future__ import annotations

import json
from pathlib import Path

import z3

from defect_rank import normalize
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_suffix import DRIVE, cap_prefix_width, cap_states, inverse_history, stopping_witness


HERE = Path(__file__).resolve().parent
HORIZON = 64
INPUT_WIDTH = 14 + 18 * HORIZON
ROW_WIDTH = INPUT_WIDTH + 4 * HORIZON


def formula() -> tuple[z3.Solver, z3.BitVecRef]:
    initial = z3.BitVec("quiet64_initial", INPUT_WIDTH)
    row = z3.ZeroExt(ROW_WIDTH - INPUT_WIDTH, initial)
    solver = z3.Solver()
    solver.add(z3.Extract(6, 0, row) != 2)
    caps = sorted(cap_states())
    for block in range(HORIZON + 1):
        solver.add(z3.Extract(1, 0, row) == 2)
        leading = z3.BoolVal(True)
        for layers in range(2 * block + 1):
            guard = z3.Extract(7 * layers + 13, 7 * layers, row)
            solver.add(z3.Implies(leading, z3.And(*(guard != cap for cap in caps))))
            if layers < 2 * block:
                leading = z3.And(leading, z3.Extract(7 * layers + 6, 7 * layers, row) == 2)
        if block < HORIZON:
            for wall in DRIVE:
                row = ((row << 1) | wall) ^ (row | z3.LShR(row, 1))
    return solver, initial


def least_witness(solver: z3.Solver, initial: z3.BitVecRef) -> int:
    low, high = 2, solver.model().eval(initial).as_long().bit_length()
    while low < high:
        middle = (low + high) // 2
        solver.push()
        solver.add(z3.ULE(initial, (1 << middle) - 1))
        checked = solver.check()
        solver.pop()
        if checked == z3.sat:
            high = middle
        elif checked == z3.unsat:
            low = middle + 1
        else:
            raise RuntimeError("width minimization is undecided")
    solver.add(z3.ULE(initial, (1 << low) - 1))
    print(f"minimum width {low}", flush=True)
    for bit in range(low - 1, -1, -1):
        solver.push()
        solver.add(z3.Extract(bit, bit, initial) == 0)
        checked = solver.check()
        solver.pop()
        if checked not in (z3.sat, z3.unsat):
            raise RuntimeError("numeric minimization is undecided")
        solver.add(z3.Extract(bit, bit, initial) == (0 if checked == z3.sat else 1))
    if solver.check() != z3.sat:
        raise AssertionError("minimization lost its witness")
    return solver.model().eval(initial).as_long()


def replay(seed: int) -> dict:
    stop = stopping_witness(seed, 1000)
    orbit = debt_orbit(seed, stop.block + 1)
    exit_record = next((k, debt, core, "X" if cap_prefix_width(core) is not None else "D<0")
                       for k, (debt, core) in enumerate(orbit)
                       if debt < 0 or cap_prefix_width(core) is not None)
    assert all(debt >= 0 and cap_prefix_width(core) is None for debt, core in orbit[:65])
    assert orbit[65][0] >= 0
    actual = tuple(
        sum(bit << position for position, bit in enumerate(row))
        for time, row in enumerate(numbered_rows(seed, 4 * stop.block, DRIVE))
        if time % 4 == 0
    )
    assert all(normalize(row) == orbit[k] for k, row in enumerate(actual))
    assert inverse_history(actual[-1], stop.block)[0] == seed
    return {"horizon": HORIZON, "input_cone": INPUT_WIDTH, "allocated_width": ROW_WIDTH,
            "seed": seed, "seed_width": seed.bit_length(),
            "stop": {"kind": stop.kind, "block": stop.block},
            "first_debt_exit": exit_record, "z3_version": z3.get_version_string(),
            "scope": "finite witness; solver minimum; no infinite history claim"}


def main() -> None:
    solver, initial = formula()
    result = solver.check()
    print(f"quiet64 decision {result}; input cone {INPUT_WIDTH}; row width {ROW_WIDTH}", flush=True)
    if result == z3.unsat:
        print("UNSAT decision; independent universal certificate remains required", flush=True)
    elif result == z3.sat:
        seed = least_witness(solver, initial)
        print(f"minimum seed {seed}", flush=True)
        (HERE / "quiet64-candidate.json").write_text(json.dumps(
            {"seed": seed, "horizon": HORIZON, "scope": "replay pending"}, indent=2) + "\n")
        report = replay(seed)
        (HERE / "quiet64-witness.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report), flush=True)
    else:
        raise RuntimeError("registered quiet64 claim is undecided")


if __name__ == "__main__":
    main()
