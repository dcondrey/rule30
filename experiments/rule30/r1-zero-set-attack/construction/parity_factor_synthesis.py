"""Exact local-factor synthesis from every parity-supported Rule 90 row.

Unknown output g(t mod T,x mod q,local input window).  Complete finite
enumeration of all parity-supported radius-(R+1) contexts enforces the
Rule 30 identity uniformly, rather than on a sampled space-time patch.
Centre g is phase-constant on every symmetric window whose centre is zero;
at phase T-1, x=1 output is the corresponding Rule 90 input bit.

A SAT model would be independently truth-table checked before retention.
UNSAT excludes only the stated finite lookup class.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
from threading import Timer
import time

from pysat.solvers import Glucose3
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r1-isolated-column'))
from drat_trim import drat_trim

HERE = Path(__file__).resolve().parent


def patterns(radius: int, phase: int, xclass: int):
    positions = [j + radius for j in range(-radius, radius + 1) if (xclass + j - phase) % 2 == 0]
    for assignment in range(1 << len(positions)):
        yield sum(((assignment >> bit) & 1) << pos for bit, pos in enumerate(positions))


def contexts(radius: int, period: int, spatial: int, ids: dict):
    mask = (1 << (2 * radius + 1)) - 1
    for phase in range(period):
        for xclass in range(spatial):
            for source in patterns(radius + 1, phase, xclass):
                a = ids[phase, (xclass - 1) % spatial, source & mask]
                b = ids[phase, xclass, (source >> 1) & mask]
                c = ids[phase, (xclass + 1) % spatial, (source >> 2) & mask]
                next_source = (source ^ (source >> 2)) & mask
                d = ids[(phase + 1) % period, xclass, next_source]
                yield phase, xclass, source, (a, b, c, d)


def instance(radius: int, period: int, spatial: int, output_rule: int = 30):
    assert period % 2 == 0 and spatial % 2 == 0
    ids = {}
    for phase in range(period):
        for xclass in range(spatial):
            for source in patterns(radius, phase, xclass):
                ids[phase, xclass, source] = len(ids) + 1
    clocks = [len(ids) + phase + 1 for phase in range(period)]
    clauses = set()
    def add(clause):
        unique = set(clause)
        if not any(-literal in unique for literal in unique):
            clauses.add(tuple(sorted(unique)))
    count_contexts = 0
    for _, _, _, (a, b, c, d) in contexts(radius, period, spatial, ids):
        count_contexts += 1
        for left, centre, right in itertools.product((0, 1), repeat=3):
            wanted = (output_rule >> (4 * left + 2 * centre + right)) & 1
            add([-a if left else a, -b if centre else b, -c if right else c, d if wanted else -d])
    centre_windows = 0
    for phase in range(period):
        for source in patterns(radius, phase, 0):
            if ((source >> radius) & 1) == 0 and all(
                ((source >> (radius - j)) & 1) == ((source >> (radius + j)) & 1)
                for j in range(1, radius + 1)
            ):
                g = ids[phase, 0, source]
                add([-g, clocks[phase]])
                add([g, -clocks[phase]])
                centre_windows += 1
    add([-clocks[-1]])
    for source in patterns(radius, period - 1, 1):
        g = ids[period - 1, 1, source]
        add([g if ((source >> radius) & 1) else -g])
    return ids, clocks, sorted(clauses), count_contexts, centre_windows


def verify(radius: int, period: int, spatial: int, ids: dict, clocks: list, model: set):
    for _, _, _, (a, b, c, d) in contexts(radius, period, spatial, ids):
        assert (d in model) == ((a in model) ^ ((b in model) or (c in model)))
    clock = [int(v in model) for v in clocks]
    for phase in range(period):
        for source in patterns(radius, phase, 0):
            if ((source >> radius) & 1) == 0 and all(
                ((source >> (radius - j)) & 1) == ((source >> (radius + j)) & 1)
                for j in range(1, radius + 1)
            ):
                assert int(ids[phase, 0, source] in model) == clock[phase]
    assert clock[-1] == 0
    for source in patterns(radius, period - 1, 1):
        assert int(ids[period - 1, 1, source] in model) == ((source >> radius) & 1)
    def rule90(t, x):
        if t < abs(x) or (t + x) % 2:
            return 0
        return int(not (((t + x) // 2) & ((t - x) // 2)))
    def value(t, x):
        pattern = sum(rule90(t, x + j) << (j + radius) for j in range(-radius, radius + 1))
        return int(ids[t % period, x % spatial, pattern] in model)
    for t in range(64):
        for x in range(-128, 129):
            assert value(t + 1, x) == (value(t, x - 1) ^ (value(t, x) | value(t, x + 1)))
        if t >= 1:
            assert value(t, 0) == clock[t % period]
        if t % period == period - 1:
            assert value(t, 1) == rule90(t, 1)
    return clock


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--period", type=int, default=4)
    parser.add_argument("--spatial", type=int, default=14)
    parser.add_argument("--max-radius", type=int, default=4)
    parser.add_argument("--seconds", type=int, default=60)
    args = parser.parse_args()
    directory = HERE / "parity-factor-certificates"
    directory.mkdir(exist_ok=True)
    output = HERE / f"parity-factor-T{args.period}-q{args.spatial}.json"
    assert not output.exists(), "Preserve previous outputs."
    result = {
        "evidence": "C", "period": args.period, "spatial_period": args.spatial,
        "quantifier": "every parity-supported Rule90 row, all spatial/temporal phases",
        "scope": "UNSAT excludes only the indicated finite-radius lookup class.", "radii": [],
    }
    for radius in range(1, args.max_radius + 1):
        start = time.monotonic()
        ids, clocks, clauses, ncontexts, ncentre = instance(radius, args.period, args.spatial)
        with Glucose3(bootstrap_with=clauses, with_proof=True) as solver:
            timer = Timer(args.seconds, solver.interrupt)
            timer.start()
            try:
                sat = solver.solve_limited(expect_interrupt=True)
            finally:
                timer.cancel()
            record = {
                "radius": radius, "sat": sat, "variables": len(ids) + len(clocks),
                "lookup_variables": len(ids), "clauses": len(clauses),
                "complete_rule_contexts": ncontexts, "centre_windows": ncentre,
                "seconds": time.monotonic() - start,
            }
            if sat:
                model = set(solver.get_model())
                clock = verify(radius, args.period, args.spatial, ids, clocks, model)
                record.update(
                    verified=True, clock="".join(map(str, clock)),
                    lookup=[{"phase": t, "x_class": x, "pattern": s, "value": int(v in model)} for (t, x, s), v in ids.items()],
                )
            elif sat is False:
                stem = f"T{args.period}-q{args.spatial}-R{radius}"
                cnf = directory / (stem + ".cnf")
                drup = directory / (stem + ".drup")
                log = directory / (stem + ".drat-trim.log")
                proof = solver.get_proof()
                cnf.write_text(f"p cnf {len(ids) + len(clocks)} {len(clauses)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in clauses))
                drup.write_text("\n".join(proof) + "\n")
                checked = subprocess.run(
                    [drat_trim(), str(cnf), str(drup)],
                    capture_output=True, text=True, timeout=args.seconds,
                )
                log.write_text(checked.stdout + checked.stderr)
                assert checked.returncode == 0 and "s VERIFIED" in checked.stdout
                record.update(proof_verified=True, files={str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest() for p in (cnf, drup, log)})
            result["radii"].append(record)
            output.write_text(json.dumps(result, indent=2) + "\n")
            print(json.dumps({k: v for k, v in record.items() if k not in ("lookup", "files")}), flush=True)
            if sat is not False:
                break


if __name__ == "__main__":
    main()
