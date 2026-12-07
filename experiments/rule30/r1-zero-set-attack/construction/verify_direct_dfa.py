"""Reconstruct direct-DFA CNFs and verify an exact Rule90 control."""
from collections import deque
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys
import random

from direct_dfa_synthesis import Synthesis, Glucose3, FWD
from direct_dfa_check import HERE, value, check_centre, check_gates

sys.path.insert(0, str(HERE.parents[1] / 'r1-isolated-column'))
from automatic_period_bound import mismatch, value as lsd_value
from drat_trim import drat_trim


def canonical_numbering_control():
    def check(delta):
        seen, order = {0: 0}, [0]
        for q in order:
            for target in delta[q]:
                if target not in seen:
                    seen[target] = len(order)
                    order.append(target)
        rows = [[seen[target] for target in delta[q]] for q in order]
        rows += [[0]*4 for _ in range(len(delta)-len(rows))]
        earlier = {0}
        for row in rows:
            for target in row:
                assert target < 2 or target-1 in earlier
                earlier.add(target)
        for q, relabelled in seen.items():
            for symbol in range(4):
                assert rows[relabelled][symbol] == seen[delta[q][symbol]]
    count = 0
    for flat in itertools.product(range(2), repeat=8):
        delta = [list(flat[:4]), list(flat[4:])]
        if delta[0][0] != 0:
            continue
        check(delta)
        count += 1
    counts = dict(all_root_padded_labelled_2state_transition_tables=count)
    rng = random.Random(20909)
    for states in range(3, 9):
        for _ in range(100):
            delta = [[rng.randrange(states) for _ in range(4)] for _ in range(states)]
            delta[0][0] = 0
            check(delta)
        counts[f'random_{states}state_tables'] = 100
    report = dict(evidence='U relabelling argument plus C/M checks', seed=20909, counts=counts)
    (HERE / 'direct-dfa-canonical-numbering-check.json').write_text(json.dumps(report, indent=2)+'\n')
    return report


def reversed_subsequence(model, phase):
    """Exact padded LSD machine for y(T*n+phase,1)."""
    assert model['period'] >= 2 and model['period'] & (model['period']-1) == 0
    low = model['period'].bit_length()-1
    functions = []
    initial = []
    for q in range(len(model['transitions'])):
        for bit in range(low-1, -1, -1):
            q = model['transitions'][q][2*((phase >> bit) & 1)+int(bit == 0)]
        initial.append(model['outputs'][phase][1 % model['spatial']][q])
    functions.append(tuple(initial))
    index = {tuple(initial): 0}
    delta = []
    for function in functions:
        row = []
        for bit in (0, 1):
            following = tuple(function[model['transitions'][q][2*bit]]
                              for q in range(len(model['transitions'])))
            if following not in index:
                index[following] = len(functions)
                functions.append(following)
            row.append(index[following])
        delta.append(row)
    outputs = [f[0] for f in functions]
    assert all(outputs[delta[q][0]] == outputs[q] for q in range(len(delta)))
    checks = 0
    for n in range(4096):
        assert lsd_value(delta, outputs, n) == value(model, model['period']*n+phase, 1)
        checks += 1
    return dict(delta=delta, output=outputs, exact_test=mismatch(delta, outputs),
                formula_checks=checks)


def rule90_control(bound_mode='reversal'):
    control = json.loads((HERE / 'direct-dfa-rule90-control.json').read_text())
    model = control['model']
    extra = 100 if bound_mode == 'msb' else 8
    synth = Synthesis(len(model['transitions']), 2, 1, extra, 90,
                      bound_mode=bound_mode, symmetry=bound_mode == 'msb')
    for q, row in enumerate(model['transitions']):
        for a, destination in enumerate(row):
            synth.cnf.add(synth.delta[q][a][destination])
    for phase in range(2):
        synth.cnf.add(-synth.clock[phase])
        for q, bit in enumerate(model['outputs'][phase][0]):
            variable = synth.outputs[phase][0][q]
            synth.cnf.add(variable if bit else -variable)
    for t in range(1, 16):
        synth.add_centre(t)
    for t in range(16):
        for x in range(1, 16):
            synth.add_gate(t, x)
    with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
        assert solver.solve()
        actual, witness = synth.extract(set(solver.get_model()))
    assert actual == model
    times = witness['actual_times']
    formula = lambda t: int(t > 0 and (t & (t+1)) == 0)
    assert all(value(model, t, 1) == formula(t) for t in times)
    assert formula(times[0]) != formula(times[1])
    centre, gates = check_centre(model), check_gates(model, rule=90)
    assert centre['valid'] and gates['valid']
    reversed_machines = [reversed_subsequence(model, phase) for phase in range(2)]
    assert reversed_machines[0]['exact_test']['eventually_periodic']
    assert not reversed_machines[1]['exact_test']['eventually_periodic']
    report = dict(evidence='U+C', rule=90, period=2, spatial=1, core_states=5,
                  bound_mode=bound_mode, canonical_state_numbering=bound_mode == 'msb',
                  sat=True, variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses),
                  aperiodicity_witness=witness, actual_time_formula_values=list(map(formula, times)),
                  exact_core_model_reproduced=True, exact_gate_states=gates['states'],
                  reversed_subsequence_machines=reversed_machines)
    suffix = '-msb' if bound_mode == 'msb' else ''
    (HERE / ('direct-dfa-synthesis-rule90-control'+suffix+'.json')).write_text(json.dumps(report, indent=2)+'\n')
    return report


