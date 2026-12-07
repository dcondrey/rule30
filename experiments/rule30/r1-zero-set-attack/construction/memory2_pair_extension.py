"""Exact offline synthesis of memory-two temporal-pair extension graphs.

A vertex is two consecutive symbols s=(left,current); E_p(a,b,c) is
an overlapping triple.  Right-surjectivity is checked by a finite subset
automaton, not by a local online choice of the next right bit.  Every
refinement is a necessary finite-path lift.  UNSAT excludes only this
specified phase/cycle certificate class; a resource limit proves nothing.
"""
from __future__ import annotations

import argparse
from collections import deque
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys
from threading import Timer
import time
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r1-isolated-column'))
from drat_trim import drat_trim

sys.dont_write_bytecode = True
from pysat.solvers import Glucose3

HERE = Path(__file__).resolve().parent
LADDER = HERE.parents[1] / 'ladder' / 'ladder.py'
assert hashlib.sha256(LADDER.read_bytes()).hexdigest() == '589ab8443e8e61a604561823335d1066eeac5d6b093800a70e8d4a1f943ff96e'
sys.path.insert(0, str(LADDER.parent))
from ladder import FWD


def local(a, b, c, rule=30):
    return (rule >> (4*a + 2*b + c)) & 1


assert all(local(*bits, rule) == FWD[rule](*bits)
           for rule in (30, 90) for bits in itertools.product((0, 1), repeat=3))


class Formula:
    def __init__(self):
        self.variables = {}
        self.clauses = set()

    def var(self, name):
        if name not in self.variables:
            self.variables[name] = len(self.variables) + 1
        return self.variables[name]

    def add(self, *literals):
        clause = set(literals)
        if not any(-v in clause for v in clause):
            self.clauses.add(tuple(sorted(clause)))

    def xor(self, a, b, name):
        out = self.var(name)
        for aa, bb in itertools.product((0, 1), repeat=2):
            self.add(-a if aa else a, -b if bb else b,
                     out if aa ^ bb else -out)
        return out


def legal_pairs(rule):
    return [(a, b) for a in range(4) for b in range(4)
            if any(local(a >> 1, a & 1, d, rule) == (b & 1) for d in (0, 1))]


def build(length, rule=30):
    assert length >= 4 and length % 2 == 0
    formula = Formula()
    legal = set(legal_pairs(rule))
    triples = [(a, b, c) for a, b in sorted(legal) for c in range(4)
               if (b, c) in legal]
    edges = {(p, a, b, c): formula.var(('E', p, a, b, c))
             for p in range(2) for a, b, c in triples}
    for (p, a, b, c), v in edges.items():
        formula.add(-v, *(edges[1-p, b, c, d] for d in range(4)
                         if (1-p, b, c, d) in edges))
    cycles = [[formula.var(('cycle', branch, t)) for t in range(length)]
              for branch in range(2)]
    # Sharing two initial symbols is sharing a graph vertex.  Either
    # closed walk can therefore follow either, with no seam assumption.
    for t in (0, 1):
        formula.add(-cycles[0][t], cycles[1][t])
        formula.add(cycles[0][t], -cycles[1][t])
    for cycle in cycles:
        for t in range(length):
            variables = [cycle[(t+i) % length] for i in range(3)]
            for bits in itertools.product((0, 1), repeat=3):
                key = (t % 2, *(2*((t+i) % 2)+bits[i] for i in range(3)))
                guards = [-v if bit else v for v, bit in zip(variables, bits)]
                formula.add(*guards, *([edges[key]] if key in edges else []))
    formula.add(*(formula.xor(cycles[0][t], cycles[1][t], ('difference', t))
                  for t in range(2, length, 2)))
    return formula, edges, cycles


