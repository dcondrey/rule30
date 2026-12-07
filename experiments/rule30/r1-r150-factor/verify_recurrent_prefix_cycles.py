"""Independent functional-graph calibration and replay of retained cycles."""
from __future__ import annotations
from collections import Counter, deque
import csv
import gzip
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def scalar_image(rule, row, width):
    value = 0
    for i in range(width):
        a = (row >> (i-2)) & 1 if i >= 2 else 0
        b = (row >> (i-1)) & 1 if i >= 1 else 0
        c = (row >> i) & 1
        value |= ((rule >> (4*a+2*b+c)) & 1) << i
    return value


def recurrent_graph(rule, width):
    states = list(range(1, 1 << width, 2))
    image = {s: scalar_image(rule, s, width) for s in states}
    indegree = Counter(image.values())
    removed = set()
    queue = deque(s for s in states if not indegree[s])
    while queue:
        s = queue.popleft()
        removed.add(s)
        v = image[s]
        indegree[v] -= 1
        if not indegree[v]:
            queue.append(v)
    return set(states)-removed


def main():
    results = []
    for rule in (30, 90):
        data = json.loads((HERE / f'recurrent-prefix-rule{rule}.json').read_text())
        with gzip.open(HERE / data['final_cycles_file'], 'rt') as stream:
            archive = json.load(stream)
        cycles = [[int(s, 16) for s in cycle] for cycle in archive['cycles']]
        width, mask = archive['width'], (1 << archive['width'])-1
        all_states = set()
        updates = 0
        for cycle in cycles:
            for index, row in enumerate(cycle):
                assert row not in all_states
                all_states.add(row)
                value = ((row << 2) ^ (((row << 1) | row) if rule == 30 else row)) & mask
                assert value == cycle[(index+1) % len(cycle)]
                updates += 1
        calibrations = []
        for n in range(1, 13):
            nmask = (1 << n)-1
            projected = {s & nmask for s in all_states}
            independent = recurrent_graph(rule, n)
            assert projected == independent
            record = data['records'][n-1]
            assert len(independent) == record['total_cycle_vertices']
            assert min(s.bit_length() for s in independent) == record['minimum_bit_length']
            calibrations.append(dict(width=n, total_functional_graph_states=1 << (n-1),
                                     recurrent_vertices=len(independent)))
        csv_path = HERE / f'recurrent-prefix-rule{rule}.csv'
        with csv_path.open('w', newline='') as stream:
            writer = csv.writer(stream)
            writer.writerow(['width', 'cycles', 'vertices', 'min_bit_length', 'min_ones',
                             'permanent_ones', 'constant_maps', 'identity_maps', 'negation_maps'])
            for record in data['records']:
                maps = record['extension']['map_counts'] if record['extension'] else {}
                writer.writerow([record['width'], record['cycle_count'], record['total_cycle_vertices'],
                                 record['minimum_bit_length'], record['minimum_ones'],
                                 ' '.join(map(str, record['permanent_one_coordinates'])),
                                 maps.get('constant', ''), maps.get('identity', ''), maps.get('negation', '')])
        results.append(dict(rule=rule, retained_cycle_updates_checked=updates,
                            all_retained_cycle_states_distinct=True,
                            independent_functional_graph_calibrations=calibrations))
    output = dict(evidence='C: independent checks at stated finite sizes only', checks=results)
    (HERE / 'recurrent-prefix-independent-check.json').write_text(json.dumps(output, indent=2)+'\n')
    print(json.dumps(output, indent=2))


if __name__ == '__main__':
    main()