def reconstruct(path):
    report = json.loads(path.read_text())
    states = report['states']
    synth = Synthesis(states, 4, 14, report.get('extra_bits', 8), 30,
                      report.get('bound_mode', 'reversal'), report.get('canonical_state_numbering', False))
    if report.get('nonzero_clock_required'):
        synth.cnf.add(*synth.clock)
    for t in range(1, 8):
        synth.add_centre(t)
    for t in range(8):
        for x in range(1, 29):
            synth.add_gate(t, x)
    for cut in report['counterexamples']:
        if cut['kind'] == 'centre':
            synth.add_centre(cut['time'])
        else:
            assert cut['kind'] == 'gate'
            synth.add_gate(cut['time'], cut['space'])
    assert len(synth.cnf.variables) == report['variables']
    assert len(synth.cnf.clauses) == report['clauses']
    scalar_cuts = 0
    prior_gate_checks = 0
    resumed = report.get('resumed_cuts', 0)
    candidates = report.get('candidate_models', [])
    for index, candidate in enumerate(candidates):
        model, witness = candidate['model'], candidate['witness']
        phase, n = witness['phase'], witness['coarse_time']
        assert model['clock'][phase] == 0 and n >= witness['onset_bound']
        assert value(model, 4*n+phase, 1) != value(model, 4*(n+witness['period_bound'])+phase, 1)
        for i, cut in enumerate(report['counterexamples']):
            if i >= resumed and cut.get('candidate', index+1) > index:
                continue
            is_failing = i >= resumed and cut['candidate'] == index
            if cut['kind'] == 'centre':
                good = value(model, cut['time'], 0) == model['clock'][cut['time'] % 4]
            else:
                t, x = cut['time'], cut['space']
                values = [value(model, t, x-1), value(model, t, x), value(model, t, x+1), value(model, t+1, x)]
                good = FWD[30](*values[:3]) == values[3]
                if is_failing:
                    assert values == cut['values']
            assert good != is_failing
            scalar_cuts += int(is_failing)
            prior_gate_checks += int(not is_failing)
    result = dict(file=path.name, states=states, counterexamples=len(report['counterexamples']),
                  variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses),
                  reported_sat=report['sat'], exact_reconstruction=True,
                  candidate_models_replayed=len(candidates), failing_cuts_scalar_replayed=scalar_cuts,
                  preceding_constraints_scalar_replayed=prior_gate_checks)
    if report.get('proof_verified'):
        text = f'p cnf {len(synth.cnf.variables)} {len(synth.cnf.clauses)}\n'+''.join(
            ' '.join(map(str, clause))+' 0\n' for clause in sorted(synth.cnf.clauses))
        for relative, digest in report['proof_files'].items():
            artifact = HERE / relative
            assert hashlib.sha256(artifact.read_bytes()).hexdigest() == digest
            if artifact.suffix == '.cnf':
                assert artifact.read_text() == text
                cnf_path = artifact
            elif artifact.suffix == '.drup':
                proof_path = artifact
        checked = subprocess.run([drat_trim(), str(cnf_path), str(proof_path)],
                                 capture_output=True, text=True, timeout=60)
        assert checked.returncode == 0 and 's VERIFIED' in checked.stdout
        result['proof_reverified'] = True
    return result


if __name__ == '__main__':
    canonical_numbering_control()
    control = rule90_control()
    msb_control = rule90_control('msb')
    results = [reconstruct(path) for path in sorted(HERE.glob('direct-dfa-R30-N*-T4-q14*.json'))]
    report = dict(evidence='C', reconstructions=results,
                  control=dict(rule=90, period=2, spatial=1, core_states=5,
                               aperiodicity_witness=control['aperiodicity_witness'],
                               reversed_state_counts=[len(x['delta']) for x in control['reversed_subsequence_machines']]),
                  direct_msb_control=msb_control['aperiodicity_witness'])
    (HERE / 'direct-dfa-independent-replay.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))
