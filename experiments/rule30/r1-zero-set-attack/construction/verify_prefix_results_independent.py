"""Replay both prefix-gated runs from their previously audited clean bases.

The new reachable-prefix CNF is independently rebuilt. Concrete prefix
gates use full coordinate residues; observations use independent endpoint
closures; paths/cubes are replayed without production cut helpers.
"""
import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from direct_dfa_general_cadical import build_general_base
from direct_dfa_odd_phase_cadical import build as build_odd
from direct_dfa_offaxis_encoding import observation_base as build_offaxis_observation
from direct_dfa_prefix_gates import PrefixGates
from verify_prefix_odd_independent import concrete_gates
from verify_direct_dfa_lean import independent_endpoints, axis_value
from verify_odd_phase_observation_independent import independent
from verify_direct_dfa_path import scalar
from streamed_report import load_streamed
from memory2_pair_extension import FWD

HERE = Path(__file__).resolve().parent


def audit(source):
    data = load_streamed(source)
    provenance = json.loads(source.with_name(source.name+'.provenance.json').read_text())
    assert data.raw_sha256 == provenance['raw_sha256'] and data.raw_bytes == provenance['raw_bytes']
    assert hashlib.sha256(source.read_bytes()).hexdigest() == provenance['gzip_sha256']
    assert data['sat'] is None and data['reason'] == 'time cap'
    kind, depth = data.get('kind', 'offaxis'), data['prefix_depth']
    if kind == 'offaxis':
        synth, original = build_offaxis_observation(4, 30)
        assert original == data['base_specification']['observation']
        for t in range(40):
            for x in range(1, 17):
                synth.add_gate(t, x)
        assert data['base_specification']['ordinary_seed'] == dict(
            gates=640, variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses))
    else:
        synth, original = build_general_base() if kind == 'binary' else build_odd()
        assert original == data['base_specification']['original']
    N, T, Q = synth.states, synth.period, synth.spatial
    assert (N, T, Q) == {'binary': (5, 4, 14), 'odd': (3, 40, 8), 'offaxis': (4, 40, 8)}[kind]
    assert depth >= 2 and data['complete_gate_bound'] == N**4*8*T*Q
    clauses = set(synth.cnf.clauses)
    prefix = PrefixGates(synth)
    added = prefix.add_depth(depth)
    assert added == data['base_specification']['prefix' if kind == 'offaxis' else 'prefix_gates']
    names = synth.cnf.variables
    def add(*values):
        values = set(values)
        if not any(-v in values for v in values):
            clauses.add(tuple(sorted(values)))
    def onehot(values):
        add(*values)
        for a, b in itertools.combinations(values, 2):
            add(-a, -b)
    tm, xm = T, Q
    while tm % 2 == 0:
        tm //= 2
    while xm % 2 == 0:
        xm //= 2
    assert (1 << depth) % (T//tm) == (1 << depth) % (Q//xm) == 0
    reach = {(q, t, x): names['prefix_reach', q, t, x]
             for q in range(N) for t in range(tm) for x in range(xm)}
    add(reach[0, 0, 0])
    for (q, t, x), active in reach.items():
        for a, b in itertools.product((0, 1), repeat=2):
            for target in range(N):
                add(-active, -synth.delta[q][2*a+b][target],
                    reach[target, (2*t+a) % tm, (2*x+b) % xm])
    def states(q, d, t, x):
        if d == 0:
            assert t == x == 0
            return [synth.true if target == q else -synth.true for target in range(N)]
        return [names['state', ('prefix_suffix', q, d, t, x), target] for target in range(N)]
    state_keys = {key[1][1:] for key in names if key[0] == 'state' and key[1][0] == 'prefix_suffix'}
    for q, d, t, x in state_keys:
        out, previous = states(q, d, t, x), states(q, d-1, t//2, x//2)
        onehot(out)
        time_literal = synth.true if t % 2 else -synth.true
        for start in range(N):
            for bit in (0, 1):
                mismatch = -time_literal if bit else time_literal
                for target in range(N):
                    add(-previous[start], mismatch, -synth.delta[start][2*bit+x % 2][target], out[target])
    for key, v in names.items():
        if key[0] == 'observed' and key[1][0] == 'prefix_suffix':
            _, q, rt, rx, d, t, x = key[1]
            phase, space = ((1 << d)*rt+t) % T, ((1 << d)*rx+x) % Q
            for target, selected in enumerate(states(q, d, t, x)):
                actual = synth.outputs[phase][space][target]
                add(-selected, -v, actual)
                add(-selected, v, -actual)
    for (q, rt, rx), active in reach.items():
        for t in range((1 << depth)-1):
            for x in range(1, (1 << depth)-1):
                out = [names['observed', ('prefix_suffix', q, rt, rx, depth, *point)]
                       for point in ((t, x-1), (t, x), (t, x+1), (t+1, x))]
                for bits in itertools.product((0, 1), repeat=3):
                    add(-active, *[-v if bit else v for v, bit in zip(out, bits)],
                        out[3] if FWD[30](*bits) else -out[3])
    assert clauses == synth.cnf.clauses
    assert (len(names), len(clauses)) == (data['base_variables'], data['base_clauses'])
    counts = dict(candidates=0, exact_observation_pairs=0, centre_equalities=0,
                  masked_witnesses=0, scalar_prefix_gates=0, full_prefix_residue_states=0,
                  seed_gates=0, path_cuts=0, paths=0, transition_steps=0, frozen_truth_rows=0)
    relations, prefix_cache = {}, {}
    moore_histogram = {}
    for candidate in data['candidate_models']:
        model, observed = candidate['model'], candidate['observation']
        assert 'clock' not in model and model['transitions'][0][0] == 0
        delta = tuple(map(tuple, model['transitions']))
        if kind == 'offaxis':
            reachable = {0}
            while True:
                following = reachable | {r for q in reachable for r in delta[q]}
                if following == reachable:
                    break
                reachable = following
            labels_by_state = {q: tuple(model['outputs'][p][x][q]
                                        for p in range(T) for x in range(Q)) for q in reachable}
            partition = {q: labels_by_state[q] for q in reachable}
            while True:
                names_by_signature = {}
                following = {}
                for q in sorted(reachable):
                    signature = (partition[q], tuple(partition[r] for r in delta[q]))
                    if signature not in names_by_signature:
                        names_by_signature[signature] = len(names_by_signature)
                    following[q] = names_by_signature[signature]
                if all((partition[q] == partition[r]) == (following[q] == following[r])
                       for q in reachable for r in reachable):
                    partition = following
                    break
                partition = following
            key = f'{len(reachable)} reachable / {len(set(partition.values()))} minimal'
            moore_histogram[key] = moore_histogram.get(key, 0)+1
        order = [0]
        for q in order:
            for symbol in (0, 2):
                if delta[q][symbol] not in order:
                    order.append(delta[q][symbol])
        assert order == list(range(len(order)))
        axis = tuple((delta[q][0], delta[q][2]) for q in order)
        if axis not in relations:
            if kind == 'binary':
                pairs = independent_endpoints(axis)[0]
                relations[axis] = pairs
            else:
                augmented = tuple(tuple(5*axis[q][bit]+(2*r+bit) % 5 for bit in (0, 1))
                                  for q in range(len(axis)) for r in range(5))
                pairs = independent(augmented)[0]
                # Representatives are looked up only after independently
                # checking the complete set from the immutable lifted catalog.
                catalog = json.loads((HERE/'direct-dfa-odd-phase-N3-T40-q8.json').read_text())['records']
                record = next(row for row in catalog if tuple(map(tuple, row['axis'])) == axis)
                assert pairs == {tuple(row['states']) for row in record['exact']['pairs']}
                relations[axis] = record['exact']
        if kind == 'binary':
            size = len(axis)
            H, P, scale = 2**size, 2**size*math.lcm(*range(1, size+1)), 4
            saved = observed['endpoint_relation']
            assert {(p['left'], p['right']) for p in saved['pairs']} == relations[axis]
            assert (saved['onset_bound'], saved['period_bound']) == (H, P)
            witnesses = []
            for pair in saved['pairs']:
                n = pair['n']
                assert n >= H and pair['shifted'] == n+P
                assert (axis_value(axis, n), axis_value(axis, n+P)) == (pair['left'], pair['right'])
                witnesses.append(n)
        else:
            exact = relations[axis]
            H, P, scale = exact['H'], exact['P'], 8
            witnesses = [pair['witness'] for pair in exact['pairs']]
            assert observed['endpoint_pairs'] == len(witnesses)
            assert (observed['actual_onset_bound'], observed['actual_period_bound']) == (scale*H, scale*P)
        for n in witnesses:
            for p in range(scale):
                assert scalar(model, scale*n+p, 0) == scalar(model, scale*(n+P)+p, 0)
                counts['centre_equalities'] += 1
            counts['exact_observation_pairs'] += 1
        witness = observed['masked_witness']
        a, b = witness['times']
        actual = [[scalar(model, t, x) for x in (0, 1)] for t in (a, b)]
        assert a >= scale*H and b-a == scale*P
        assert actual == witness['values' if kind == 'binary' else 'observations']
        assert actual[0][0] == actual[1][0] == 0 and actual[0][1] != actual[1][1]
        assert observed['R1_countermodel_observation'] and observed['centre_failure'] is None
        counts['masked_witnesses'] += 1
        if delta not in prefix_cache:
            prefix_cache[delta] = concrete_gates(delta, T, Q, depth)
        gates, full_states, projected = prefix_cache[delta]
        labels = [v for row in model['outputs'] for word in row for v in word]
        assert all(labels[g[3]] == FWD[30](*(labels[i] for i in g[:3])) for g in gates)
        assert candidate['prefix_check'] == dict(valid=True, gates=projected*((1 << depth)-1)*((1 << depth)-2))
        counts['scalar_prefix_gates'] += len(gates)
        counts['full_prefix_residue_states'] += full_states
        for t in range(8 if kind == 'binary' else 40):
            for x in range(1, 29 if kind == 'binary' else 17):
                values = [scalar(model, *point) for point in ((t, x-1), (t, x), (t, x+1), (t+1, x))]
                assert values[3] == FWD[30](*values[:3])
                counts['seed_gates'] += 1
        counts['candidates'] += 1
    legal = [(*bits, FWD[30](*bits)) for bits in itertools.product((0, 1), repeat=3)]
    for cut in data['counterexamples']:
        assert cut['kind'] == 'gate' and cut['clock_assignment'] is None
        model = data['candidate_models'][cut['candidate']]['model']
        t, x = cut['time'], cut['space']
        assert t >= 0 and x >= 1
        paths = []
        for tt, xx in ((t, x-1), (t, x), (t, x+1), (t+1, x)):
            q, steps = 0, []
            for position in range(max(1, tt.bit_length(), xx.bit_length())-1, -1, -1):
                symbol = 2*((tt >> position) & 1)+((xx >> position) & 1)
                target = model['transitions'][q][symbol]
                steps.append(dict(bit_position=position, source=q, symbol=symbol, target=target,
                                  literal=synth.delta[q][symbol][target]))
                q = target
            out = model['outputs'][tt % T][xx % Q][q]
            variable = synth.outputs[tt % T][xx % Q][q]
            paths.append(dict(time=tt, space=xx, steps=steps, final_state=q, output_value=out,
                              output_variable=variable, output_literal=variable if out else -variable))
        assert paths == cut['paths']
        retained = cut['retained_output_sites']
        assert retained == sorted(set(retained)) and retained
        values = [p['output_value'] for p in paths]
        assert all(any(row[i] != values[i] for i in retained) for row in legal)
        for omitted in retained:
            assert any(all(row[i] == values[i] for i in retained if i != omitted) for row in legal)
        transitions = {step['literal'] for i in retained for step in paths[i]['steps']}
        implicant = transitions | {paths[i]['output_literal'] for i in retained}
        assert not any(-v in implicant for v in implicant)
        assert cut['implicant'] == sorted(implicant) and cut['clause'] == sorted(-v for v in implicant)
        assert cut['transition_literals'] == len(transitions)
        add(*cut['clause'])
        counts['path_cuts'] += 1
        counts['paths'] += 4
        counts['transition_steps'] += sum(len(p['steps']) for p in paths)
        counts['frozen_truth_rows'] += 8
    assert counts['candidates'] == data['candidate_count'] and counts['path_cuts'] == data['path_cut_count']
    assert (len(names), len(clauses)) == (data['variables'], data['clauses'])
    digest = hashlib.sha256(f'p cnf {len(names)} {len(clauses)}\n'.encode())
    for clause in sorted(clauses):
        digest.update((' '.join(map(str, clause))+' 0\n').encode())
    sys.path.insert(0, str(HERE.parents[1]/'ladder-rung2'))
    from controls import rule90_control
    controls = rule90_control(6)
    assert all(row['L90_bijective'] and row['torus_ok'] for row in controls)
    report = dict(evidence='C independent prefix-CNF, observation, scalar gate and path replay; UNKNOWN remains',
                  kind=kind, source_raw_sha256=data.raw_sha256, source_gzip_sha256=provenance['gzip_sha256'],
                  original_base_rebuilt_from_previously_audited_constructor=True,
                  all_new_prefix_clauses_independently_rebuilt=True,
                  **counts, variables=len(names), clauses=len(clauses),
                  independent_cnf_sha256=digest.hexdigest(), unchanged_rule90_control=controls,
                  scope='Validates this exact necessary-clause pool only; no R1 or model-class refutation.')
    if kind == 'offaxis':
        report['Moore_full_output_vector_minimization_diagnostic'] = moore_histogram
    destination = HERE/(source.name.removesuffix('.json.gz')+'-independent-check.json')
    if destination.exists():
        assert json.loads(destination.read_text()) == report
    else:
        destination.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2), flush=True)
    data.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sources', nargs='*', type=Path)
    args = parser.parse_args()
    sources = args.sources or [HERE/f'direct-dfa-prefix-R30-{suffix}-d3-60.json.gz'
                               for suffix in ('N5-T4-q14', 'N3-T40-q8')]
    for source in sources:
        audit(source)
