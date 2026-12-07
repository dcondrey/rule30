"""Complete memory-one, phase-independent right-extension graph check."""
from __future__ import annotations
import json
from pathlib import Path
from markov_extension_sat import local, inclusion

HERE = Path(__file__).resolve().parent


def main():
    legal = [(s, v) for s in range(4) for v in range(4)
             if any(local(s >> 1, s & 1, d) == (v & 1) for d in (0, 1))]
    assert len(legal) == 12
    seen = set()
    closed = []
    subset_states = 0
    for mask in range(1, 1 << 12):
        edges = {legal[i] for i in range(12) if (mask >> i) & 1}
        vertices = set(range(4))
        while True:
            remaining = {s for s in vertices if any(a == s and b in vertices for a, b in edges)}
            if vertices == remaining:
                break
            vertices = remaining
        edges = frozenset((a, b) for a, b in edges if a in vertices and b in vertices)
        if not vertices or edges in seen:
            continue
        seen.add(edges)
        result = inclusion({(p, a, b) for p in range(2) for a, b in edges})
        subset_states += result['subset_states']
        if result['surjective']:
            closed.append(dict(edges=sorted(edges), subset_states=result['subset_states']))
    expected = [{(0, 0)}, {(1, 1), (2, 2)}, {(0, 0), (1, 1), (2, 2)},
                {(0, 0), (3, 0)}, {(0, 0), (1, 1), (2, 2), (3, 0)}]
    assert {frozenset(c['edges']) for c in closed} == {frozenset(e) for e in expected}
    maximal_failure = inclusion({(p, a, b) for p in range(2) for a, b in legal})
    assert maximal_failure['source_path'] == [2, 0, 0]
    report = dict(evidence='C', candidate_nonempty_edge_sets=4095,
                  distinct_nonempty_trimmed_graphs=len(seen),
                  right_surjective_graphs=len(closed), subset_states_inspected=subset_states,
                  closed_graphs=closed, maximal_pin_graph_failure=maximal_failure,
                  scope='All one-step phase-independent pair graphs; every accepted path in the five survivors is eventually constant')
    (HERE / 'markov-extension-memory1-census.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
