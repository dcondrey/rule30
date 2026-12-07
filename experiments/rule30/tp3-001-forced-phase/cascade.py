"""Exact pin cascade on the left half-line under a period-three centre schedule.

Usage: PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with python-sat python -B cascade.py [M]

Left coordinates: x_t(j) is cell -(j+1) at time t, x_t(-1) = c_t (the centre).
Rule 30: x_(t+1)(j) = x_t(j+1) XOR (x_t(j) OR x_t(j-1)).
Rule 210: x_(t+1)(j) = x_t(j+1) XOR (NOT x_t(j) AND x_t(j-1)).
A pin fixes x_t(0) at a phase; '*' leaves it free.  Over the triangle t + j < M the
variables are x_0(0..M-1) (an arbitrary row), every cell is Tseitin-encoded, and a
cell is reported forced to v when x_t(j) = 1-v is UNSAT.  Forcing is exact (SAT),
so it captures every GF(2)-affine and nonlinear consequence of the pins inside
the triangle.  Writes cascade.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent

SCHEDULES = {
    # name: (rule, centre word from phase 0, pins on x_t(0) at phases 0,1,2; None = free)
    "r30_001_old": (30, (0, 0, 1), (None, None, 1)),
    "r30_001_forced": (30, (0, 0, 1), (0, None, 1)),
    "r30_011": (30, (0, 1, 1), (None, 0, 1)),
    "r210_001_old": (210, (0, 0, 1), (None, None, 0)),
    "r210_011": (210, (0, 1, 1), (None, 1, 0)),
    "r210_001_forced": (210, (0, 0, 1), (1, 1, 0)),
    "r210_011_forced": (210, (0, 1, 1), (0, 1, 0)),
}


class CNF:
    def __init__(self):
        self.n = 0
        self.clauses = []
        self.true = self.new()
        self.clauses.append([self.true])

    def new(self):
        self.n += 1
        return self.n

    def const(self, b):
        return self.true if b else -self.true

    def OR(self, a, b):
        z = self.new()
        self.clauses += [[-a, z], [-b, z], [a, b, -z]]
        return z

    def AND(self, a, b):
        z = self.new()
        self.clauses += [[a, -z], [b, -z], [-a, -b, z]]
        return z

    def XOR(self, a, b):
        z = self.new()
        self.clauses += [[-a, -b, -z], [a, b, -z], [a, -b, z], [-a, b, z]]
        return z


def build(rule, word, pins, M, start_phase=0):
    f = CNF()
    cells = {}
    for j in range(M):
        cells[(0, j)] = f.new()
    for t in range(M - 1):
        c = word[(start_phase + t) % 3]
        cells[(t, -1)] = f.const(c)
        for j in range(M - t - 1):
            left = cells[(t, j + 1)]
            mid = cells[(t, j)]
            right = cells[(t, j - 1)]
            if rule == 30:
                m = f.OR(mid, right)
            else:
                m = f.AND(-mid, right)
            cells[(t + 1, j)] = f.XOR(left, m)
    for t in range(M):
        p = pins[(start_phase + t) % 3]
        if p is not None:
            v = cells[(t, 0)]
            f.clauses.append([v] if p else [-v])
    return f, cells


def forced_table(rule, word, pins, M):
    f, cells = build(rule, word, pins, M)
    table = {}
    with Solver(name="cd19", bootstrap_with=f.clauses) as s:
        if not s.solve():
            return None
        for (t, j), v in cells.items():
            if j < 0:
                continue
            can1 = s.solve(assumptions=[v])
            can0 = s.solve(assumptions=[-v])
            table[(t, j)] = None if (can0 and can1) else (1 if can1 else 0)
    return table


def summarize(table, M):
    first_one = {}
    forced_cells = {}
    for (t, j), v in sorted(table.items()):
        if v is not None:
            forced_cells.setdefault(j, []).append([t, v])
            if v == 1 and j not in first_one:
                first_one[j] = t
    cols = list(range(M))
    return {
        "columns_with_forced_one": sorted(first_one),
        "first_forced_one_time": {str(j): first_one[j] for j in sorted(first_one)},
        "columns_without_forced_one_below": [j for j in cols if j not in first_one and j < M // 2],
        "forced_cells_by_column": {str(j): forced_cells[j] for j in sorted(forced_cells) if j < 16},
    }


def main():
    M = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    out = {"date": "2026-10-07", "triangle": f"t + j < {M}", "runs": {}}
    for name, (rule, word, pins) in SCHEDULES.items():
        table = forced_table(rule, word, pins, M)
        if table is None:
            out["runs"][name] = {"unsat": True}
            print(name, "UNSAT triangle")
            continue
        s = summarize(table, M)
        out["runs"][name] = s
        print(name, "forced-one columns:", s["columns_with_forced_one"][:30])
        print("   first times:", list(s["first_forced_one_time"].items())[:20])
    (HERE / "cascade.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
