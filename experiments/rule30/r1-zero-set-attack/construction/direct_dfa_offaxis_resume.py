"""Resume the N4/axis<=3/T40/q8 pool with necessary depth-four gates.

The original ordinary cuts are regenerated before allocating new auxiliary
variables.  The 50 Rule30 OR-tail clauses and both prefix depths preserve
the same exact eventual-centre/aperiodic-mask construction class.
"""
import argparse
import ctypes
import hashlib
import json
from pathlib import Path
import time

from pysat.solvers import Cadical195, Glucose3
from direct_dfa_offaxis_encoding import HERE, build, fix_parameters
from direct_dfa_odd_phase_observation import classify, cached_lifted_relation
from direct_dfa_odd_or_tail_prune import add_odd_or_tail_prune
from direct_dfa_prefix_gates import PrefixGates, check_prefix_depth
from direct_dfa_check import check_gates
from direct_dfa_path_cegis import make_cut, replay, write_proof
from direct_dfa_lean_path_cegis import save_report
from direct_dfa_rule90_minimal import model as rule90_model
from streamed_report import load_streamed


def import_depth3(synth, source_path):
    source_path = source_path.resolve()
    source = load_streamed(source_path)
    provenance = json.loads(source_path.with_name(source_path.name+'.provenance.json').read_text())
    assert (source.raw_sha256, source.raw_bytes) == (provenance['raw_sha256'], provenance['raw_bytes'])
    assert hashlib.sha256(source_path.read_bytes()).hexdigest() == provenance['gzip_sha256']
    assert (source['states'], source['maximum_axis_states'], source['period'],
            source['spatial'], source['rule'], source['prefix_depth']) == (4, 3, 40, 8, 30, 3)
    assert source['arbitrary_eventual_centre_period'] and source['arbitrary_offaxis_transitions']
    assert source['no_clock_variables'] and source['complete_gate_bound'] == 655360
    assert (len(synth.cnf.variables), len(synth.cnf.clauses)) == (
        source['base_variables'], source['base_clauses']) == (7956, 74395)
    models = []
    last = time.monotonic()
    for candidate in source['candidate_models']:
        assert json.loads(json.dumps(classify(candidate['model']))) == candidate['observation']
        models.append(candidate['model'])
        if time.monotonic()-last >= 10:
            print(json.dumps(dict(progress='source observations', checked=len(models))), flush=True)
            last = time.monotonic()
    assert len(models) == source['candidate_count'] == 6129
    before = len(synth.cnf.clauses)
    digest = hashlib.sha256()
    count = 0
    for old in source['counterexamples']:
        assert old['kind'] == 'gate'
        violation = dict(kind='gate', time=old['time'], space=old['space'],
                         values=[item['output_value'] for item in old['paths']])
        rebuilt = make_cut(synth, models[old['candidate']], violation, old['candidate'])
        assert rebuilt == old and all(abs(lit) <= 1345 for lit in rebuilt['clause'])
        synth.cnf.add(*rebuilt['clause'])
        digest.update((json.dumps([count, rebuilt['clause']], separators=(',', ':'))+'\n').encode())
        count += 1
        if time.monotonic()-last >= 10:
            print(json.dumps(dict(progress='source ordinary cuts', checked=count)), flush=True)
            last = time.monotonic()
    assert count == source['path_cut_count'] == 169416
    assert (len(synth.cnf.variables), len(synth.cnf.clauses)) == (
        source['variables'], source['clauses']) == (7956, 243508)
    result = dict(source=str(source_path), source_raw_sha256=source.raw_sha256,
                  source_gzip_sha256=provenance['gzip_sha256'], source_candidates=len(models),
                  source_path_cuts=count, source_clause_stream_sha256=digest.hexdigest(),
                  fresh_source_clauses=len(synth.cnf.clauses)-before,
                  exact_cached_observations_reproduced=True, every_source_path_regenerated=True,
                  source_final_variables=7956, source_final_clauses=243508)
    source.close()
    return result


