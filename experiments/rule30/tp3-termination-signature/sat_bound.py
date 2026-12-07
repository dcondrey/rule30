#!/usr/bin/env python3
"""Maximum pinned lifetime L(n) over x < 2^n by SAT, beyond the exhaustive census.

The left half-line is unrolled as a circuit: cell(t+1, j) = cell(t, j+1) XOR
g(cell(t, j), cell(t, j-1)) with cell(t, -1) = c_t, cells at j >= n+t fixed to
zero, g = OR for Rule 30 and g = NOT q AND r for Rule 210.  Each pin is guarded
by a selector literal, so one incremental solver answers "does some x < 2^n
survive T accepted steps" for increasing T under assumptions.

Usage: sat_bound.py [n_start] [n_stop] [seconds_per_solve] [total_seconds]
Appends rows to ``sat-bound.jsonl`` (one line per (rule, schedule, phase, n)).
"""

from __future__ import annotations

import hashlib
import json
import sys
import threading
import time
from pathlib import Path

from pysat.solvers import Glucose4

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from integer_map import SCHEDULES, lifetime  # noqa: E402


class Circuit:
    def __init__(self) -> None:
        self.n_vars = 0
        self.clauses: list[list[int]] = []

    def new(self) -> int:
        self.n_vars += 1
        return self.n_vars

    def const(self, value: bool) -> int:
        v = self.new()
        self.clauses.append([v] if value else [-v])
        return v

    def xor(self, a: int, b: int) -> int:
        z = self.new()
        self.clauses += [[-z, a, b], [-z, -a, -b], [z, -a, b], [z, a, -b]]
        return z

    def or_(self, a: int, b: int) -> int:
        z = self.new()
        self.clauses += [[-z, a, b], [z, -a], [z, -b]]
        return z

    def and_not_first(self, q: int, r: int) -> int:
        """z = (NOT q) AND r."""
        z = self.new()
        self.clauses += [[-z, -q], [-z, r], [z, q, -r]]
        return z


def build(rule: int, sched, phase: int, n: int, t_max: int):
    circ = Circuit()
    zero = circ.const(False)
    one = circ.const(True)
    x = [circ.new() for _ in range(n)]
    row = x[:]  # cell(t, j) for j < n + t
    selectors = []
    for t in range(t_max):
        c = sched[(phase + t) % 3]
        c_next = sched[(phase + t + 1) % 3]
        if c == 1:
            want = (1 - c_next) if rule == 30 else c_next
            sel = circ.new()
            circ.clauses.append([-sel, row[0] if want else -row[0]])
            selectors.append((t, sel))
        wall = one if c else zero
        width = len(row)
        nxt = []
        for j in range(width + 1):
            left = row[j + 1] if j + 1 < width else zero
            q = row[j] if j < width else zero
            r = row[j - 1] if j >= 1 else wall
            gate = circ.or_(q, r) if rule == 30 else circ.and_not_first(q, r)
            nxt.append(circ.xor(left, gate))
        row = nxt
    return circ, x, selectors


def solve_series(rule: int, name: str, phase: int, n: int, t_lo: int, t_max: int,
                 seconds: float) -> dict:
    sched = SCHEDULES[name]
    circ, x, selectors = build(rule, sched, phase, n, t_max)
    solver = Glucose4(bootstrap_with=circ.clauses)
    best = t_lo  # known lower bound (monotone in n)
    witness = None
    timed_out = False
    t0 = time.time()
    # Survival through T accepted steps requires every pin at time < T.
    for T in range(t_lo + 1, t_max + 1):
        assumptions = [sel for t, sel in selectors if t < T]
        remaining = seconds - (time.time() - t0)
        if remaining <= 0:
            timed_out = True
            break
        timer = threading.Timer(remaining, solver.interrupt)
        timer.start()
        res = solver.solve_limited(assumptions=assumptions, expect_interrupt=True)
        timer.cancel()
        solver.clear_interrupt()
        if res is None:
            timed_out = True
            break
        if res:
            model = set(v for v in solver.get_model() if v > 0)
            value = sum(1 << i for i, v in enumerate(x) if v in model)
            witness = value
            best = T
        else:
            break
    solver.delete()
    if witness is not None:
        check = lifetime(witness, phase, sched, rule, 10 * t_max)
        assert check == best, (witness, check, best)
    return {"rule": rule, "schedule": name, "phase": phase, "n": n, "L": best,
            "witness": witness, "timed_out": timed_out, "t_max": t_max,
            "seconds": round(time.time() - t0, 1)}


def main() -> None:
    n_start = int(sys.argv[1]) if len(sys.argv) > 1 else 25
    n_stop = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    per_solve = float(sys.argv[3]) if len(sys.argv) > 3 else 300.0
    total = float(sys.argv[4]) if len(sys.argv) > 4 else 3000.0
    out = HERE / "sat-bound.jsonl"
    series = [(30, "001"), (30, "011"), (210, "001"), (210, "011")]
    known: dict[tuple, int] = {}
    census = HERE / f"census-{n_start - 1}.json"
    if census.exists():  # seed the monotone lower bounds from the exhaustive census
        for r in json.loads(census.read_text())["runs"]:
            if r["schedule"] in SCHEDULES:
                known[((r["rule"], r["schedule"]), r["phase"])] = r["L_of_n"][-1]["L"]
    alive = {s: True for s in series}
    start = time.time()
    self_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    for n in range(n_start, n_stop + 1):
        for s in series:
            if not alive[s] or time.time() - start > total:
                continue
            rule, name = s
            factor = 4 if name == "001" else 3
            row_best = 0
            for phase in range(3):
                lo = known.get((s, phase), 0)
                r = solve_series(rule, name, phase, n, lo, factor * n + 30, per_solve)
                r["sha256_self"] = self_hash
                known[(s, phase)] = r["L"]
                with out.open("a") as f:
                    f.write(json.dumps(r) + "\n")
                print(r, flush=True)
                if r["timed_out"]:
                    alive[s] = False
                row_best = max(row_best, r["L"])
        if not any(alive.values()):
            break


if __name__ == "__main__":
    main()
