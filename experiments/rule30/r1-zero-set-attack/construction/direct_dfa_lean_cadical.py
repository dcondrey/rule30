"""Persistent CaDiCaL195 portfolio for the shared N5/T4/q14 certificate class.

Imports only semantically regenerated observation/path refinements from an
audited checkpoint. The fixed 2028-variable map is retained. Budgeted solve
chunks preserve learned clauses; they are not solver restarts. Native proof
output is flushed before retrieval and checked against the exact final CNF.
"""
from __future__ import annotations
import argparse
import ctypes
import hashlib
import json
from pathlib import Path
import time

from pysat.solvers import Cadical195
from direct_dfa_check import HERE, check_centre, check_gates
from direct_dfa_observation import observe, add_observation_cut
from direct_dfa_lean_path_cegis import build_base, read_report, save_report, import_semantic_cuts
from direct_dfa_path_cegis import make_cut, replay, write_proof


def run(args):
    output = HERE / args.output
    assert not output.exists()
    synth = build_base(raw_output_prune=True)
    seed_variables, seed_clauses = len(synth.cnf.variables), len(synth.cnf.clauses)
    assert seed_variables == 2028 and seed_clauses == 21103
    previous = read_report(args.resume)
    assert previous['shared_observation_selectors'] and previous['raw_output_nonconstant_prune']
    candidates, paths, observations, order = import_semantic_cuts(synth, previous, share_selectors=True)
    imported_candidates, imported_paths, imported_observations = len(candidates), len(paths), len(observations)
    del previous
    base_variables, base_clauses = len(synth.cnf.variables), len(synth.cnf.clauses)
    assert base_variables == 2028
    print(json.dumps(dict(initialized=True, solver='cadical195', variables=base_variables,
                          clauses=base_clauses, imported_candidates=imported_candidates,
                          imported_paths=imported_paths, imported_observations=imported_observations)), flush=True)
    started = last_update = time.monotonic()
    status, reason, certificate, proof = None, 'time cap', None, None
    chunks = 0
    with Cadical195(bootstrap_with=sorted(synth.cnf.clauses), with_proof=True) as solver:
        while time.monotonic()-started < args.seconds:
            solver.conf_budget(args.conflict_chunk)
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
                observation = observe(model)
                index = len(candidates)
                candidates.append(dict(model=model, observation=observation,
                                       seconds=time.monotonic()-started))
                before_variables = len(synth.cnf.variables)
                if not observation['aperiodic']:
                    fresh = add_observation_cut(synth, observation, model, len(observations), share_selectors=True)
                    assert fresh
                    observations.append(dict(candidate=index, clauses=fresh, added_variables=0))
                    order.append(dict(kind='observation', index=len(observations)-1))
                else:
                    centre = check_centre(model)
                    if not centre['valid']:
                        pending = [dict(kind='centre', time=centre['time'])]
                    else:
                        gates = check_gates(model, 30, args.closure_cap, args.batch)
                        if gates['valid'] is None:
                            status, reason = None, gates['reason']
                            break
                        if gates['valid']:
                            certificate = dict(model=model, aperiodicity_witness=observation['witness'],
                                               observation=observation, centre=centre, gates=gates)
                            reason = 'verified full diagram and automatic aperiodicity'
                            break
                        pending = [dict(kind='gate', **failure) for failure in gates['failures']]
                    fresh = []
                    for failure in pending:
                        cut = make_cut(synth, model, failure, index)
                        assert all(v in assignment for v in cut['implicant'])
                        clause = tuple(cut['clause'])
                        if clause not in synth.cnf.clauses:
                            fresh.append(clause)
                        synth.cnf.add(*clause)
                        paths.append(cut)
                        order.append(dict(kind='path', index=len(paths)-1))
                    assert fresh
                assert len(synth.cnf.variables) == before_variables == 2028
                solver.append_formula(fresh)
            now = time.monotonic()
            if now-last_update >= 10:
                statistics = solver.accum_stats()
                print(json.dumps(dict(progress=True, solver='cadical195', candidates=len(candidates),
                                      path_cuts=len(paths), observation_cuts=len(observations),
                                      variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses),
                                      chunks=chunks, conflicts=statistics['conflicts'], seconds=now-started)), flush=True)
                last_update = now
        else:
            status, reason = None, 'time cap'
        statistics = solver.accum_stats()
    elapsed = time.monotonic()-started
    checked = replay(synth, candidates, paths)
    report = dict(evidence='C' if status is not None else 'M',
                  backend='lean exact observation clauses and deterministic path clauses',
                  solver='cadical195', solve_chunks=chunks, solver_statistics=statistics,
                  states=5, period=4, spatial=14, rule=30, bound_mode='msb',
                  canonical_state_numbering=True, nonzero_clock_required=True,
                  exact_unbounded_observation_test=True, long_witness_circuit=False,
                  shared_observation_selectors=True, raw_output_nonconstant_prune=True,
                  imported_ground_cuts=0, seed_ground_gates=224, seed_centre_equations=7,
                  semantic_resume_source=str(args.resume),
                  semantic_resume_file_sha256=hashlib.sha256(args.resume.read_bytes()).hexdigest(),
                  imported_candidate_count=imported_candidates, imported_path_cut_count=imported_paths,
                  imported_observation_cut_count=imported_observations,
                  caps=dict(seconds=args.seconds, closure_states=args.closure_cap, gate_batch=args.batch,
                            conflicts_per_solve_chunk=args.conflict_chunk),
                  seed_variables=seed_variables, seed_clauses=seed_clauses,
                  base_variables=base_variables, base_clauses=base_clauses,
                  variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses),
                  candidate_count=len(candidates), path_cut_count=len(paths), observation_cut_count=len(observations),
                  seconds=elapsed, sat=status, reason=reason, cut_replay=checked,
                  candidate_models=candidates, counterexamples=paths, observation_cuts=observations,
                  refinement_order=order)
    if certificate:
        report['certificate'] = certificate
    if status is False:
        report.update(write_proof(synth, proof, output.stem))
    save_report(output, report)
    print(json.dumps({key: val for key, val in report.items() if key not in (
        'candidate_models', 'counterexamples', 'observation_cuts', 'refinement_order', 'certificate')}, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--resume', type=Path, required=True)
    parser.add_argument('--seconds', type=float, default=900)
    parser.add_argument('--conflict-chunk', type=int, default=2000)
    parser.add_argument('--batch', type=int, default=32)
    parser.add_argument('--closure-cap', type=int, default=500000)
    parser.add_argument('--output', default='direct-dfa-lean-path-R30-N5-T4-q14-shared-cadical900.json.gz')
    run(parser.parse_args())
