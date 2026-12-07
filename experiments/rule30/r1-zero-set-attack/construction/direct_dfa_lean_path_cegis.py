"""Lean observation CEGIS plus path-clause gates, fixed N5/T4/q14 class.

No witness circuit and no imported ground-cut base. Exact endpoint-pair
observation clauses and deterministic gate-path clauses preserve every
actual aperiodic automatic diagram in the specified class.
"""
from __future__ import annotations
import argparse
import gc
import gzip
import hashlib
import json
from pathlib import Path
from threading import Timer
import time

from pysat.solvers import Glucose3
from direct_dfa_check import HERE, check_centre, check_gates
from direct_dfa_observation import LeanSynthesis, observe, add_observation_cut, add_raw_output_nonconstant
from direct_dfa_path_cegis import make_cut, replay, write_proof


# Four core states, three binary coordinate differences, and t/x residues.
# This bounds the complete product, independently of the candidate table.
GATE_PRODUCT_BOUND = 5**4 * 2**3 * 4 * 14
assert GATE_PRODUCT_BOUND == 280000


def build_base(raw_output_prune=False):
    synth = LeanSynthesis(5,4,14,100,30,bound_mode='msb',symmetry=True)
    synth.cnf.add(*synth.clock)
    for t in range(1,8):
        synth.add_centre(t)
    for t in range(8):
        for x in range(1,29):
            synth.add_gate(t,x)
    if raw_output_prune:
        add_raw_output_nonconstant(synth)
    return synth


def read_report(path):
    if str(path).endswith('.gz'):
        with gzip.open(path,'rt') as stream:
            return json.load(stream)
    return json.loads(path.read_text())


def save_report(path,report):
    raw_hash = hashlib.sha256()
    raw_bytes = 0
    def write_json(stream):
        nonlocal raw_bytes
        chunks,size = [],0
        def flush():
            nonlocal raw_bytes,size
            encoded = ''.join(chunks).encode()
            raw_hash.update(encoded)
            raw_bytes += len(encoded)
            stream.write(encoded)
            chunks.clear()
            size = 0
        for chunk in json.JSONEncoder(indent=2).iterencode(report):
            chunks.append(chunk)
            size += len(chunk)
            if size >= 1024*1024:
                flush()
        chunks.append('\n')
        flush()
    with path.open('wb') as stream:
        if str(path).endswith('.gz'):
            with gzip.GzipFile(filename='',mode='wb',fileobj=stream,compresslevel=6,mtime=0) as compressed:
                write_json(compressed)
        else:
            write_json(stream)
    if str(path).endswith('.gz'):
        provenance = dict(raw_sha256=raw_hash.hexdigest(),raw_bytes=raw_bytes,
                          gzip_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),gzip_bytes=path.stat().st_size,
                          all_information_preserved=True)
        path.with_name(path.name+'.provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')


def import_semantic_cuts(synth,previous,share_selectors):
    assert (previous['states'],previous['period'],previous['spatial'],previous['rule']) == (5,4,14,30)
    candidates = previous['candidate_models'][:]
    path_cuts,observation_cuts,order = [],[],[]
    for entry in previous['refinement_order']:
        if entry['kind'] == 'observation':
            old = previous['observation_cuts'][entry['index']]
            candidate = old['candidate']
            before_vars = len(synth.cnf.variables)
            fresh = add_observation_cut(synth,candidates[candidate]['observation'],candidates[candidate]['model'],
                                        len(observation_cuts),share_selectors=share_selectors)
            observation_cuts.append(dict(candidate=candidate,clauses=fresh,
                                         added_variables=len(synth.cnf.variables)-before_vars))
            order.append(dict(kind='observation',index=len(observation_cuts)-1))
        else:
            old = previous['counterexamples'][entry['index']]
            violation = dict(kind=old['kind'],time=old['time'])
            if old['kind'] == 'gate':
                violation.update(space=old['space'],values=[p['output_value'] for p in old['paths']])
            cut = make_cut(synth,candidates[old['candidate']]['model'],violation,old['candidate'])
            synth.cnf.add(*cut['clause'])
            # Reuse storage only after the entire regenerated record agrees.
            path_cuts.append(old if cut == old else cut)
            order.append(dict(kind='path',index=len(path_cuts)-1))
    return candidates,path_cuts,observation_cuts,order


