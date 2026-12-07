"""All-temporal-depth seam identities by finite vertical Mealy bisimulation.

No spatial orbit or original-frontier census is run. Full temporal input
columns are arbitrary within the stated initial high-bit slice.
"""
from collections import deque
import hashlib
import json
from pathlib import Path

from constant_high_history_certificate import column_step

HERE = Path(__file__).resolve().parent


def local_step(state, symbol):
    previous, a, b = state >> 2, (state >> 1) & 1, state & 1
    u, v = symbol >> 1, symbol & 1
    V = v ^ (previous | b)
    U = u ^ (V | a)
    return 4*u+2*U+V, 2*U+V


def initial(word, previous):
    states = []
    for symbol in map(int, word):
        states.append(4*previous+symbol)
        previous = symbol >> 1
    return tuple(states)


def cascade_step(states, symbol):
    following = []
    for state in states:
        state, symbol = local_step(state, symbol)
        following.append(state)
    return tuple(following), symbol


def bisimulation(left, right, previous, cap=20000):
    assert int(left[-1]) >> 1 == int(right[-1]) >> 1
    start = initial(left, previous), initial(right, previous)
    states, ids, prefixes, edges = [start], {start: 0}, [()], []
    for i, (a, b) in enumerate(states):
        assert len(states) <= cap, 'Bisimulation cap: no equality conclusion'
        for x in range(4):
            aa, y = cascade_step(a, x)
            bb, z = cascade_step(b, x)
            if y != z:
                return {'left_word': left, 'right_word': right, 'initial_high': previous,
                        'equal': False, 'input_pairs': prefixes[i]+(x,),
                        'differing_output_pairs': (y, z), 'states_reached': len(states)}
            pair = aa, bb
            if pair not in ids:
                ids[pair] = len(states)
                states.append(pair)
                prefixes.append(prefixes[i]+(x,))
            edges.append((i, x, y, ids[pair]))
    return {'left_word': left, 'right_word': right, 'initial_high': previous,
            'equal': True, 'all_temporal_depths': True, 'closed_states': len(states),
            'closed_edges': len(edges), 'states': states, 'edges': edges}


def scan_column(word, n, column):
    for x in map(int, word):
        column = column_step(column, n, x)
    return column


def direct_controls(identities, failures):
    local_cases = full_column_cases = 0
    for state in range(8):
        p, x = state >> 2, state & 3
        for pair in range(4):
            following, emitted = local_step(state, pair)
            output = column_step(p+(pair << 1), 1, x)
            assert output == (x >> 1)+(emitted << 1)
            assert following == 4*(pair >> 1)+emitted
            local_cases += 1
    for record in identities:
        for n in range(1, 5):
            for pairs in range(4**n):
                q = record['initial_high']+(pairs << 1)
                assert scan_column(record['left_word'], n, q) == scan_column(record['right_word'], n, q)
                full_column_cases += 1
    for record in failures:
        q = record['initial_high']+sum(x << (2*j+1) for j, x in enumerate(record['input_pairs']))
        n = len(record['input_pairs'])
        outputs = [scan_column(record[side], n, q) for side in ('left_word', 'right_word')]
        assert outputs[0] != outputs[1]
        record['packed_original_column'] = q
        record['packed_final_columns'] = outputs
    return {'local_eight_state_cases': local_cases,
            'independent_full_column_controls': full_column_cases,
            'control_temporal_depths': [1, 2, 3, 4],
            'method': 'Existing column_step scans temporal layers inside each spatial letter; the proof machine instead cascades letters inside each temporal layer.'}


def main():
    identities = [bisimulation('03131', '13031', 1),
                  bisimulation('303131', '313031', 0)]
    assert all(p['equal'] for p in identities)
    assert [(p['closed_states'], p['closed_edges']) for p in identities] == [(143, 572), (283, 1132)]
    failures = [bisimulation('121313', '131213', 1),
                bisimulation('03131', '13031', 0),
                bisimulation('21313', '31213', 0),
                bisimulation('1000', '2100', 1)]
    assert not any(p['equal'] for p in failures)
    controls = direct_controls(identities, failures)
    result = {'identities': identities, 'failed_global_intertwinings': failures,
              'direct_controls': controls,
              'all_parameter_reductions': [
                  {'cap32_pattern_index': 5, 'frontier': '21213(13)^a031(31)^b303',
                   'equivalent_frontier': '21213(13)^(a+b)031303', 'initial_original_scalars': '00'},
                  {'cap32_pattern_index': 12, 'frontier': '213(13)^a031(31)^b303',
                   'equivalent_frontier': '213(13)^(a+b)031303', 'initial_original_scalars': '00'},
                  {'cap32_pattern_index': 27, 'frontier': '3031(31)^a3031(31)^b303',
                   'equivalent_frontier': '3031(31)^(a+b)3031303', 'initial_original_scalars': '00'}],
              'scope': 'Exact final-column equality for every temporal depth and every initial column in the specified high-bit slice. The guarded terminal-signature theorem then preserves every chronological scalar and failure time for these full endpoint families. No new mortality orbit or original census is run; no unrestricted mortality or counting theorem follows.',
              'source_sha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in
                                (Path(__file__), HERE/'constant_high_history_certificate.py',
                                 HERE/'cumulative_history_transfer.py')}}
    (HERE/'column-seam-intertwining.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({'identities': [{k: v for k, v in p.items() if k not in ('states', 'edges')}
                                     for p in identities],
                      'failures': failures, 'controls': controls,
                      'reductions': result['all_parameter_reductions']}, indent=2))


if __name__ == '__main__':
    main()
