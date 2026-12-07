"""Independent finite check of the uniform c=01 memory-two obstruction.

No temporal horizon is used: every subset of the nine pin-legal observed
triple edges is checked as a finite graph.  The symbolic proof is in
RESULTS-r1-markov-extension-obstruction.md.  Frozen engines are read-only.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
LADDER = HERE.parent / 'ladder' / 'ladder.py'
assert hashlib.sha256(LADDER.read_bytes()).hexdigest() == '589ab8443e8e61a604561823335d1066eeac5d6b093800a70e8d4a1f943ff96e'
sys.path.insert(0, str(LADDER.parent))
from ladder import FWD
sys.path.insert(0, str(HERE.parent / 'ladder-rung2'))
from controls import rule90_control


def observed_edges(rule):
    result = []
    for p in (0, 1):
        for bits in itertools.product((0, 1), repeat=3):
            if any(all(FWD[rule]((p+i) % 2, bits[i], right[i]) == bits[i+1]
                       for i in range(2))
                   for right in itertools.product((0, 1), repeat=2)):
                result.append((p, *bits))
    return result


def macrograph(edges):
    return {(2*a+b, 2*c+d)
            for a, b, c, d in itertools.product((0, 1), repeat=4)
            if (0, a, b, c) in edges and (1, b, c, d) in edges}


def reachability(edges, vertices):
    reached = set(edges)
    for middle in vertices:
        reached |= {(a, b) for a in vertices for b in vertices
                    if (a, middle) in reached and (middle, b) in reached}
    return reached


def main():
    legal = observed_edges(30)
    assert legal == [(0, 0, 0, 0), (0, 0, 0, 1), (0, 0, 1, 0), (0, 1, 1, 0),
                     (1, 0, 0, 0), (1, 0, 0, 1), (1, 0, 1, 1),
                     (1, 1, 0, 0), (1, 1, 0, 1)]
    assert macrograph(set(legal)) == {(0, 0), (0, 1), (0, 3),
                                            (1, 0), (1, 1), (3, 0), (3, 1)}
    counts = dict(graphs=512, zero_cycle=0, no_zero_cycle=0,
                  no_zero_cycle_acyclic=0, no_zero_cycle_alternating=0)
    distinct = set()
    for mask in range(512):
        active = {e for i, e in enumerate(legal) if (mask >> i) & 1}
        graph = macrograph(active)
        distinct.add(frozenset(graph))
        zero_reach = reachability({(a, b) for a, b in graph if a < 2 and b < 2}, (0, 1))
        if any((a, a) in zero_reach for a in (0, 1)):
            counts['zero_cycle'] += 1
            continue
        counts['no_zero_cycle'] += 1
        reach = reachability(graph, (0, 1, 3))
        recurrent_edges = {(a, b) for a, b in graph if (b, a) in reach}
        assert recurrent_edges in (set(), {(0, 3), (3, 0)})
        counts['no_zero_cycle_alternating' if recurrent_edges else 'no_zero_cycle_acyclic'] += 1
    assert len(observed_edges(90)) == 16
    controls = rule90_control()
    assert all(r['L90_bijective'] and r['torus_ok'] and r['max_col_m1_period'] == r['T']
               for r in controls)
    report = dict(evidence='U+C', legal_observed_triples=legal,
                  possible_macro_edges=sorted(macrograph(set(legal))),
                  counts=counts, distinct_macrographs=len(distinct),
                  rule90_observed_triples=16, unchanged_rule90_control=controls,
                  scope='Phase-2 memory-two observed temporal-pair graphs; arbitrary full-path right extensions. No R1 proof or kill.')
    (HERE / 'memory2-observed-graph-audit.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
