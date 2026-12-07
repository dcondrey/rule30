"""Bounded N3/T40/q8 exact-gate refinement with arbitrary EP centre.

The complete odd-phase observation predicate is installed before solving.
No centre word, onset, or eventual period is prescribed.  Only necessary
ordinary Rule30 gate implicants are subsequently added.
"""
import argparse
import ctypes
import hashlib
import json
from pathlib import Path
import time

from pysat.solvers import Cadical195
from direct_dfa_check import check_gates
from direct_dfa_odd_phase_encoding import HERE, observation_base
from direct_dfa_odd_phase_observation import classify, cached_lifted_relation
from direct_dfa_path_cegis import make_cut, replay, write_proof
from direct_dfa_lean_path_cegis import save_report

GATE_BOUND = 3**4 * 8 * 40 * 8


def build():
    synth, observation = observation_base()
    for t in range(40):
        for x in range(1, 17):
            synth.add_gate(t, x)
    assert not hasattr(synth, 'clock')
    return synth, dict(observation=observation, seed_gate_equations=640,
                       variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses))


def import_pool(synth, source_path):
    """Rebuild a saved exact-class pool, retaining all source dependencies.

    Candidate observations are rechecked using the cached exact relation;
    every gate implicant is regenerated from its original coordinate paths.
    Old candidate/path arrays stay in the hash-provenanced source artifact.
    """
    from streamed_report import load_streamed
    source_path = source_path.resolve()
    source = load_streamed(source_path)
    provenance = json.loads(source_path.with_name(source_path.name+'.provenance.json').read_text())
    assert source.raw_sha256 == provenance['raw_sha256'] and source.raw_bytes == provenance['raw_bytes']
    assert hashlib.sha256(source_path.read_bytes()).hexdigest() == provenance['gzip_sha256']
    assert (source['states'], source['period'], source['spatial'], source['rule']) == (3, 40, 8, 30)
    assert source['arbitrary_eventual_centre_period'] and source['no_clock_variables']
    assert source['no_early_centre_equations'] and source['complete_axis_catalog']
    ancestor = None
    if source.get('semantic_resume'):
        ancestor = import_pool(synth, Path(source['semantic_resume']['source']))
        assert ancestor == source['semantic_resume']
    assert (len(synth.cnf.variables), len(synth.cnf.clauses)) == (
        source['base_variables'], source['base_clauses'])
    last_update = time.monotonic()
    candidates_checked = 0
    for candidate in source['candidate_models']:
        # JSON records tuples as arrays.  Compare the exact serialized
        # observation rather than its incidental Python tuple/list types.
        assert json.loads(json.dumps(classify(candidate['model']))) == candidate['observation']
        candidates_checked += 1
    assert candidates_checked == source['candidate_count']
    before = len(synth.cnf.clauses)
    digest = hashlib.sha256()
    count = 0
    for old in source['counterexamples']:
        assert old['kind'] == 'gate'
        model = source['candidate_models'][old['candidate']]['model']
        violation = dict(kind='gate', time=old['time'], space=old['space'],
                         values=[item['output_value'] for item in old['paths']])
        rebuilt = make_cut(synth, model, violation, old['candidate'])
        assert rebuilt == old and all(abs(lit) <= 997 for lit in rebuilt['clause'])
        synth.cnf.add(*rebuilt['clause'])
        digest.update((json.dumps([count, rebuilt['clause']], separators=(',', ':'))+'\n').encode())
        count += 1
        if time.monotonic()-last_update >= 10:
            print(json.dumps(dict(progress='exact T40 source replay', cuts=count)), flush=True)
            last_update = time.monotonic()
    assert count == source['path_cut_count']
    assert (len(synth.cnf.variables), len(synth.cnf.clauses)) == (source['variables'], source['clauses'])
    metadata = dict(source=str(source_path), source_raw_sha256=source.raw_sha256,
                    source_gzip_sha256=provenance['gzip_sha256'],
                    source_candidates=candidates_checked, source_path_cuts=count,
                    source_clause_stream_sha256=digest.hexdigest(),
                    fresh_source_clauses=len(synth.cnf.clauses)-before,
                    exact_cached_observations_reproduced=True,
                    every_source_path_regenerated=True, ancestor=ancestor)
    source.close()
    return metadata


