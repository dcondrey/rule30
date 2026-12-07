"""Independent exact-language audit of both spatial cover implementations.

Reference languages are complete subset DFAs after productive-state
classification by transitive closure. The production implementations use
degree peeling and quotient graphs instead. Equivalence/inclusion checks
below range over all finite prefixes, not just a selected horizon.
"""
from collections import deque
import itertools
import json
from pathlib import Path

import sofic_return_cover as dfa
import sofic_return_cover_nfa as nfa

HERE = Path(__file__).resolve().parent


def reference(graph):
    rows, roots = graph['rows'], graph['roots']
    size = len(rows)
    reach = [sum(1 << r for r in set().union(*row)) for row in rows]
    for pivot in range(size):
        for q in range(size):
            if (reach[q] >> pivot) & 1:
                reach[q] |= reach[pivot]
    cyclic = sum(1 << q for q in range(size) if (reach[q] >> q) & 1)
    productive = {q for q in range(size) if ((cyclic >> q) & 1) or reach[q] & cyclic}
    initial = frozenset(q for q in roots if q in productive)
    states, index, result = [initial], {initial: 0}, []
    for subset in states:
        row = []
        for bit in (0, 1):
            following = frozenset(r for q in subset for r in rows[q][bit] if r in productive)
            if following not in index:
                index[following] = len(states)
                states.append(following)
            row.append(index[following])
        result.append(tuple(row))
    return tuple(result), tuple(bool(s) for s in states)


def missing(left, right):
    rows_a, yes_a = left
    rows_b, yes_b = right
    queue = deque([(0, 0, '')])
    seen = {(0, 0)}
    while queue:
        a, b, word = queue.popleft()
        if yes_a[a] and not yes_b[b]:
            return word
        for bit in (0, 1):
            pair = rows_a[a][bit], rows_b[b][bit]
            if pair not in seen:
                seen.add(pair)
                queue.append((*pair, word+str(bit)))
    return None


def same(left, right):
    assert missing(left, right) is None and missing(right, left) is None


def cartesian_image(graph, boundary, rule, first):
    # All source states and all two-bit histories are allocated, even
    # unreachable ones. The independent productive/subset routine removes
    # their semantic effects rather than using the producer's traversal.
    rows = []
    for q in range(len(graph['rows'])):
        for l, c in itertools.product((0, 1), repeat=2):
            targets = [set(), set()]
            for r in (0, 1):
                value = l ^ ((c | r) if rule == 30 else r)
                targets[value].update(4*target+2*c+r for target in graph['rows'][q][r])
            rows.append(tuple(frozenset(t) for t in targets))
    roots = {4*target+2*boundary+bit for q in graph['roots'] for bit in (0, 1)
             if first is None or bit == first for target in graph['rows'][q][bit]}
    return dict(roots=tuple(sorted(roots)), rows=tuple(rows))


def cartesian_intersection(a, b):
    rows = []
    width = len(b['rows'])
    for qa in range(len(a['rows'])):
        for qb in range(width):
            rows.append(tuple(frozenset(ra*width+rb for ra in a['rows'][qa][bit]
                                       for rb in b['rows'][qb][bit]) for bit in (0, 1)))
    return dict(roots=tuple(qa*width+qb for qa in a['roots'] for qb in b['roots']), rows=tuple(rows))


def frozen_graph(graph):
    return graph['roots'], graph['rows']


def run():
    budget = lambda: dfa.Budget(states=100000, seconds=30)
    raw_graphs = [nfa.EMPTY]
    for size in (1, 2):
        choices = [frozenset(q for q in range(size) if (mask >> q) & 1) for mask in range(1 << size)]
        for entries in itertools.product(choices, repeat=2*size):
            rows = tuple(tuple(entries[2*q:2*q+2]) for q in range(size))
            for roots in choices[1:]:
                raw_graphs.append(dict(roots=tuple(sorted(roots)), rows=rows))
    unique = {}
    image_checks = 0
    for raw in raw_graphs:
        normalized = nfa.normalize(raw, budget())
        same(reference(raw), reference(normalized))
        unique.setdefault(frozen_graph(normalized), normalized)
        for rule, boundary, first in itertools.product((30, 90), (0, 1), (None, 0, 1)):
            actual = nfa.image(normalized, boundary, rule, budget(), first)
            expected = cartesian_image(normalized, boundary, rule, first)
            same(reference(actual), reference(expected))
            image_checks += 1
    representatives = list(unique.values())
    inclusion_checks = intersection_checks = 0
    for a, b in itertools.product(representatives, repeat=2):
        expected = missing(reference(a), reference(b))
        observed = nfa.included(a, b, budget())
        assert observed['included'] == (expected is None)
        if expected is not None:
            word = tuple(map(int, observed['word']))
            assert nfa.accept(a, word) and not nfa.accept(b, word)
            assert len(word) == len(expected)
        inclusion_checks += 1
        actual = nfa.intersection([a, b], budget())
        expected_graph = cartesian_intersection(a, b)
        same(reference(actual), reference(expected_graph))
        intersection_checks += 1
    dfa_graphs = [()]
    for size in (1, 2):
        for entries in itertools.product(range(-1, size), repeat=2*size):
            dfa_graphs.append(tuple(tuple(entries[2*q:2*q+2]) for q in range(size)))
    deterministic_images = 0
    for graph in dfa_graphs:
        normalized = dfa.canonical(graph, budget())
        same(reference(nfa.raw_dfa(graph)), reference(nfa.raw_dfa(normalized)))
        for rule, boundary, first in itertools.product((30, 90), (0, 1), (None, 0, 1)):
            actual = dfa.image(normalized, boundary, rule, budget(), first)
            expected = cartesian_image(nfa.raw_dfa(normalized), boundary, rule, first)
            same(reference(nfa.raw_dfa(actual)), reference(expected))
            deterministic_images += 1
    # Complete semantic replay of the one-step-return positive control.
    source = nfa.FULL
    for first in (0, 1):
        for drive in ('01', '0101', '010101'):
            current = source
            for i, boundary in enumerate(drive):
                current = nfa.image(current, int(boundary), 90, budget(), first if i == 0 else None)
            same(reference(source), reference(current))
    result = dict(evidence='C exact all-prefix equivalence/inclusion audit; U symbolic image and compact-cover argument separately reviewed',
                  raw_NFA_graphs=len(raw_graphs), maximum_raw_NFA_states=2,
                  all_normalizations_exact=True, NFA_image_equivalences=image_checks,
                  normalized_NFA_representations=len(representatives),
                  exact_inclusion_pairs=inclusion_checks, exact_intersection_pairs=intersection_checks,
                  raw_partial_DFA_graphs=len(dfa_graphs), DFA_image_equivalences=deterministic_images,
                  rule90_complete_branch_covers=6,
                  method='Independent productive transitive closure, complete subset languages, Cartesian gate/product graphs, all-word product BFS',
                  scope='Audits both spatial-language engines and the Rule90 cover control; no Rule30 fixed point or R1 counterdiagram claimed.')
    path = HERE/'sofic-return-cover-independent-check.json'
    if path.exists():
        assert json.loads(path.read_text()) == result
    else:
        path.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    run()
