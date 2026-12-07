"""Exact R1 automatic synthesis with uniform reachable-prefix seed gates.

Finite suffix gates are necessary preconstraints.  All-coordinate closure
and the full R1 observation predicate are still required for a certificate.
"""
import argparse
import ctypes
import json
from pathlib import Path
import time

from pysat.solvers import Cadical195
from direct_dfa_general_cadical import build_general_base
from direct_dfa_general_observation import classify_general
from direct_dfa_check import HERE, check_gates
from direct_dfa_prefix_gates import PrefixGates, check_prefix_depth
from direct_dfa_path_cegis import make_cut, replay, write_proof
from direct_dfa_lean_path_cegis import save_report


def build(kind, depth):
    if kind == 'binary':
        synth, base = build_general_base()
    else:
        from direct_dfa_odd_phase_cadical import build as odd_base
        synth, base = odd_base()
    prefix = PrefixGates(synth)
    added = prefix.add_depth(depth)
    return synth, dict(kind=kind, original=base, prefix_gates=added,
                       variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses))


def run(args):
    destination = HERE/args.output
    assert not destination.exists()
    synth, base = build(args.kind, args.depth)
    if args.kind == 'binary':
        classify = classify_general
    else:
        from direct_dfa_odd_phase_observation import classify
    bound = synth.states**4 * 8 * synth.period * synth.spatial
    print(json.dumps(dict(initialized=True, base=base, complete_gate_bound=bound)), flush=True)
    candidates, cuts = [], []
    started = update = time.monotonic()
    status, reason, certificate, proof = None, 'time cap', None, None
    with Cadical195(bootstrap_with=sorted(synth.cnf.clauses), with_proof=True) as solver:
        while time.monotonic()-started < args.seconds:
            solver.conf_budget(2000)
            status = solver.solve_limited()
            if status is False:
                reason = 'UNSAT'
                assert ctypes.CDLL(None).fflush(None) == 0
                proof = solver.get_proof()
                break
            if status:
                assignment = set(solver.get_model())
                model = synth.extract(assignment)
                observation = classify(model)
                assert observation['R1_countermodel_observation']
                prefix_check = check_prefix_depth(model, args.depth)
                assert prefix_check['valid']
                idx = len(candidates)
                candidates.append(dict(model=model, observation=observation, prefix_check=prefix_check))
                closure = check_gates(model, 30, bound, args.batch)
                assert closure['valid'] is not None and closure['states'] <= bound
                if closure['valid']:
                    certificate = dict(model=model, observation=observation, gates=closure)
                    reason = 'full all-coordinate Rule30 closure and exact R1 observation'
                    break
                fresh = []
                for failure in closure['failures']:
                    cut = make_cut(synth, model, dict(kind='gate', **failure), idx)
                    assert all(v in assignment for v in cut['implicant'])
                    clause = tuple(cut['clause'])
                    if clause not in synth.cnf.clauses:
                        fresh.append(clause)
                    synth.cnf.add(*clause)
                    cuts.append(cut)
                assert fresh
                solver.append_formula(fresh)
            now = time.monotonic()
            if now-update >= 10:
                print(json.dumps(dict(seconds=now-started, candidates=len(candidates), cuts=len(cuts),
                                      conflicts=solver.accum_stats()['conflicts'])), flush=True)
                update = now
        else:
            status, reason = None, 'time cap'
        stats = solver.accum_stats()
    elapsed = time.monotonic()-started
    result = dict(evidence='M', kind=args.kind, prefix_depth=args.depth,
                  states=synth.states, period=synth.period, spatial=synth.spatial, rule=30,
                  base_specification=base, base_variables=base['variables'], base_clauses=base['clauses'],
                  variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses),
                  seconds=elapsed, caps=dict(seconds=args.seconds, batch=args.batch, conflicts_per_chunk=2000),
                  candidate_count=len(candidates), path_cut_count=len(cuts), sat=status, reason=reason,
                  solver_statistics=stats, cut_replay=replay(synth,candidates,cuts),
                  complete_gate_bound=bound, candidate_models=candidates, counterexamples=cuts,
                  scope='Only the stated automatic class; finite prefix constraints are necessary, not full closure.')
    if certificate:
        result['certificate'] = certificate
        result['evidence'] = 'C'
    save_report(destination, result)
    if status is False:
        result.update(write_proof(synth, proof, destination.stem))
        result['evidence'] = 'C'
        save_report(destination, result)
    print(json.dumps({k:v for k,v in result.items() if k not in ('candidate_models','counterexamples','certificate')},indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kind', choices=['binary','odd'], default='binary')
    parser.add_argument('--depth', type=int, default=3)
    parser.add_argument('--seconds', type=float, default=60)
    parser.add_argument('--batch', type=int, default=32)
    parser.add_argument('--output', required=True)
    run(parser.parse_args())
