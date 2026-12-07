"""Measure redundant guard choices in an audited candidate checkpoint.

This is a diagnostic only. It does not change the running synthesis or
assert that a finite sample settles any automatic-factor class.
"""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import itertools
import json
from pathlib import Path

import ijson


def signature(model, observation):
    delta = model['transitions']
    period = model['period']
    states = len(delta)
    axis = observation['reachable_axis_states']
    active = tuple(p for p in range(period)
                   if model['clock'][p] == 0 and
                   len(set(model['outputs'][p][1 % model['spatial']])) > 1)
    old = tuple((q, a, delta[q][a]) for q in axis
                for a in ((0, 2) if observation['all_diagonal'] else range(4)))
    needed = {(q, a) for q in axis for a in (0, 2)}
    low = period.bit_length()-1
    for p in active:
        for pair in observation['endpoint_relation']['pairs']:
            if pair['left'] == pair['right']:
                continue
            for endpoint in (pair['left'], pair['right']):
                q = endpoint
                for bit in range(low-1, 0, -1):
                    q = delta[q][2*((p >> bit) & 1)]
                needed.add((q, 2*(p & 1)+1))
    reduced = tuple((q, a, delta[q][a]) for q, a in sorted(needed))
    # Equality partitions give the semantic content of all folded edges;
    # their particular spanning edge representation is irrelevant.
    partitions = []
    for p in range(period):
        parent = list(range(states))
        def find(a):
            while parent[a] != a:
                a = parent[a]
            return a
        for e in observation['folded_edges']:
            if e['phase'] == p:
                a, b = find(e['left']), find(e['right'])
                parent[max(a, b)] = min(a, b)
        partitions.append(tuple(find(a) for a in range(states)))
    return active, old, reduced, tuple(partitions)


def run(path, output):
    counts = Counter()
    active_hist, guard_hist, axis_hist = Counter(), Counter(), Counter()
    old_cores, new_cores, full_partitions = set(), set(), set()
    axis_to_cores = defaultdict(set)
    reduced_to_cores = defaultdict(set)
    reduced_to_partitions = defaultdict(set)
    examples = []
    with gzip.open(path, 'rb') as stream:
        for index, candidate in enumerate(ijson.items(stream, 'candidate_models.item')):
            counts['candidates'] += 1
            observation = candidate['observation']
            if observation['aperiodic']:
                counts['passed_observation'] += 1
                continue
            counts['failed_observation'] += 1
            model = candidate['model']
            active, old, reduced, partitions = signature(model, observation)
            counts['all_diagonal'] += observation['all_diagonal']
            counts['guard_literals_removed'] += len(old)-len(reduced)
            counts['old_guard_literals'] += len(old)
            counts['reduced_guard_literals'] += len(reduced)
            if len(reduced) < len(old):
                counts['cuts_with_smaller_guard'] += 1
                if len(examples) < 3:
                    examples.append(dict(candidate=index, model=model, active_phases=active,
                                         old_guard=old, reduced_guard=reduced,
                                         endpoint_pairs=observation['endpoint_relation']['pairs']))
            active_hist[str(active)] += 1
            guard_hist[str((len(old), len(reduced)))] += 1
            axis = tuple((q, model['transitions'][q][0], model['transitions'][q][2])
                         for q in observation['reachable_axis_states'])
            axis_to_cores[axis].add(old)
            axis_hist[len(axis)] += 1
            key = (active, reduced)
            reduced_to_cores[key].add(old)
            reduced_to_partitions[key].add(tuple(partitions[p] for p in active))
            old_cores.add(old)
            new_cores.add(key)
            full_partitions.add(partitions)
    report = dict(evidence='M: diagnostic of this exact saved finite checkpoint',
                  source=str(path), compressed_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                  counts=dict(counts), active_phase_histogram=dict(active_hist),
                  guard_size_histogram=dict(guard_hist), axis_size_histogram=dict(axis_hist),
                  unique_old_core_guards=len(old_cores),
                  unique_reduced_guard_and_active_phase_keys=len(new_cores),
                  unique_folded_equality_partitions=len(full_partitions),
                  unique_axis_tables=len(axis_to_cores),
                  old_core_variants_per_axis_histogram=dict(Counter(len(v) for v in axis_to_cores.values())),
                  old_core_variants_per_reduced_key_histogram=dict(Counter(len(v) for v in reduced_to_cores.values())),
                  active_partition_variants_per_reduced_key_histogram=dict(Counter(len(v) for v in reduced_to_partitions.values())),
                  examples=examples)
    output.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'examples'}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('checkpoint', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    run(args.checkpoint, args.output)
