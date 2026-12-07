"""Exhaustive Boolean equivalence of full endpoint graphs and forests."""
import itertools
import json

from direct_dfa_check import HERE
from direct_dfa_general_observation import phase_forests


def evaluate(edges, centre, neighbour):
    same = all(centre >> a & 1 == centre >> b & 1 for a, b in edges)
    eligible = same and any(not (centre >> a & 1) and not (centre >> b & 1)
                            and (neighbour >> a & 1) != (neighbour >> b & 1) for a, b in edges)
    return same, eligible


def run():
    rows = []
    for size in range(1, 6):
        edges = list(itertools.combinations(range(size), 2))
        cases = 0
        for graph in range(1 << len(edges)):
            selected = [e for i, e in enumerate(edges) if graph >> i & 1]
            forest = [(a, b) for _, a, b in phase_forests([(0, *e) for e in selected])]
            assert set(forest) <= set(selected) and len(forest) <= size-1
            for centre, neighbour in itertools.product(range(1 << size), repeat=2):
                assert evaluate(selected, centre, neighbour) == evaluate(forest, centre, neighbour)
                cases += 1
        rows.append(dict(states=size, all_undirected_graphs=1 << len(edges),
                         centre_neighbour_labelings_per_graph=1 << (2*size),
                         exact_equivalence_checks=cases))
    report = dict(evidence='C exhaustive all graphs and labels through five vertices; U forest equivalence',
                  phase_checks=rows, total=sum(row['exact_equivalence_checks'] for row in rows))
    (HERE / 'direct-dfa-endpoint-forest-regression.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    run()
