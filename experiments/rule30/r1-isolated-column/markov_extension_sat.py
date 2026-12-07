"""Finite surjective right-extension certificates for temporal pair graphs.

The online certificate is sufficient: a right-bit choice may inspect the
current input edge, then every next input edge has a legal continuation.
It does not exhaust strategies requiring longer lookahead.  Independent
subset-automaton verification is required for every SAT graph.
"""
from __future__ import annotations
import argparse
from collections import deque
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
from threading import Timer
import sys
import time
from drat_trim import drat_trim

sys.dont_write_bytecode = True
from pysat.solvers import Glucose3

HERE = Path(__file__).resolve().parent
LADDER = HERE.parent / 'ladder' / 'ladder.py'
assert hashlib.sha256(LADDER.read_bytes()).hexdigest() == '589ab8443e8e61a604561823335d1066eeac5d6b093800a70e8d4a1f943ff96e'
sys.path.insert(0, str(LADDER.parent))
from ladder import FWD


def local(left, centre, right, rule=30):
    return (rule >> (4*left+2*centre+right)) & 1


assert all(local(a, b, c, rule) == FWD[rule](a, b, c)
           for rule in (30, 90) for a, b, c in itertools.product((0, 1), repeat=3))


class Formula:
    def __init__(self):
        self.variables = {}
        self.clauses = set()

    def var(self, name):
        if name not in self.variables:
            self.variables[name] = len(self.variables)+1
        return self.variables[name]

    def add(self, *literals):
        values = set(literals)
        if not any(-v in values for v in values):
            self.clauses.add(tuple(sorted(values)))

    def conjunction(self, a, b):
        v = self.var(('and', a, b))
        self.add(-v, a)
        self.add(-v, b)
        self.add(v, -a, -b)
        return v

    def xor(self, a, b, name):
        v = self.var(name)
        for aa, bb in itertools.product((0, 1), repeat=2):
            self.add(-a if aa else a, -b if bb else b, v if aa ^ bb else -v)
        return v


def build(length, online=True, rule=30, centre_word='01'):
    phase_period = len(centre_word)
    centre = list(map(int, centre_word))
    assert set(centre) == {0, 1} and length >= 2*phase_period and length % phase_period == 0
    cnf = Formula()
    legal = [(s, v) for s in range(4) for v in range(4)
             if any(local(s >> 1, s & 1, d, rule) == (v & 1) for d in (0, 1))]
    E = {(p, s, v): cnf.var(('E', p, s, v))
         for p in range(phase_period) for s, v in legal}
    # Removing dead vertices never changes an infinite path language.
    # Requiring nonblocking edges makes later inclusion counterexamples
    # actual prefixes of infinite source paths.
    for (p, s, v), variable in E.items():
        cnf.add(-variable, *(E[((p+1) % phase_period, v, w)] for a, w in legal if a == v))
    W = {}
    if online:
        for (p, s, v), edge in E.items():
            choices = []
            for d in (0, 1):
                if local(s >> 1, s & 1, d, rule) != (v & 1):
                    continue
                variable = cnf.var(('W', p, s, v, d))
                W[p, s, v, d] = variable
                choices.append(variable)
                cnf.add(-variable, edge)
            cnf.add(-edge, *choices)
        for (p, s, v, d), witness in W.items():
            for a, w in legal:
                if a != v:
                    continue
                following_edge = E[(p+1) % phase_period, v, w]
                choices = []
                for dd in (0, 1):
                    next_witness = W.get(((p+1) % phase_period, v, w, dd))
                    target_edge = E.get((p, 2*(s & 1)+d, 2*(v & 1)+dd))
                    if next_witness is not None and target_edge is not None:
                        choices.append(cnf.conjunction(next_witness, target_edge))
                cnf.add(-witness, -following_edge, *choices)
    cycles = [[cnf.var(('cycle', branch, t)) for t in range(length)]
              for branch in range(2)]
    cnf.add(-cycles[0][0], cycles[1][0])
    cnf.add(cycles[0][0], -cycles[1][0])
    for variables in cycles:
        for t in range(length):
            p, next_p = t % phase_period, (t+1) % phase_period
            left, right = variables[t], variables[(t+1) % length]
            for a, b in itertools.product((0, 1), repeat=2):
                guards = [-left if a else left, -right if b else right]
                edge = E.get((p, 2*centre[p]+a, 2*centre[next_p]+b))
                cnf.add(*(guards + ([] if edge is None else [edge])))
    differences = [cnf.xor(cycles[0][t], cycles[1][t], ('observable_difference', t))
                   for t in range(1, length) if centre[t % phase_period] == 0]
    cnf.add(*differences)
    return cnf, E, W, cycles


