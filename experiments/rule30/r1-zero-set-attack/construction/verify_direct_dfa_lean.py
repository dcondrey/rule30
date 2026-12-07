"""Independent all-endpoint and clause replay for the lean direct-DFA search.

Endpoint sets are computed differently from the synthesis backend: an
unbounded coarse-prefix difference graph, followed by exhaustive fixed low
words. No production observation, cube, path-cut, or replay helper is used.
"""
from collections import deque
import argparse
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
import subprocess
import sys
import time
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r1-isolated-column'))
from drat_trim import drat_trim

sys.dont_write_bytecode = True
from direct_dfa_synthesis import Synthesis
from direct_dfa_check import HERE, check_centre, check_gates
from memory2_pair_extension import FWD
from verify_direct_dfa_path import scalar


class AuditBase(Synthesis):
    def add_aperiodicity(self):
        self.cnf.add(*[-v for v in self.clock])


def axis_value(delta, number):
    q = 0
    for bit in bin(number)[2:]:
        q = delta[q][int(bit)]
    return q


def moore_counts(model):
    """Diagnostic only: full output-vector equivalence and reachability."""
    size = len(model['transitions'])
    keys = [tuple(model['outputs'][p][s][q]
                  for p in range(model['period']) for s in range(model['spatial']))
            for q in range(size)]
    def partition(values):
        ids = {}
        return [ids.setdefault(value, len(ids)) for value in values]
    classes = partition(keys)
    while True:
        following = partition([(classes[q], *(classes[r] for r in model['transitions'][q]))
                               for q in range(size)])
        if following == classes:
            break
        classes = following
    reached, queue = {0}, [0]
    for q in queue:
        for r in model['transitions'][q]:
            if r not in reached:
                reached.add(r)
                queue.append(r)
    return len(set(classes)), len(reached), len({classes[q] for q in reached})


def independent_endpoints(delta):
    """Exact all-n relation by n=2^L*m+r, P<2^L, H<=2^L.

The finite coarse graph represents all pairs m,m+c, c in {0,1},
including whether m is positive. Append every L-bit r and r+P mod2^L
with its required carry c. The threshold only matters when m=0.
"""
    size = len(delta)
    assert 1 <= size <= 5 and delta[0][0] == 0
    onset = 1 << size
    period = onset*math.lcm(*range(1, size+1))
    length = period.bit_length()
    initial = (0, 0, 0, False)
    seen, queue = {initial}, deque([initial])
    while queue:
        q, r, difference, positive = queue.popleft()
        for a, b in itertools.product((0, 1), repeat=2):
            following_difference = 2*difference+b-a
            if following_difference not in (0, 1):
                continue
            following = (delta[q][a], delta[r][b], following_difference, positive or bool(a))
            if following not in seen:
                seen.add(following)
                queue.append(following)
    assert len(seen) <= 4*size*size
    groups = {(c, positive): [] for c in (0, 1) for positive in (False, True)}
    for q, r, c, positive in seen:
        groups[c, positive].append((q, r))
    modulus = 1 << length
    maps = [tuple(range(size))]
    for _ in range(length):
        maps = [tuple(delta[q][bit] for q in row) for row in maps for bit in (0, 1)]
    paired_maps = {(c, positive): set() for c in (0, 1) for positive in (False, True)}
    for low in range(modulus):
        carry, shifted = divmod(low+period, modulus)
        pair = (maps[low], maps[shifted])
        paired_maps[carry, True].add(pair)
        if low >= onset:
            paired_maps[carry, False].add(pair)
    result = set()
    for key, low_pairs in paired_maps.items():
        for left, right in low_pairs:
            for q, r in groups[key]:
                result.add((left[q], right[r]))
    return result, dict(coarse_states=len(seen), low_words=modulus)


