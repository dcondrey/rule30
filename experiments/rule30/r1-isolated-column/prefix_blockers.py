"""Exact finite-prefix blockers under a periodic externally driven boundary.

This tests a bounded sufficient condition, never asymptotic nonblocking.
For each N-bit prefix, exhaust all 2**p input extensions needed for p steps.
Retain the partial edge w -> v iff every extension gives the same N-bit v.
A directed cycle is an invariant union of cylinders. Acyclicity at finite N
does not prove no longer blocker exists. Frozen engines are not imported.
"""
from __future__ import annotations

import argparse
from collections import deque
import itertools
import json
from pathlib import Path

import numpy as np


def packed_step(rows, boundary, width, rule):
    left = (rows << np.uint64(1)) | np.uint64(boundary)
    right = rows >> np.uint64(1)
    result = left ^ ((rows | right) if rule == 30 else right)
    return result & np.uint64((1 << (width - 1)) - 1)


def successors(width, drive, rule=30):
    n_words = 1 << width
    n_tails = 1 << len(drive)
    tails_per_chunk = max(1, min(n_tails, (1 << 18) // n_words))
    lower = np.full(n_words, n_words - 1, dtype=np.uint64)
    upper = np.zeros(n_words, dtype=np.uint64)
    for tail_start in range(0, n_tails, tails_per_chunk):
        tail_stop = min(n_tails, tail_start + tails_per_chunk)
        rows = np.arange(tail_start * n_words, tail_stop * n_words, dtype=np.uint64)
        for t, boundary in enumerate(drive):
            rows = packed_step(rows, boundary, width + len(drive) - t, rule)
        rows = rows.reshape(tail_stop - tail_start, n_words)
        lower = np.minimum(lower, rows.min(axis=0))
        upper = np.maximum(upper, rows.max(axis=0))
    result = lower.astype(np.int64)
    result[lower != upper] = -1
    return result


def scalar_successors(width, drive, rule):
    result = []
    for w in range(1 << width):
        outputs = set()
        for tail in range(1 << len(drive)):
            row = [(w >> i) & 1 for i in range(width)]
            row += [(tail >> i) & 1 for i in range(len(drive))]
            for boundary in drive:
                values = [boundary] + row
                row = [
                    (rule >> (4 * values[i] + 2 * values[i+1] + values[i+2])) & 1
                    for i in range(len(row)-1)
                ]
            outputs.add(sum(b << i for i, b in enumerate(row)))
        result.append(next(iter(outputs)) if len(outputs) == 1 else -1)
    return np.array(result, dtype=np.int64)


def cycles(successor):
    valid = successor >= 0
    indegree = np.bincount(successor[valid], minlength=len(successor))
    queue = deque(np.flatnonzero(indegree == 0).tolist())
    while queue:
        x = queue.popleft()
        y = int(successor[x])
        if y >= 0:
            indegree[y] -= 1
            if indegree[y] == 0:
                queue.append(y)
    remaining = set(np.flatnonzero(indegree > 0).tolist())
    found = []
    while remaining:
        start = min(remaining)
        cycle = [start]
        remaining.remove(start)
        x = int(successor[start])
        while x != start:
            cycle.append(x)
            remaining.remove(x)
            x = int(successor[x])
        found.append(cycle)
    return found


def word(value, width):
    return ''.join(str((value >> i) & 1) for i in range(width))


def correlation_regain():
    """Actual cone witness: nine known cells lose and regain their prefix.

    No exterior cell is refreshed independently during the evolution.
    The exterior is chosen once in the initial row and evolved by Rule 30.
    """
    prefix = tuple(map(int, '101010100'))
    rows = []
    for h in range(1, 5):
        outputs = {}
        for tail in itertools.product((0, 1), repeat=2*h):
            row = list(prefix + tail)
            for boundary in (0, 1) * h:
                values = [boundary] + row
                row = [values[i] ^ (values[i+1] | values[i+2])
                       for i in range(len(row)-1)]
            outputs.setdefault(''.join(map(str, row)), ''.join(map(str, tail)))
        rows.append({'h': h, 'tail_assignments': 1 << (2*h),
                     'outputs_with_one_initial_tail_each': outputs})
    assert [len(r['outputs_with_one_initial_tail_each']) for r in rows] == [2, 2, 2, 1]
    assert set(rows[-1]['outputs_with_one_initial_tail_each']) == {'100011001'}
    return {'initial_prefix': ''.join(map(str, prefix)), 'rows': rows,
            'minimality_scope': 'first found in the bounded h,width scan; no global minimality claim'}


def verify():
    comparisons = 0
    for rule in (30, 90):
        for p in range(1, 4):
            for drive in itertools.product((0, 1), repeat=p):
                for width in range(1, 6):
                    assert np.array_equal(successors(width, drive, rule),
                                          scalar_successors(width, drive, rule))
                    comparisons += 1
    assert [1] in cycles(successors(1, (0,), 30))
    assert [2] in cycles(successors(2, (1,), 30))
    # Exact local gate used by the symbolic all-width c=01 argument.
    # e,d,a,b are x_(N-3),...,x_N; u,v are the only exterior inputs.
    for e, d, a, b in itertools.product((0, 1), repeat=4):
        pairs = set()
        for u, v in itertools.product((0, 1), repeat=2):
            first = [e ^ (d | a), d ^ (a | b), a ^ (b | u), b ^ (u | v)]
            pairs.add((first[0] ^ (first[1] | first[2]),
                       first[1] ^ (first[2] | first[3])))
        safe = ((a, b) == (0, 1)) or ((d, a, b) == (0, 1, 0))
        assert (len(pairs) == 1) == safe
        if safe:
            assert next(iter(pairs))[1] == d
            assert d <= b
    return {'independent_graph_comparisons': comparisons, 'mismatches': 0,
            'constant_boundary_positive_controls': 2,
            'safe_suffix_local_assignments': 64,
            'safe_suffix_quartets': 6}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--max-width', type=int, default=20)
    parser.add_argument('--max-input-bits', type=int,
                        help='Skip widths whose prefix plus extension exceeds this explicit cap.')
    parser.add_argument('--drives', nargs='+', default=['01', '001', '011'])
    parser.add_argument('--rule', type=int, choices=[30, 90], default=30)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    report = {'scope': 'finite invariant-cylinder census; no all-width inference',
              'validation': verify(), 'rule': args.rule,
              'max_input_bits': args.max_input_bits,
              'rule30_correlation_regain_witness': correlation_regain(), 'results': []}
    for drive_word in args.drives:
        drive = tuple(map(int, drive_word))
        for width in range(1, args.max_width + 1):
            if args.max_input_bits and width + len(drive) > args.max_input_bits:
                continue
            successor = successors(width, drive, args.rule)
            recurrent = cycles(successor)
            item = {'drive': drive_word, 'width': width,
                    'prefixes': len(successor),
                    'eligible_edges': int(np.count_nonzero(successor >= 0)),
                    'cycles': [[word(x, width) for x in cycle] for cycle in recurrent]}
            report['results'].append(item)
            print(json.dumps(item), flush=True)
    if args.out:
        args.out.write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
