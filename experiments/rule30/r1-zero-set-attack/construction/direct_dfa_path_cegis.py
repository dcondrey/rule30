"""Class-preserving CEGIS with independently replayable DFA path clauses.

The base predicate is the existing complete N5/T4/q14 MSB predicate.
Each cut negates selected transition assignments and output bits which
deterministically force one actual-coordinate violation. No new variables
are allocated for a path cut. The exact all-coordinate checker is unchanged.
"""
from __future__ import annotations
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys
from threading import Timer
import time
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r1-isolated-column'))
from drat_trim import drat_trim

sys.dont_write_bytecode = True
from pysat.solvers import Glucose3
from direct_dfa_synthesis import Synthesis
from direct_dfa_check import HERE, check_centre, check_gates, value
from memory2_pair_extension import FWD


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def output_cube(values, rule):
    """Minimize against the ordinary 8-row truth table, with no path aliases."""
    legal = [(*bits, FWD[rule](*bits)) for bits in itertools.product((0, 1), repeat=3)]
    retained = list(range(4))
    assert not any(all(row[i] == values[i] for i in retained) for row in legal)
    for dropped in range(4):
        trial = [i for i in retained if i != dropped]
        if not any(all(row[i] == values[i] for i in trial) for row in legal):
            retained = trial
    assert retained
    return retained


def coordinate_path(synth, model, t, x):
    state = 0
    steps = []
    for bit in range(max(t.bit_length(), x.bit_length(), 1)-1, -1, -1):
        symbol = 2*((t >> bit) & 1)+((x >> bit) & 1)
        following = model['transitions'][state][symbol]
        steps.append(dict(bit_position=bit, source=state, symbol=symbol, target=following,
                          literal=synth.delta[state][symbol][following]))
        state = following
    output = model['outputs'][t % synth.period][x % synth.spatial][state]
    variable = synth.outputs[t % synth.period][x % synth.spatial][state]
    assert value(model, t, x) == output
    return dict(time=t, space=x, steps=steps, final_state=state,
                output_value=output, output_variable=variable,
                output_literal=variable if output else -variable)


def make_cut(synth, model, violation, candidate):
    t = violation['time']
    if violation['kind'] == 'gate':
        x = violation['space']
        coordinates = [(t, x-1), (t, x), (t, x+1), (t+1, x)]
        paths = [coordinate_path(synth, model, *coordinate) for coordinate in coordinates]
        values = [p['output_value'] for p in paths]
        assert values == violation['values']
        assert values[3] != FWD[synth.rule](*values[:3])
        retained = output_cube(values, synth.rule)
        clock = None
    else:
        assert t >= 1
        paths = [coordinate_path(synth, model, t, 0)]
        retained = [0]
        phase = t % synth.period
        expected = model['clock'][phase]
        assert paths[0]['output_value'] != expected
        clock = dict(phase=phase, value=expected, variable=synth.clock[phase],
                     literal=synth.clock[phase] if expected else -synth.clock[phase])
    implicant = set()
    for index in retained:
        path = paths[index]
        implicant.update(step['literal'] for step in path['steps'])
        implicant.add(path['output_literal'])
    if clock:
        implicant.add(clock['literal'])
    assert not any(-literal in implicant for literal in implicant)
    clause = sorted(-literal for literal in implicant)
    return dict(kind=violation['kind'], time=t, space=violation.get('space'),
                candidate=candidate, paths=paths, retained_output_sites=retained,
                clock_assignment=clock, implicant=sorted(implicant), clause=clause,
                transition_literals=len({step['literal'] for i in retained for step in paths[i]['steps']}))


def build_base(args):
    synth = Synthesis(5, 4, 14, 100, 30, bound_mode='msb', symmetry=True)
    synth.cnf.add(*synth.clock)
    for t in range(1, 8):
        synth.add_centre(t)
    for t in range(8):
        for x in range(1, 29):
            synth.add_gate(t, x)
    imported = []
    if args.import_base:
        old = json.loads(args.import_base.read_text())
        assert (old['states'], old['period'], old['spatial'], old['rule']) == (5, 4, 14, 30)
        for cut in old['counterexamples']:
            if cut['kind'] == 'centre':
                synth.add_centre(cut['time'])
            else:
                synth.add_gate(cut['time'], cut['space'])
            imported.append({k:cut[k] for k in ('kind', 'time', 'space') if k in cut})
    assert synth.witness_bits == 111
    return synth, imported


def replay(synth, candidates, cuts):
    for cut in cuts:
        model = candidates[cut['candidate']]['model']
        violation = dict(kind=cut['kind'], time=cut['time'])
        if cut['kind'] == 'gate':
            violation.update(space=cut['space'], values=[path['output_value'] for path in cut['paths']])
        rebuilt = make_cut(synth, model, violation, cut['candidate'])
        assert rebuilt == cut
        assert cut['transition_literals'] <= 4*synth.states
    return dict(cuts=len(cuts), deterministic_path_replay=True,
                ordinary_truth_table_cube_replay=True,
                max_clause_width=max([len(c['clause']) for c in cuts], default=0),
                max_transition_literals=max([c['transition_literals'] for c in cuts], default=0))


