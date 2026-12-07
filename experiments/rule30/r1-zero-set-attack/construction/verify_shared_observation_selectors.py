"""Exact cross-cut selector-sharing replay and raw-output prune checks.

Uniform equivalence: OR the separate selector copies to obtain one shared
selector per phase/state pair. Each eligibility implication is preserved,
as is every enabled guarded disjunction. Conversely copy a shared value
into every separate occurrence. These maps preserve every primary-variable
assignment. The exhaustive finite checks below replay both maps on SAT
models as well as comparing against independent direct Boolean semantics.
"""
import itertools
import json
import random

from memory2_pair_extension import Formula, Glucose3
from direct_dfa_observation import LeanSynthesis, add_raw_output_nonconstant, add_observation_cut, observe
from direct_dfa_check import HERE


def build(states, family, shared):
    formula = Formula()
    clocks = [formula.var(('clock', p)) for p in range(2)]
    output = [[formula.var(('output', p, q)) for q in range(states)] for p in range(2)]
    guards = [formula.var(('disabled', j)) for j in range(len(family))]
    primary = clocks+[v for row in output for v in row]+guards
    selectors = {}
    for j, edges in enumerate(family):
        choices = []
        for edge in sorted(edges):
            p, a, b = edge
            key = edge if shared else (j, edge)
            selector = formula.var(('selector', key))
            selectors[key] = selector
            choices.append(selector)
            formula.add(-selector, -clocks[p])
            formula.add(-selector, output[p][a], output[p][b])
            formula.add(-selector, -output[p][a], -output[p][b])
        formula.add(guards[j], *choices)
    return formula, primary, selectors


def replay_family(states, family):
    old, old_primary, old_selectors = build(states, family, False)
    new, new_primary, new_selectors = build(states, family, True)
    assert old_primary == new_primary
    cases = sat_cases = 0
    with Glucose3(bootstrap_with=sorted(old.clauses)) as old_solver, Glucose3(bootstrap_with=sorted(new.clauses)) as new_solver:
        for bits in itertools.product((0, 1), repeat=len(old_primary)):
            clock = bits[:2]
            output = [bits[2+p*states:2+(p+1)*states] for p in range(2)]
            disabled = bits[2+2*states:]
            eligible = lambda e: clock[e[0]] == 0 and output[e[0]][e[1]] != output[e[0]][e[2]]
            expected = all(disabled[j] or any(eligible(edge) for edge in edges)
                           for j, edges in enumerate(family))
            assignment = {v: bool(bit) for v, bit in zip(old_primary, bits)}
            assumptions = [v if bit else -v for v, bit in assignment.items()]
            assert old_solver.solve(assumptions=assumptions) == expected
            assert new_solver.solve(assumptions=assumptions) == expected
            if expected:
                sat_cases += 1
                old_model, new_model = set(old_solver.get_model()), set(new_solver.get_model())
                forward = dict(assignment)
                for edge, variable in new_selectors.items():
                    forward[variable] = any(old_variable in old_model for (j, e), old_variable in old_selectors.items() if e == edge)
                assert all(any(forward[abs(v)] == (v > 0) for v in clause) for clause in new.clauses)
                backward = dict(assignment)
                for (j, edge), variable in old_selectors.items():
                    backward[variable] = new_selectors[edge] in new_model
                assert all(any(backward[abs(v)] == (v > 0) for v in clause) for clause in old.clauses)
            cases += 1
    return cases, sat_cases


