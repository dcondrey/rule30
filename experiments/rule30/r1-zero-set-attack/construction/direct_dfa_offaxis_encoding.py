"""Full N-state binary core with a reachable time axis of at most three.

This module prepares the enlarged N4/T40/q8 class and its depth-three
uniform-prefix necessary gates.  Its main command runs encoding controls,
not a Rule30 construction search.
"""
import itertools
import json
import sys

from pysat.solvers import Glucose3
from direct_dfa_axis_canonical import Bare, discovery_order, rename_model
from direct_dfa_check import check_gates
from direct_dfa_general_observation import composed, selector, add_catalog_record
from direct_dfa_odd_phase_encoding import HERE, OddPhaseSynthesis, fix_parameters
from direct_dfa_odd_phase_observation import classify
from direct_dfa_prefix_gates import PrefixGates, check_prefix_depth
from direct_dfa_rule90_minimal import model as minimal_rule90_model, DELTA as RULE90_DELTA


def add_bounded_axis_naming(synth, maximum=3):
    N = len(synth.delta)
    assert 1 <= maximum <= N and not getattr(synth, 'axis_first_canonical', False)
    before = set(synth.cnf.clauses)
    sizes = {R:synth.cnf.var(('axis_reachable_size', R)) for R in range(1, maximum+1)}
    synth.cnf.add(*sizes.values())
    for a, b in itertools.combinations(sizes.values(), 2):
        synth.cnf.add(-a, -b)
    for R, chosen in sizes.items():
        for q in range(R):
            for symbol in (0, 2):
                for target in range(R, N):
                    synth.cnf.add(-chosen, -synth.delta[q][symbol][target])
        for target in range(1, R):
            synth.cnf.add(-chosen, *(synth.delta[q][symbol][target]
                                    for q in range(target) for symbol in (0, 2)))
        earlier = []
        for q in range(R):
            for symbol in (0, 2):
                for target in range(2, R):
                    synth.cnf.add(-chosen, -synth.delta[q][symbol][target],
                                  *(row[target-1] for row in earlier))
                earlier.append(synth.delta[q][symbol])
    synth.axis_first_canonical = True
    synth.axis_size_selectors = sizes
    return sorted(synth.cnf.clauses-before)


def add_axis_output_composition(synth, maximum=3):
    before = set(synth.cnf.clauses)
    for phase in range(synth.period):
        for q in range(maximum):
            for x in (0, 1):
                v = composed(synth, phase, q, x)
                for target in range(synth.states):
                    chosen = synth.delta[q][2*(phase % 2)+x][target]
                    actual = synth.outputs[phase][x % synth.spatial][target]
                    synth.cnf.add(-chosen, -v, actual)
                    synth.cnf.add(-chosen, v, -actual)
        for a, b in itertools.combinations(range(maximum), 2):
            chosen = selector(synth, phase, a, b)
            synth.cnf.add(-chosen, -composed(synth, phase, a, 0))
            synth.cnf.add(-chosen, -composed(synth, phase, b, 0))
            synth.cnf.add(-chosen, composed(synth, phase, a, 1), composed(synth, phase, b, 1))
            synth.cnf.add(-chosen, -composed(synth, phase, a, 1), -composed(synth, phase, b, 1))
    return sorted(synth.cnf.clauses-before)


def observation_base(states=4, rule=30):
    assert states >= 3
    synth = OddPhaseSynthesis(states, 40, 8, rule)
    names = add_bounded_axis_naming(synth, 3)
    composition = add_axis_output_composition(synth, 3)
    records = json.loads((HERE/'direct-dfa-odd-phase-N3-T40-q8.json').read_text())['records']
    before = len(synth.cnf.clauses)
    forests = 0
    for record in records:
        added = add_catalog_record(synth, dict(states=record['axis_states'], delta=record['axis'],
                                               pre_final_pairs=record['pre_final_pairs']))
        forests += len(added['forest'])
    assert len(records) == 50 and forests == 1346
    assert len(names) == 12*states-15
    assert len(composition) == 480*states+480
    assert len(synth.cnf.clauses)-before == 2742
    assert len(synth.cnf.variables) == 364+4*states**2+320*states
    assert len(synth.cnf.clauses) == 3209+496*states+2*states**2*(states-1)
    specification = dict(full_states=states, maximum_axis_states=3, period=40, spatial=8,
                         axis_records=50, phase_forest_edges=1346,
                         naming_clauses=len(names), composition_clauses=len(composition),
                         variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses),
                         no_clock_variables=True, no_early_centre_equations=True,
                         arbitrary_offaxis_transitions=True, arbitrary_offaxis_returns=True)
    return synth, specification


