#!/usr/bin/env python3
"""Exact quiet-source graph certificate, with no seed trajectory scan."""

from __future__ import annotations

import argparse
import hashlib
import json
from itertools import product
from pathlib import Path


def potential(c: int, r: int, s: int) -> int:
    return -s * (1 - r) - 2 * r - c * r * (1 - s)


def successors(state: tuple[int, int, int]):
    c, r, s = state
    return {(next_c, c ^ (r | s), r ^ (s | u))
            for next_c, u in product(range(2), repeat=2)}


def reachability(graph, start):
    seen = {start}
    pending = [start]
    while pending:
        state = pending.pop()
        for nxt in graph[state]:
            if nxt not in seen:
                seen.add(nxt)
                pending.append(nxt)
    return seen


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()

    quiet = {state for state in product(range(2), repeat=3) if state[0] <= state[1]}
    names = {(0, 0, 0): 'A', (0, 0, 1): 'B', (0, 1, 0): 'C',
             (0, 1, 1): 'D', (1, 1, 0): 'E', (1, 1, 1): 'F'}
    quiet_graph = {state: successors(state) & quiet for state in quiet}
    expected = {'A': 'AB', 'B': 'DF', 'C': 'CDEF', 'D': 'CE', 'E': 'AB', 'F': 'A'}
    assert {names[s]: ''.join(sorted(names[t] for t in out))
            for s, out in quiet_graph.items()} == expected

    # The counter remembers the actual trailing center-zero run length.
    states = {(c, r, s, zeros) for c, r, s in quiet
              for zeros in ((0,) if c else (1, 2))}
    graph = {}
    for state in states:
        c, r, s, zeros = state
        out = set()
        for cc, rr, ss in quiet_graph[(c, r, s)]:
            next_zeros = 0 if cc else zeros + 1
            target = cc, rr, ss, next_zeros
            if target in states:
                out.add(target)
        graph[state] = out

    reach = {state: reachability(graph, state) for state in states}
    components = []
    remaining = set(states)
    while remaining:
        first = min(remaining)
        component = {s for s in remaining if s in reach[first] and first in reach[s]}
        components.append(component)
        remaining -= component
    recurrent = [c for c in components if len(c) > 1 or any(s in graph[s] for s in c)]
    expected_cycles = [
        {(1, 1, 1, 0), (0, 0, 0, 1), (0, 0, 1, 2)},
        {(1, 1, 0, 0), (0, 0, 1, 1), (0, 1, 1, 2)},
    ]
    assert {frozenset(c) for c in recurrent} == {frozenset(c) for c in expected_cycles}
    for component in recurrent:
        assert all(len(graph[s] & component) == 1 for s in component)

    # The source-density coefficient five is sharp for this relaxation.
    tight_cycle = [(1, 1, 1), (1, 0, 0), (1, 1, 0), (0, 0, 1)]
    for old, new in zip(tight_cycle, tight_cycle[1:] + tight_cycle[:1]):
        assert new in successors(old)
    weight = sum(3 * c - 1 for c, r, s in tight_cycle)
    source_count = sum(c * (1 - r) for c, r, s in tight_cycle)
    assert weight == 5 and source_count == 1
    assert weight - 4 * source_count > 0

    # Dropping the 000 prohibition admits the constant-zero self-cycle,
    # showing that the two-cycle classification cannot be used without it.
    assert (0, 0, 0) in quiet_graph[(0, 0, 0)]

    result = {
        'scope': 'Exact six-state quiet-source graph and ten-state graph also forbidding center 000, with complete recurrent-component classification. No trajectory or previous rank/period experiment rerun.',
        'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'quiet_graph': expected,
        'augmented_states': len(states),
        'augmented_edges': sum(map(len, graph.values())),
        'recurrent_components': [sorted(c) for c in expected_cycles],
        'each_recurrent_component_is_a_three_cycle': True,
        'coefficient_five_sharp_for_relaxation': {'cycle': tight_cycle, 'weight': weight, 'source_count': source_count},
        'negative_controls_rejected': ['coefficient_four', 'omit_000_prohibition'],
        'passed': True,
    }
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'passed': True, 'states': len(states),
                      'edges': result['augmented_edges'], 'recurrent_three_cycles': len(recurrent)}))


if __name__ == '__main__':
    main()
