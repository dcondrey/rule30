"""Spatially periodic families of temporal-pair graph extension certificates.

For each spatial type j, every path in E_j must have an exact Rule 30 right
lift in E_(j+1).  This is a language-surjectivity condition, not a relation
equating any two columns.  Two observable loops in E_0 would allow an
aperiodic selector and hence a full counterdiagram by repeated extension.
"""
from __future__ import annotations
import argparse
from collections import deque
import hashlib
import itertools
import json
from pathlib import Path
import sys
import subprocess
import time
from drat_trim import drat_trim

sys.dont_write_bytecode = True
from pysat.solvers import Glucose3
from markov_extension_sat import Formula, local, write_proof

HERE = Path(__file__).resolve().parent


def build(width, clock, length, rule):
    period = len(clock)
    assert width >= 1 and length >= 2*period and length % period == 0
    assert 0 in clock
    cnf = Formula()
    legal = [(s, v) for s in range(4) for v in range(4)
             if any(local(s >> 1, s & 1, d, rule) == (v & 1) for d in (0, 1))]
    E = {(j, p, s, v): cnf.var(('E', j, p, s, v))
         for j in range(width) for p in range(period) for s, v in legal}
    for (j, p, s, v), variable in E.items():
        cnf.add(-variable, *(E[j, (p+1) % period, v, w] for a, w in legal if a == v))
    cycles = [[cnf.var(('cycle', branch, t)) for t in range(length)] for branch in range(2)]
    cnf.add(-cycles[0][0], cycles[1][0])
    cnf.add(cycles[0][0], -cycles[1][0])
    for cycle in cycles:
        for t in range(length):
            p, pp = t % period, (t+1) % period
            for a, b in itertools.product((0, 1), repeat=2):
                guards = [-cycle[t] if a else cycle[t],
                          -cycle[(t+1) % length] if b else cycle[(t+1) % length]]
                target = E.get((0, p, 2*clock[p]+a, 2*clock[pp]+b))
                cnf.add(*(guards + ([] if target is None else [target])))
    cnf.add(*(cnf.xor(cycles[0][t], cycles[1][t], ('difference', t))
              for t in range(1, length) if clock[t % period] == 0))
    return cnf, E, cycles


def inclusion(source, target, period, rule):
    """Exact inclusion, with finite-prefix lift subsets of the right bit."""
    outgoing = {(p, s): sorted(v for pp, ss, v in source if (pp, ss) == (p, s))
                for p in range(period) for s in range(4)}
    assert all(outgoing[(p+1) % period, v] for p, s, v in source)
    starts = [(p, s, 3) for p in range(period) for s in range(4) if outgoing[p, s]]
    paths = {state: [state[1]] for state in starts}
    queue = deque(starts)
    while queue:
        p, s, possible = state = queue.popleft()
        for v in outgoing[p, s]:
            following = 0
            for d in (0, 1):
                if not (possible >> d) & 1 or local(s >> 1, s & 1, d, rule) != (v & 1):
                    continue
                for dd in (0, 1):
                    if (p, 2*(s & 1)+d, 2*(v & 1)+dd) in target:
                        following |= 1 << dd
            if not following:
                return dict(surjective=False, start_phase=(p-len(paths[state])+1) % period,
                            source_path=paths[state]+[v], subset_states=len(paths))
            successor = ((p+1) % period, v, following)
            if successor not in paths:
                paths[successor] = paths[state]+[v]
                queue.append(successor)
    return dict(surjective=True, subset_states=len(paths))


