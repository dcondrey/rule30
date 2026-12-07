"""Independent base, observation, and geometric-cut replay of the T40 pool.

Production build supplies variable names/IDs and a comparison formula.
Expected clauses, endpoint relations, scalar paths and invalid cubes are
reconstructed without production observation, path, cut or replay helpers.
"""
from collections import Counter
import argparse
import bisect
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
from direct_dfa_odd_phase_cadical import build
from verify_odd_phase_observation_independent import independent, run_state
from verify_direct_dfa_path import scalar
from memory2_pair_extension import FWD

HERE = Path(__file__).resolve().parent


class JoinedArrays:
    def __init__(self, segments, field):
        self.segments, self.field = segments, field
        self.starts, self.candidate_starts = [0], [0]
        for segment in segments:
            self.starts.append(self.starts[-1]+len(segment[field]))
            self.candidate_starts.append(self.candidate_starts[-1]+len(segment['candidate_models']))

    def __len__(self):
        return self.starts[-1]

    def __getitem__(self, index):
        assert 0 <= index < len(self)
        part = bisect.bisect_right(self.starts, index)-1
        value = self.segments[part][self.field][index-self.starts[part]]
        if self.field == 'counterexamples':
            value = dict(value, candidate=value['candidate']+self.candidate_starts[part])
        return value

    def __iter__(self):
        for part, segment in enumerate(self.segments):
            for value in segment[self.field]:
                if self.field == 'counterexamples':
                    value = dict(value, candidate=value['candidate']+self.candidate_starts[part])
                yield value


def load_segments(path, streamed):
    path = path.resolve()
    if not path.exists():
        path = path.with_suffix(path.suffix+'.gz')
    if streamed:
        from streamed_report import load_streamed
        record = load_streamed(path)
        digest = record.raw_sha256
    else:
        raw = gzip.decompress(path.read_bytes()) if path.suffix == '.gz' else path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        record = json.loads(raw)
    segments, provenance = [], []
    resume = record.get('semantic_resume')
    if resume:
        prior_path = Path(resume['source'])
        assert hashlib.sha256(prior_path.read_bytes()).hexdigest() == resume['source_gzip_sha256']
        segments, provenance = load_segments(prior_path, streamed)
        prior = segments[-1]
        assert provenance[-1]['raw_sha256'] == resume['source_raw_sha256']
        assert prior['candidate_count'] == resume['source_candidates']
        assert prior['path_cut_count'] == resume['source_path_cuts']
        assert prior['clauses']-prior['base_clauses'] == resume['fresh_source_clauses']
        assert prior.get('semantic_resume') == resume['ancestor']
        digest_stream = hashlib.sha256()
        for index, cut in enumerate(prior['counterexamples']):
            digest_stream.update((json.dumps([index, cut['clause']], separators=(',', ':'))+'\n').encode())
        assert digest_stream.hexdigest() == resume['source_clause_stream_sha256']
        assert resume['exact_cached_observations_reproduced'] and resume['every_source_path_regenerated']
    segments.append(record)
    provenance.append(dict(source=path.name, raw_sha256=digest))
    return segments, provenance


