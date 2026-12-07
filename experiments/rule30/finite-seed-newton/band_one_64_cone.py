"""Decide the debt-band restriction of the registered block-64 claim."""

from __future__ import annotations

import json
from pathlib import Path

import z3

from quiet64_cone import HORIZON, least_witness, replay
from relay_debt import debt_orbit
from zero_suffix import DRIVE, cap_prefix_width, cap_states


HERE = Path(__file__).resolve().parent
INPUT_WIDTH = 21 + 4 * HORIZON
ROW_WIDTH = INPUT_WIDTH + 4 * HORIZON


def formula() -> tuple[z3.Solver, z3.BitVecRef]:
    initial = z3.BitVec("band_one_64", INPUT_WIDTH)
    row = z3.ZeroExt(ROW_WIDTH - INPUT_WIDTH, initial)
    solver = z3.Solver()
    solver.add(z3.Extract(6, 0, row) != 2)
    caps = sorted(cap_states())
    for block in range(HORIZON + 1):
        solver.add(z3.Extract(1, 0, row) == 2)
        relay = z3.Extract(6, 0, row) == 2
        solver.add(z3.Implies(relay, z3.Extract(13, 7, row) != 2))
        solver.add(z3.And(*(z3.Extract(13, 0, row) != cap for cap in caps)))
        solver.add(z3.Implies(relay, z3.And(*(z3.Extract(20, 7, row) != cap for cap in caps))))
        if block < HORIZON:
            for wall in DRIVE:
                row = ((row << 1) | wall) ^ (row | z3.LShR(row, 1))
    return solver, initial


def main() -> None:
    solver, initial = formula()
    result = solver.check()
    print(f"band-one quiet64 {result}; input cone {INPUT_WIDTH}; row width {ROW_WIDTH}", flush=True)
    if result == z3.unsat:
        print("UNSAT decision; independent certificate remains required", flush=True)
    elif result == z3.sat:
        seed = least_witness(solver, initial)
        print(f"minimum band-one seed {seed}", flush=True)
        (HERE / "band-one-quiet64-candidate.json").write_text(json.dumps(
            {"seed": seed, "horizon": HORIZON,
             "minimum_scope": "debt-band {0,1} survivors through 64"}, indent=2) + "\n")
        report = replay(seed)
        prefix = debt_orbit(seed, HORIZON + 1)
        assert all(debt in (0, 1) and cap_prefix_width(core) is None
                   for debt, core in prefix[:HORIZON + 1])
        report["input_cone"] = INPUT_WIDTH
        report["allocated_width"] = ROW_WIDTH
        report["first_exit"] = report.pop("first_debt_exit")
        report["scope"] = "finite independently replayed witness; solver minimum in the band subdomain"
        (HERE / "band-one-quiet64-witness.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report), flush=True)
    else:
        raise RuntimeError("registered debt-band quiet64 claim is undecided")


if __name__ == "__main__":
    main()
