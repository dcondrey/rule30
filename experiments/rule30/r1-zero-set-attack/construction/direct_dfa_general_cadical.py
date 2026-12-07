"""Binary N5/T4/q14 synthesis with the complete automatic R1 predicate.

Only ordinary Rule30 gate cuts are imported from the earlier pool.
Centre clocks, centre cuts, old observation clauses, and whole-alphabet
state naming are absent. Every canonical reachable axis is covered before
solving. A SAT result requires a full all-coordinate Rule30 gate closure.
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

from pysat.solvers import Cadical195
from direct_dfa_check import HERE, check_gates
from direct_dfa_axis_canonical import add_axis_canonical
from direct_dfa_general_observation import GeneralSynthesis, add_general_composition, add_catalog_record, classify_general
from direct_dfa_lean_path_cegis import save_report, GATE_PRODUCT_BOUND
from direct_dfa_path_cegis import make_cut, replay, write_proof
from streamed_report import load_streamed

CATALOG = HERE.parents[1] / 'r1-isolated-column' / 'canonical-axis-b2-N5-T4.jsonl.gz'


def file_hash(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024*1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def build_general_base(catalog=CATALOG):
    synth = GeneralSynthesis(5, 4, 14, 30)
    assert len(synth.cnf.variables) == 381
    primary_variables = dict(synth.cnf.variables)
    for t in range(8):
        for x in range(1, 29):
            synth.add_gate(t, x)
    assert not any(key[0] == 'clock' for key in synth.cnf.variables)
    naming = add_axis_canonical(synth)
    composition = add_general_composition(synth)
    digest = hashlib.sha256()
    count = forest_edges = 0
    with gzip.open(catalog, 'rb') as stream:
        for line in stream:
            digest.update(line)
            record = json.loads(line)
            added = add_catalog_record(synth, record)
            forest_edges += len(added['forest'])
            count += 1
    manifest = json.loads(catalog.with_suffix('.manifest.json').read_text())
    assert digest.hexdigest() == manifest['raw_sha256'] and count == 21091
    assert all(synth.cnf.variables[key] == v for key, v in primary_variables.items())
    return synth, dict(states=5, time_lookup_phases=4, spatial_lookup_classes=14,
                       no_clock_variables=True, no_early_centre_equations=True,
                       seed_gate_equations=224, axis_first_naming_clauses=len(naming),
                       exact_composition_clauses=len(composition),
                       catalog_source=str(catalog), catalog_raw_sha256=digest.hexdigest(),
                       catalog_records=count, total_phase_forest_edges=forest_edges,
                       variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses))


def import_ordinary_gates(synth, source_path):
    """Every imported clause is regenerated from its exact gate paths.

    The source remains a provenance dependency; its multi-gigabyte arrays
    are not duplicated in the new artifact. No centre/observation clause
    enters this base. Primary delta/g IDs are unchanged by removing clocks.
    """
    source = load_streamed(source_path)
    provenance = json.loads(source_path.with_name(source_path.name+'.provenance.json').read_text())
    assert source.raw_sha256 == provenance['raw_sha256'] and source.raw_bytes == provenance['raw_bytes']
    assert (source['states'], source['period'], source['spatial'], source['rule']) == (5, 4, 14, 30)
    before = len(synth.cnf.clauses)
    original_variables = len(synth.cnf.variables)
    digest = hashlib.sha256()
    imported = ignored = 0
    last_update = time.monotonic()
    for index, old in enumerate(source['counterexamples']):
        if old['kind'] == 'centre':
            ignored += 1
            continue
        assert old['kind'] == 'gate'
        model = source['candidate_models'][old['candidate']]['model']
        failure = dict(kind='gate', time=old['time'], space=old['space'],
                       values=[part['output_value'] for part in old['paths']])
        regenerated = make_cut(synth, model, failure, old['candidate'])
        assert regenerated == old
        assert all(abs(v) <= 381 for v in regenerated['clause'])
        synth.cnf.add(*regenerated['clause'])
        digest.update((json.dumps([index, regenerated['clause']], separators=(',', ':'))+'\n').encode())
        imported += 1
        if time.monotonic()-last_update >= 10:
            print(json.dumps(dict(progress='semantic ordinary-gate import', imported=imported,
                                  ignored_centre_cuts=ignored, source_position=index)), flush=True)
            last_update = time.monotonic()
    assert len(synth.cnf.variables) == original_variables
    metadata = dict(source=str(source_path), source_gzip_sha256=file_hash(source_path),
                    source_raw_sha256=source.raw_sha256,
                    source_candidate_count=source['candidate_count'],
                    source_path_cut_count=source['path_cut_count'],
                    imported_gate_cuts=imported, ignored_centre_cuts=ignored,
                    ignored_observation_cuts=source['observation_cut_count'],
                    imported_gate_clause_stream_sha256=digest.hexdigest(),
                    fresh_gate_clauses=len(synth.cnf.clauses)-before,
                    all_gate_records_regenerated_exactly=True,
                    no_source_clock_centre_or_observation_clause_imported=True)
    source.close()
    del source
    gc.collect()
    return metadata


def run(args):
    destination = HERE / args.output
    assert not destination.exists()
    synth, base = build_general_base()
    print(json.dumps(dict(base_built=True, **base)), flush=True)
    imported = import_ordinary_gates(synth, args.gate_source)
    print(json.dumps(dict(initialized=True, imported=imported, variables=len(synth.cnf.variables),
                          clauses=len(synth.cnf.clauses))), flush=True)
    base_variables, base_clauses = len(synth.cnf.variables), len(synth.cnf.clauses)
    candidates, paths = [], []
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
                observation = classify_general(model)
                assert observation['R1_countermodel_observation']
                assert observation['reachable_axis_states'] == list(range(observation['axis_size']))
                index = len(candidates)
                candidates.append(dict(model=model, observation=observation, seconds=time.monotonic()-started))
                gates = check_gates(model, 30, args.closure_cap, args.batch)
                assert gates['states'] <= GATE_PRODUCT_BOUND
                if args.closure_cap >= GATE_PRODUCT_BOUND:
                    assert gates['valid'] is not None
                if gates['valid'] is None:
                    status, reason = None, gates['reason']
                    break
                if gates['valid']:
                    certificate = dict(model=model, observation=observation, gates=gates)
                    reason = 'verified all-coordinate Rule30 diagram and exact R1 observation'
                    break
                fresh = []
                for failure in gates['failures']:
                    cut = make_cut(synth, model, dict(kind='gate', **failure), index)
                    assert all(v in assignment for v in cut['implicant'])
                    clause = tuple(cut['clause'])
                    if clause not in synth.cnf.clauses:
                        fresh.append(clause)
                    synth.cnf.add(*clause)
                    paths.append(cut)
                assert fresh and len(synth.cnf.variables) == base_variables
                solver.append_formula(fresh)
            now = time.monotonic()
            if now-last_update >= 10:
                stats = solver.accum_stats()
                print(json.dumps(dict(progress=True, candidates=len(candidates), new_gate_cuts=len(paths),
                                      variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses),
                                      chunks=chunks, conflicts=stats['conflicts'], seconds=now-started)), flush=True)
                last_update = now
        else:
            status, reason = None, 'time cap'
        statistics = solver.accum_stats()
    elapsed = time.monotonic()-started
    checked = replay(synth, candidates, paths)
    report = dict(evidence='C' if status is not None else 'M',
                  backend='binary complete-axis general R1 predicate with ordinary gate refinement',
                  states=5, period=4, spatial=14, rule=30, solver='cadical195',
                  arbitrary_eventual_centre_period=True, no_clock_variables=True,
                  no_early_centre_equations=True, complete_axis_catalog=True,
                  axis_first_state_naming=True, endpoint_forests=True,
                  uniform_gate_product_bound=GATE_PRODUCT_BOUND,
                  base_specification=base, semantic_gate_import=imported,
                  caps=dict(seconds=args.seconds, closure_states=args.closure_cap, gate_batch=args.batch,
                            conflicts_per_solve_chunk=args.conflict_chunk),
                  base_variables=base_variables, base_clauses=base_clauses,
                  variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses),
                  candidate_count=len(candidates), path_cut_count=len(paths),
                  solve_chunks=chunks, solver_statistics=statistics,
                  seconds=elapsed, sat=status, reason=reason, cut_replay=checked,
                  candidate_models=candidates, counterexamples=paths)
    if certificate:
        report['certificate'] = certificate
    if status is False:
        pending_path = destination.with_name(destination.name.removesuffix('.json.gz')+'-proof-pending.json.gz')
        save_report(pending_path, dict(report, evidence='M', proof_verification_pending=True,
                                       reason='UNSAT solver result; independent DRUP check pending'))
        report.update(write_proof(synth, proof, destination.stem))
    save_report(destination, report)
    print(json.dumps({k: v for k, v in report.items() if k not in ('candidate_models', 'counterexamples', 'certificate')}, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--gate-source', type=Path, required=True)
    parser.add_argument('--seconds', type=float, default=180)
    parser.add_argument('--conflict-chunk', type=int, default=2000)
    parser.add_argument('--batch', type=int, default=32)
    parser.add_argument('--closure-cap', type=int, default=500000)
    parser.add_argument('--output', default='direct-dfa-general-R30-N5-T4-q14-cadical180.json.gz')
    run(parser.parse_args())
