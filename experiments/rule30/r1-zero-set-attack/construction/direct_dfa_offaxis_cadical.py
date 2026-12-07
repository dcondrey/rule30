"""N4/R<=3/T40/q8 depth3 construction diagnostic.

The prefix gates are uniform necessary constraints.  Every proposed
certificate must still pass the complete all-coordinate Rule30 checker
and the exact eventual-centre/aperiodic-mask predicate.
"""
import argparse
import ctypes
import json
import time

from pysat.solvers import Cadical195
from direct_dfa_offaxis_encoding import HERE, build
from direct_dfa_odd_phase_observation import classify
from direct_dfa_prefix_gates import check_prefix_depth
from direct_dfa_check import check_gates
from direct_dfa_path_cegis import make_cut, replay, write_proof
from direct_dfa_lean_path_cegis import save_report


def run(args):
    destination = HERE/args.output
    assert not destination.exists()
    synth, base = build(4, 3, 30)
    assert (len(synth.cnf.variables), len(synth.cnf.clauses)) == (7956, 74395)
    bound = 4**4*8*40*8
    assert bound == 655360
    print(json.dumps(dict(initialized=True, base=base)), flush=True)
    candidates, cuts = [], []
    started = update = time.monotonic()
    status, reason, certificate, proof = None, 'time cap', None, None
    chunks = 0
    with Cadical195(bootstrap_with=sorted(synth.cnf.clauses), with_proof=True) as solver:
        while time.monotonic()-started < args.seconds:
            solver.conf_budget(2000)
            status = solver.solve_limited()
            chunks += 1
            if status is False:
                reason = 'UNSAT'
                assert ctypes.CDLL(None).fflush(None) == 0
                proof = solver.get_proof()
                break
            if status is True:
                assignment = set(solver.get_model())
                model = synth.extract(assignment)
                observation = classify(model)
                assert observation['R1_countermodel_observation']
                assert observation['axis_order'] == list(range(len(observation['axis_order'])))
                assert len(observation['axis_order']) <= 3
                prefix_check = check_prefix_depth(model, 3, 30)
                assert prefix_check['valid']
                index = len(candidates)
                candidates.append(dict(model=model, observation=observation, prefix_check=prefix_check,
                                       seconds=time.monotonic()-started))
                gates = check_gates(model, 30, bound, args.batch)
                assert gates['valid'] is not None and gates['states'] <= bound
                if gates['valid']:
                    certificate = dict(model=model, observation=observation, prefix_check=prefix_check, gates=gates)
                    reason = 'complete Rule30 closure and exact R1 countermodel observation'
                    print(json.dumps(dict(complete_candidate=True, certificate=certificate)), flush=True)
                    break
                fresh = []
                for failure in gates['failures']:
                    cut = make_cut(synth, model, dict(kind='gate', **failure), index)
                    assert all(lit in assignment for lit in cut['implicant'])
                    assert all(abs(lit) <= 1345 for lit in cut['clause'])
                    clause = tuple(cut['clause'])
                    if clause not in synth.cnf.clauses:
                        fresh.append(clause)
                    synth.cnf.add(*clause)
                    cuts.append(cut)
                assert fresh and len(synth.cnf.variables) == 7956
                solver.append_formula(fresh)
            now = time.monotonic()
            if now-update >= 10:
                print(json.dumps(dict(progress=True, seconds=now-started, candidates=len(candidates),
                                      cuts=len(cuts), clauses=len(synth.cnf.clauses),
                                      conflicts=solver.accum_stats()['conflicts'], chunks=chunks)), flush=True)
                update = now
        else:
            status, reason = None, 'time cap'
        statistics = solver.accum_stats()
    elapsed = time.monotonic()-started
    result = dict(evidence='M', states=4, maximum_axis_states=3, period=40, spatial=8, rule=30,
                  prefix_depth=3, base_specification=base, arbitrary_offaxis_transitions=True,
                  arbitrary_eventual_centre_period=True, no_clock_variables=True,
                  base_variables=base['variables'], base_clauses=base['clauses'],
                  variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses),
                  seconds=elapsed, caps=dict(seconds=args.seconds, batch=args.batch, conflicts_per_chunk=2000),
                  candidate_count=len(candidates), path_cut_count=len(cuts), sat=status, reason=reason,
                  solver_statistics=statistics, cut_replay=replay(synth, candidates, cuts),
                  complete_gate_bound=bound, candidate_models=candidates, counterexamples=cuts,
                  scope='Only the fullN4/axisR<=3/T40/q8 class; finite prefix gates do not establish closure.')
    if certificate:
        result['certificate'] = certificate
        result['evidence'] = 'C'
    save_report(destination, result)
    if status is False:
        result.update(write_proof(synth, proof, destination.stem))
        result['evidence'] = 'C'
        save_report(destination, result)
    print(json.dumps({k:v for k,v in result.items()
                      if k not in ('candidate_models', 'counterexamples', 'certificate')}, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seconds', type=float, default=300)
    parser.add_argument('--batch', type=int, default=32)
    parser.add_argument('--output', default='direct-dfa-offaxis-R30-N4-R3-T40-q8-depth3-cadical300.json.gz')
    run(parser.parse_args())