def inclusion(edges, rule=30, phase_period=2):
    """Exact infinite-path inclusion for nonblocking phase-labelled graphs.

    A state retains the source pair and every possible current right bit.
    An empty successor gives a shortest unliftable source path.  Nonempty
    subsets along every finite prefix imply an infinite lift by Koenig.
    """
    outgoing = {(p, s): sorted(v for pp, ss, v in edges if (pp, ss) == (p, s))
                for p in range(phase_period) for s in range(4)}
    for p, s, v in edges:
        assert outgoing[(p+1) % phase_period, v]
    starts = [(p, s, 3) for p in range(phase_period) for s in range(4) if outgoing[p, s]]
    paths = {state: [state[1]] for state in starts}
    queue = deque(starts)
    while queue:
        p, s, possible = state = queue.popleft()
        for v in outgoing[p, s]:
            following = 0
            for d in (0, 1):
                if not ((possible >> d) & 1) or local(s >> 1, s & 1, d, rule) != (v & 1):
                    continue
                for dd in (0, 1):
                    if (p, 2*(s & 1)+d, 2*(v & 1)+dd) in edges:
                        following |= 1 << dd
            if not following:
                return dict(surjective=False, start_phase=(p-len(paths[state])+1) % phase_period,
                            source_path=paths[state]+[v], subset_states=len(paths))
            successor = ((p+1) % phase_period, v, following)
            if successor not in paths:
                paths[successor] = paths[state]+[v]
                queue.append(successor)
    return dict(surjective=True, subset_states=len(paths))