def run(args):
    destination = HERE/args.output
    assert not destination.exists()
    assert not args.raw_output_prune or args.shared_selectors
    synth = build_base(args.raw_output_prune)
    seed_variables,seed_clauses = len(synth.cnf.variables),len(synth.cnf.clauses)
    candidates,path_cuts,observation_cuts = [],[],[]
    order = []
    resume_hash = None
    if args.resume:
        previous = read_report(args.resume)
        resume_hash = hashlib.sha256(args.resume.read_bytes()).hexdigest()
        candidates,path_cuts,observation_cuts,order = import_semantic_cuts(synth,previous,args.shared_selectors)
        del previous
        gc.collect()
    imported_candidates,imported_paths,imported_observations = len(candidates),len(path_cuts),len(observation_cuts)
    base_variables,base_clauses = len(synth.cnf.variables),len(synth.cnf.clauses)
    print(json.dumps(dict(initialized=True,variables=base_variables,clauses=base_clauses,
                          imported_candidates=imported_candidates,imported_path_cuts=imported_paths,
                          imported_observation_cuts=imported_observations,
                          shared_selectors=args.shared_selectors,raw_output_prune=args.raw_output_prune)),flush=True)
    started = time.monotonic()
    previous_update = started
    status,reason,certificate,proof = None,'time cap',None,None
    with Glucose3(bootstrap_with=sorted(synth.cnf.clauses),with_proof=True) as solver:
        timer = Timer(args.seconds,solver.interrupt)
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
                observation = observe(model)
                number = len(candidates)
                candidates.append(dict(model=model,observation=observation,
                                       seconds=time.monotonic()-started))
                if not observation['aperiodic']:
                    before_vars = len(synth.cnf.variables)
                    fresh = add_observation_cut(synth,observation,model,len(observation_cuts),
                                                share_selectors=args.shared_selectors)
                    assert fresh
                    observation_cuts.append(dict(candidate=number,clauses=fresh,
                                                 added_variables=len(synth.cnf.variables)-before_vars))
                    order.append(dict(kind='observation',index=len(observation_cuts)-1))
                else:
                    centre = check_centre(model)
                    if not centre['valid']:
                        pending = [dict(kind='centre',time=centre['time'])]
                    else:
                        gates = check_gates(model,30,args.closure_cap,args.batch)
                        assert gates['states'] <= GATE_PRODUCT_BOUND
                        if args.closure_cap >= GATE_PRODUCT_BOUND:
                            assert gates['valid'] is not None
                        if gates['valid'] is None:
                            status,reason = None,gates['reason']
                            break
                        if gates['valid']:
                            certificate = dict(model=model,aperiodicity_witness=observation['witness'],
                                               observation=observation,centre=centre,gates=gates)
                            reason = 'verified full diagram and automatic aperiodicity'
                            break
                        pending = [dict(kind='gate',**failure) for failure in gates['failures']]
                    before_vars = len(synth.cnf.variables)
                    fresh = []
                    for violation in pending:
                        cut = make_cut(synth,model,violation,number)
                        assert all(lit in assignment for lit in cut['implicant'])
                        clause = tuple(cut['clause'])
                        if clause not in synth.cnf.clauses:
                            fresh.append(clause)
                        synth.cnf.add(*clause)
                        path_cuts.append(cut)
                        order.append(dict(kind='path',index=len(path_cuts)-1))
                    assert fresh and len(synth.cnf.variables) == before_vars
                solver.append_formula(fresh)
                now = time.monotonic()
                if now-previous_update >= 10:
                    print(json.dumps(dict(progress=True,candidates=len(candidates),path_cuts=len(path_cuts),
                                          observation_cuts=len(observation_cuts),variables=len(synth.cnf.variables),
                                          clauses=len(synth.cnf.clauses),seconds=now-started)),flush=True)
                    previous_update = now
            else:
                status,reason = None,'time cap'
        finally:
            timer.cancel()
    elapsed = time.monotonic()-started
    checked = replay(synth,candidates,path_cuts)
    report = dict(evidence='C' if status is not None else 'M',
                  backend='lean exact observation clauses and deterministic path clauses',
                  states=5,period=4,spatial=14,rule=30,bound_mode='msb',
                  canonical_state_numbering=True,nonzero_clock_required=True,
                  exact_unbounded_observation_test=True,long_witness_circuit=False,
                  uniform_gate_product_bound=GATE_PRODUCT_BOUND,
                  shared_observation_selectors=args.shared_selectors,raw_output_nonconstant_prune=args.raw_output_prune,
                  imported_ground_cuts=0,seed_ground_gates=224,seed_centre_equations=7,
                  semantic_resume_source=str(args.resume) if args.resume else None,
                  semantic_resume_file_sha256=resume_hash,
                  imported_candidate_count=imported_candidates,imported_path_cut_count=imported_paths,
                  imported_observation_cut_count=imported_observations,
                  caps=dict(seconds=args.seconds,closure_states=args.closure_cap,gate_batch=args.batch),
                  seed_variables=seed_variables,seed_clauses=seed_clauses,
                  base_variables=base_variables,base_clauses=base_clauses,
                  variables=len(synth.cnf.variables),clauses=len(synth.cnf.clauses),
                  candidate_count=len(candidates),path_cut_count=len(path_cuts),
                  observation_cut_count=len(observation_cuts),
                  seconds=elapsed,sat=status,reason=reason,cut_replay=checked,
                  candidate_models=candidates,counterexamples=path_cuts,
                  observation_cuts=observation_cuts,refinement_order=order)
    if certificate:
        report['certificate'] = certificate
    if status is False:
        report.update(write_proof(synth,proof,destination.stem))
    save_report(destination,report)
    print(json.dumps({k:v for k,v in report.items() if k not in (
        'candidate_models','counterexamples','observation_cuts','refinement_order','certificate')},indent=2),flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seconds',type=float,default=180)
    parser.add_argument('--closure-cap',type=int,default=500000)
    parser.add_argument('--batch',type=int,default=32)
    parser.add_argument('--shared-selectors',action='store_true')
    parser.add_argument('--raw-output-prune',action='store_true')
    parser.add_argument('--resume',type=Path)
    parser.add_argument('--output',default='direct-dfa-lean-path-R30-N5-T4-q14.json')
    run(parser.parse_args())