def controls():
    model = rule90_model(full_states=4)
    model['transitions'][0][1] = 3
    synth, _ = build(4, 3, 90)
    prefix = PrefixGates(synth).add_depth(4)
    checked = check_prefix_depth(model, 4, 90)
    assert checked['valid'] and checked['gates'] == 4200
    observed = classify(model)
    assert observed['R1_countermodel_observation']
    gates = check_gates(model, 90, 655360)
    assert gates['valid']
    with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
        assert solver.solve(assumptions=fix_parameters(synth, model))
    return dict(rule90_depth4=checked, rule90_complete_gates=gates,
                rule90_exact_observation=observed, prefix_addition=prefix,
                fixed_rule90_parameters_SAT=True,
                OR_tail_prune_not_applied_to_rule90=True)


def run(args):
    destination = HERE/args.output
    assert not destination.exists()
    control = controls()
    print(json.dumps(dict(controls_passed=True, depth4_gates=control['rule90_depth4']['gates'])), flush=True)
    synth, original = build(4, 3, 30)
    imported = import_depth3(synth, args.resume)
    prefix = PrefixGates(synth).add_depth(4)
    assert prefix == dict(depth=4, prefix_states=20, symbolic_gates=4200,
                          added_variables=9176, added_clauses=114176)
    records = json.loads((HERE/'direct-dfa-odd-phase-N3-T40-q8.json').read_text())['records']
    prune = add_odd_or_tail_prune(synth, records)
    assert prune == dict(records=50, witness_sites=3426, fresh_clauses=50)
    assert (len(synth.cnf.variables), len(synth.cnf.clauses)) == (17132, 357734)
    base = dict(original_depth3=original, semantic_resume=imported,
                depth4_after_import=prefix, OR_tail_after_import=prune,
                variables=17132, clauses=357734)
    (HERE/(args.output.removesuffix('.json.gz')+'-producer.json')).write_text(
        json.dumps(dict(base=base, controls=control), indent=2)+'\n')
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
                checked = check_prefix_depth(model, 4, 30)
                assert checked['valid']
                index = len(candidates)
                candidates.append(dict(model=model, observation=observation, prefix_check=checked,
                                       seconds=time.monotonic()-started))
                gates = check_gates(model, 30, 655360, args.batch)
                assert gates['valid'] is not None and gates['states'] <= 655360
                if gates['valid']:
                    certificate = dict(model=model, observation=observation, prefix_check=checked, gates=gates)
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
                assert fresh and len(synth.cnf.variables) == 17132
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
    result = dict(evidence='M', states=4, maximum_axis_states=3, period=40, spatial=8, rule=30,
                  prefix_depth=4, retained_prefix_depths=[3, 4], necessary_OR_tail_prune=True,
                  base_specification=base, semantic_resume=imported,
                  arbitrary_offaxis_transitions=True, arbitrary_eventual_centre_period=True,
                  no_clock_variables=True, base_variables=17132, base_clauses=357734,
                  variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses),
                  seconds=time.monotonic()-started,
                  caps=dict(seconds=args.seconds, batch=args.batch, conflicts_per_chunk=2000),
                  candidate_count=len(candidates), path_cut_count=len(cuts), sat=status, reason=reason,
                  solver_statistics=statistics, cut_replay=replay(synth, candidates, cuts),
                  complete_gate_bound=655360, candidate_models=candidates, counterexamples=cuts,
                  controls=control, lifted_relation_cache=cached_lifted_relation.cache_info()._asdict(),
                  scope='Same fullN4/axisR<=3/T40/q8 class; necessary prefix gates are not full closure.')
    if certificate:
        result['certificate'] = certificate
        result['evidence'] = 'C'
    save_report(destination, result)
    if status is False:
        result.update(write_proof(synth, proof, destination.stem))
        result['evidence'] = 'C'
        save_report(destination, result)
    print(json.dumps({k:v for k,v in result.items()
                      if k not in ('candidate_models', 'counterexamples', 'certificate', 'controls')}, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seconds', type=float, default=300)
    parser.add_argument('--batch', type=int, default=32)
    parser.add_argument('--resume', type=Path, default=HERE/'direct-dfa-offaxis-R30-N4-R3-T40-q8-depth3-cadical300.json.gz')
    parser.add_argument('--output', default='direct-dfa-offaxis-R30-N4-R3-T40-q8-depth4-cadical300.json.gz')
    run(parser.parse_args())