def build(states=4, depth=3, rule=30):
    synth, observation = observation_base(states, rule)
    for t in range(40):
        for x in range(1, 17):
            synth.add_gate(t, x)
    ordinary = dict(gates=640, variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses))
    prefix = PrefixGates(synth)
    added = prefix.add_depth(depth)
    return synth, dict(observation=observation, ordinary_seed=ordinary,
                       prefix_depth=depth, prefix=added,
                       variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses),
                       complete_gate_bound=states**4*8*40*8)


def naming_regression():
    synth = Bare(4)
    clauses = add_bounded_axis_naming(synth)
    accepted = {R:0 for R in (1, 2, 3)}
    checks = renamed = 0
    with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
        for rest in itertools.product(range(4), repeat=7):
            flat = (0,)+rest
            axis = [flat[2*q:2*q+2] for q in range(4)]
            order = discovery_order(axis)
            fixed = [synth.delta[q][2*d][axis[q][d]] for q in range(4) for d in (0, 1)]
            for R, chosen in synth.axis_size_selectors.items():
                expected = len(order) == R and order == list(range(R))
                assert solver.solve(assumptions=fixed+[chosen]) == expected
                accepted[R] += int(expected)
                checks += 1
            if len(order) <= 3:
                all_order = order+[q for q in range(4) if q not in order]
                inverse = {old:new for new, old in enumerate(all_order)}
                renamed_axis = [[inverse[target] for target in axis[old]] for old in all_order]
                fixed = [synth.delta[q][2*d][renamed_axis[q][d]] for q in range(4) for d in (0, 1)]
                assert solver.solve(assumptions=fixed+[synth.axis_size_selectors[len(order)]])
                renamed += 1
    assert checks == 49152 and accepted == {1:4096, 2:1024, 3:720} and renamed == 11488
    assert all(abs(v) not in {item for row in synth.delta for symbol in (1,3) for item in row[symbol]}
               for clause in clauses for v in clause)
    return dict(all_labelled_axis_tables=16384, exact_size_SAT_queries=checks,
                canonical_acceptances_by_axis_size=accepted, bounded_axis_renaming_checks=renamed,
                odd_transition_variables_absent=True)


