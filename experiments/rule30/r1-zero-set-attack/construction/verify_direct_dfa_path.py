"""Independent geometric replay of saved direct-DFA path-clause runs.

Does not use the backend's make_cut, output_cube, coordinate_path, or replay.
Every added clause is checked as the negation of deterministic coordinate
paths and a locally impossible output cube. Frozen engines stay read-only.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r1-isolated-column'))
from drat_trim import drat_trim

sys.dont_write_bytecode = True
from direct_dfa_synthesis import Synthesis
from direct_dfa_check import HERE, check_centre, check_gates
from memory2_pair_extension import FWD

ROOT = HERE.parents[3]


def scalar(model, t, x):
    q = 0
    width = max(1, t.bit_length(), x.bit_length())
    for j in range(width-1, -1, -1):
        q = model['transitions'][q][2*((t >> j) & 1)+((x >> j) & 1)]
    return model['outputs'][t % model['period']][x % model['spatial']][q]


def verify(path):
    data = json.loads(path.read_text())
    assert (data['states'], data['period'], data['spatial'], data['rule']) == (5, 4, 14, 30)
    assert data['witness_cap_complete'] and data['extra_bits'] == 100
    assert data['bound_mode'] == 'msb' and data['canonical_state_numbering']
    assert data['nonzero_clock_required']
    synth = Synthesis(5, 4, 14, 100, 30, bound_mode='msb', symmetry=True)
    synth.cnf.add(*synth.clock)
    for t in range(1, 8):
        synth.add_centre(t)
    for t in range(8):
        for x in range(1, 29):
            synth.add_gate(t, x)
    if data['imported_base_source']:
        source = Path(data['imported_base_source'])
        if not source.is_absolute():
            source = ROOT/source
        assert hashlib.sha256(source.read_bytes()).hexdigest() == data['imported_base_sha256']
        old = json.loads(source.read_text())
        imported = [{k: cut[k] for k in ('kind', 'time', 'space') if k in cut}
                    for cut in old['counterexamples']]
        assert imported == data['imported_ground_cuts']
    else:
        assert not data['imported_ground_cuts']
    for cut in data['imported_ground_cuts']:
        if cut['kind'] == 'centre':
            synth.add_centre(cut['time'])
        else:
            assert cut['kind'] == 'gate'
            synth.add_gate(cut['time'], cut['space'])
    assert (len(synth.cnf.variables), len(synth.cnf.clauses)) == (data['base_variables'], data['base_clauses'])
    assert synth.witness_bits == data['witness_bits'] == 111

    candidates = data['candidate_models']
    assert len(candidates) == data['candidate_count']
    for candidate in candidates:
        model, witness = candidate['model'], candidate['witness']
        assert (model['period'], model['spatial'], len(model['transitions'])) == (4, 14, 5)
        assert model['transitions'][0][0] == 0 and any(model['clock'])
        earlier = set()
        for row in model['transitions']:
            for destination in row:
                assert 0 <= destination < 5
                assert destination < 2 or destination-1 in earlier
                earlier.add(destination)
        n, phase = witness['coarse_time'], witness['phase']
        assert witness['onset_bound'] == synth.onset_bound
        assert witness['period_bound'] == synth.period_bound
        assert synth.onset_bound <= n < 2**111
        assert model['clock'][phase] == 0
        times = [4*n+phase, 4*(n+synth.period_bound)+phase]
        assert witness['actual_times'] == times
        assert scalar(model, times[0], 1) != scalar(model, times[1], 1)

    counts = dict(path_cuts=0, coordinate_paths=0, transition_steps=0,
                  centre_cuts=0, gate_cuts=0, truth_rows_checked=0,
                  max_clause_width=0)
    legal = [(*bits, FWD[30](*bits)) for bits in itertools.product((0, 1), repeat=3)]
    for cut in data['counterexamples']:
        model = candidates[cut['candidate']]['model']
        t, x = cut['time'], cut['space']
        if cut['kind'] == 'gate':
            assert t >= 0 and x >= 1
            coordinates = [(t, x-1), (t, x), (t, x+1), (t+1, x)]
            assert cut['clock_assignment'] is None
            counts['gate_cuts'] += 1
        else:
            assert cut['kind'] == 'centre' and t >= 1 and x is None
            coordinates = [(t, 0)]
            counts['centre_cuts'] += 1
        assert len(cut['paths']) == len(coordinates)
        path_implicants, values = [], []
        for saved, (tt, xx) in zip(cut['paths'], coordinates):
            assert (saved['time'], saved['space']) == (tt, xx)
            q = 0
            steps = saved['steps']
            width = max(1, tt.bit_length(), xx.bit_length())
            assert len(steps) == width
            used = set()
            for bit, step in zip(range(width-1, -1, -1), steps):
                symbol = 2*((tt >> bit) & 1)+((xx >> bit) & 1)
                target = model['transitions'][q][symbol]
                literal = synth.delta[q][symbol][target]
                assert step == dict(bit_position=bit, source=q, symbol=symbol,
                                    target=target, literal=literal)
                used.add(literal)
                q = target
                counts['transition_steps'] += 1
            variable = synth.outputs[tt % 4][xx % 14][q]
            bit_value = model['outputs'][tt % 4][xx % 14][q]
            literal = variable if bit_value else -variable
            assert saved['final_state'] == q
            assert (saved['output_variable'], saved['output_value'], saved['output_literal']) == (variable, bit_value, literal)
            assert bit_value == scalar(model, tt, xx)
            path_implicants.append((used, literal))
            values.append(bit_value)
            counts['coordinate_paths'] += 1
        retained = cut['retained_output_sites']
        assert retained == sorted(set(retained)) and retained
        assert all(0 <= i < len(values) for i in retained)
        implicant, transitions = set(), set()
        for i in retained:
            used, literal = path_implicants[i]
            transitions |= used
            implicant |= used | {literal}
        if cut['kind'] == 'gate':
            # Deliberately ignore all path/output-variable alias relations.
            assert not any(all(row[i] == values[i] for i in retained) for row in legal)
            for dropped in retained:
                assert any(all(row[i] == values[i] for i in retained if i != dropped) for row in legal)
            counts['truth_rows_checked'] += 8
        else:
            assert retained == [0]
            phase, bit_value = t % 4, model['clock'][t % 4]
            variable = synth.clock[phase]
            literal = variable if bit_value else -variable
            assert values[0] != bit_value
            assert cut['clock_assignment'] == dict(phase=phase, value=bit_value,
                                                    variable=variable, literal=literal)
            implicant.add(literal)
        assert not any(-literal in implicant for literal in implicant)
        assert cut['transition_literals'] == len(transitions) <= 20
        assert cut['implicant'] == sorted(implicant)
        clause = sorted(-literal for literal in implicant)
        assert cut['clause'] == clause
        synth.cnf.add(*clause)
        counts['path_cuts'] += 1
        counts['max_clause_width'] = max(counts['max_clause_width'], len(clause))
    assert counts['path_cuts'] == data['path_cut_count']
    assert (len(synth.cnf.variables), len(synth.cnf.clauses)) == (data['variables'], data['clauses'])
    assert len(synth.cnf.clauses)-data['base_clauses'] == data['distinct_added_path_clauses']
    result = dict(evidence='C independent necessary-clause replay', source=path.name,
                  source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                  reported_sat=data['sat'], candidate_witnesses_checked=len(candidates),
                  imported_ground_constraints=len(data['imported_ground_cuts']),
                  counts=counts, exact_cnf_reconstruction=True)
    if data['sat'] is False:
        assert data['proof_verified']
        text = f'p cnf {len(synth.cnf.variables)} {len(synth.cnf.clauses)}\n'+''.join(
            ' '.join(map(str, clause))+' 0\n' for clause in sorted(synth.cnf.clauses))
        for relative, digest in data['proof_files'].items():
            artifact = HERE/relative
            assert hashlib.sha256(artifact.read_bytes()).hexdigest() == digest
            if artifact.suffix == '.cnf':
                assert artifact.read_text() == text
                cnf_path = artifact
            elif artifact.suffix == '.drup':
                proof_path = artifact
        checked = subprocess.run([drat_trim(), str(cnf_path), str(proof_path)],
                                 text=True, capture_output=True, timeout=60)
        assert checked.returncode == 0 and 's VERIFIED' in checked.stdout
        result['drup_independently_reverified'] = True
    elif data['sat'] is True:
        assert data['certificate']['model'] == candidates[-1]['model']
        assert data['certificate']['aperiodicity_witness'] == candidates[-1]['witness']
        model = data['certificate']['model']
        centre, gates = check_centre(model), check_gates(model, 30)
        assert centre['valid'] and gates['valid']
        result['full_coordinate_closure_reverified'] = True
    sys.path.insert(0, str(HERE.parents[1]/'ladder-rung2'))
    from controls import rule90_control
    result['unchanged_rule90_control'] = rule90_control(6)
    assert all(row['L90_bijective'] and row['torus_ok'] for row in result['unchanged_rule90_control'])
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    result = verify(args.path)
    output = args.path.with_name(args.path.stem+'-independent-check.json')
    if args.write:
        assert not output.exists()
        output.write_text(json.dumps(result, indent=2)+'\n')
    elif output.exists():
        assert json.loads(output.read_text()) == result
    print(json.dumps(result, indent=2))
