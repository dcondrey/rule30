"""N3/base3/T3/q7 synthesis with ANY eventually periodic centre.

Exact endpoint equalities classify centre labels, and a centre-zero pair
with distinct right labels classifies masked-neighbour aperiodicity.
No clock variable, centre onset pin, or old centre constraint is retained.
Only ordinary Rule30 gate implicants are imported from the older search.
"""
from __future__ import annotations
import argparse
import hashlib
import itertools
import json
from pathlib import Path
from threading import Timer
import time

from pysat.solvers import Glucose3
from memory2_pair_extension import Formula
from direct_dfa_ternary_synthesis import TernarySynthesis, make_cut, write_proof
from direct_dfa_radix_check import HERE, value, check_gates
from radix_automatic_period_bound import endpoint_pairs


class EventualCentreSynthesis:
    onehot = TernarySynthesis.onehot
    ground_state = TernarySynthesis.ground_state
    ground_value = TernarySynthesis.ground_value
    add_gate = TernarySynthesis.add_gate

    def __init__(self):
        self.cnf = Formula()
        self.true = self.cnf.var(('true',))
        self.cnf.add(self.true)
        self.delta = [[[self.cnf.var(('delta', q, symbol, target)) for target in range(3)]
                       for symbol in range(9)] for q in range(3)]
        preceding = []
        for row in self.delta:
            for options in row:
                self.onehot(options)
                self.cnf.add(-options[2], *(old[1] for old in preceding))
                preceding.append(options)
        self.cnf.add(self.delta[0][0][0])
        self.outputs = [[[self.cnf.var(('output', p, x, q)) for q in range(3)]
                         for x in range(7)] for p in range(3)]
        # This prefix of the numbering is exactly the old true/delta/g
        # prefix, so every imported gate implicant keeps its literal IDs.
        assert len(self.cnf.variables) == 145
        self.start = [self.true, -self.true, -self.true]
        self.ground_states, self.ground_outputs = {(0, 0): self.start}, {}
        self.composed = {}
        self.selectors = {}
        for p in range(3):
            for x in (0, 1):
                for q in range(3):
                    v = self.cnf.var(('epcentre_composed', p, x, q))
                    self.composed[p, x, q] = v
                    for target in range(3):
                        transition = self.delta[q][3*p+x][target]
                        output = self.outputs[p][x][target]
                        self.cnf.add(-transition, -v, output)
                        self.cnf.add(-transition, v, -output)
            for a, b in itertools.combinations(range(3), 2):
                selector = self.cnf.var(('epcentre_pair', p, a, b))
                self.selectors[p, a, b] = selector
                self.cnf.add(-selector, -self.composed[p, 0, a])
                self.cnf.add(-selector, -self.composed[p, 0, b])
                self.cnf.add(-selector, self.composed[p, 1, a], self.composed[p, 1, b])
                self.cnf.add(-selector, -self.composed[p, 1, a], -self.composed[p, 1, b])
        self.axis_records = []
        for rest in itertools.product(range(3), repeat=8):
            entries = (0,)+rest
            axis = tuple(tuple(entries[3*q+d] for d in range(3)) for q in range(3))
            exact = endpoint_pairs(axis)
            pairs = sorted({tuple(sorted(item['states'])) for item in exact['pairs']
                            if item['states'][0] != item['states'][1]})
            guard = [-self.delta[q][3*d][axis[q][d]] for q in range(3) for d in range(3)]
            for p in range(3):
                for a, b in pairs:
                    left, right = self.composed[p, 0, a], self.composed[p, 0, b]
                    self.cnf.add(*guard, -left, right)
                    self.cnf.add(*guard, left, -right)
            self.cnf.add(*guard, *[self.selectors[p, a, b] for p in range(3) for a, b in pairs])
            self.axis_records.append(dict(axis=axis, exact=exact, unordered_pairs=pairs))

    def extract(self, assignment):
        return dict(radix=3, period=3, spatial=7,
                    transitions=[[next(v for v, lit in enumerate(options) if lit in assignment)
                                  for options in row] for row in self.delta],
                    outputs=[[[int(lit in assignment) for lit in words] for words in row]
                             for row in self.outputs])


def observation(model):
    axis = tuple(tuple(row[3*d] for d in range(3)) for row in model['transitions'])
    exact = endpoint_pairs(axis)
    witness = None
    for p in range(3):
        for item in exact['pairs']:
            a, b = item['states']
            centre = [model['outputs'][p][0][model['transitions'][q][3*p]] for q in (a, b)]
            right = [model['outputs'][p][1][model['transitions'][q][3*p+1]] for q in (a, b)]
            if centre[0] != centre[1]:
                return dict(centre_eventually_periodic=False, exact=exact)
            if not centre[0] and right[0] != right[1] and witness is None:
                n = item['witness']
                times = [3*n+p, 3*(n+exact['P'])+p]
                assert [value(model, t, 0) for t in times] == [0, 0]
                assert value(model, times[0], 1) != value(model, times[1], 1)
                witness = dict(phase=p, coarse_time=n, actual_times=times)
    return dict(centre_eventually_periodic=True, centre_onset_bound=3*exact['H'],
                centre_period_bound=3*exact['P'], masked_neighbour_aperiodic=witness is not None,
                witness=witness, exact=exact)