def verify(cnf, E, W, cycles, model, rule=30, centre_word='01'):
    phase_period = len(centre_word)
    centre = list(map(int, centre_word))
    assert all(any(v in model for v in clause) for clause in cnf.clauses)
    edges = {key for key, v in E.items() if v in model}
    active_witnesses = {key for key, v in W.items() if v in model}
    for p, s, v in edges:
        if W:
            assert any((p, s, v, d) in active_witnesses for d in (0, 1))
    for p, s, v, d in active_witnesses:
        assert local(s >> 1, s & 1, d, rule) == (v & 1)
        for pp, vv, w in edges:
            if (pp, vv) == ((p+1) % phase_period, v):
                assert any(((p+1) % phase_period, v, w, dd) in active_witnesses and
                           (p, 2*(s & 1)+d, 2*(v & 1)+dd) in edges for dd in (0, 1))
    words = [[int(v in model) for v in cycle] for cycle in cycles]
    assert words[0][0] == words[1][0]
    assert any(words[0][t] != words[1][t] for t in range(1, len(words[0])) if centre[t % phase_period] == 0)
    for word in words:
        for t, bit in enumerate(word):
            assert (t % phase_period, 2*centre[t % phase_period]+bit,
                    2*centre[(t+1) % phase_period]+word[(t+1) % len(word)]) in edges
    independent = inclusion(edges, rule, phase_period)
    assert independent['surjective']
    return dict(edges=sorted(edges), witnesses=sorted(active_witnesses),
                centre_word=centre_word*(len(words[0])//phase_period), neighbour_cycles=words,
                independent_projection_check=independent)


def write_proof(cnf, proof, stem):
    directory = HERE / 'markov-extension-certificates'
    directory.mkdir(exist_ok=True)
    cnf_path, proof_path, log_path = [directory / (stem+suffix) for suffix in ('.cnf', '.drup', '.log')]
    cnf_path.write_text(f'p cnf {len(cnf.variables)} {len(cnf.clauses)}\n'+
                        ''.join(' '.join(map(str, c))+' 0\n' for c in sorted(cnf.clauses)))
    proof_path.write_text('\n'.join(proof)+'\n')
    checked = subprocess.run([drat_trim(), str(cnf_path), str(proof_path)],
                             text=True, capture_output=True, timeout=60)
    log_path.write_text(checked.stdout+checked.stderr)
    assert checked.returncode == 0 and 's VERIFIED' in checked.stdout
    return {str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in (cnf_path, proof_path, log_path)}


def add_counterexample(cnf, E, counterexample, number):
    """If the source path remains enabled, require an exact finite lift.

    Nonblocking E means every enabled source path has an infinite source
    continuation. Therefore every right-surjective graph satisfies each
    refinement; this is not an extra online-strategy assumption.
    """
    path, phase = counterexample['source_path'], counterexample['start_phase']
    phase_period = 1+max(p for p, s, v in E)
    source_edges = [E[(phase+i) % phase_period, path[i], path[i+1]] for i in range(len(path)-1)]
    disabled_path = [-edge for edge in source_edges]
    right = [cnf.var(('counterexample_right', number, t)) for t in range(len(path))]
    before = set(cnf.clauses)
    for i, (s, v) in enumerate(zip(path, path[1:])):
        p = (phase+i) % phase_period
        for d in (0, 1):
            if local(s >> 1, s & 1, d) != (v & 1):
                cnf.add(*disabled_path, -right[i] if d else right[i])
            for dd in (0, 1):
                target = E.get((p, 2*(s & 1)+d, 2*(v & 1)+dd))
                guards = disabled_path + [-right[i] if d else right[i],
                                           -right[i+1] if dd else right[i+1]]
                cnf.add(*(guards + ([] if target is None else [target])))
    return sorted(cnf.clauses-before)


def run_cegis(args, output, stem):
    cnf, E, W, cycles = build(args.length, online=False, centre_word=args.centre)
    started = time.monotonic()
    counterexamples = []
    certificate = None
    sat = None
    reason = 'iteration cap'
    with Glucose3(bootstrap_with=sorted(cnf.clauses)) as solver:
        timer = Timer(args.seconds, solver.interrupt)
        timer.start()
        try:
            for iteration in range(args.iterations):
                sat = solver.solve_limited(expect_interrupt=True)
                if sat is not True:
                    reason = 'UNSAT' if sat is False else 'time cap'
                    break
                model = set(solver.get_model())
                edges = {key for key, v in E.items() if v in model}
                result = inclusion(edges, phase_period=len(args.centre))
                if result['surjective']:
                    certificate = verify(cnf, E, W, cycles, model, centre_word=args.centre)
                    reason = 'verified certificate'
                    break
                counterexamples.append(result)
                solver.append_formula(add_counterexample(cnf, E, result, iteration))
            else:
                sat = None
        finally:
            timer.cancel()
    report = dict(evidence='C', temporal_phase_period=len(args.centre), centre_word=args.centre, cycle_length=args.length,
                  certificate_class='exact phase-labelled memory-one pair graph projection',
                  variables=len(cnf.variables), clauses=len(cnf.clauses), sat=sat,
                  seconds=time.monotonic()-started, stop_reason=reason,
                  refinement_count=len(counterexamples), counterexamples=counterexamples)
    if certificate:
        report['certificate'] = certificate
    elif sat is False:
        # Obtain a self-contained proof against the final refined CNF.
        with Glucose3(bootstrap_with=sorted(cnf.clauses), with_proof=True) as solver:
            timer = Timer(args.seconds, solver.interrupt)
            timer.start()
            try:
                certified_sat = solver.solve_limited(expect_interrupt=True)
            finally:
                timer.cancel()
            assert certified_sat is False
            report['proof_files'] = write_proof(cnf, solver.get_proof(), stem)
            report['proof_verified'] = True
    output.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'counterexamples'}, indent=2))