def forest(edges):
    chosen = []
    for phase, a, b in sorted(set(map(tuple, edges))):
        reached = {a}
        while True:
            following = reached | {v for p, u, v in chosen if p == phase and u in reached}
            following |= {u for p, u, v in chosen if p == phase and v in reached}
            if following == reached:
                break
            reached = following
        if b not in reached:
            chosen.append((phase, a, b))
    return chosen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', nargs='?', type=Path,
                        default=HERE/'direct-dfa-odd-phase-R30-N3-T40-q8-cadical60.json')
    parser.add_argument('--stream', action='store_true')
    args = parser.parse_args()
    segments, provenance = load_segments(args.source, args.stream)
    source_sha256 = provenance[-1]['raw_sha256']
    data = dict(segments[-1])
    data['candidate_models'] = JoinedArrays(segments, 'candidate_models')
    data['counterexamples'] = JoinedArrays(segments, 'counterexamples')
    data['candidate_count'] = len(data['candidate_models'])
    data['path_cut_count'] = len(data['counterexamples'])
    data['base_variables'], data['base_clauses'] = segments[0]['base_variables'], segments[0]['base_clauses']
    assert (data['states'], data['period'], data['spatial'], data['rule']) == (3, 40, 8, 30)
    assert data['sat'] is None and data['reason'] == 'time cap'
    assert data['uniform_gate_product_bound'] == 3**4*8*40*8 == 207360
    synth, specification = build()
    names = synth.cnf.variables
    assert not any(name[0] == 'clock' for name in names)
    clauses = set()
    def add(*values):
        values = set(values)
        if not any(-v in values for v in values):
            clauses.add(tuple(sorted(values)))
    def onehot(values):
        add(*values)
        for a, b in itertools.combinations(values, 2):
            add(-a, -b)
    add(synth.true)
    for row in synth.delta:
        for options in row:
            onehot(options)
    add(synth.delta[0][0][0])
    sizes = {n: names['axis_reachable_size', n] for n in range(1, 4)}
    onehot(list(sizes.values()))
    for size, chosen in sizes.items():
        for q in range(size):
            for symbol in (0, 2):
                for target in range(size, 3):
                    add(-chosen, -synth.delta[q][symbol][target])
        for target in range(1, size):
            add(-chosen, *(synth.delta[q][symbol][target]
                           for q in range(target) for symbol in (0, 2)))
        preceding = []
        for q in range(size):
            for symbol in (0, 2):
                for target in range(2, size):
                    add(-chosen, -synth.delta[q][symbol][target],
                        *(row[target-1] for row in preceding))
                preceding.append(synth.delta[q][symbol])
    def composed(p, q, x):
        return names['general_composed_output', p, q, x]
    def selector(p, a, b):
        return names['general_mask_pair', p, a, b]
    for p in range(40):
        for q in range(3):
            for x in (0, 1):
                v = composed(p, q, x)
                for target in range(3):
                    selected = synth.delta[q][2*(p % 2)+x][target]
                    actual = synth.outputs[p][x][target]
                    add(-selected, -v, actual)
                    add(-selected, v, -actual)
        for a, b in itertools.combinations(range(3), 2):
            selected = selector(p, a, b)
            add(-selected, -composed(p, a, 0))
            add(-selected, -composed(p, b, 0))
            add(-selected, composed(p, a, 1), composed(p, b, 1))
            add(-selected, -composed(p, a, 1), -composed(p, b, 1))
    catalog_source = HERE/'direct-dfa-odd-phase-N3-T40-q8.json'
    assert hashlib.sha256(catalog_source.read_bytes()).hexdigest() == data['catalog_sha256']
    catalog = json.loads(catalog_source.read_text())['records']
    relations = {}
    endpoint_count = forest_count = 0
    for record in catalog:
        axis = tuple(map(tuple, record['axis']))
        size = len(axis)
        augmented = tuple(tuple(5*axis[q][bit]+(2*s+bit) % 5 for bit in (0, 1))
                          for q in range(size) for s in range(5))
        exact, _, _ = independent(augmented)
        saved = record['exact']
        assert exact == {tuple(row['states']) for row in saved['pairs']}
        assert (saved['H'], saved['P']) == (2**(5*size), 2**(5*size)*math.lcm(*range(1, 5*size+1)))
        folded = set()
        for item in saved['pairs']:
            qa, residue = divmod(item['states'][0], 5)
            qb, other = divmod(item['states'][1], 5)
            n = item['witness']
            assert n >= saved['H'] and residue == other == n % 5 == (n+saved['P']) % 5
            assert (run_state(axis, n), run_state(axis, n+saved['P'])) == (qa, qb)
            for r in range(8):
                a, b = qa, qb
                for bit in (r//4, r//2 % 2):
                    a, b = axis[a][bit], axis[b][bit]
                if a != b:
                    folded.add((8*residue+r, min(a, b), max(a, b)))
        assert sorted(folded) == list(map(tuple, record['pre_final_pairs']))
        tree = forest(folded)
        guards = [-sizes[size]]+[-synth.delta[q][2*bit][axis[q][bit]]
                                for q in range(size) for bit in (0, 1)]
        for p, a, b in tree:
            add(*guards, -composed(p, a, 0), composed(p, b, 0))
            add(*guards, composed(p, a, 0), -composed(p, b, 0))
        add(*guards, *(selector(*edge) for edge in tree))
        assert axis not in relations
        relations[axis] = saved
        endpoint_count += len(exact)
        forest_count += len(tree)
    assert len(relations) == 50 and forest_count == 1346
    assert len(clauses) == 4733
    def ground(t, x):
        if (t, x) == (0, 0):
            return [synth.true, -synth.true, -synth.true]
        return [names['state', ('coordinate', t, x), q] for q in range(3)]
    points = {key[1][1:] for key in names if key[0] == 'state'}
    for t, x in sorted(points):
        row, previous = ground(t, x), ground(t//2, x//2)
        onehot(row)
        time_literal = synth.true if t % 2 else -synth.true
        for q in range(3):
            for bit in (0, 1):
                mismatch = -time_literal if bit else time_literal
                for target in range(3):
                    add(-previous[q], mismatch, -synth.delta[q][2*bit+x % 2][target], row[target])
    for key, v in names.items():
        if key[0] == 'observed':
            _, t, x = key[1]
            for q, chosen in enumerate(ground(t, x)):
                actual = synth.outputs[t % 40][x % 8][q]
                add(-chosen, -v, actual)
                add(-chosen, v, -actual)
    for t in range(40):
        for x in range(1, 17):
            variables = [names['observed', ('coordinate', *point)]
                         for point in ((t, x-1), (t, x), (t, x+1), (t+1, x))]
            for bits in itertools.product((0, 1), repeat=3):
                add(*[-v if bit else v for v, bit in zip(variables, bits)],
                    variables[3] if FWD[30](*bits) else -variables[3])
    assert clauses == synth.cnf.clauses
    assert (len(names), len(clauses)) == (data['base_variables'], data['base_clauses']) == (4301, 30412)
    counts = dict(candidates=0, centre_endpoint_equalities=0, masked_witnesses=0,
                  seed_gate_checks=0, path_cuts=0, coordinate_paths=0,
                  transition_steps=0, truth_rows_checked=0)
    candidate_axes = Counter()
    last = time.monotonic()
    for candidate in data['candidate_models']:
        model, observed = candidate['model'], candidate['observation']
        assert 'clock' not in model and model['transitions'][0][0] == 0
        order = [0]
        for q in order:
            for symbol in (0, 2):
                target = model['transitions'][q][symbol]
                if target not in order:
                    order.append(target)
        assert order == list(range(len(order))) == observed['axis_order']
        axis = tuple((model['transitions'][q][0], model['transitions'][q][2]) for q in order)
        exact = relations[axis]
        assert observed['augmented_states'] == 5*len(axis)
        assert observed['endpoint_pairs'] == len(exact['pairs'])
        assert (observed['actual_onset_bound'], observed['actual_period_bound']) == (8*exact['H'], 8*exact['P'])
        for pair in exact['pairs']:
            n = pair['witness']
            for r in range(8):
                assert scalar(model, 8*n+r, 0) == scalar(model, 8*(n+exact['P'])+r, 0)
                counts['centre_endpoint_equalities'] += 1
        witness = observed['masked_witness']
        a, b = witness['times']
        assert a >= 8*exact['H'] and b-a == 8*exact['P']
        actual = [[scalar(model, t, x) for x in (0, 1)] for t in (a, b)]
        assert actual == witness['observations'] and actual[0][0] == actual[1][0] == 0
        assert actual[0][1] != actual[1][1]
        assert observed['centre_eventually_periodic'] and observed['masked_neighbour_aperiodic']
        assert observed['R1_countermodel_observation'] and observed['centre_failure'] is None
        counts['masked_witnesses'] += 1
        for t in range(40):
            for x in range(1, 17):
                a, b, c, out = [scalar(model, *point)
                               for point in ((t, x-1), (t, x), (t, x+1), (t+1, x))]
                assert out == FWD[30](a, b, c)
                counts['seed_gate_checks'] += 1
        counts['candidates'] += 1
        candidate_axes[str(axis)] += 1
        if time.monotonic()-last > 10:
            print(json.dumps(dict(progress=True, candidates=counts['candidates'])), flush=True)
            last = time.monotonic()
    legal = [(*bits, FWD[30](*bits)) for bits in itertools.product((0, 1), repeat=3)]
    boundaries, cumulative = {}, 0
    for index, segment in enumerate(segments):
        cumulative += len(segment['counterexamples'])
        boundaries[cumulative] = (index, segment)
    for cut in data['counterexamples']:
        model = data['candidate_models'][cut['candidate']]['model']
        t, x = cut['time'], cut['space']
        assert cut['kind'] == 'gate' and cut['clock_assignment'] is None and t >= 0 and x >= 1
        paths = []
        for tt, xx in ((t, x-1), (t, x), (t, x+1), (t+1, x)):
            q, steps = 0, []
            for position in range(max(1, tt.bit_length(), xx.bit_length())-1, -1, -1):
                symbol = 2*((tt >> position) & 1)+((xx >> position) & 1)
                target = model['transitions'][q][symbol]
                steps.append(dict(bit_position=position, source=q, symbol=symbol, target=target,
                                  literal=synth.delta[q][symbol][target]))
                q = target
            variable = synth.outputs[tt % 40][xx % 8][q]
            value = model['outputs'][tt % 40][xx % 8][q]
            paths.append(dict(time=tt, space=xx, steps=steps, final_state=q,
                              output_value=value, output_variable=variable,
                              output_literal=variable if value else -variable))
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
        assert all(abs(v) <= 997 for v in implicant)
        add(*cut['clause'])
        counts['path_cuts'] += 1
        counts['coordinate_paths'] += 4
        counts['transition_steps'] += sum(len(p['steps']) for p in paths)
        counts['truth_rows_checked'] += 8
        if counts['path_cuts'] in boundaries:
            index, segment = boundaries[counts['path_cuts']]
            assert (len(names), len(clauses)) == (segment['variables'], segment['clauses'])
            if index+1 < len(segments):
                after = segments[index+1]
                assert (len(names), len(clauses)) == (after['base_variables'], after['base_clauses'])
    assert counts['candidates'] == data['candidate_count']
    assert counts['path_cuts'] == data['path_cut_count']
    assert (len(names), len(clauses)) == (data['variables'], data['clauses'])
    text = f'p cnf {len(names)} {len(clauses)}\n'+''.join(' '.join(map(str, row))+' 0\n' for row in sorted(clauses))
    sys.path.insert(0, str(HERE.parents[1]/'ladder-rung2'))
    from controls import rule90_control
    controls = rule90_control(6)
    assert all(row['L90_bijective'] and row['torus_ok'] for row in controls)
    report = dict(evidence='C independent necessary-clause and observation replay; search remains UNKNOWN',
                  source_sha256=source_sha256,
                  axis_catalogs=len(relations), catalog_endpoint_pairs=endpoint_count,
                  catalog_forest_edges=forest_count, **counts,
                  unique_candidate_axes=len(candidate_axes), variables=len(names), clauses=len(clauses),
                  reconstructed_cnf_sha256=hashlib.sha256(text.encode()).hexdigest(),
                  unchanged_rule90_control=controls,
                  scope='Validates the bounded T40 clause pool only; no R1 theorem or automatic-class refutation.')
    if len(segments) > 1:
        report['semantic_dependency_chain'] = provenance
        report['new_candidate_count'] = segments[-1]['candidate_count']
        report['new_path_cut_count'] = segments[-1]['path_cut_count']
    stem = args.source.name.removesuffix('.gz').removesuffix('.json')
    destination = HERE/(stem+'-independent-check.json')
    if destination.exists():
        assert json.loads(destination.read_text()) == report
    else:
        destination.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))
    for segment in segments:
        if hasattr(segment, 'close'):
            segment.close()


if __name__ == '__main__':
    main()
