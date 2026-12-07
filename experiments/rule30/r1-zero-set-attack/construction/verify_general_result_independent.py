"""Independent replay of the broad binary any-EP-centre UNKNOWN pool.

The producer supplies variable numbering and a base comparison formula.
This verifier independently rebuilds all base clauses, filters the old
independently audited pool by semantic gate kind, and replays every new
path cube and exact observation.  It imports no producer observation,
forest, path, cut, or gate-import implementation.
"""
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
import sys
import time

from direct_dfa_general_cadical import build_general_base
from verify_odd_phase_result_independent import forest
from verify_direct_dfa_lean import independent_endpoints, axis_value, check_path
from verify_direct_dfa_path import scalar
from streamed_report import load_streamed, HashReader
from memory2_pair_extension import FWD

HERE = Path(__file__).resolve().parent


def file_hash(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024*1024), b''):
            digest.update(block)
    return digest.hexdigest()


def main():
    import ijson
    source = HERE/'direct-dfa-general-R30-N5-T4-q14-cadical180.json.gz'
    data = load_streamed(source)
    provenance = json.loads(source.with_name(source.name+'.provenance.json').read_text())
    assert data.raw_sha256 == provenance['raw_sha256'] and data.raw_bytes == provenance['raw_bytes']
    assert file_hash(source) == provenance['gzip_sha256']
    assert (data['states'], data['period'], data['spatial'], data['rule']) == (5, 4, 14, 30)
    assert data['sat'] is None and data['reason'] == 'time cap'
    assert data['arbitrary_eventual_centre_period'] and data['no_clock_variables']
    assert data['no_early_centre_equations'] and data['uniform_gate_product_bound'] == 280000
    synth, specification = build_general_base()
    assert specification == data['base_specification']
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
    sizes = {n: names['axis_reachable_size', n] for n in range(1, 6)}
    onehot(list(sizes.values()))
    for size, chosen in sizes.items():
        for q in range(size):
            for symbol in (0, 2):
                for target in range(size, 5):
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
    for p in range(4):
        for q in range(5):
            for x in (0, 1):
                v = composed(p, q, x)
                for target in range(5):
                    chosen = synth.delta[q][2*(p % 2)+x][target]
                    actual = synth.outputs[p][x][target]
                    add(-chosen, -v, actual)
                    add(-chosen, v, -actual)
        for a, b in itertools.combinations(range(5), 2):
            chosen = selector(p, a, b)
            add(-chosen, -composed(p, a, 0))
            add(-chosen, -composed(p, b, 0))
            add(-chosen, composed(p, a, 1), composed(p, b, 1))
            add(-chosen, -composed(p, a, 1), -composed(p, b, 1))
    catalog_path = Path(specification['catalog_source'])
    catalog_audit = json.loads((HERE/'canonical-axis-catalog-independent-audit.json').read_text())
    catalog_hash = hashlib.sha256()
    catalog_axes = catalog_forests = 0
    with gzip.open(catalog_path, 'rb') as stream:
        for line in stream:
            catalog_hash.update(line)
            record = json.loads(line)
            size = record['states']
            axis = record['delta']
            tree = forest(record['pre_final_pairs'])
            guards = [-sizes[size]]+[-synth.delta[q][2*bit][axis[q][bit]]
                                    for q in range(size) for bit in (0, 1)]
            for p, a, b in tree:
                add(*guards, -composed(p, a, 0), composed(p, b, 0))
                add(*guards, composed(p, a, 0), -composed(p, b, 0))
            add(*guards, *(selector(*edge) for edge in tree))
            catalog_axes += 1
            catalog_forests += len(tree)
    assert catalog_hash.hexdigest() == catalog_audit['raw_sha256'] == specification['catalog_raw_sha256']
    assert catalog_axes == catalog_audit['all_records_distinct_canonical_and_reachable'] == 21091
    assert catalog_forests == specification['total_phase_forest_edges']
    def ground(t, x):
        if (t, x) == (0, 0):
            return [synth.true]+[-synth.true]*4
        return [names['state', ('coordinate', t, x), q] for q in range(5)]
    for t, x in sorted({key[1][1:] for key in names if key[0] == 'state'}):
        row, previous = ground(t, x), ground(t//2, x//2)
        onehot(row)
        time_literal = synth.true if t % 2 else -synth.true
        for q in range(5):
            for bit in (0, 1):
                mismatch = -time_literal if bit else time_literal
                for target in range(5):
                    add(-previous[q], mismatch, -synth.delta[q][2*bit+x % 2][target], row[target])
    for key, v in names.items():
        if key[0] == 'observed':
            _, t, x = key[1]
            for q, chosen in enumerate(ground(t, x)):
                actual = synth.outputs[t % 4][x % 14][q]
                add(-chosen, -v, actual)
                add(-chosen, v, -actual)
    for t in range(8):
        for x in range(1, 29):
            variables = [names['observed', ('coordinate', *point)]
                         for point in ((t, x-1), (t, x), (t, x+1), (t+1, x))]
            for bits in itertools.product((0, 1), repeat=3):
                add(*[-v if bit else v for v, bit in zip(variables, bits)],
                    variables[3] if FWD[30](*bits) else -variables[3])
    assert clauses == synth.cnf.clauses
    assert (len(names), len(clauses)) == (specification['variables'], specification['clauses'])
    synth.cnf.clauses = clauses
    print(json.dumps(dict(base_independently_rebuilt=True, variables=len(names), clauses=len(clauses))), flush=True)

    # Every old path was independently checked in the immutable source audit.
    # Here independently filter by kind, hash the complete source, and rebuild
    # the imported clause stream without any producer import implementation.
    imported = data['semantic_gate_import']
    old_path = Path(imported['source'])
    old_audit = json.loads((HERE/'direct-dfa-lean-path-R30-N5-T4-q14-shared-900-independent-check.json').read_text())
    assert imported['source_raw_sha256'] == old_audit['source_sha256']
    assert old_audit['exact_cnf_reconstruction'] and old_audit['semantic_imports_preserved']
    assert file_hash(old_path) == imported['source_gzip_sha256']
    stream_hash = hashlib.sha256()
    imported_count = ignored = 0
    before = len(clauses)
    last = time.monotonic()
    with gzip.open(old_path, 'rb') as raw:
        reader = HashReader(raw)
        for index, cut in enumerate(ijson.items(reader, 'counterexamples.item')):
            if cut['kind'] == 'centre':
                ignored += 1
                continue
            assert cut['kind'] == 'gate' and cut['clock_assignment'] is None
            assert all(abs(v) <= 381 for v in cut['clause'])
            add(*cut['clause'])
            stream_hash.update((json.dumps([index, cut['clause']], separators=(',', ':'))+'\n').encode())
            imported_count += 1
            if time.monotonic()-last > 10:
                print(json.dumps(dict(progress='independent audited-source gate filter', gates=imported_count,
                                      ignored_centre=ignored, raw_bytes=reader.bytes)), flush=True)
                last = time.monotonic()
        assert reader.digest.hexdigest() == imported['source_raw_sha256']
    assert imported_count == imported['imported_gate_cuts'] == 728441
    assert ignored == imported['ignored_centre_cuts'] == 2379
    assert imported_count+ignored == old_audit['path_cuts_checked']
    assert stream_hash.hexdigest() == imported['imported_gate_clause_stream_sha256']
    assert len(clauses)-before == imported['fresh_gate_clauses']
    assert (len(names), len(clauses)) == (data['base_variables'], data['base_clauses'])

    counts = dict(candidates=0, endpoint_pairs=0, centre_equalities=0, masked_witnesses=0,
                  seed_gate_checks=0, new_gate_cuts=0, coordinate_paths=0, transition_steps=0,
                  frozen_truth_rows=0)
    relations = {}
    for candidate in data['candidate_models']:
        model, observed = candidate['model'], candidate['observation']
        assert 'clock' not in model and model['transitions'][0][0] == 0
        order = [0]
        for q in order:
            for symbol in (0, 2):
                target = model['transitions'][q][symbol]
                if target not in order:
                    order.append(target)
        assert order == list(range(len(order))) == observed['reachable_axis_states']
        axis = tuple((model['transitions'][q][0], model['transitions'][q][2]) for q in order)
        size = len(axis)
        if axis not in relations:
            relations[axis] = independent_endpoints(axis)[0]
        pairs = relations[axis]
        H, P = 2**size, 2**size*math.lcm(*range(1, size+1))
        saved = observed['endpoint_relation']
        assert (saved['onset_bound'], saved['period_bound']) == (H, P)
        assert {(p['left'], p['right']) for p in saved['pairs']} == pairs
        assert len(saved['pairs']) == len(pairs)
        assert (observed['onset_bound'], observed['centre_period_bound']) == (4*H, 4*P)
        for pair in saved['pairs']:
            n = pair['n']
            assert n >= H and pair['shifted'] == n+P
            assert (axis_value(axis, n), axis_value(axis, n+P)) == (pair['left'], pair['right'])
            for p in range(4):
                assert scalar(model, 4*n+p, 0) == scalar(model, 4*(n+P)+p, 0)
                counts['centre_equalities'] += 1
            counts['endpoint_pairs'] += 1
        witness = observed['masked_witness']
        a, b = witness['times']
        assert a >= 4*H and b-a == 4*P
        actual = [[scalar(model, t, x) for x in (0, 1)] for t in (a, b)]
        assert actual == witness['values'] and actual[0][0] == actual[1][0] == 0
        assert actual[0][1] != actual[1][1]
        assert observed['centre_eventually_periodic'] and observed['masked_neighbour_aperiodic']
        assert observed['R1_countermodel_observation'] and observed['centre_failure'] is None
        counts['masked_witnesses'] += 1
        for t in range(8):
            for x in range(1, 29):
                a, b, c, out = [scalar(model, *point)
                               for point in ((t, x-1), (t, x), (t, x+1), (t+1, x))]
                assert out == FWD[30](a, b, c)
                counts['seed_gate_checks'] += 1
        counts['candidates'] += 1
        if time.monotonic()-last > 10:
            print(json.dumps(dict(progress='independent new observations', candidates=counts['candidates'])), flush=True)
            last = time.monotonic()
    for cut in data['counterexamples']:
        assert cut['kind'] == 'gate' and all(abs(v) <= 381 for v in cut['clause'])
        model = data['candidate_models'][cut['candidate']]['model']
        paths, steps = check_path(synth, model, cut)
        counts['new_gate_cuts'] += 1
        counts['coordinate_paths'] += paths
        counts['transition_steps'] += steps
        counts['frozen_truth_rows'] += 8
        if time.monotonic()-last > 10:
            print(json.dumps(dict(progress='independent new gate paths', cuts=counts['new_gate_cuts'])), flush=True)
            last = time.monotonic()
    assert counts['candidates'] == data['candidate_count']
    assert counts['new_gate_cuts'] == data['path_cut_count']
    assert (len(names), len(clauses)) == (data['variables'], data['clauses'])
    final_hash = hashlib.sha256(f'p cnf {len(names)} {len(clauses)}\n'.encode())
    for clause in sorted(clauses):
        final_hash.update((' '.join(map(str, clause))+' 0\n').encode())
    sys.path.insert(0, str(HERE.parents[1]/'ladder-rung2'))
    from controls import rule90_control
    controls = rule90_control(6)
    assert all(row['L90_bijective'] and row['torus_ok'] for row in controls)
    result = dict(evidence='C independent clean-base, audited-source filter, new observations and paths; UNKNOWN remains',
                  source_raw_sha256=data.raw_sha256, source_gzip_sha256=provenance['gzip_sha256'],
                  catalog_axes=catalog_axes, catalog_forest_edges=catalog_forests,
                  imported_certified_gate_cuts=imported_count, discarded_centre_cuts=ignored,
                  old_observation_constraints_imported=0, **counts, unique_new_axes=len(relations),
                  variables=len(names), clauses=len(clauses), reconstructed_cnf_sha256=final_hash.hexdigest(),
                  exact_clean_base_and_final_clause_reconstruction=True,
                  unchanged_rule90_control=controls,
                  scope='Validates the N5/T4/q14 any-EP-centre pool only; no R1 proof, diagram or class refutation.')
    destination = HERE/'direct-dfa-general-R30-N5-T4-q14-cadical180-independent-check.json'
    if destination.exists():
        assert json.loads(destination.read_text()) == result
    else:
        destination.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))
    data.close()


if __name__ == '__main__':
    main()
