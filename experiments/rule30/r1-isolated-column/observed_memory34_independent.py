"""Independent finite observed-memory audit using cyclic label classes.

Unlike the production paired-return test, an SCC is observation-periodic
iff each of its graph-period classes has a constant binary label.
"""
from collections import Counter, deque
import hashlib
from itertools import product
import json
from math import gcd
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def legal(word, phase):
    for offset, (a, b) in enumerate(zip(word, word[1:])):
        centre = (phase+offset) % 2
        if a == 1 and b != (centre ^ 1):
            return False
    return True


def recurrent_components(adj):
    clock = 0
    discovery, low, stack, active, result = {}, {}, [], set(), []
    def visit(v):
        nonlocal clock
        discovery[v] = low[v] = clock
        clock += 1
        stack.append(v)
        active.add(v)
        for w in adj[v]:
            if w not in discovery:
                visit(w)
                low[v] = min(low[v], low[w])
            elif w in active:
                low[v] = min(low[v], discovery[w])
        if low[v] == discovery[v]:
            component = set()
            while True:
                w = stack.pop()
                active.remove(w)
                component.add(w)
                if w == v:
                    break
            if len(component) > 1 or v in adj[v]:
                result.append(component)
    for v in range(len(adj)):
        if v not in discovery:
            visit(v)
    return result


def periodic_labels(adj, component, labels):
    root = min(component)
    depth, queue = {root: 0}, deque([root])
    while queue:
        v = queue.popleft()
        for w in adj[v]:
            if w in component and w not in depth:
                depth[w] = depth[v]+1
                queue.append(w)
    period = 0
    for v in component:
        for w in adj[v]:
            if w in component:
                period = gcd(period, depth[v]+1-depth[w])
    assert 1 <= period <= len(component)
    classes = {}
    for v in component:
        residue = depth[v] % period
        if residue in classes and classes[residue] != labels[v]:
            return False
        classes[residue] = labels[v]
    return True


def has_word(adj, component, labels, word):
    possible = {v for v in component if labels[v] == int(word[0])}
    for bit in map(int, word[1:]):
        possible = {w for v in possible for w in adj[v]
                    if w in component and labels[w] == bit}
        if not possible:
            return False
    return bool(possible)


def check(memory, factors):
    windows = [(p, word) for p in (0, 1)
               for word in product((0, 1), repeat=memory+1) if legal(word, p)]
    indices = {entry: n for n, entry in enumerate(windows)}
    vertices = [word for word in product((0, 1), repeat=memory) if legal(word, 0)]
    vertex_index = {word: n for n, word in enumerate(vertices)}
    edges = {}
    # Build from one actual length-(memory+2) temporal word, then obtain
    # both overlapping (memory+1)-windows; no algebraic bit slicing.
    for word in product((0, 1), repeat=memory+2):
        if not legal(word, 0):
            continue
        a, b = vertex_index[word[:memory]], vertex_index[word[2:]]
        first, second = indices[0, word[:-1]], indices[1, word[1:]]
        assert (a, b) not in edges
        edges[a, b] = (1 << first) | (1 << second)
    edges = sorted(edges.items())
    selections = np.arange(1 << len(windows), dtype=np.uint32)
    signatures = np.zeros(len(selections), dtype=np.uint32)
    for number, (_, requirement) in enumerate(edges):
        signatures[(selections & requirement) == requirement] |= 1 << number
    unique, weights = np.unique(signatures, return_counts=True)
    labels = [word[0] for word in vertices]
    counts, graph_counts = Counter(), Counter()
    for signature, multiplicity in zip(unique.tolist(), weights.tolist()):
        adj = [[] for _ in vertices]
        for number, ((a, b), _) in enumerate(edges):
            if (signature >> number) & 1:
                adj[a].append(b)
        components = recurrent_components(adj)
        safe = [component for component in components
                if not any(has_word(adj, component, labels, w) for w in factors)]
        if not components:
            kind = 'acyclic'
        elif not safe:
            kind = 'every_recurrent_component_killed'
        elif all(periodic_labels(adj, component, labels) for component in safe):
            kind = 'periodic_survivors_only'
        else:
            kind = 'live_branching'
        counts[kind] += multiplicity
        graph_counts[kind] += 1
    expected = json.loads((HERE/f'memory{memory}-observed-factor-audit.json').read_text())
    assert len(windows) == expected['edge_count']
    assert len(selections) == expected['selections']
    assert all(counts[k] == v for k, v in expected['classification'].items())
    assert all(counts[k] == expected['classification'].get(k, 0) for k in counts)
    assert not counts['live_branching']
    return dict(memory=memory, phase_windows=len(windows), macrovertices=vertices,
                possible_macroedges=len(edges), graph_selections=len(selections),
                distinct_macrographs=len(unique), selection_classification=dict(counts),
                distinct_graph_classification=dict(graph_counts))


def main():
    source = HERE/'cumulative-factor-results.json'
    factors = json.loads(source.read_text())['minimal_factors']
    report = dict(evidence='C independent exhaustive observed-memory class audit, not R1',
                  method='Actual temporal words, Tarjan SCCs, graph-period cyclic label classes',
                  factor_source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                  results=[check(memory, factors) for memory in (3, 4)])
    path = HERE/'observed-memory34-independent.json'
    if path.exists():
        assert json.loads(path.read_text()) == json.loads(json.dumps(report))
    else:
        path.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
