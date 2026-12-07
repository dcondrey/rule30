"""Independent complete CNF, endpoint, path and DRUP replay for ternary N3.

Production build() supplies only variable names/numbers and a comparison
CNF. Every expected clause and geometric implicant is rebuilt separately.
"""
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r1-isolated-column'))
from drat_trim import drat_trim

sys.dont_write_bytecode = True
from direct_dfa_ternary_synthesis import build
from memory2_pair_extension import FWD
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'r1-isolated-column'))
from radix_endpoint_independent import independent

HERE = Path(__file__).resolve().parent


def path(model, time, space):
    t, x = time, space
    raw = []
    while t or x:
        raw.append((t % 3, x % 3))
        t, x = t//3, x//3
    if not raw:
        raw.append((0, 0))
    q, steps = 0, []
    for a, b in reversed(raw):
        symbol = 3*a+b
        following = model['transitions'][q][symbol]
        steps.append([q, symbol, following])
        q = following
    return dict(time=time, space=space, steps=steps, state=q,
                output=model['outputs'][time % 3][space % 7][q])


def axis_state(axis, n):
    digits = []
    while n:
        digits.append(n % 3)
        n //= 3
    state = 0
    for digit in reversed(digits):
        state = axis[state][digit]
    return state


def main():
    source = HERE/'direct-dfa-base3-N3-T3-q7.json'
    data = json.loads(source.read_text())
    assert (data['radix'], data['states'], data['period'], data['spatial'], data['rule']) == (3, 3, 3, 7, 30)
    synth = build()
    clauses = set()
    def add(*values):
        row = set(values)
        if not any(-v in row for v in row):
            clauses.add(tuple(sorted(row)))
    def onehot(values):
        add(*values)
        for a, b in itertools.combinations(values, 2):
            add(-a, -b)
    add(synth.true)
    preceding = []
    for row in synth.delta:
        for values in row:
            onehot(values)
            add(-values[2], *(v[1] for v in preceding))
            preceding.append(values)
    add(synth.delta[0][0][0])
    add(*synth.clock)
    for p in range(3):
        for q in range(3):
            v = synth.composed[p][q]
            for target in range(3):
                d, out = synth.delta[q][3*p+1][target], synth.outputs[p][1][target]
                add(-d, -v, out)
                add(-d, v, -out)
        for a, b in itertools.combinations(range(3), 2):
            selector = synth.selectors[p, a, b]
            add(-selector, -synth.clock[p])
            add(-selector, synth.composed[p][a], synth.composed[p][b])
            add(-selector, -synth.composed[p][a], -synth.composed[p][b])
    endpoint_cache = {}
    axis_pairs = 0
    assert len(data['axis_records']) == 6561
    for rest, record in zip(itertools.product(range(3), repeat=8), data['axis_records']):
        flat = (0,)+rest
        axis = tuple(tuple(flat[3*q+d] for d in range(3)) for q in range(3))
        assert axis == tuple(tuple(row) for row in record['axis'])
        exact, _ = independent(axis)
        endpoint_cache[axis] = exact
        assert exact == {tuple(item['states']) for item in record['exact']['pairs']}
        guards = [-synth.delta[q][3*d][axis[q][d]] for q in range(3) for d in range(3)]
        pairs = {tuple(sorted((a, b))) for a, b in exact if a != b}
        expected = sorted(set(guards+[synth.selectors[p, a, b] for p in range(3) for a, b in pairs]))
        assert record['clause'] == expected
        add(*expected)
        axis_pairs += len(exact)
    names = synth.cnf.variables
    state_coords = sorted({name[1:3] for name in names if name[0] == 'ground_state'})
    def ground_state(t, x):
        if (t, x) == (0, 0):
            return [synth.true, -synth.true, -synth.true]
        return [names['ground_state', t, x, q] for q in range(3)]
    for t, x in state_coords:
        values, parent = ground_state(t, x), ground_state(t//3, x//3)
        onehot(values)
        for q in range(3):
            for v in range(3):
                add(-parent[q], -synth.delta[q][3*(t % 3)+x % 3][v], values[v])
    for name, out in names.items():
        if name[0] == 'ground_output':
            _, t, x = name
            for q, state in enumerate(ground_state(t, x)):
                actual = synth.outputs[t % 3][x % 7][q]
                add(-state, -out, actual)
                add(-state, out, -actual)
    for t in range(1, 6):
        out, clock = names['ground_output', t, 0], synth.clock[t % 3]
        add(-out, clock)
        add(out, -clock)
    for t in range(6):
        for x in range(1, 15):
            variables = [names['ground_output', *point] for point in ((t, x-1), (t, x), (t, x+1), (t+1, x))]
            for a, b, c in itertools.product((0, 1), repeat=3):
                add(*[-v if bit else v for bit, v in zip((a, b, c), variables)],
                    variables[3] if FWD[30](a, b, c) else -variables[3])
    assert clauses == synth.cnf.clauses
    assert (len(names), len(clauses)) == (data['base_variables'], data['base_clauses'])
    seed_gate_checks = endpoint_witness_checks = 0
    candidates = data['candidates']
    assert len(candidates) == data['candidate_count']
    for candidate in candidates:
        model, observed = candidate['model'], candidate['observation']
        assert (model['radix'], model['period'], model['spatial']) == (3, 3, 7)
        assert model['transitions'][0][0] == 0 and any(model['clock']) and not all(model['clock'])
        appeared = set()
        for row in model['transitions']:
            for target in row:
                assert 0 <= target < 3 and (target < 2 or 1 in appeared)
                appeared.add(target)
        axis = tuple(tuple(row[3*d] for d in range(3)) for row in model['transitions'])
        exact = observed['exact']
        assert (exact['base'], exact['H'], exact['P']) == (3, 27, 162)
        assert {tuple(item['states']) for item in exact['pairs']} == endpoint_cache[axis]
        for item in exact['pairs']:
            n = item['witness']
            assert n >= 27
            assert [axis_state(axis, n), axis_state(axis, n+162)] == item['states']
            endpoint_witness_checks += 1
        p, n = observed['phase'], observed['coarse_time']
        times = [3*n+p, 3*(n+162)+p]
        assert observed['aperiodic'] and n >= 27 and not model['clock'][p]
        assert observed['actual_times'] == times
        assert path(model, times[0], 1)['output'] != path(model, times[1], 1)['output']
        for t in range(1, 6):
            assert path(model, t, 0)['output'] == model['clock'][t % 3]
        for t in range(6):
            for x in range(1, 15):
                a, b, c, out = [path(model, *point)['output'] for point in ((t, x-1), (t, x), (t, x+1), (t+1, x))]
                assert FWD[30](a, b, c) == out
                seed_gate_checks += 1
    valid_rows = [(*abc, FWD[30](*abc)) for abc in itertools.product((0, 1), repeat=3)]
    path_count = path_steps = cube_checks = 0
    for cut in data['counterexamples']:
        model = candidates[cut['candidate']]['model']
        violation = cut['violation']
        t = violation['time']
        if violation['kind'] == 'centre':
            assert t >= 1
            coordinates = [(t, 0)]
        else:
            assert violation['kind'] == 'gate' and violation['space'] >= 1
            x = violation['space']
            coordinates = [(t, x-1), (t, x), (t, x+1), (t+1, x)]
        paths = [path(model, *point) for point in coordinates]
        assert paths == cut['paths']
        selected = cut['selected']
        assert selected == sorted(set(selected)) and selected
        if violation['kind'] == 'gate':
            values = [entry['output'] for entry in paths]
            assert values == violation['values']
            assert all(any(row[i] != values[i] for i in selected) for row in valid_rows)
            cube_checks += 8
            for omitted in selected:
                assert any(all(row[i] == values[i] for i in selected if i != omitted) for row in valid_rows)
        else:
            assert selected == [0] and paths[0]['output'] != model['clock'][t % 3]
        implicant = set()
        for i in selected:
            entry = paths[i]
            for q, symbol, target in entry['steps']:
                implicant.add(synth.delta[q][symbol][target])
            out = synth.outputs[entry['time'] % 3][entry['space'] % 7][entry['state']]
            implicant.add(out if entry['output'] else -out)
        if violation['kind'] == 'centre':
            v = synth.clock[t % 3]
            implicant.add(v if model['clock'][t % 3] else -v)
        assert not any(-v in implicant for v in implicant)
        assert cut['implicant'] == sorted(implicant)
        assert cut['clause'] == sorted(-v for v in implicant)
        add(*cut['clause'])
        path_count += len(paths)
        path_steps += sum(len(entry['steps']) for entry in paths)
    assert len(data['counterexamples']) == data['cut_count']
    assert (len(names), len(clauses)) == (data['variables'], data['clauses'])
    assert data['sat'] is False and data['proof_verified']
    expected_text = f'p cnf {len(names)} {len(clauses)}\n'+''.join(' '.join(map(str, row))+' 0\n' for row in sorted(clauses))
    for relative, digest in data['proof_files'].items():
        artifact = HERE/relative
        assert hashlib.sha256(artifact.read_bytes()).hexdigest() == digest
        if artifact.suffix == '.cnf':
            assert artifact.read_text() == expected_text
            cnf = artifact
        elif artifact.suffix == '.drup':
            proof = artifact
    result = subprocess.run([drat_trim(), str(cnf), str(proof)],
                            capture_output=True, text=True, timeout=60)
    assert result.returncode == 0 and 's VERIFIED' in result.stdout
    sys.path.insert(0, str(HERE.parents[1]/'ladder-rung2'))
    from controls import rule90_control
    control = rule90_control(6)
    assert all(item['L90_bijective'] and item['torus_ok'] for item in control)
    report = dict(evidence='C independent complete CNF and DRUP replay',
                  source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                  padded_axis_tables=6561, exact_axis_endpoint_pairs=axis_pairs,
                  candidates_checked=len(candidates), candidate_endpoint_witnesses=endpoint_witness_checks,
                  frozen_seed_gate_checks=seed_gate_checks, path_cuts=len(data['counterexamples']),
                  coordinate_paths=path_count, coordinate_steps=path_steps,
                  frozen_valid_row_cube_checks=cube_checks,
                  final_variables=len(names), final_clauses=len(clauses),
                  exact_base_and_final_cnf_reconstruction=True, independent_drup_verified=True,
                  unchanged_rule90_control=control,
                  scope='Excludes the specified padded N3/base3/T3/q7 automatic construction class; neither proves nor kills R1')
    destination = HERE/'direct-dfa-base3-N3-T3-q7-independent-check.json'
    if destination.exists():
        assert json.loads(destination.read_text()) == report
    else:
        destination.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