def add_cut(cnf, E, cut, number, width, period, rule):
    j, phase, path = cut['spatial_type'], cut['start_phase'], cut['source_path']
    disabled = [-E[j, (phase+i) % period, path[i], path[i+1]] for i in range(len(path)-1)]
    right = [cnf.var(('right_lift', number, t)) for t in range(len(path))]
    before = set(cnf.clauses)
    for i, (s, v) in enumerate(zip(path, path[1:])):
        p = (phase+i) % period
        for d in (0, 1):
            if local(s >> 1, s & 1, d, rule) != (v & 1):
                cnf.add(*disabled, -right[i] if d else right[i])
            for dd in (0, 1):
                target = E.get(((j+1) % width, p, 2*(s & 1)+d, 2*(v & 1)+dd))
                guards = disabled + [-right[i] if d else right[i],
                                     -right[i+1] if dd else right[i+1]]
                cnf.add(*(guards + ([] if target is None else [target])))
    return sorted(cnf.clauses-before)


def finite_lifts(path, phase, target, period, rule):
    """Independent DFS replay of a failed inclusion prefix."""
    states = [(d,) for d in (0, 1)]
    for i, (s, v) in enumerate(zip(path, path[1:])):
        states = [prefix+(dd,) for prefix in states for dd in (0, 1)
                  if local(s >> 1, s & 1, prefix[-1], rule) == (v & 1)
                  and ((phase+i) % period, 2*(s & 1)+prefix[-1], 2*(v & 1)+dd) in target]
        # Only final right bits matter; keeping one witness avoids exponential work.
        states = list({prefix[-1]: prefix for prefix in states}.values())
    return states


def run(args):
    clock = tuple(map(int, args.clock))
    period = len(clock)
    length = args.length or 2*period
    stem = f'spatial-W{args.width}-C{args.clock}-B{length}-R{args.rule}'
    output = HERE / f'markov-extension-{stem}.json'
    assert not output.exists()
    cnf, E, cycles = build(args.width, clock, length, args.rule)
    started = time.monotonic()
    cuts, certificate = [], None
    sat, reason = None, 'iteration cap'
    with Glucose3(bootstrap_with=sorted(cnf.clauses)) as solver:
        for iteration in range(args.iterations):
            if time.monotonic()-started >= args.seconds:
                reason = 'time cap'
                sat = None
                break
            # Individual instances are small. A solver conflict budget is
            # separate from the outer elapsed-time and iteration limits.
            solver.conf_budget(args.conflicts)
            sat = solver.solve_limited()
            if sat is not True:
                reason = 'UNSAT' if sat is False else 'conflict cap'
                break
            model = set(solver.get_model())
            assert all(any(v in model for v in c) for c in cnf.clauses)
            graphs = [{key[1:] for key, variable in E.items() if key[0] == j and variable in model}
                      for j in range(args.width)]
            checks = [inclusion(graphs[j], graphs[(j+1) % args.width], period, args.rule)
                      for j in range(args.width)]
            if all(result['surjective'] for result in checks):
                words = [[int(v in model) for v in cycle] for cycle in cycles]
                assert words[0][0] == words[1][0]
                assert any(words[0][t] != words[1][t]
                           for t in range(length) if clock[t % period] == 0)
                for word in words:
                    assert all((t % period, 2*clock[t % period]+word[t],
                                2*clock[(t+1) % period]+word[(t+1) % length]) in graphs[0]
                               for t in range(length))
                certificate = dict(graphs=[sorted(g) for g in graphs], checks=checks,
                                   centre_clock=args.clock, neighbour_cycles=words)
                reason = 'verified graph candidate'
                break
            new_clauses = []
            for j, result in enumerate(checks):
                if result['surjective']:
                    continue
                result['spatial_type'] = j
                result['source_graph'] = sorted(graphs[j])
                result['target_graph'] = sorted(graphs[(j+1) % args.width])
                assert not finite_lifts(result['source_path'], result['start_phase'],
                                        graphs[(j+1) % args.width], period, args.rule)
                new_clauses.extend(add_cut(cnf, E, result, len(cuts), args.width, period, args.rule))
                cuts.append(result)
            solver.append_formula(new_clauses)
        else:
            sat = None
    report = dict(evidence='C', spatial_types=args.width, centre_clock=args.clock,
                  cycle_length=length, rule=args.rule, variables=len(cnf.variables),
                  clauses=len(cnf.clauses), sat=sat, stop_reason=reason,
                  seconds=time.monotonic()-started, refinement_count=len(cuts),
                  cuts=cuts, certificate=certificate)
    if sat is False:
        with Glucose3(bootstrap_with=sorted(cnf.clauses), with_proof=True) as solver:
            assert solver.solve() is False
            report['proof_files'] = write_proof(cnf, solver.get_proof(), stem)
            report['proof_verified'] = True
    output.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({key: value for key, value in report.items() if key != 'cuts'}, indent=2))