def rule90_check():
    cnf, E, W, cycles = build(4, rule=90)
    with Glucose3(bootstrap_with=sorted(cnf.clauses)) as solver:
        assert solver.solve()
        certificate = verify(cnf, E, W, cycles, set(solver.get_model()), rule=90)
    return dict(rule=90, sat=True, variables=len(cnf.variables), clauses=len(cnf.clauses),
                certificate=certificate, frozen_truth_table_verified=True)


def verify_saved(args, output):
    report = json.loads(output.read_text())
    cnf, E, W, cycles = build(args.length, online=not args.cegis, centre_word=args.centre)
    if args.cegis:
        for number, counterexample in enumerate(report['counterexamples']):
            add_counterexample(cnf, E, counterexample, number)
    assert len(cnf.variables) == report['variables']
    assert len(cnf.clauses) == report['clauses']
    expected = f'p cnf {len(cnf.variables)} {len(cnf.clauses)}\n'+''.join(
        ' '.join(map(str, c))+' 0\n' for c in sorted(cnf.clauses))
    for relative, digest in report['proof_files'].items():
        path = HERE / relative
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
        if path.suffix == '.cnf':
            cnf_path = path
            assert path.read_text() == expected
        elif path.suffix == '.drup':
            proof_path = path
    checked = subprocess.run([drat_trim(), str(cnf_path), str(proof_path)],
                             capture_output=True, text=True, timeout=60)
    assert checked.returncode == 0 and 's VERIFIED' in checked.stdout
    control = rule90_check()
    print(json.dumps(dict(rebuilt_cnf_matches=True, proof_verified=True,
                          refinement_count=report.get('refinement_count', 0),
                          rule90_control_sat=control['sat'],
                          rule90_projection_states=control['certificate']['independent_projection_check']['subset_states'])))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--length', type=int, required=True)
    parser.add_argument('--centre', default='01')
    parser.add_argument('--seconds', type=int, default=60)
    parser.add_argument('--cegis', action='store_true')
    parser.add_argument('--iterations', type=int, default=1000)
    parser.add_argument('--verify-existing', action='store_true')
    parser.add_argument('--rule90-control', action='store_true')
    args = parser.parse_args()
    prefix = 'T2' if args.centre == '01' else f'T{len(args.centre)}-c{args.centre}'
    stem = f'{prefix}-B{args.length}-'+('cegis' if args.cegis else 'online')
    output = HERE / f'markov-extension-{stem}.json'
    if args.rule90_control:
        control = rule90_check()
        control_path = HERE / 'markov-extension-rule90-control.json'
        assert not control_path.exists()
        control_path.write_text(json.dumps(control, indent=2)+'\n')
        print(json.dumps(control, indent=2))
        return
    if args.verify_existing:
        verify_saved(args, output)
        return
    assert not output.exists()
    if args.cegis:
        run_cegis(args, output, stem)
        return
    cnf, E, W, cycles = build(args.length, centre_word=args.centre)
    started = time.monotonic()
    with Glucose3(bootstrap_with=sorted(cnf.clauses), with_proof=True) as solver:
        timer = Timer(args.seconds, solver.interrupt)
        timer.start()
        try:
            sat = solver.solve_limited(expect_interrupt=True)
        finally:
            timer.cancel()
        report = dict(evidence='C', temporal_phase_period=len(args.centre), centre_word=args.centre, cycle_length=args.length,
                      certificate_class='one-edge-lookahead temporal-pair graph extension',
                      variables=len(cnf.variables), clauses=len(cnf.clauses), sat=sat,
                      seconds=time.monotonic()-started)
        if sat:
            report['certificate'] = verify(cnf, E, W, cycles, set(solver.get_model()), centre_word=args.centre)
        elif sat is False:
            report['proof_files'] = write_proof(cnf, solver.get_proof(), stem)
            report['proof_verified'] = True
    output.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