def inclusion(active, rule=30):
    """Exact universal finite-source-path / existential-right-path check.

    The four mask bits represent (right_t,right_(t+1)).  There are at
    most 2 * len(legal_pairs) * 15 nonempty subset states.  If no empty
    subset is reached, compactness supplies an infinite lift for every
    infinite source path.  Enabled source paths extend by nonblocking.
    """
    outgoing = {(p, a, b): [] for p in range(2) for a, b in legal_pairs(rule)}
    for p, a, b, c in sorted(active):
        outgoing[p, a, b].append(c)
    assert all(outgoing[1-p, b, c] for p, a, b, c in active)
    starts = [(p, a, b, 15) for (p, a, b), values in outgoing.items() if values]
    paths = {state: (state[0], [state[1], state[2]]) for state in starts}
    queue = deque(starts)
    while queue:
        p, a, b, possible = state = queue.popleft()
        start_phase, path = paths[state]
        for c in outgoing[p, a, b]:
            following = 0
            for d0, d1 in itertools.product((0, 1), repeat=2):
                if not (possible & (1 << (2*d0+d1))):
                    continue
                if local(a >> 1, a & 1, d0, rule) != (b & 1):
                    continue
                if local(b >> 1, b & 1, d1, rule) != (c & 1):
                    continue
                for d2 in (0, 1):
                    target = (p, 2*(a & 1)+d0, 2*(b & 1)+d1, 2*(c & 1)+d2)
                    if target in active:
                        following |= 1 << (2*d1+d2)
            if not following:
                return dict(surjective=False, start_phase=start_phase,
                            source_path=path+[c], subset_states=len(paths))
            successor = (1-p, b, c, following)
            if successor not in paths:
                paths[successor] = (start_phase, path+[c])
                queue.append(successor)
    return dict(surjective=True, subset_states=len(paths))


def finite_lift_sat(active, path, phase, rule=30):
    """Independent fixed-path SAT replay using the frozen LUT directly."""
    clauses = []
    for i in range(len(path)-1):
        a, b = path[i:i+2]
        for d in (0, 1):
            if FWD[rule](a >> 1, a & 1, d) != (b & 1):
                clauses.append([-(i+1) if d else i+1])
    for i in range(len(path)-2):
        for bits in itertools.product((0, 1), repeat=3):
            target = ((phase+i) % 2, *(2*(path[i+j] & 1)+bits[j] for j in range(3)))
            if target not in active:
                clauses.append([-(i+j+1) if bits[j] else i+j+1 for j in range(3)])
    with Glucose3(bootstrap_with=clauses) as solver:
        return solver.solve()


def add_counterexample(formula, edges, counterexample, number, rule=30):
    """If every source triple remains enabled, demand one finite lift."""
    path, phase = counterexample['source_path'], counterexample['start_phase']
    disabled = [-edges[(phase+i) % 2, *path[i:i+3]] for i in range(len(path)-2)]
    right = [formula.var(('lift', number, t)) for t in range(len(path))]
    before = set(formula.clauses)
    for i in range(len(path)-1):
        a, b = path[i:i+2]
        for d in (0, 1):
            if local(a >> 1, a & 1, d, rule) != (b & 1):
                formula.add(*disabled, -right[i] if d else right[i])
    for i in range(len(path)-2):
        for bits in itertools.product((0, 1), repeat=3):
            target = ((phase+i) % 2, *(2*(path[i+j] & 1)+bits[j] for j in range(3)))
            guards = [-right[i+j] if bits[j] else right[i+j] for j in range(3)]
            formula.add(*disabled, *guards, *([edges[target]] if target in edges else []))
    return sorted(formula.clauses-before)


def verify_candidate(formula, edges, cycles, model, rule=30):
    assert all(any(v in model for v in clause) for clause in formula.clauses)
    active = {key for key, v in edges.items() if v in model}
    result = inclusion(active, rule)
    assert result['surjective']
    words = [[int(v in model) for v in cycle] for cycle in cycles]
    assert words[0][:2] == words[1][:2]
    assert words[0][::2] != words[1][::2]
    for word in words:
        for t in range(len(word)):
            assert (t % 2, *(2*((t+i) % 2)+word[(t+i) % len(word)] for i in range(3))) in active
    return dict(active_edges=sorted(active), neighbour_cycles=words,
                centre_word='01', inclusion=result)


def proof(formula, seconds, stem):
    with Glucose3(bootstrap_with=sorted(formula.clauses), with_proof=True) as solver:
        timer = Timer(seconds, solver.interrupt)
        timer.start()
        try:
            status = solver.solve_limited(expect_interrupt=True)
        finally:
            timer.cancel()
        if status is not False:
            return dict(proof_verified=False, proof_status='resource limit' if status is None else 'unexpected SAT')
        lines = solver.get_proof()
    directory = HERE / 'memory2-pair-certificates'
    directory.mkdir(exist_ok=True)
    cnf_path, drup_path, log_path = [directory / (stem+suffix) for suffix in ('.cnf', '.drup', '.log')]
    cnf_path.write_text(f'p cnf {len(formula.variables)} {len(formula.clauses)}\n'+''.join(
        ' '.join(map(str, clause))+' 0\n' for clause in sorted(formula.clauses)))
    drup_path.write_text('\n'.join(lines)+'\n')
    checked = subprocess.run([drat_trim(), str(cnf_path), str(drup_path)],
                             text=True, capture_output=True, timeout=60)
    log_path.write_text(checked.stdout+checked.stderr)
    assert checked.returncode == 0 and 's VERIFIED' in checked.stdout
    return dict(proof_verified=True, proof_files={str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
                                                 for p in (cnf_path, drup_path, log_path)})


