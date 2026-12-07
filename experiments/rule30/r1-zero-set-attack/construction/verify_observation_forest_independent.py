"""Independent exhaustive C/R assignment audit of endpoint forests."""
import itertools
import json
from pathlib import Path

from direct_dfa_general_observation import phase_forests

HERE = Path(__file__).resolve().parent


def audit(vertices, phases):
    total_vertices = vertices*phases
    assignments = 1 << (2*total_vertices)
    universe = (1 << assignments)-1
    edges = [(p, a, b) for p in range(phases)
             for a, b in itertools.combinations(range(vertices), 2)]
    loops = [(p, a, a) for p in range(phases) for a in range(vertices)]
    bad, eligible = {}, {}
    for edge in edges+loops:
        p, a, b = edge
        i, j = p*vertices+a, p*vertices+b
        ca_xor_cb = mask = 0
        for assignment in range(assignments):
            ca, cb = (assignment >> i) & 1, (assignment >> j) & 1
            va, vb = (assignment >> (total_vertices+i)) & 1, (assignment >> (total_vertices+j)) & 1
            if ca != cb:
                ca_xor_cb |= 1 << assignment
            if ca == cb == 0 and va != vb:
                mask |= 1 << assignment
        bad[edge], eligible[edge] = ca_xor_cb, mask
        if a == b:
            assert ca_xor_cb == mask == 0
    graph_count = valid_assignments = 0
    for selection in range(1 << len(edges)):
        graph = [edge for i, edge in enumerate(edges) if (selection >> i) & 1]
        forest = phase_forests(graph)
        assert phase_forests(graph+loops) == forest
        # Independently establish connectivity by ordinary path expansion.
        for p in range(phases):
            for start in range(vertices):
                sets = []
                for current in (graph, forest):
                    reached = {start}
                    while True:
                        after = reached | {b for q, a, b in current if q == p and a in reached} | {
                            a for q, a, b in current if q == p and b in reached}
                        if after == reached:
                            break
                        reached = after
                    sets.append(reached)
                assert sets[0] == sets[1]
        original_bad = original_eligible = forest_bad = forest_eligible = 0
        for edge in graph:
            original_bad |= bad[edge]
            original_eligible |= eligible[edge]
        for edge in forest:
            forest_bad |= bad[edge]
            forest_eligible |= eligible[edge]
        assert original_bad == forest_bad  # Both centre-equality systems.
        original = universe & ~original_bad & original_eligible
        compressed = universe & ~forest_bad & forest_eligible
        assert original == compressed
        graph_count += 1
        valid_assignments += original.bit_count()
    return dict(vertices_per_phase=vertices, phases=phases, loop_free_graphs=graph_count,
                labels_per_graph=assignments, complete_C_R_assignments=graph_count*assignments,
                centre_EP_and_mask_aper_assignments=valid_assignments,
                all_loops_added_checks=graph_count, individually_zero_loop_predicates=len(loops))


def main():
    rows = [audit(n, 1) for n in range(1, 6)] + [audit(3, 2)]
    report = dict(evidence='U spanning-forest equivalence; C exhaustive graph/label calibration',
                  method='Independent connectivity and bit-packed truth tables for every C/R labelling',
                  rows=rows,
                  loop_scope='Every loop has identically zero mismatch/equality-violation predicates; adding every loop preserves the computed forest. Hence arbitrary loop subsets also have no effect.',
                  scope='Exact compression of the conditional observation predicate, not a Rule30 existence or nonexistence theorem')
    path = HERE/'direct-dfa-observation-forest-independent.json'
    if path.exists():
        assert json.loads(path.read_text()) == report
    else:
        path.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
