"""Specified Fibonacci gap words against an actual c=011 Rule 30 cone.

All claims are finite certificates.  No finite SAT result is an infinite
realization.  New truth-table CNF; frozen cone implementations are untouched.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import time
from threading import Timer

from pysat.solvers import Glucose3
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r1-isolated-column'))
from drat_trim import drat_trim

HERE = Path(__file__).resolve().parent


def sample_times(drive: str, length: int) -> list[int]:
    answer = []
    t = 0
    while len(answer) < length:
        if drive[t % len(drive)] == "0":
            answer.append(t)
        t += 1
    return answer


def cone_cnf(drive: str, word: str, rule: int = 30):
    times = sample_times(drive, len(word))
    width = times[-1] + 1
    observed = dict(zip(times, word))
    count = width
    row = list(range(1, width + 1))
    clauses = []
    for t in range(width):
        if t in observed:
            clauses.append([row[0] if observed[t] == "1" else -row[0]])
        following = list(range(count + 1, count + len(row)))
        count += len(following)
        for x, output in enumerate(following):
            inputs = ([row[x - 1]] if x else []) + [row[x], row[x + 1]]
            for bits in itertools.product((0, 1), repeat=len(inputs)):
                left, centre, right = bits if x else (int(drive[t % len(drive)]), *bits)
                wanted = (rule >> (4 * left + 2 * centre + right)) & 1
                clause = [-v if bit else v for v, bit in zip(inputs, bits)]
                clauses.append(clause + [output if wanted else -output])
        row = following
    return width, count, clauses


def forward(drive: str, initial: str, rule: int) -> str:
    row = [int(b) for b in initial]
    output = []
    for t in range(len(initial)):
        boundary = int(drive[t % len(drive)])
        if not boundary:
            output.append(str(row[0]))
        row = [
            (boundary if x == 0 else row[x - 1])
            ^ ((row[x] | row[x + 1]) if rule == 30 else row[x + 1])
            for x in range(len(row) - 1)
        ]
    return "".join(output)


def query(drive: str, word: str, rule: int, seconds: int, proof: bool = False):
    start = time.monotonic()
    width, variables, clauses = cone_cnf(drive, word, rule)
    with Glucose3(bootstrap_with=clauses, with_proof=proof) as solver:
        timer = Timer(seconds, solver.interrupt)
        timer.start()
        try:
            sat = solver.solve_limited(expect_interrupt=True)
        finally:
            timer.cancel()
        result = {
            "sat": sat, "samples": len(word), "initial_cells": width,
            "variables": variables, "clauses": len(clauses),
            "seconds": time.monotonic() - start,
        }
        if sat:
            model = set(solver.get_model())
            initial = "".join(str(int(i in model)) for i in range(1, width + 1))
            assert forward(drive, initial, rule) == word
            result.update(initial_right_row=initial, forward_verified=True)
        elif sat is False and proof:
            return result, clauses, solver.get_proof()
        return result


def fibonacci_word(length: int, gap_a: int, gap_b: int) -> str:
    letters = "A"
    while len(letters) * 3 < length:
        letters = "".join("AB" if a == "A" else "A" for a in letters)
    return "".join("0" + "1" * (gap_a if a == "A" else gap_b) for a in letters)[:length]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=int, default=60)
    parser.add_argument("--checker", type=Path, default=None)
    args = parser.parse_args()
    directory = HERE / "fibonacci-gap-certificates"
    directory.mkdir(exist_ok=True)
    output = HERE / "fibonacci-gap-cones.json"
    assert not output.exists(), "Keep previous outputs; use a new filename for an intentional rerun."
    result = {
        "evidence": "C",
        "scope": "Specified finite Fibonacci-gap prefixes only; no infinite SAT claim.",
        "drive": "011", "morphism": {"A": "AB", "B": "A"}, "cases": [],
    }
    for gap_a, gap_b in ((2, 3), (3, 2)):
        rho = fibonacci_word(132, gap_a, gap_b)
        for phase in range(4):
            name = f"a{gap_a}b{gap_b}-shift{phase}"
            target = rho[phase:phase + 128]
            record = {"name": name, "gaps": {"A": gap_a, "B": gap_b}, "bit_shift": phase, "queries": []}
            cache = {}
            def solve(n):
                if n not in cache:
                    cache[n] = query("011", target[:n], 30, args.seconds)
                    record["queries"].append(cache[n])
                    print(json.dumps({"case": name, **{k: v for k, v in cache[n].items() if k != "initial_right_row"}}), flush=True)
                return cache[n]["sat"]
            lo = 0
            hi = None
            for length in (16, 32, 64, 128):
                sat = solve(length)
                if sat is not True:
                    if sat is False:
                        hi = length
                    else:
                        record["status"] = "timeout"
                    break
                lo = length
            if hi is not None:
                while hi - lo > 1:
                    middle = (lo + hi) // 2
                    sat = solve(middle)
                    if sat is None:
                        break
                    if sat:
                        lo = middle
                    else:
                        hi = middle
                record.update(sat_lower_bound=lo, unsat_upper_bound=hi)
                if hi - lo == 1:
                    solved = query("011", target[:hi], 30, args.seconds, proof=True)
                    assert isinstance(solved, tuple), solved
                    data, clauses, proof = solved
                    cnf = directory / (name + ".cnf")
                    drup = directory / (name + ".drup")
                    log = directory / (name + ".drat-trim.log")
                    cnf.write_text(f"p cnf {data['variables']} {len(clauses)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in clauses))
                    drup.write_text("\n".join(proof) + "\n")
                    checked = subprocess.run([str(args.checker or drat_trim()), str(cnf), str(drup)], capture_output=True, text=True, timeout=args.seconds)
                    log.write_text(checked.stdout + checked.stderr)
                    assert checked.returncode == 0 and "s VERIFIED" in checked.stdout, checked.stdout + checked.stderr
                    record.update(
                        status="shortest_prefix_unsat", shortest_infeasible_prefix=hi,
                        forbidden_prefix=target[:hi], predecessor=cache[lo],
                        proof_verified=True, certificate=data,
                        files={str(path.relative_to(HERE)): hashlib.sha256(path.read_bytes()).hexdigest() for path in (cnf, drup, log)},
                    )
            elif lo == 128:
                record.update(status="sat_through_128", longest_sat=cache[128])
            control_length = hi if hi else max(16, lo)
            record["rule90_control"] = query("011", target[:control_length], 90, args.seconds)
            assert record["rule90_control"]["sat"] is True
            result["cases"].append(record)
            output.write_text(json.dumps(result, indent=2) + "\n")
            print(json.dumps({"case": name, "status": record.get("status"), "shortest": record.get("shortest_infeasible_prefix")}), flush=True)


if __name__ == "__main__":
    main()