def run(args):
    formula, edges, cycles = build(args.length, args.rule)
    started = time.monotonic()
    cuts = []
    certificate = None
    status = None
    reason = 'iteration cap'
    with Glucose3(bootstrap_with=sorted(formula.clauses)) as solver:
        timer = Timer(args.seconds, solver.interrupt)
        timer.start()
        try:
            for iteration in range(args.iterations):
                if time.monotonic()-started >= args.seconds:
                    status, reason = None, 'time cap'
                    break
                status = solver.solve_limited(expect_interrupt=True)
                if status is not True:
                    reason = 'UNSAT' if status is False else 'time cap'
                    break
                model = set(solver.get_model())
                active = {key for key, v in edges.items() if v in model}
                result = inclusion(active, args.rule)
                if result['surjective']:
                    certificate = verify_candidate(formula, edges, cycles, model, args.rule)
                    reason = 'verified certificate'
                    break
                path, phase = result['source_path'], result['start_phase']
                assert all(((phase+i) % 2, *path[i:i+3]) in active for i in range(len(path)-2))
                assert not finite_lift_sat(active, path, phase, args.rule)
                result['candidate_edges'] = sorted(active)
                new_clauses = add_counterexample(formula, edges, result, iteration, args.rule)
                # Independently check that the actual refinement rejects this
                # graph even with all fresh right bits existentially free.
                assumptions = [v if key in active else -v for key, v in edges.items()]
                with Glucose3(bootstrap_with=new_clauses) as replay:
                    assert not replay.solve(assumptions=assumptions)
                result['finite_lift_and_cut_replayed'] = True
                cuts.append(result)
                solver.append_formula(new_clauses)
            else:
                status = None
        finally:
            timer.cancel()
    report = dict(evidence='C' if status is not None else 'M', rule=args.rule,
                  centre_word='01', temporal_memory=2, cycle_length=args.length,
                  edge_variables=len(edges), variables=len(formula.variables), clauses=len(formula.clauses),
                  sat=status, stop_reason=reason, seconds=time.monotonic()-started,
                  caps=dict(seconds=args.seconds, iterations=args.iterations),
                  refinement_count=len(cuts), counterexamples=cuts)
    if certificate:
        report['certificate'] = certificate
    elif status is False:
        report.update(proof(formula, args.seconds, f'rule{args.rule}-B{args.length}'))
    output = HERE / f'memory2-pair-rule{args.rule}-B{args.length}.json'
    output.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'counterexamples'}, indent=2), flush=True)


def rule90_control():
    # Every temporal pair sequence has the uniquely determined right
    # sequence N_t = L_t XOR M_(t+1).  The full graph is right-surjective.
    _, edges, _ = build(6, rule=90)
    active = set(edges)
    result = inclusion(active, rule=90)
    assert result['surjective']
    cycles = [[0]*6, [0, 0, 1, 0, 0, 0]]
    for word in cycles:
        path = [2*(t % 2)+word[t % 6] for t in range(14)]
        assert finite_lift_sat(active, path, 0, rule=90)
        for t in range(12):
            assert (t % 2, *path[t:t+3]) in active
    report = dict(evidence='U+C', rule=90, active_edges=len(active),
                  inclusion=result, centre_word='01', neighbour_cycles=cycles,
                  exact_extension='N_t = L_t XOR M_(t+1)', frozen_truth_table_verified=True)
    (HERE / 'memory2-pair-rule90-control.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--length', type=int, default=6)
    parser.add_argument('--seconds', type=float, default=60)
    parser.add_argument('--iterations', type=int, default=1000)
    parser.add_argument('--rule', type=int, default=30, choices=(30, 90))
    parser.add_argument('--rule90-control', action='store_true')
    args = parser.parse_args()
    if args.rule90_control:
        rule90_control()
    else:
        run(args)