def build(import_source):
    synth = EventualCentreSynthesis()
    for t in range(6):
        for x in range(1, 15):
            synth.add_gate(t, x)
    seed = (len(synth.cnf.variables), len(synth.cnf.clauses))
    old = json.loads(import_source.read_text())
    imported = []
    for number, record in enumerate(old['counterexamples']):
        if record['violation']['kind'] != 'gate':
            continue
        assert all(abs(v) <= 145 for v in record['clause'])
        rebuilt = make_cut(synth, old['candidates'][record['candidate']]['model'],
                           record['violation'], record['candidate'])
        assert rebuilt == record
        synth.cnf.add(*record['clause'])
        imported.append(number)
    assert not any(name[0] in ('clock', 'pair', 'composed') for name in synth.cnf.variables)
    return synth, seed, imported


def run(args):
    source = HERE/'direct-dfa-base3-N3-T3-q7.json'
    destination = HERE/args.output
    assert not destination.exists()
    synth, seed, imported = build(source)
    base = (len(synth.cnf.variables), len(synth.cnf.clauses))
    print(json.dumps(dict(initialized=True, variables=base[0], clauses=base[1],
                          imported_gate_cuts=len(imported), old_centre_constraints_imported=0)), flush=True)
    candidates, cuts = [], []
    status, reason, certificate, proof = None, 'time cap', None, None
    started = last = time.monotonic()
    with Glucose3(bootstrap_with=sorted(synth.cnf.clauses), with_proof=True) as solver:
        timer = Timer(args.seconds, solver.interrupt)
        timer.start()
        try:
            while time.monotonic()-started < args.seconds:
                status = solver.solve_limited(expect_interrupt=True)
                if status is not True:
                    reason = 'UNSAT' if status is False else 'time cap'
                    if status is False:
                        proof = solver.get_proof()
                    break
                assignment = set(solver.get_model())
                model = synth.extract(assignment)
                obs = observation(model)
                assert obs['centre_eventually_periodic'] and obs['masked_neighbour_aperiodic']
                number = len(candidates)
                candidates.append(dict(model=model, observation=obs))
                gates = check_gates(model, 30, bad_cap=args.batch)
                assert gates['valid'] is not None and gates['product_bound'] == 13608
                if gates['valid']:
                    certificate = dict(model=model, observation=obs, gates=gates)
                    reason = 'verified full diagram, eventually periodic centre, and aperiodic zero-set neighbour'
                    break
                fresh = []
                for failure in gates['failures']:
                    violation = dict(kind='gate', **failure)
                    cut = make_cut(synth, model, violation, number)
                    assert all(lit in assignment for lit in cut['implicant'])
                    if tuple(cut['clause']) not in synth.cnf.clauses:
                        fresh.append(cut['clause'])
                    synth.cnf.add(*cut['clause'])
                    cuts.append(cut)
                assert fresh and len(synth.cnf.variables) == base[0]
                solver.append_formula(fresh)
                if time.monotonic()-last >= 10:
                    last = time.monotonic()
                    print(json.dumps(dict(progress=True, candidates=len(candidates), cuts=len(cuts),
                                          seconds=last-started)), flush=True)
            else:
                status = None
        finally:
            timer.cancel()
    for cut in cuts:
        assert make_cut(synth, candidates[cut['candidate']]['model'], cut['violation'], cut['candidate']) == cut
    report = dict(evidence='C' if status is not None else 'M',
                  radix=3, states=3, lookup_period=3, spatial=7, rule=30,
                  centre_scope='Any eventually periodic centre; no prescribed clock, period, or onset',
                  canonical_state_numbering=True, exact_upfront_observation=True,
                  seed_gates=84, centre_constraints_imported=0,
                  import_source=source.name, import_source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                  imported_gate_cut_indices=imported, seed_variables=seed[0], seed_clauses=seed[1],
                  base_variables=base[0], base_clauses=base[1], variables=len(synth.cnf.variables),
                  clauses=len(synth.cnf.clauses), seconds=time.monotonic()-started, seconds_cap=args.seconds,
                  sat=status, reason=reason, candidate_count=len(candidates), cut_count=len(cuts),
                  candidates=candidates, counterexamples=cuts, axis_records=synth.axis_records)
    if certificate:
        report['certificate'] = certificate
    destination.write_text(json.dumps(report, indent=2)+'\n')
    if status is False:
        report.update(write_proof(synth, proof, destination.stem))
        destination.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({k: v for k, v in report.items() if k not in (
        'candidates', 'counterexamples', 'axis_records', 'certificate', 'imported_gate_cut_indices')}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seconds', type=float, default=60)
    parser.add_argument('--batch', type=int, default=32)
    parser.add_argument('--output', default='direct-dfa-base3-N3-T3-q7-any-epcentre.json')
    run(parser.parse_args())
