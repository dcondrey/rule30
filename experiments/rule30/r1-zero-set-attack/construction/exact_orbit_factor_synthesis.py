"""Local-factor synthesis with exact Rule90 lone-seed context automata.

Unlike parity_factor_synthesis.py, enforce only contexts actually present
somewhere on the fixed orbit, and pin only actual fixed-column patterns.
Every context/pin set is an exact transition-closed carry computation.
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
from r90_exact_contexts import context, exact_contexts, exact_column_patterns, rule90
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r1-isolated-column'))
from drat_trim import drat_trim

HERE = Path(__file__).resolve().parent


def instance(radius, period, spatial, output_rule=30, free_polarity=False):
    source_contexts, source_metadata = exact_contexts(radius + 1, period, spatial)
    centre_patterns, centre_metadata = exact_column_patterns(radius, period, 0, exclude_t0=True)
    neighbour_patterns, neighbour_metadata = exact_column_patterns(radius, period, 1)
    mask = (1 << (2 * radius + 1)) - 1
    gates = []
    all_keys = set()
    for phase, xclass, source in sorted(source_contexts):
        keys = (
            (phase, (xclass - 1) % spatial, source & mask),
            (phase, xclass, (source >> 1) & mask),
            (phase, (xclass + 1) % spatial, (source >> 2) & mask),
            ((phase + 1) % period, xclass, (source ^ (source >> 2)) & mask),
        )
        gates.append(keys)
        all_keys.update(keys)
    ids = {key: i + 1 for i, key in enumerate(sorted(all_keys))}
    clocks = [len(ids) + p + 1 for p in range(period)]
    polarity = len(ids) + len(clocks) + 1 if free_polarity else None
    clauses = set()
    def add(clause):
        unique = set(clause)
        if not any(-literal in unique for literal in unique):
            clauses.add(tuple(sorted(unique)))
    for gate in gates:
        a, b, c, d = (ids[key] for key in gate)
        for left, centre, right in itertools.product((0, 1), repeat=3):
            wanted = (output_rule >> (4 * left + 2 * centre + right)) & 1
            add([-a if left else a, -b if centre else b, -c if right else c, d if wanted else -d])
    for (phase, source), _ in centre_patterns.items():
        g = ids[phase, 0, source]
        add([-g, clocks[phase]])
        add([g, -clocks[phase]])
    add([-clocks[-1]])
    for (phase, source), _ in neighbour_patterns.items():
        if phase == period - 1:
            g = ids[phase, 1, source]
            if polarity is None:
                add([g if (source >> radius) & 1 else -g])
            elif (source >> radius) & 1:
                add([-g, -polarity])
                add([g, polarity])
            else:
                add([-g, polarity])
                add([g, -polarity])
    metadata = dict(global_context_automaton=source_metadata, centre_pattern_automaton=centre_metadata, neighbour_pattern_automaton=neighbour_metadata)
    return ids, clocks, sorted(clauses), gates, centre_patterns, neighbour_patterns, metadata, polarity


def verify(radius, period, spatial, ids, clocks, gates, centre_patterns, neighbour_patterns, model, output_rule=30, polarity=None):
    for gate in gates:
        a, b, c, d = [int(ids[key] in model) for key in gate]
        assert d == ((output_rule >> (4 * a + 2 * b + c)) & 1)
    clock = [int(v in model) for v in clocks]
    for phase, source in centre_patterns:
        assert int(ids[phase, 0, source] in model) == clock[phase]
    assert clock[-1] == 0
    for phase, source in neighbour_patterns:
        if phase == period - 1:
            assert int(ids[phase, 1, source] in model) == (((source >> radius) & 1) ^ int(polarity in model))
    def value(t, x):
        return int(ids[t % period, x % spatial, context(t, x, radius)] in model)
    for t in range(128):
        for x in range(-256, 257):
            a, b, c = value(t, x - 1), value(t, x), value(t, x + 1)
            assert value(t + 1, x) == ((output_rule >> (4 * a + 2 * b + c)) & 1)
        if t > 0:
            assert value(t, 0) == clock[t % period]
        if t % period == period - 1:
            assert value(t, 1) == (rule90(t, 1) ^ int(polarity in model))
    return "".join(map(str, clock))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--radius", type=int, default=2)
    parser.add_argument("--period", type=int, default=4)
    parser.add_argument("--spatial", type=int, default=14)
    parser.add_argument("--seconds", type=int, default=60)
    parser.add_argument("--free-polarity", action="store_true")
    args = parser.parse_args()
    suffix = "-free-polarity" if args.free_polarity else ""
    output = HERE / f"exact-orbit-factor-R{args.radius}-T{args.period}-q{args.spatial}{suffix}.json"
    assert not output.exists(), "Preserve previous outputs."
    start = time.monotonic()
    ids, clocks, clauses, gates, centre, neighbour, metadata, polarity = instance(args.radius, args.period, args.spatial, free_polarity=args.free_polarity)
    nvars = len(ids) + len(clocks) + int(polarity is not None)
    # Positive control: Rule90 identity output must satisfy the SAME exact
    # context set and fixed-column pins.  No SAT oracle is needed for this.
    control = instance(args.radius, args.period, args.spatial, output_rule=90, free_polarity=args.free_polarity)
    cid, cclocks, cclauses, cgates, cc, cn, _, cpolarity = control
    cmodel = {v if (source >> args.radius) & 1 else -v for (_, _, source), v in cid.items()}
    cmodel.update(-v for v in cclocks)
    if cpolarity is not None:
        cmodel.add(-cpolarity)
    assert all(any(literal in cmodel for literal in clause) for clause in cclauses)
    verify(args.radius, args.period, args.spatial, cid, cclocks, cgates, cc, cn, cmodel, output_rule=90, polarity=cpolarity)
    result = dict(evidence="C", radius=args.radius, period=args.period, spatial=args.spatial,
                  variables=nvars, lookup_variables=len(ids), clauses=len(clauses), free_polarity=args.free_polarity,
                  contexts=len(gates), rule90_identity_control_verified=True, **metadata)
    with Glucose3(bootstrap_with=clauses, with_proof=True) as solver:
        timer = Timer(args.seconds, solver.interrupt)
        timer.start()
        try:
            sat = solver.solve_limited(expect_interrupt=True)
        finally:
            timer.cancel()
        result.update(sat=sat, seconds=time.monotonic()-start)
        if sat:
            model = set(solver.get_model())
            result["clock"] = verify(args.radius,args.period,args.spatial,ids,clocks,gates,centre,neighbour,model,polarity=polarity)
            result["neighbour_polarity"] = int(polarity in model)
            result["lookup"] = [dict(phase=p,xclass=x,pattern=s,value=int(v in model)) for (p,x,s),v in ids.items()]
            result["uniform_gate_verification"] = True
        elif sat is False:
            directory = HERE / "exact-orbit-factor-certificates"
            directory.mkdir(exist_ok=True)
            stem = f"R{args.radius}-T{args.period}-q{args.spatial}{suffix}"
            cnf, drup, log = [directory / (stem+extension) for extension in (".cnf", ".drup", ".drat-trim.log")]
            cnf.write_text(f"p cnf {nvars} {len(clauses)}\n"+"".join(" ".join(map(str,c))+" 0\n" for c in clauses))
            drup.write_text("\n".join(solver.get_proof())+"\n")
            checked = subprocess.run([drat_trim(),str(cnf),str(drup)],capture_output=True,text=True,timeout=args.seconds)
            log.write_text(checked.stdout+checked.stderr)
            assert checked.returncode == 0 and "s VERIFIED" in checked.stdout
            result["proof_verified"] = True
            result["files"] = {str(p.relative_to(HERE)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (cnf,drup,log)}
    output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k not in ("lookup","files")}),flush=True)


if __name__ == "__main__":
    main()