def write_proof(synth, lines, stem):
    directory = HERE/'direct-dfa-path-certificates'
    directory.mkdir(exist_ok=True)
    cnf, proof, log = [directory/(stem+extension) for extension in ('.cnf', '.drup', '.log')]
    cnf.write_text(f'p cnf {len(synth.cnf.variables)} {len(synth.cnf.clauses)}\n'+''.join(
        ' '.join(map(str, clause))+' 0\n' for clause in sorted(synth.cnf.clauses)))
    proof.write_text('\n'.join(lines)+'\n')
    check = subprocess.run([drat_trim(), str(cnf), str(proof)],
                           capture_output=True, text=True, timeout=60)
    log.write_text(check.stdout+check.stderr)
    assert check.returncode == 0 and 's VERIFIED' in check.stdout
    return dict(proof_verified=True, proof_files={str(p.relative_to(HERE)):sha(p) for p in (cnf,proof,log)})


def run(args):
    destination = HERE/args.output
    assert not destination.exists()
    synth, imported = build_base(args)
    base_variables, base_clauses = len(synth.cnf.variables), len(synth.cnf.clauses)
    candidates, cuts = [], []
    started = time.monotonic()
    previous_update = started
    status, reason, certificate, proof = None, 'time cap', None, None
    with Glucose3(bootstrap_with=sorted(synth.cnf.clauses), with_proof=True) as solver:
        timer = Timer(args.seconds, solver.interrupt)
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
                model, witness = synth.extract(assignment)
                candidates.append(dict(model=model, witness=witness))
                centre = check_centre(model)
                if not centre['valid']:
                    pending = [dict(kind='centre', time=centre['time'])]
                else:
                    gates = check_gates(model, 30, args.closure_cap, args.batch)
                    if gates['valid'] is None:
                        status, reason = None, gates['reason']
                        break
                    if gates['valid']:
                        certificate = dict(model=model, aperiodicity_witness=witness,
                                           centre=centre, gates=gates)
                        reason = 'verified full diagram closure and proved automatic aperiodicity witness'
                        break
                    pending = [dict(kind='gate', **failure) for failure in gates['failures']]
                before = set(synth.cnf.clauses)
                for violation in pending:
                    cut = make_cut(synth, model, violation, len(candidates)-1)
                    assert all(lit in assignment for lit in cut['implicant'])
                    synth.cnf.add(*cut['clause'])
                    cuts.append(cut)
                fresh = sorted(synth.cnf.clauses-before)
                assert fresh and len(synth.cnf.variables) == base_variables
                solver.append_formula(fresh)
                now = time.monotonic()
                if now-previous_update >= 10:
                    print(json.dumps(dict(progress=True, candidates=len(candidates), path_clauses=len(cuts),
                                          distinct_new_clauses=len(synth.cnf.clauses)-base_clauses,
                                          variables=base_variables, seconds=now-started)), flush=True)
                    previous_update = now
            else:
                status, reason = None, 'time cap'
        finally:
            timer.cancel()
    elapsed = time.monotonic()-started
    checked = replay(synth, candidates, cuts)
    local_control = {}
    for rule in (30,90):
        widths = {}
        for values in itertools.product((0,1), repeat=4):
            if values[3] == FWD[rule](*values[:3]):
                continue
            retained = output_cube(values,rule)
            assert rule != 90 or 1 not in retained
            widths[len(retained)] = widths.get(len(retained),0)+1
        local_control[str(rule)] = widths
    report = dict(evidence='C' if status is not None else 'M', backend='negated deterministic path implicants',
                  states=5,period=4,spatial=14,rule=30,bound_mode='msb',extra_bits=100,witness_bits=111,
                  witness_cap_complete=True,canonical_state_numbering=True,nonzero_clock_required=True,
                  caps=dict(seconds=args.seconds,closure_states=args.closure_cap,gate_batch=args.batch),
                  imported_ground_cuts=imported,
                  imported_base_source=str(args.import_base) if args.import_base else None,
                  imported_base_sha256=sha(args.import_base) if args.import_base else None,
                  base_variables=base_variables,base_clauses=base_clauses,
                  variables=len(synth.cnf.variables),clauses=len(synth.cnf.clauses),
                  candidate_count=len(candidates),path_cut_count=len(cuts),
                  distinct_added_path_clauses=len(synth.cnf.clauses)-base_clauses,
                  seconds=elapsed,sat=status,reason=reason,cut_replay=checked,
                  ordinary_truth_table_control=local_control,counterexamples=cuts,candidate_models=candidates)
    if certificate:
        report['certificate'] = certificate
    if status is False:
        report.update(write_proof(synth,proof,destination.stem))
    destination.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('imported_ground_cuts','counterexamples','candidate_models','certificate')},indent=2),flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seconds',type=float,default=180)
    parser.add_argument('--closure-cap',type=int,default=500000)
    parser.add_argument('--batch',type=int,default=32)
    parser.add_argument('--import-base',type=Path)
    parser.add_argument('--output',default='direct-dfa-path-R30-N5-T4-q14-complete111.json')
    run(parser.parse_args())