def run(args):
    destination = HERE / args.output
    assert not destination.exists()
    synth, base = build()
    print(json.dumps(dict(base_built=True, **base)), flush=True)
    resume = import_pool(synth, args.resume) if args.resume else None
    if resume:
        print(json.dumps(dict(resumed=True, source=resume['source'],
                              variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses))), flush=True)
    base_variables, base_clauses = len(synth.cnf.variables), len(synth.cnf.clauses)
    candidates, cuts = [], []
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
                observation = classify(model)
                assert observation['R1_countermodel_observation']
                assert observation['axis_order'] == list(range(len(observation['axis_order'])))
                index = len(candidates)
                candidates.append(dict(model=model, observation=observation,
                                       seconds=time.monotonic()-started))
                gates = check_gates(model, 30, GATE_BOUND, args.batch)
                assert gates['states'] <= GATE_BOUND and gates['valid'] is not None
                if gates['valid']:
                    certificate = dict(model=model, observation=observation, gates=gates)
                    reason = 'verified all-coordinate Rule30 diagram and exact R1 observation'
                    break
                fresh = []
                for failure in gates['failures']:
                    cut = make_cut(synth, model, dict(kind='gate', **failure), index)
                    assert all(lit in assignment for lit in cut['implicant'])
                    assert all(abs(lit) <= 997 for lit in cut['clause'])
                    clause = tuple(cut['clause'])
                    if clause not in synth.cnf.clauses:
                        fresh.append(clause)
                    synth.cnf.add(*clause)
                    cuts.append(cut)
                assert fresh and len(synth.cnf.variables) == base_variables
                solver.append_formula(fresh)
            now = time.monotonic()
            if now-last_update >= 10:
                stats = solver.accum_stats()
                print(json.dumps(dict(progress=True, candidates=len(candidates), gate_cuts=len(cuts),
                                      variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses),
                                      conflicts=stats['conflicts'], chunks=chunks,
                                      seconds=now-started)), flush=True)
                last_update = now
        else:
            status, reason = None, 'time cap'
        statistics = solver.accum_stats()
    elapsed = time.monotonic()-started
    checked = replay(synth, candidates, cuts)
    catalog = HERE/'direct-dfa-odd-phase-N3-T40-q8.json'
    report = dict(evidence='C' if status is not None else 'M',
                  backend='binary odd-phase exact R1 predicate and ordinary gate refinement',
                  states=3, period=40, spatial=8, rule=30, solver='cadical195',
                  arbitrary_eventual_centre_period=True, no_clock_variables=True,
                  no_early_centre_equations=True, complete_axis_catalog=True,
                  catalog_sha256=hashlib.sha256(catalog.read_bytes()).hexdigest(),
                  lifted_relation_cache=True, semantic_resume=resume,
                  axis_first_state_naming=True, endpoint_forests=True,
                  uniform_gate_product_bound=GATE_BOUND,
                  base_specification=base, base_variables=base_variables, base_clauses=base_clauses,
                  variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses),
                  caps=dict(seconds=args.seconds, gate_batch=args.batch,
                            conflicts_per_solve_chunk=args.conflict_chunk),
                  candidate_count=len(candidates), path_cut_count=len(cuts),
                  solve_chunks=chunks, solver_statistics=statistics,
                  seconds=elapsed, sat=status, reason=reason, cut_replay=checked,
                  lifted_relation_cache_statistics=cached_lifted_relation.cache_info()._asdict(),
                  candidate_models=candidates, counterexamples=cuts)
    if certificate:
        report['certificate'] = certificate
    # Preserve the candidate and clause pool before invoking a proof checker.
    save_report(destination, report)
    if status is False:
        report.update(write_proof(synth, proof, destination.stem))
        save_report(destination, report)
    print(json.dumps({k:v for k,v in report.items()
                      if k not in ('candidate_models', 'counterexamples', 'certificate')}, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seconds', type=float, default=60)
    parser.add_argument('--conflict-chunk', type=int, default=2000)
    parser.add_argument('--batch', type=int, default=32)
    parser.add_argument('--resume', type=Path)
    parser.add_argument('--output', default='direct-dfa-odd-phase-R30-N3-T40-q8-cadical60.json')
    run(parser.parse_args())