def verify_saved(path):
    report = json.loads(path.read_text())
    clock = tuple(map(int, report['centre_clock']))
    width, rule, length = report['spatial_types'], report['rule'], report['cycle_length']
    cnf, E, cycles = build(width, clock, length, rule)
    for number, cut in enumerate(report['cuts']):
        source, target = set(map(tuple, cut['source_graph'])), set(map(tuple, cut['target_graph']))
        route, phase = cut['source_path'], cut['start_phase']
        assert all(((phase+i) % len(clock), a, b) in source
                   for i, (a, b) in enumerate(zip(route, route[1:])))
        assert not finite_lifts(route, phase, target, len(clock), rule)
        assert not inclusion(source, target, len(clock), rule)['surjective']
        add_cut(cnf, E, cut, number, width, len(clock), rule)
    assert (len(cnf.variables), len(cnf.clauses)) == (report['variables'], report['clauses'])
    if report['sat'] is False:
        expected = f'p cnf {len(cnf.variables)} {len(cnf.clauses)}\n'+''.join(
            ' '.join(map(str, clause))+' 0\n' for clause in sorted(cnf.clauses))
        for relative, digest in report['proof_files'].items():
            artifact = HERE / relative
            assert hashlib.sha256(artifact.read_bytes()).hexdigest() == digest
            if artifact.suffix == '.cnf':
                assert artifact.read_text() == expected
                cnf_path = artifact
            elif artifact.suffix == '.drup':
                proof_path = artifact
        checked = subprocess.run([drat_trim(), str(cnf_path), str(proof_path)],
                                 capture_output=True, text=True, timeout=60)
        assert checked.returncode == 0 and 's VERIFIED' in checked.stdout
    elif report['sat'] is True:
        certificate = report['certificate']
        graphs = list(map(lambda edges: set(map(tuple, edges)), certificate['graphs']))
        assert all(inclusion(graphs[j], graphs[(j+1) % width], len(clock), rule)['surjective']
                   for j in range(width))
        words = certificate['neighbour_cycles']
        assert words[0][0] == words[1][0]
        assert any(words[0][t] != words[1][t] for t in range(length) if clock[t % len(clock)] == 0)
        for word in words:
            assert all((t % len(clock), 2*clock[t % len(clock)]+word[t],
                        2*clock[(t+1) % len(clock)]+word[(t+1) % length]) in graphs[0]
                       for t in range(length))
    return dict(file=path.name, cuts_replayed=len(report['cuts']), sat=report['sat'], verified=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--width', type=int)
    parser.add_argument('--clock', default='01')
    parser.add_argument('--length', type=int)
    parser.add_argument('--rule', type=int, choices=(30, 90), default=30)
    parser.add_argument('--iterations', type=int, default=2000)
    parser.add_argument('--seconds', type=int, default=45)
    parser.add_argument('--conflicts', type=int, default=100000)
    parser.add_argument('--verify-existing', action='store_true')
    args = parser.parse_args()
    if args.verify_existing:
        results = [verify_saved(path) for path in sorted(HERE.glob('markov-extension-spatial-*.json'))]
        sys.path.insert(0, str(HERE.parent / 'ladder-rung2'))
        from controls import rule90_control
        print(json.dumps(dict(results=results, unchanged_rule90_control=rule90_control(6)), indent=2))
    else:
        assert args.width is not None
        run(args)
