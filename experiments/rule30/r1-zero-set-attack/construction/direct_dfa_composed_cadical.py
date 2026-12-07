"""Persistent CaDiCaL continuation with exact axis-only observation cuts.

The old shared clause pool is retained semantically. Global composed
outputs add only sixty variables to the fixed N5/T4/q14 class. Existing
periodicity failures seed at most one new clause per reachable axis core.
"""
from __future__ import annotations
import argparse
import ctypes
import gc
import gzip
import hashlib
import json
from pathlib import Path
import time

import ijson

from pysat.solvers import Cadical195
from direct_dfa_check import HERE, check_centre, check_gates
from direct_dfa_observation import observe, add_observation_cut
from direct_dfa_composed_observation import add_composed_base, add_composed_cut, axis_cut_specification
from direct_dfa_lean_path_cegis import build_base, save_report, GATE_PRODUCT_BOUND
from direct_dfa_path_cegis import make_cut, replay, write_proof


def read_streamed_report(path):
    """Avoid a multi-gigabyte temporary decoded JSON string.

    Keep arbitrary-size integers exact. The saved schema's only decimal
    fields are elapsed seconds in these three positions; converting them
    matches json.load's float semantics without touching proof integers.
    """
    opener = gzip.open if str(path).endswith('.gz') else open
    report = {}
    with opener(path, 'rb') as stream:
        for key, item in ijson.kvitems(stream, '', use_float=False):
            if key == 'seconds':
                item = float(item)
            elif key == 'caps' and 'seconds' in item:
                item['seconds'] = float(item['seconds'])
            elif key == 'candidate_models':
                for candidate in item:
                    if 'seconds' in candidate:
                        candidate['seconds'] = float(candidate['seconds'])
            report[key] = item
    return report


def import_checkpoint(synth, previous):
    assert (previous['states'], previous['period'], previous['spatial'], previous['rule']) == (5, 4, 14, 30)
    assert previous['shared_observation_selectors'] and previous['raw_output_nonconstant_prune']
    candidates = previous['candidate_models'][:]
    paths, observations, composed, order = [], [], [], []
    for entry in previous['refinement_order']:
        kind = entry['kind']
        if kind == 'observation':
            old = previous['observation_cuts'][entry['index']]
            candidate = old['candidate']
            fresh = add_observation_cut(synth, candidates[candidate]['observation'], candidates[candidate]['model'],
                                        len(observations), share_selectors=True)
            record = dict(candidate=candidate, clauses=fresh, added_variables=0)
            assert record == {**old, 'clauses': [tuple(c) for c in old['clauses']]}
            observations.append(old)
            order.append(dict(kind=kind, index=len(observations)-1))
        elif kind == 'composed':
            old = previous['composed_observation_cuts'][entry['index']]
            candidate = old['candidate']
            record = dict(candidate=candidate, **add_composed_cut(synth, candidates[candidate]['model'],
                                                                 candidates[candidate]['observation']))
            assert record == {**old, 'clauses': [tuple(c) for c in old['clauses']]}
            composed.append(old)
            order.append(dict(kind=kind, index=len(composed)-1))
        else:
            assert kind == 'path'
            old = previous['counterexamples'][entry['index']]
            violation = dict(kind=old['kind'], time=old['time'])
            if old['kind'] == 'gate':
                violation.update(space=old['space'], values=[p['output_value'] for p in old['paths']])
            cut = make_cut(synth, candidates[old['candidate']]['model'], violation, old['candidate'])
            assert cut == old
            synth.cnf.add(*cut['clause'])
            paths.append(old)
            order.append(dict(kind=kind, index=len(paths)-1))
    return candidates, paths, observations, composed, order


