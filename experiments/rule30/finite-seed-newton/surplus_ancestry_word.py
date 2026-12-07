"""Decide and replay the registered zero-zero-unit-unit ancestry word."""

from __future__ import annotations

import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
DEBTS = (0, 0, 0, 1, 2)
INPUT_WIDTH = 44
ROW_WIDTH = 60


def main() -> None:
    import z3

    from defect_rank import assemble, normalize
    from quiet64_cone import least_witness
    from raw_parent_reduction import numbered_raw_orbit, quiet_parent, raw_orbit
    from verify import numbered_rows
    from zero_parent_reduction import exact_parent
    from zero_suffix import DRIVE, cap_states, inverse_history

    initial = z3.BitVec("ancestry_0011_initial", INPUT_WIDTH)
    row = z3.ZeroExt(ROW_WIDTH - INPUT_WIDTH, initial)
    solver = z3.Solver()
    for block, debt in enumerate(DEBTS):
        offset = 7 * debt
        if offset:
            solver.add(z3.Extract(offset - 1, 0, row) == assemble(debt, 0))
        solver.add(z3.Extract(offset + 6, offset, row) != 2)
        solver.add(z3.Extract(offset + 1, offset, row) == 2)
        guard = z3.Extract(offset + 13, offset, row)
        solver.add(*(guard != cap for cap in sorted(cap_states())))
        if block < 4:
            for wall in DRIVE:
                row = ((row << 1) | wall) ^ (row | z3.LShR(row, 1))
    result = solver.check()
    print(f"registered ancestry word 0,0,+1,+1: {result}", flush=True)
    if result == z3.unsat:
        report = {"status": "unsat", "substance": "producer decision; independent certificate is separate",
                  "input_cells": INPUT_WIDTH, "allocated_width": ROW_WIDTH}
    elif result == z3.sat:
        p = least_witness(solver, initial)
        prefix = raw_orbit(p, 4)
        assert tuple(debt for debt, _ in prefix) == DEBTS
        physical = []
        for time, cells in enumerate(numbered_rows(p, 16, DRIVE)):
            if time % 4 == 0:
                physical.append(sum(bit << j for j, bit in enumerate(cells)))
        assert tuple(normalize(value) for value in physical) == prefix
        inverse = inverse_history(physical[-1], 4)
        assert inverse is not None and inverse[0] == p
        q = prefix[-1][1]
        assert normalize(q) == (0, q) and q & 3 == 2
        assert q.bit_length() == p.bit_length() + 2
        assert quiet_parent(q) is None
        assert exact_parent(q) == (prefix[3][1], 1)
        assert exact_parent(prefix[3][1]) == (prefix[2][1], 1)
        histories = []
        for value in (p, q):
            observed = raw_orbit(value, 100)
            stop = next((k for k, (debt, core) in enumerate(observed)
                         if debt < 0 or core & 16383 in cap_states()), None)
            end = stop if stop is not None else 100
            observed = observed[:end + 1]
            assert numbered_raw_orbit(value, end) == observed
            histories.append({"input": value, "first_game_exit": stop,
                              "exit_kind": "uncaptured_horizon" if stop is None else
                              "negative" if observed[-1][0] < 0 else "X",
                              "orbit": [list(state) for state in observed]})
        report = {"status": "sat", "substance": "certified finite realization; not an infinite escape",
                  "input_cells": INPUT_WIDTH, "allocated_width": ROW_WIDTH,
                  "least_seed": p, "p_width": p.bit_length(), "q": q,
                  "q_width": q.bit_length(), "width_drop": 2,
                  "surplus_relays": 2, "prepended_units": 2,
                  "normalized_parent_changes": [1, 1], "histories": histories}
    else:
        raise RuntimeError("registered ancestry-word predicate undecided")
    (HERE / "surplus-ancestry-word-verification.json").write_text(
        json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "histories"}), flush=True)


if __name__ == "__main__":
    main()