def check_observation(model, saved, cache):
    axis = tuple((row[0], row[2]) for row in model['transitions'])
    if axis not in cache:
        cache[axis] = independent_endpoints(axis)
    exact, counts = cache[axis]
    relation = saved['endpoint_relation']
    size, period = len(axis), model['period']
    onset, shift = 2**size, 2**size*math.lcm(*range(1, size+1))
    assert (relation['onset_bound'], relation['period_bound']) == (onset, shift)
    assert {(p['left'], p['right']) for p in relation['pairs']} == exact
    assert len(relation['pairs']) == len(exact)
    for pair in relation['pairs']:
        n, m = pair['n'], pair['shifted']
        assert n >= onset and m == n+shift
        assert (axis_value(axis, n), axis_value(axis, m)) == (pair['left'], pair['right'])
    reached, queue = {0}, [0]
    for q in queue:
        for r in axis[q]:
            if r not in reached:
                reached.add(r)
                queue.append(r)
    assert saved['reachable_axis_states'] == sorted(reached)
    assert saved['all_diagonal'] == all(a == b for a, b in exact)
    folded = {}
    low = period.bit_length()-1
    for phase in range(period):
        for pair in relation['pairs']:
            targets = []
            for q in (pair['left'], pair['right']):
                for bit in range(low-1, -1, -1):
                    assert q in reached  # Only the final spatial-1 step may leave.
                    q = model['transitions'][q][2*((phase >> bit) & 1)+int(bit == 0)]
                targets.append(q)
            if targets[0] != targets[1]:
                key = (phase, *sorted(targets))
                folded.setdefault(key, pair['n'])
    expected = [dict(phase=p, left=a, right=b, witness_n=folded[p, a, b])
                for p, a, b in sorted(folded)]
    assert saved['folded_edges'] == expected
    witness = None
    for edge in expected:
        p, a, b = edge['phase'], edge['left'], edge['right']
        out = model['outputs'][p][1 % model['spatial']]
        if model['clock'][p] == 0 and out[a] != out[b]:
            n = edge['witness_n']
            times = [period*n+p, period*(n+shift)+p]
            assert scalar(model, times[0], 1) != scalar(model, times[1], 1)
            witness = dict(phase=p, coarse_time=n, actual_times=times,
                           onset_bound=onset, period_bound=shift)
            break
    assert saved['aperiodic'] == (witness is not None)
    assert saved['witness'] == witness
    return counts


def check_path(synth, model, cut):
    t, x = cut['time'], cut['space']
    if cut['kind'] == 'gate':
        assert t >= 0 and x >= 1
        coordinates = [(t, x-1), (t, x), (t, x+1), (t+1, x)]
        assert cut['clock_assignment'] is None
    else:
        assert cut['kind'] == 'centre' and t >= 1 and x is None
        coordinates = [(t, 0)]
    assert len(cut['paths']) == len(coordinates)
    values, ingredients, steps_checked = [], [], 0
    for path, (tt, xx) in zip(cut['paths'], coordinates):
        assert (path['time'], path['space']) == (tt, xx)
        q, used = 0, set()
        width = max(1, tt.bit_length(), xx.bit_length())
        assert len(path['steps']) == width
        for bit, step in zip(range(width-1, -1, -1), path['steps']):
            symbol = 2*((tt >> bit) & 1)+((xx >> bit) & 1)
            target = model['transitions'][q][symbol]
            literal = synth.delta[q][symbol][target]
            assert step == dict(bit_position=bit, source=q, symbol=symbol, target=target, literal=literal)
            q = target
            used.add(literal)
            steps_checked += 1
        variable = synth.outputs[tt % 4][xx % 14][q]
        value = model['outputs'][tt % 4][xx % 14][q]
        literal = variable if value else -variable
        assert path['final_state'] == q
        assert (path['output_variable'], path['output_value'], path['output_literal']) == (variable, value, literal)
        assert scalar(model, tt, xx) == value
        values.append(value)
        ingredients.append((used, literal))
    retained = cut['retained_output_sites']
    assert retained == sorted(set(retained)) and retained
    assert all(0 <= i < len(values) for i in retained)
    transitions, implicant = set(), set()
    for i in retained:
        used, literal = ingredients[i]
        transitions |= used
        implicant |= used | {literal}
    if cut['kind'] == 'gate':
        legal = [(*bits, FWD[30](*bits)) for bits in itertools.product((0, 1), repeat=3)]
        assert not any(all(row[i] == values[i] for i in retained) for row in legal)
        for dropped in retained:
            assert any(all(row[i] == values[i] for i in retained if i != dropped) for row in legal)
    else:
        assert retained == [0]
        p, v = t % 4, model['clock'][t % 4]
        variable = synth.clock[p]
        literal = variable if v else -variable
        assert values[0] != v
        assert cut['clock_assignment'] == dict(phase=p, value=v, variable=variable, literal=literal)
        implicant.add(literal)
    assert not any(-v in implicant for v in implicant)
    assert cut['transition_literals'] == len(transitions) <= 20
    assert cut['implicant'] == sorted(implicant)
    clause = sorted(-v for v in implicant)
    assert cut['clause'] == clause
    synth.cnf.add(*clause)
    return len(coordinates), steps_checked