def regression():
    rows = []
    for states in (2, 3):
        universe = [(p, a, b) for p in range(2) for a, b in itertools.combinations(range(states), 2)]
        if states == 2:
            subsets = [tuple(e for i, e in enumerate(universe) if mask >> i & 1)
                       for mask in range(1 << len(universe))]
            families = list(itertools.product(subsets, repeat=3))
        else:
            e = universe
            families = [((e[0],), (e[0],), (e[0],)),
                        ((e[0], e[1]), (e[1], e[2]), (e[0], e[2])),
                        (tuple(e[:3]), tuple(e[3:]), (e[0], e[5])),
                        (tuple(e), tuple(e), tuple(e)),
                        ((), tuple(e), (e[1], e[4]))]
        cases = sat_cases = 0
        for family in families:
            c, s = replay_family(states, family)
            cases += c
            sat_cases += s
        rows.append(dict(output_states=states, phases=2, cuts=3,
                         cut_families=len(families), primary_assignments=cases,
                         sat_assignments=sat_cases, both_assignment_maps_verified=True))
    synth = LeanSynthesis(3, 2, 1, 36, 30, bound_mode='msb', symmetry=False)
    add_raw_output_nonconstant(synth)
    selectors = [v for key, v in synth.cnf.variables.items() if key[0] == 'observation_pair_shared']
    assert len(selectors) == 6
    fixed = [synth.delta[q][symbol][0] for q in range(3) for symbol in range(4)]
    raw_checks = 0
    with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
        for bits in itertools.product((0, 1), repeat=8):
            clock, output = bits[:2], [bits[2:5], bits[5:8]]
            expected = any(clock[p] == 0 and len(set(output[p])) > 1 for p in range(2))
            assumptions = fixed+[v if bit else -v for v, bit in zip(synth.clock, clock)]
            assumptions += [synth.outputs[p][0][q] if output[p][q] else -synth.outputs[p][0][q]
                            for p in range(2) for q in range(3)]
            assert solver.solve(assumptions=assumptions) == expected
            raw_checks += 1
    # Raw nonconstancy can occur only on unreachable states. This concrete
    # example proves why the exact observation checker remains necessary.
    inadequate = dict(period=2, spatial=1, transitions=[[0]*4 for _ in range(3)],
                      clock=[0, 1], outputs=[[[0, 1, 0]], [[1, 1, 1]]])
    assert not observe(inadequate)['aperiodic']
    large = LeanSynthesis(5, 4, 14, 100, 30, bound_mode='msb', symmetry=True)
    large.cnf.add(*large.clock)
    core_variables, core_clauses = len(large.cnf.variables), len(large.cnf.clauses)
    add_raw_output_nonconstant(large)
    for t in range(1, 8):
        large.add_centre(t)
    for t in range(8):
        for x in range(1, 29):
            large.add_gate(t, x)
    count = sum(key[0] == 'observation_pair_shared' for key in large.cnf.variables)
    assert count == 40
    # Independent reference rebuilding of the actual shared-cut helper.
    # This also checks that its optimized membership-based fresh-clause
    # detection returns exactly the old full-set-difference result.
    fast = LeanSynthesis(3, 2, 1, 36, 30, bound_mode='msb', symmetry=False)
    slow = LeanSynthesis(3, 2, 1, 36, 30, bound_mode='msb', symmetry=False)
    add_raw_output_nonconstant(fast)
    add_raw_output_nonconstant(slow)
    rng = random.Random(20909)
    for number in range(100):
        delta = [[rng.randrange(3) for _ in range(4)] for _ in range(3)]
        delta[0][0] = 0
        model = dict(period=2, spatial=1, transitions=delta, clock=[0, 1],
                     outputs=[[[0]*3] for _ in range(2)])
        result = observe(model)
        assert not result['aperiodic']
        actual = add_observation_cut(fast, result, model, number, share_selectors=True)
        before = set(slow.cnf.clauses)
        symbols = (0, 2) if result['all_diagonal'] else range(4)
        guards = [-slow.delta[q][symbol][delta[q][symbol]]
                  for q in result['reachable_axis_states'] for symbol in symbols]
        choices = []
        for edge in result['folded_edges']:
            p, a, b = edge['phase'], edge['left'], edge['right']
            selector = slow.cnf.var(('observation_pair_shared', p, min(a, b), max(a, b)))
            choices.append(selector)
            x, y = slow.outputs[p][0][a], slow.outputs[p][0][b]
            slow.cnf.add(-selector, -slow.clock[p])
            slow.cnf.add(-selector, x, y)
            slow.cnf.add(-selector, -x, -y)
        slow.cnf.add(*guards, *choices)
        assert actual == sorted(slow.cnf.clauses-before)
        assert fast.cnf.variables == slow.cnf.variables and fast.cnf.clauses == slow.cnf.clauses
    rule90 = json.loads((HERE / 'direct-dfa-rule90-control.json').read_text())['model']
    control = LeanSynthesis(5, 2, 1, 100, 90, bound_mode='msb', symmetry=True)
    add_raw_output_nonconstant(control)
    assumptions = [control.delta[q][a][v] for q, row in enumerate(rule90['transitions']) for a, v in enumerate(row)]
    assumptions += [-v for v in control.clock]
    assumptions += [control.outputs[p][0][q] if rule90['outputs'][p][0][q] else -control.outputs[p][0][q]
                    for p in range(2) for q in range(5)]
    with Glucose3(bootstrap_with=sorted(control.cnf.clauses)) as solver:
        assert solver.solve(assumptions=assumptions)
    rule90_observation = observe(rule90)
    assert rule90_observation['aperiodic']
    report = dict(evidence='U two explicit assignment maps plus C exhaustive replay',
                  cross_cut_equivalence=rows, raw_output_condition_assignments=raw_checks,
                  actual_shared_cut_builder_reference_checks=100,
                  rule90_raw_prune_control=dict(sat=True, witness=rule90_observation['witness']),
                  raw_condition_not_sufficient_witness=inadequate,
                  N5_T4_q14=dict(core_variables=core_variables, core_clauses=core_clauses,
                                 shared_selectors=count, seeded_variables=len(large.cnf.variables),
                                 seeded_clauses=len(large.cnf.clauses),
                                 all_further_observation_and_path_cuts_add_no_variables=True))
    (HERE / 'direct-dfa-shared-selector-equivalence.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    regression()