def controls():
    synth, observation = observation_base(4)
    thue = dict(period=40, spatial=8,
                transitions=[[(q % 2) ^ (symbol//2) for symbol in range(4)] for q in range(4)],
                outputs=[[[q % 2 if x == 1 else 0 for q in range(4)]
                          for x in range(8)] for _ in range(40)])
    constant = dict(thue, outputs=[[[0]*4 for _ in range(8)] for _ in range(40)])
    assert classify(thue)['R1_countermodel_observation']
    with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
        assert solver.solve(assumptions=fix_parameters(synth, thue))
        assert not solver.solve(assumptions=fix_parameters(synth, constant))
    minimal_presentations = []
    for full_states in (3, 4):
        minimal = minimal_rule90_model(full_states=full_states)
        if full_states == 4:
            # Split the zero-output dead state into two equivalent states.
            # State3 is actually reached by an odd exit from the axis.
            minimal['transitions'][0][1] = 3
        projection = [0, 1, 2]+([2] if full_states == 4 else [])
        for q in range(full_states):
            for symbol in range(4):
                assert projection[minimal['transitions'][q][symbol]] == RULE90_DELTA[projection[q]][symbol]
        observed_minimal = classify(minimal)
        assert observed_minimal['R1_countermodel_observation'] and observed_minimal['axis_order'] == [0, 1, 2]
        minimal_base, minimal_specification = build(full_states, 3, 90)
        with Glucose3(bootstrap_with=sorted(minimal_base.cnf.clauses)) as solver:
            assert solver.solve(assumptions=fix_parameters(minimal_base, minimal))
        prefix_check = check_prefix_depth(minimal, 3, 90)
        gate_check = check_gates(minimal, 90, full_states**4*8*40*8)
        assert prefix_check['valid'] and gate_check['valid']
        reached = {0}
        while True:
            following = reached | {target for q in reached for target in minimal['transitions'][q]}
            if following == reached:
                break
            reached = following
        assert len(reached) == full_states
        minimal_presentations.append(dict(full_states=full_states, reached_full_states=len(reached),
                                          axis_states=3, projection_to_minimal=projection,
                                          entire_prepared_formula_accepts=True,
                                          prefix_check=prefix_check, full_gate_states=gate_check['states'],
                                          specification=minimal_specification))
    source = json.loads((HERE/'direct-dfa-rule90-control.json').read_text())['model']
    additive = dict(period=40, spatial=8, transitions=source['transitions'],
                    outputs=[[source['outputs'][p % source['period']][x % source['spatial']][:]
                              for x in range(8)] for p in range(40)])
    additive, permutation = rename_model(additive)
    observed = classify(additive)
    assert observed['R1_countermodel_observation'] and len(observed['axis_order']) == 3
    control, control_specification = build(5, 3, 90)
    with Glucose3(bootstrap_with=sorted(control.cnf.clauses)) as solver:
        assert solver.solve(assumptions=fix_parameters(control, additive))
    additive_prefix = check_prefix_depth(additive, 3, 90)
    assert additive_prefix['valid'] and check_gates(additive, 90, 1600000)['valid']
    rows = json.loads((HERE/'direct-dfa-odd-phase-N3-T40-q8.json').read_text())['controls']['ether']['rows']
    ether = dict(period=40, spatial=8, transitions=[[0]*4 for _ in range(4)],
                 outputs=[[[row >> x & 1]*4 for x in range(8)] for row in rows])
    ether_seed = OddPhaseSynthesis(4, 40, 8, 30)
    for t in range(40):
        for x in range(1, 17):
            ether_seed.add_gate(t, x)
    PrefixGates(ether_seed).add_depth(3)
    with Glucose3(bootstrap_with=sorted(ether_seed.cnf.clauses)) as solver:
        assert solver.solve(assumptions=fix_parameters(ether_seed, ether))
    ether_prefix = check_prefix_depth(ether, 3, 30)
    assert ether_prefix['valid'] and check_gates(ether, 30, 655360)['valid']
    prepared, specification = build(4, 3, 30)
    assert not hasattr(prepared, 'clock')
    sys.path.insert(0, str(HERE.parents[1]/'ladder-rung2'))
    from controls import rule90_control
    frozen = rule90_control(6)
    assert all(row['L90_bijective'] and row['torus_ok'] for row in frozen)
    return dict(N4_observation_only=observation, N4_depth3_prepared=specification,
                thue_morse_observation_accepted=True, same_core_constant_labels_rejected=True,
                minimal_rule90_presentations=minimal_presentations,
                rule90=dict(full_states=5, axis_states=3, permutation=permutation,
                            entire_prepared_formula_accepts=True, prefix_check=additive_prefix,
                            specification=control_specification),
                rule30_ether=dict(full_states=4, ordinary_and_prefix_formula_accepts=True,
                                  prefix_check=ether_prefix, full_gate_check=True),
                unchanged_rule90_control=frozen)


def main():
    report = dict(evidence='U axis/full-core separation; C bounded encoding controls only',
                  naming=naming_regression(), controls=controls(),
                  scope='Prepares N4/R<=3/T40/q8 depth3; no enlarged Rule30 synthesis run.')
    destination = HERE/'direct-dfa-offaxis-N4-R3-T40-q8-depth3-controls.json'
    normalized = json.loads(json.dumps(report))
    if destination.exists():
        assert json.loads(destination.read_text()) == normalized
    else:
        destination.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