def verify(path, streamed=False):
    opener = gzip.open if path.suffix == '.gz' else open
    if streamed:
        from streamed_report import load_streamed
        data = load_streamed(path)
    else:
        with opener(path, 'rt') as stream:
            data = json.load(stream)
    assert (data['states'], data['period'], data['spatial'], data['rule']) == (5, 4, 14, 30)
    assert data['exact_unbounded_observation_test'] and not data['long_witness_circuit']
    synth = AuditBase(5, 4, 14, 100, 30, bound_mode='msb', symmetry=True)
    synth.cnf.add(*synth.clock)
    for t in range(1, 8):
        synth.add_centre(t)
    for t in range(8):
        for x in range(1, 29):
            synth.add_gate(t, x)
    shared = data.get('shared_observation_selectors', False)
    raw_prune = data.get('raw_output_nonconstant_prune', False)
    if raw_prune:
        assert shared
        selectors = []
        for p in range(4):
            for a, b in itertools.combinations(range(5), 2):
                selector = synth.cnf.var(('observation_pair_shared', p, a, b))
                selectors.append(selector)
                left, right = synth.outputs[p][1][a], synth.outputs[p][1][b]
                synth.cnf.add(-selector, -synth.clock[p])
                synth.cnf.add(-selector, left, right)
                synth.cnf.add(-selector, -left, -right)
        synth.cnf.add(*selectors)
    composed = data.get('composed_observation', False)
    if composed:
        assert shared and raw_prune
        before = set(synth.cnf.clauses)
        selectors = []
        for p in range(4):
            values = []
            for q in range(5):
                value = synth.cnf.var(('observation_composed_value', p, q))
                values.append(value)
                for target in range(5):
                    transition = synth.delta[q][2*(p % 2)+1][target]
                    output = synth.outputs[p][1][target]
                    synth.cnf.add(-transition, -value, output)
                    synth.cnf.add(-transition, value, -output)
            for a, b in itertools.combinations(range(5), 2):
                selector = synth.cnf.var(('observation_composed_pair', p, a, b))
                selectors.append(selector)
                synth.cnf.add(-selector, -synth.clock[p])
                synth.cnf.add(-selector, values[a], values[b])
                synth.cnf.add(-selector, -values[a], -values[b])
        synth.cnf.add(*selectors)
        assert sorted(synth.cnf.clauses-before) == [tuple(row) for row in data['composed_base_clauses']]
    assert (len(synth.cnf.variables), len(synth.cnf.clauses)) == (
        data.get('seed_variables', data['base_variables']), data.get('seed_clauses', data['base_clauses']))
    imported = data.get('imported_counts', {})
    imported_candidates = imported.get('candidates', data.get('imported_candidate_count', 0))
    imported_paths = imported.get('paths', data.get('imported_path_cut_count', 0))
    imported_observations = imported.get('observations', data.get('imported_observation_cut_count', 0))
    imported_composed = imported.get('composed', 0)
    imported_events = imported_paths+imported_observations+imported_composed
    base_events = imported_events+data.get('seeded_composed_cuts', imported_composed)-imported_composed
    if data.get('semantic_resume_source'):
        source = Path(data['semantic_resume_source'])
        if not source.is_absolute():
            source = HERE.parents[3]/source
        file_digest = hashlib.sha256()
        with source.open('rb') as stream:
            for chunk in iter(lambda: stream.read(1024*1024), b''):
                file_digest.update(chunk)
        assert file_digest.hexdigest() == data['semantic_resume_file_sha256']
        source_opener = gzip.open if source.suffix == '.gz' else open
        if streamed:
            previous = load_streamed(source)
        else:
            with source_opener(source, 'rt') as stream:
                previous = json.load(stream)
        assert (previous['candidate_count'], previous['path_cut_count'], previous['observation_cut_count']) == (
            imported_candidates, imported_paths, imported_observations)
        assert previous.get('composed_observation_cut_count', 0) == imported_composed
        assert data['candidate_models'][:imported_candidates] == previous['candidate_models']
        assert data['refinement_order'][:imported_events] == previous['refinement_order']
        for old, new in zip(previous['counterexamples'], data['counterexamples'][:imported_paths]):
            for key in ('kind', 'time', 'space', 'candidate', 'retained_output_sites'):
                assert old[key] == new[key]
            assert len(old['paths']) == len(new['paths'])
            for a, b in zip(old['paths'], new['paths']):
                for key in ('time', 'space', 'final_state', 'output_value'):
                    assert a[key] == b[key]
                assert len(a['steps']) == len(b['steps'])
                for x, y in zip(a['steps'], b['steps']):
                    assert all(x[key] == y[key] for key in ('bit_position', 'source', 'symbol', 'target'))
        assert [c['candidate'] for c in data['observation_cuts'][:imported_observations]] == [
            c['candidate'] for c in previous['observation_cuts']]
        if imported_composed:
            assert data['composed_observation_cuts'][:imported_composed] == previous['composed_observation_cuts']
        if streamed:
            previous.close()
        del previous
    else:
        assert imported_candidates == imported_events == 0
    if not base_events:
        assert (len(synth.cnf.variables), len(synth.cnf.clauses)) == (data['base_variables'], data['base_clauses'])
    candidates, cache = data['candidate_models'], {}
    assert len(candidates) == data['candidate_count']
    endpoint_count = 0
    moore_histograms = dict(all_state_classes={}, reachable_states={}, reachable_minimized_states={})
    new_moore_histograms = dict(all_state_classes={}, reachable_states={}, reachable_minimized_states={})
    last_progress = time.monotonic()
    for number, candidate in enumerate(candidates):
        model = candidate['model']
        assert (model['period'], model['spatial'], len(model['transitions'])) == (4, 14, 5)
        assert model['transitions'][0][0] == 0 and any(model['clock']) and not all(model['clock'])
        earlier = set()
        for row in model['transitions']:
            for destination in row:
                assert 0 <= destination < 5
                assert destination < 2 or destination-1 in earlier
                earlier.add(destination)
        if raw_prune and number >= imported_candidates:
            assert any(model['clock'][p] == 0 and len(set(model['outputs'][p][1])) > 1 for p in range(4))
        check_observation(model, candidate['observation'], cache)
        for key, count in zip(moore_histograms, moore_counts(model)):
            histogram = moore_histograms[key]
            histogram[str(count)] = histogram.get(str(count), 0)+1
            if number >= imported_candidates:
                histogram = new_moore_histograms[key]
                histogram[str(count)] = histogram.get(str(count), 0)+1
        endpoint_count += len(candidate['observation']['endpoint_relation']['pairs'])
        if time.monotonic()-last_progress >= 10:
            print(json.dumps(dict(progress='independent endpoint replay', candidates=number+1,
                                  total=len(candidates), unique_axes=len(cache))), flush=True)
            last_progress = time.monotonic()
    path_seen, observation_seen, composed_seen = set(), set(), set()
    coordinate_paths = transition_steps = 0
    for event_number, event in enumerate(data['refinement_order']):
        i = event['index']
        if event['kind'] == 'path':
            assert i not in path_seen
            path_seen.add(i)
            cut = data['counterexamples'][i]
            candidate = candidates[cut['candidate']]
            assert candidate['observation']['aperiodic']
            a, b = check_path(synth, candidate['model'], cut)
            coordinate_paths += a
            transition_steps += b
        elif event['kind'] == 'composed':
            assert composed and i not in composed_seen
            composed_seen.add(i)
            cut = data['composed_observation_cuts'][i]
            candidate = candidates[cut['candidate']]
            model, observed = candidate['model'], candidate['observation']
            assert not observed['aperiodic']
            guards = [(q, a, model['transitions'][q][a])
                      for q in observed['reachable_axis_states'] for a in (0, 2)]
            pairs = set()
            for phase in range(4):
                for pair in observed['endpoint_relation']['pairs']:
                    a = model['transitions'][pair['left']][2*(phase//2)]
                    b = model['transitions'][pair['right']][2*(phase//2)]
                    if a != b:
                        pairs.add((phase, min(a, b), max(a, b)))
            assert cut['axis_guard'] == [list(row) for row in guards]
            assert cut['pre_final_pairs'] == [list(row) for row in sorted(pairs)]
            clause = tuple(sorted({-synth.delta[q][a][target] for q, a, target in guards} |
                                  {synth.cnf.variables['observation_composed_pair', p, a, b]
                                   for p, a, b in pairs}))
            fresh = [] if clause in synth.cnf.clauses else [clause]
            assert fresh == [tuple(row) for row in cut['clauses']]
            synth.cnf.add(*clause)
        else:
            assert event['kind'] == 'observation' and i not in observation_seen
            observation_seen.add(i)
            cut = data['observation_cuts'][i]
            candidate = candidates[cut['candidate']]
            model, observed = candidate['model'], candidate['observation']
            assert not observed['aperiodic']
            before_vars, fresh = len(synth.cnf.variables), set()
            def append(*literals):
                clause = set(literals)
                if any(-v in clause for v in clause):
                    return
                normalized = tuple(sorted(clause))
                if normalized not in synth.cnf.clauses:
                    fresh.add(normalized)
                synth.cnf.add(*normalized)
            symbols = (0, 2) if observed['all_diagonal'] else range(4)
            guard = [-synth.delta[q][a][model['transitions'][q][a]]
                     for q in observed['reachable_axis_states'] for a in symbols]
            selectors = []
            for j, edge in enumerate(observed['folded_edges']):
                p = edge['phase']
                name = (('observation_pair_shared', p, edge['left'], edge['right']) if shared
                        else ('observation_pair', i, j))
                selector = synth.cnf.var(name)
                selectors.append(selector)
                a, b = synth.outputs[p][1][edge['left']], synth.outputs[p][1][edge['right']]
                append(-selector, -synth.clock[p])
                append(-selector, a, b)
                append(-selector, -a, -b)
            append(*guard, *selectors)
            assert len(synth.cnf.variables)-before_vars == cut['added_variables']
            assert sorted(fresh) == [tuple(c) for c in cut['clauses']]
        if event_number+1 == base_events:
            assert (len(synth.cnf.variables), len(synth.cnf.clauses)) == (data['base_variables'], data['base_clauses'])
        if time.monotonic()-last_progress >= 10:
            print(json.dumps(dict(progress='independent necessary-clause replay', events=event_number+1,
                                  total=len(data['refinement_order']), paths=len(path_seen),
                                  observations=len(observation_seen), composed=len(composed_seen))), flush=True)
            last_progress = time.monotonic()
    assert path_seen == set(range(data['path_cut_count']))
    assert observation_seen == set(range(data['observation_cut_count']))
    assert composed_seen == set(range(data.get('composed_observation_cut_count', 0)))
    assert (len(synth.cnf.variables), len(synth.cnf.clauses)) == (data['variables'], data['clauses'])
    if streamed:
        raw_digest = data.raw_sha256
    else:
        digest = hashlib.sha256()
        with opener(path, 'rb') as stream:
            for chunk in iter(lambda: stream.read(1024*1024), b''):
                digest.update(chunk)
        raw_digest = digest.hexdigest()
    result = dict(evidence='C independent exact endpoint and necessary-clause replay',
                  source=path.name.removesuffix('.gz'), source_sha256=raw_digest, reported_sat=data['sat'],
                  candidates_checked=len(candidates), unique_axis_tables=len(cache),
                  endpoint_pairs_checked=endpoint_count,
                  independent_coarse_states=sum(v[1]['coarse_states'] for v in cache.values()),
                  path_cuts_checked=len(path_seen), observation_cuts_checked=len(observation_seen),
                  coordinate_paths=coordinate_paths, transition_steps=transition_steps,
                  exact_cnf_reconstruction=True)
    # Added only for the resumed audit, preserving the earlier saved report.
    if shared or raw_prune or imported_events:
        result['moore_state_diagnostic'] = dict(
            evidence='M candidate diagnostic, not a proof or census of realizable diagrams',
            output='Entire time-phase/spatial-phase output vector at every core state',
            histograms=moore_histograms, new_candidates_histograms=new_moore_histograms)
    if shared or raw_prune or imported_events:
        result.update(shared_observation_selectors=shared, raw_output_nonconstant_prune=raw_prune,
                      imported_candidates=imported_candidates, imported_path_cuts=imported_paths,
                      imported_observation_cuts=imported_observations,
                      semantic_imports_preserved=True)
    if composed:
        result.update(composed_observation=True, composed_cuts_checked=len(composed_seen),
                      imported_composed_cuts=imported_composed,
                      seeded_composed_cuts=data['seeded_composed_cuts'])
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
        assert candidates[-1]['observation']['aperiodic']
        model = data['certificate']['model']
        assert check_centre(model)['valid'] and check_gates(model, 30)['valid']
        result['full_coordinate_closure_reverified'] = True
    sys.path.insert(0, str(HERE.parents[1]/'ladder-rung2'))
    from controls import rule90_control
    result['unchanged_rule90_control'] = rule90_control(6)
    assert all(row['L90_bijective'] and row['torus_ok'] for row in result['unchanged_rule90_control'])
    if streamed:
        data.close()
    return result


def endpoint_regression():
    from direct_dfa_observation import endpoint_pairs
    rows = []
    for size in (1, 2, 3):
        tables = pairs = coarse_states = 0
        for rest in itertools.product(range(size), repeat=2*size-1):
            flat = (0,)+rest
            delta = tuple(tuple(flat[2*q:2*q+2]) for q in range(size))
            actual, counts = independent_endpoints(delta)
            recorded = endpoint_pairs(delta)
            assert actual == {(p['left'], p['right']) for p in recorded['pairs']}
            tables += 1
            pairs += len(actual)
            coarse_states += counts['coarse_states']
        rows.append(dict(states=size, transition_tables=tables, endpoint_pairs=pairs,
                         independent_coarse_states=coarse_states))
    result = dict(evidence='C exact independent finite regression',
                  distinction='Compares every endpoint pair, not only output-label equivalence classes',
                  rows=rows)
    path = HERE/'direct-dfa-endpoint-independent-regression.json'
    if path.exists():
        assert json.loads(path.read_text()) == result
    else:
        path.write_text(json.dumps(result, indent=2)+'\n')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=Path, nargs='?')
    parser.add_argument('--write', action='store_true')
    parser.add_argument('--endpoint-regression', action='store_true')
    parser.add_argument('--stream', action='store_true', help='Use lossless temporary SQLite arrays (requires ijson)')
    args = parser.parse_args()
    if args.endpoint_regression:
        print(json.dumps(endpoint_regression(), indent=2))
        raise SystemExit(0)
    assert args.path is not None
    result = verify(args.path, streamed=args.stream)
    output = args.path.with_name(args.path.name.removesuffix('.gz').removesuffix('.json')+'-independent-check.json')
    if args.write:
        assert not output.exists()
        output.write_text(json.dumps(result, indent=2)+'\n')
    elif output.exists():
        assert json.loads(output.read_text()) == result
    print(json.dumps(result, indent=2))
