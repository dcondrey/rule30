"""Resume the same complete binary automatic class with conjugated gate cuts.

All old failed-coordinate clauses remain in the pool.  An axis-first renaming
of each old source model yields additional necessary clauses at those SAME
coordinates.  No old centre or observation constraint is imported.  The
optional Rule30-only tail prune is a separately proved necessary condition.
"""
from __future__ import annotations
import argparse
from collections import OrderedDict
import ctypes
import gc
import gzip
import hashlib
import json
from pathlib import Path
import time

from pysat.solvers import Cadical195
from direct_dfa_axis_canonical import rename_model
from direct_dfa_check import HERE, check_gates
from direct_dfa_general_cadical import CATALOG, build_general_base, file_hash
from direct_dfa_general_observation import classify_general
from direct_dfa_lean_path_cegis import save_report, GATE_PRODUCT_BOUND
from direct_dfa_or_tail_prune import add_nonzero_tail_prune
from direct_dfa_path_cegis import make_cut, replay, write_proof
from streamed_report import load_streamed


def update_digest(digest, item):
    digest.update((json.dumps(item, separators=(',', ':'))+'\n').encode())


def checked_source(path):
    print(json.dumps(dict(progress='loading provenance dependency', source=str(path))), flush=True)
    source = load_streamed(path)
    provenance = json.loads(path.with_name(path.name+'.provenance.json').read_text())
    assert source.raw_sha256 == provenance['raw_sha256']
    assert source.raw_bytes == provenance['raw_bytes']
    assert (source['states'], source['period'], source['spatial'], source['rule']) == (5,4,14,30)
    return source, dict(source=str(path), source_raw_sha256=source.raw_sha256,
                        source_gzip_sha256=file_hash(path), source_raw_bytes=source.raw_bytes)


def checked_rename(model):
    """Full-table conjugacy proves equality for every finite coordinate word."""
    renamed, order = rename_model(model)
    assert sorted(order) == list(range(5)) and order[0] == 0
    for new in range(5):
        for symbol in range(4):
            assert order[renamed['transitions'][new][symbol]] == model['transitions'][order[new]][symbol]
        for phase in range(4):
            for spatial in range(14):
                assert renamed['outputs'][phase][spatial][new] == model['outputs'][phase][spatial][order[new]]
    return renamed, order


def failure_from_cut(cut):
    assert cut['kind'] == 'gate'
    return dict(kind='gate', time=cut['time'], space=cut['space'],
                values=[part['output_value'] for part in cut['paths']])


def import_original_and_collect_conjugates(synth, source_path):
    """Keep conjugates separate until the WHOLE earlier broad pool is present."""
    source, metadata = checked_source(source_path)
    before = len(synth.cnf.clauses)
    variables = len(synth.cnf.variables)
    canonical_clauses = set()
    cache = OrderedDict()
    checked = set()
    changed = set()
    raw_digest, canonical_digest, permutation_digest = (hashlib.sha256() for _ in range(3))
    imported = ignored = renamed_records = 0
    last_update = time.monotonic()
    for index, old in enumerate(source['counterexamples']):
        if old['kind'] == 'centre':
            ignored += 1
            continue
        candidate = old['candidate']
        if candidate not in cache:
            model = source['candidate_models'][candidate]['model']
            renamed, order = checked_rename(model)
            cache[candidate] = (model, renamed, order)
            if len(cache) > 128:
                cache.popitem(last=False)
            if candidate not in checked:
                checked.add(candidate)
                changed.update([candidate] if order != list(range(5)) else [])
                update_digest(permutation_digest, [candidate, order])
        model, renamed, order = cache[candidate]
        failure = failure_from_cut(old)
        original = make_cut(synth, model, failure, candidate)
        assert original == old
        assert all(abs(literal) <= 381 for literal in original['clause'])
        synth.cnf.add(*original['clause'])
        update_digest(raw_digest, [index, original['clause']])
        conjugate = make_cut(synth, renamed, failure, candidate)
        assert [p['output_value'] for p in conjugate['paths']] == failure['values']
        assert all(abs(literal) <= 381 for literal in conjugate['clause'])
        # Verify each coordinate path, not merely its final output.
        for old_path, new_path in zip(original['paths'], conjugate['paths']):
            assert order[new_path['final_state']] == old_path['final_state']
            for old_step, new_step in zip(old_path['steps'], new_path['steps']):
                assert old_step['symbol'] == new_step['symbol']
                assert old_step['source'] == order[new_step['source']]
                assert old_step['target'] == order[new_step['target']]
        canonical_clauses.add(tuple(conjugate['clause']))
        update_digest(canonical_digest, [index, conjugate['clause']])
        imported += 1
        renamed_records += int(order != list(range(5)))
        if time.monotonic()-last_update >= 10:
            print(json.dumps(dict(progress='ordinary import and conjugate replay', imported=imported,
                                  canonical_unique=len(canonical_clauses), checked_models=len(checked))), flush=True)
            last_update = time.monotonic()
    assert len(synth.cnf.variables) == variables
    metadata.update(source_candidate_count=source['candidate_count'],
                    source_path_cut_count=source['path_cut_count'],
                    imported_gate_records=imported, ignored_centre_records=ignored,
                    ignored_observation_records=source['observation_cut_count'],
                    fresh_original_gate_clauses=len(synth.cnf.clauses)-before,
                    original_gate_stream_sha256=raw_digest.hexdigest(),
                    canonical_gate_stream_sha256=canonical_digest.hexdigest(),
                    model_permutation_stream_sha256=permutation_digest.hexdigest(),
                    checked_gate_models=len(checked), renamed_gate_models=len(changed),
                    renamed_gate_records=renamed_records,
                    distinct_canonical_gate_clauses=len(canonical_clauses),
                    transition_conjugacy_entries=20*len(checked),
                    output_conjugacy_entries=280*len(checked),
                    every_original_record_rebuilt=True,
                    every_conjugate_path_replayed=True,
                    no_old_clock_centre_observation_or_naming_constraints=True)
    source.close()
    del source, cache
    gc.collect()
    return canonical_clauses, metadata


