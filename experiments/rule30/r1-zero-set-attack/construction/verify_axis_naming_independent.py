"""Independent full-table SAT audit of axis-first state naming."""
from collections import Counter
import itertools
import json
import math
import sys

from pysat.solvers import Glucose3
from memory2_pair_extension import Formula
from direct_dfa_check import HERE, value, check_gates
from direct_dfa_axis_canonical import add_axis_canonical

sys.path.insert(0, str(HERE.parents[1] / 'r1-isolated-column'))
from canonical_axis_catalog import axes


class Instance:
    def __init__(self, size):
        self.cnf = Formula()
        self.delta = [[[self.cnf.var(('d', q, a, r)) for r in range(size)]
                       for a in range(4)] for q in range(size)]
        for row in self.delta:
            for choices in row:
                self.cnf.add(*choices)
                for a, b in itertools.combinations(choices, 2):
                    self.cnf.add(-a, -b)
        self.cnf.add(self.delta[0][0][0])


def reached(axis):
    seen = {0}
    while True:
        following = seen | {r for q in seen for r in axis[q]}
        if following == seen:
            return seen
        seen = following


def run():
    records = []
    for size in (1, 2, 3):
        catalog = {r: set(axes(r, 2)) for r in range(1, size+1)}
        synth = Instance(size)
        fresh = add_axis_canonical(synth)
        axis_variables = {v for q in range(size) for a in (0, 2) for v in synth.delta[q][a]}
        allowed = axis_variables | set(synth.axis_size_selectors.values())
        assert all(abs(v) in allowed for clause in fresh for v in clause)
        tables = sat_queries = renamed = conjugacy_entries = 0
        accepted = Counter()
        permutations = list(itertools.permutations(range(1, size)))
        with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
            for tail in itertools.product(range(size), repeat=4*size-1):
                flat = (0,)+tail
                delta = tuple(tuple(flat[4*q:4*q+4]) for q in range(size))
                axis = tuple((row[0], row[2]) for row in delta)
                reachable = reached(axis)
                r = len(reachable)
                expected = reachable == set(range(r)) and axis[:r] in catalog[r]
                fixed = [synth.delta[q][a][delta[q][a]] for q in range(size) for a in range(4)]
                permitted_sizes = []
                for selected, variable in synth.axis_size_selectors.items():
                    actual = solver.solve(assumptions=fixed+[variable])
                    assert actual == (expected and selected == r)
                    if actual:
                        permitted_sizes.append(selected)
                        accepted[selected] += 1
                    sat_queries += 1
                assert permitted_sizes == ([r] if expected else [])
                renamings = 0
                for suffix in permutations:
                    order = (0,)+suffix
                    inverse = {old: new for new, old in enumerate(order)}
                    transformed = tuple(tuple(inverse[target] for target in delta[old]) for old in order)
                    transformed_axis = tuple((row[0], row[2]) for row in transformed)
                    if transformed_axis[:r] not in catalog[r]:
                        continue
                    renamings += 1
                    for q in range(size):
                        for a in range(4):
                            assert order[transformed[q][a]] == delta[order[q]][a]
                            conjugacy_entries += 1
                assert renamings == math.factorial(size-r)
                renamed += 1
                tables += 1
        records.append(dict(states=size, full_padded_four_symbol_tables=tables,
                            SAT_size_selector_queries=sat_queries,
                            canonical_tables_accepted_by_reachable_size=dict(accepted),
                            all_tables_have_a_valid_renaming=renamed,
                            renamed_transition_conjugacy_entries=conjugacy_entries,
                            selector_unique_on_every_accepted_table=True,
                            no_constraint_on_odd_symbol_transitions=True))
    control = json.loads((HERE / 'direct-dfa-rule90-control.json').read_text())['model']
    order = [0, 2, 3, 1, 4]
    inverse = {old: new for new, old in enumerate(order)}
    renamed = dict(control)
    renamed['transitions'] = [[inverse[target] for target in control['transitions'][old]] for old in order]
    renamed['outputs'] = [[[word[old] for old in order] for word in row] for row in control['outputs']]
    synth = Instance(5)
    add_axis_canonical(synth)
    assumptions = [synth.delta[q][a][v] for q, row in enumerate(renamed['transitions']) for a, v in enumerate(row)]
    with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
        assert solver.solve(assumptions=assumptions+[synth.axis_size_selectors[3]])
    assert check_gates(renamed, 90)['valid']
    for t, x in itertools.product(range(64), repeat=2):
        assert value(control, t, x) == value(renamed, t, x)
    report = dict(evidence='C exhaustive full-table and permutation checks; U naming equivalence',
                  full_table_regressions=records,
                  Rule90=dict(axis_first_permutation=order, selected_axis_size=3,
                              exact_gate_closure=True, coordinate_equalities=4096))
    (HERE / 'direct-dfa-axis-naming-independent.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    run()
