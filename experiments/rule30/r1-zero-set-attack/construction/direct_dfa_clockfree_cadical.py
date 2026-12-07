"""Bounded exact synthesis in the six-state clock-free construction class."""
import argparse
import ctypes
import json
import time

from pysat.solvers import Cadical195
from direct_dfa_clockfree_encoding import HERE, build
from direct_dfa_general_observation import classify_general
from direct_dfa_prefix_gates import check_prefix_depth
from direct_dfa_check import check_gates
from direct_dfa_path_cegis import make_cut, replay, write_proof
from direct_dfa_lean_path_cegis import save_report


def run(args):
    destination = HERE/args.output
    assert not destination.exists()
    synth, base = build(30, 3)
    assert (len(synth.cnf.variables), len(synth.cnf.clauses)) == (4118, 59152)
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
                assert model['outputs'][0] == model['outputs'][1]
                observed = classify_general(model)
                assert observed['R1_countermodel_observation']
                assert observed['reachable_axis_states'] == list(range(observed['axis_size']))
                assert observed['axis_size'] <= 3
                prefix = check_prefix_depth(model, 3, 30)
                assert prefix['valid']
                index = len(candidates)
                candidates.append(dict(model=model, observation=observed, prefix_check=prefix,
                                       seconds=time.monotonic()-started))
                gates = check_gates(model, 30, 20736, args.batch)
                assert gates['valid'] is not None and gates['states'] <= 20736
                if gates['valid']:
                    certificate = dict(model=model, observation=observed, prefix_check=prefix, gates=gates)
                    reason = 'complete Rule30 closure and exact R1 countermodel observation'
                    print(json.dumps(dict(complete_candidate=True, certificate=certificate)), flush=True)
                    break
                fresh = []
                for failure in gates['failures']:
                    cut = make_cut(synth, model, dict(kind='gate', **failure), index)
                    assert all(lit in assignment for lit in cut['implicant'])
                    assert all(abs(lit) <= 157 for lit in cut['clause'])
                    clause = tuple(cut['clause'])
                    if clause not in synth.cnf.clauses:
                        fresh.append(clause)
                    synth.cnf.add(*clause)
                    cuts.append(cut)
                assert fresh and len(synth.cnf.variables) == 4118
                solver.append_formula(fresh)
            now = time.monotonic()
            if now-update >= 10:
                print(json.dumps(dict(progress=True, seconds=now-started, candidates=len(candidates),
                                      cuts=len(cuts), clauses=len(synth.cnf.clauses),
                                      conflicts=solver.accum_stats()['conflicts'], chunks=chunks)), flush=True)
                update = now
        else:
            status, reason = None, 'time cap'
        stats = solver.accum_stats()
    result = dict(evidence='M', states=6, maximum_axis_states=3, period=2, spatial=1, rule=30,
                  true_lookup_period=1, output_tables_equated=True, prefix_depth=3,
                  arbitrary_eventual_centre_period=True, no_clock_variables=True,
                  arbitrary_offaxis_transitions=True, base_specification=base,
                  base_variables=4118, base_clauses=59152,
                  variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses),
                  complete_gate_bound=20736, seconds=time.monotonic()-started,
                  caps=dict(seconds=args.seconds, batch=args.batch, conflicts_per_chunk=2000),
                  candidate_count=len(candidates), path_cut_count=len(cuts), sat=status, reason=reason,
                  solver_statistics=stats, cut_replay=replay(synth, candidates, cuts),
                  candidate_models=candidates, counterexamples=cuts,
                  scope='Only six-state clock-free presentations with reachable time axis at most three.')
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
    parser.add_argument('--seconds', type=float, default=60)
    parser.add_argument('--batch', type=int, default=32)
    parser.add_argument('--output', default='direct-dfa-clockfree-R30-N6-R3-cadical60.json.gz')
    run(parser.parse_args())