def import_broad_checkpoint(synth, path, original_source_sha):
    source, metadata = checked_source(path)
    assert source['arbitrary_eventual_centre_period']
    assert source['semantic_gate_import']['source_raw_sha256'] == original_source_sha
    assert source['sat'] is None
    before, variables = len(synth.cnf.clauses), len(synth.cnf.variables)
    digest = hashlib.sha256()
    imported = 0
    last_update = time.monotonic()
    for index, old in enumerate(source['counterexamples']):
        model = source['candidate_models'][old['candidate']]['model']
        rebuilt = make_cut(synth, model, failure_from_cut(old), old['candidate'])
        assert rebuilt == old and all(abs(literal) <= 381 for literal in rebuilt['clause'])
        synth.cnf.add(*rebuilt['clause'])
        update_digest(digest, [index, rebuilt['clause']])
        imported += 1
        if time.monotonic()-last_update >= 10:
            print(json.dumps(dict(progress='broad checkpoint gate import', imported=imported)), flush=True)
            last_update = time.monotonic()
    assert len(synth.cnf.variables) == variables
    assert len(synth.cnf.clauses) == source['clauses']
    metadata.update(imported_gate_records=imported,
                    source_candidate_count=source['candidate_count'],
                    fresh_gate_clauses=len(synth.cnf.clauses)-before,
                    gate_stream_sha256=digest.hexdigest(),
                    complete_old_broad_cnf_rebuilt=True)
    source.close()
    del source
    gc.collect()
    return metadata


def build_resume(args):
    synth, base = build_general_base()
    canonical_clauses, old = import_original_and_collect_conjugates(synth, args.gate_source)
    checkpoint = import_broad_checkpoint(synth, args.checkpoint, old['source_raw_sha256'])
    old_broad_clauses = len(synth.cnf.clauses)
    new_canonical = sorted(canonical_clauses-synth.cnf.clauses)
    digest = hashlib.sha256()
    for clause in new_canonical:
        synth.cnf.add(*clause)
        update_digest(digest, clause)
    old.update(canonical_clauses_already_in_complete_broad_pool=len(canonical_clauses)-len(new_canonical),
               fresh_canonical_clauses=len(new_canonical),
               fresh_canonical_clause_sorted_stream_sha256=digest.hexdigest())
    del canonical_clauses, new_canonical
    gc.collect()
    before_prune = len(synth.cnf.clauses)
    records = 0
    if args.nonzero_tail:
        with gzip.open(CATALOG, 'rt') as stream:
            for line in stream:
                add_nonzero_tail_prune(synth, json.loads(line))
                records += 1
    metadata = dict(base_specification=base, original_gate_import=old,
                    broad_checkpoint_import=checkpoint,
                    previous_complete_broad_clauses=old_broad_clauses,
                    rule30_nonzero_tail_prune=args.nonzero_tail,
                    prune_catalog_records=records,
                    fresh_prune_clauses=len(synth.cnf.clauses)-before_prune,
                    variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses))
    return synth, metadata


def run(args):
    destination = HERE/args.output
    assert not destination.exists()
    synth, imported = build_resume(args)
    producer_path = destination.with_name(destination.name.removesuffix('.json.gz')+'-producer.json')
    producer_path.write_text(json.dumps(imported, indent=2)+'\n')
    print(json.dumps(dict(producer_checks_pass=True, **imported), indent=2), flush=True)
    if args.prepare_only:
        return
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
                    print(json.dumps(dict(verified_full_diagram=True, certificate=certificate)), flush=True)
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
                  backend='complete-axis general R1 predicate; canonical gate conjugates; optional Rule30 tail prune',
                  states=5, period=4, spatial=14, rule=30, solver='cadical195',
                  arbitrary_eventual_centre_period=True, no_clock_variables=True,
                  no_early_centre_equations=True, complete_axis_catalog=True,
                  axis_first_state_naming=True, endpoint_forests=True,
                  uniform_gate_product_bound=GATE_PRODUCT_BOUND,
                  semantic_resume_import=imported,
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
        pending = destination.with_name(destination.name.removesuffix('.json.gz')+'-proof-pending.json.gz')
        save_report(pending, dict(report, evidence='M', proof_verification_pending=True,
                                  reason='UNSAT solver result; independent DRUP check pending'))
        report.update(write_proof(synth, proof, destination.stem))
    save_report(destination, report)
    print(json.dumps({k:v for k,v in report.items() if k not in ('candidate_models','counterexamples','certificate')}, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--gate-source', type=Path, required=True)
    parser.add_argument('--checkpoint', type=Path, required=True)
    parser.add_argument('--seconds', type=float, default=300)
    parser.add_argument('--conflict-chunk', type=int, default=2000)
    parser.add_argument('--batch', type=int, default=32)
    parser.add_argument('--closure-cap', type=int, default=500000)
    parser.add_argument('--nonzero-tail', action='store_true')
    parser.add_argument('--prepare-only', action='store_true')
    parser.add_argument('--output', default='direct-dfa-general-R30-N5-T4-q14-canonical-gates-cadical300.json.gz')
    run(parser.parse_args())