def run(args):
    output = HERE / args.output
    assert not output.exists()
    synth = build_base(raw_output_prune=True)
    assert len(synth.cnf.variables) == 2028
    composition_base = add_composed_base(synth)
    assert len(synth.cnf.variables) == 2088 and len(composition_base) == 321
    seed_variables, seed_clauses = len(synth.cnf.variables), len(synth.cnf.clauses)
    previous = read_streamed_report(args.resume)
    candidates, paths, observations, composed, order = import_checkpoint(synth, previous)
    del previous
    gc.collect()
    imported = dict(candidates=len(candidates), paths=len(paths), observations=len(observations), composed=len(composed))
    axes = {tuple(tuple(e) for e in record['axis_guard']) for record in composed}
    for candidate, item in enumerate(candidates):
        result, model = item['observation'], item['model']
        if result['aperiodic']:
            continue
        key = tuple((q, a, model['transitions'][q][a]) for q in result['reachable_axis_states'] for a in (0, 2))
        if key in axes:
            continue
        record = dict(candidate=candidate, **add_composed_cut(synth, model, result))
        # An all-diagonal axis produces exactly the old axis-only cut,
        # so its clause may already be present in the imported pool.
        # Retain its semantic record even when it adds no fresh clause.
        composed.append(record)
        order.append(dict(kind='composed', index=len(composed)-1))
        axes.add(key)
    base_variables, base_clauses = len(synth.cnf.variables), len(synth.cnf.clauses)
    seeded_composed = len(composed)
    print(json.dumps(dict(initialized=True, solver='cadical195', variables=base_variables,
                          clauses=base_clauses, imported=imported, seeded_composed_cuts=seeded_composed)), flush=True)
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
                candidates.append(dict(model=model, observation=observation, seconds=time.monotonic()-started))
                if not observation['aperiodic']:
                    record = dict(candidate=index, **add_composed_cut(synth, model, observation))
                    fresh = record['clauses']
                    assert fresh
                    composed.append(record)
                    order.append(dict(kind='composed', index=len(composed)-1))
                else:
                    centre = check_centre(model)
                    if not centre['valid']:
                        pending = [dict(kind='centre', time=centre['time'])]
                    else:
                        gates = check_gates(model, 30, args.closure_cap, args.batch)
                        assert gates['states'] <= GATE_PRODUCT_BOUND
                        if args.closure_cap >= GATE_PRODUCT_BOUND:
                            assert gates['valid'] is not None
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
                assert len(synth.cnf.variables) == 2088
                solver.append_formula(fresh)
            now = time.monotonic()
            if now-last_update >= 10:
                statistics = solver.accum_stats()
                print(json.dumps(dict(progress=True, solver='cadical195', candidates=len(candidates),
                                      path_cuts=len(paths), old_observation_cuts=len(observations),
                                      composed_cuts=len(composed), variables=len(synth.cnf.variables),
                                      clauses=len(synth.cnf.clauses), chunks=chunks,
                                      conflicts=statistics['conflicts'], seconds=now-started)), flush=True)
                last_update = now
        else:
            status, reason = None, 'time cap'
        statistics = solver.accum_stats()
    elapsed = time.monotonic()-started
    checked = replay(synth, candidates, paths)
    report = dict(evidence='C' if status is not None else 'M',
                  backend='composed exact axis observation clauses and deterministic path clauses',
                  solver='cadical195', solve_chunks=chunks, solver_statistics=statistics,
                  states=5, period=4, spatial=14, rule=30, bound_mode='msb',
                  canonical_state_numbering=True, nonzero_clock_required=True,
                  exact_unbounded_observation_test=True, long_witness_circuit=False,
                  uniform_gate_product_bound=GATE_PRODUCT_BOUND,
                  shared_observation_selectors=True, raw_output_nonconstant_prune=True,
                  composed_observation=True, composed_base_clauses=composition_base,
                  imported_ground_cuts=0, seed_ground_gates=224, seed_centre_equations=7,
                  semantic_resume_source=str(args.resume),
                  semantic_resume_file_sha256=hashlib.sha256(args.resume.read_bytes()).hexdigest(),
                  imported_counts=imported, seeded_composed_cuts=seeded_composed,
                  caps=dict(seconds=args.seconds, closure_states=args.closure_cap, gate_batch=args.batch,
                            conflicts_per_solve_chunk=args.conflict_chunk),
                  seed_variables=seed_variables, seed_clauses=seed_clauses,
                  base_variables=base_variables, base_clauses=base_clauses,
                  variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses),
                  candidate_count=len(candidates), path_cut_count=len(paths), observation_cut_count=len(observations),
                  composed_observation_cut_count=len(composed),
                  seconds=elapsed, sat=status, reason=reason, cut_replay=checked,
                  candidate_models=candidates, counterexamples=paths, observation_cuts=observations,
                  composed_observation_cuts=composed, refinement_order=order)
    if certificate:
        report['certificate'] = certificate
    if status is False:
        report.update(write_proof(synth, proof, output.stem))
    save_report(output, report)
    print(json.dumps({key: val for key, val in report.items() if key not in (
        'candidate_models', 'counterexamples', 'observation_cuts', 'composed_observation_cuts',
        'refinement_order', 'certificate', 'composed_base_clauses')}, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--resume', type=Path, required=True)
    parser.add_argument('--seconds', type=float, default=180)
    parser.add_argument('--conflict-chunk', type=int, default=2000)
    parser.add_argument('--batch', type=int, default=32)
    parser.add_argument('--closure-cap', type=int, default=500000)
    parser.add_argument('--output', default='direct-dfa-composed-R30-N5-T4-q14-cadical180.json.gz')
    run(parser.parse_args())
