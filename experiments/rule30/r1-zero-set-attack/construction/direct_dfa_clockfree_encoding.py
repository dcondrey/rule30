"""Clock-free six-state coordinate DFA with a time axis of at most three.

Two identical output tables implement one output function.  Keeping the
formal lookup period two permits the audited final-digit C/V composition;
no independent time or spatial lookup clock remains.
"""
import json

from pysat.solvers import Glucose3
from direct_dfa_offaxis_encoding import HERE, add_bounded_axis_naming, add_axis_output_composition
from direct_dfa_general_observation import GeneralSynthesis, add_catalog_record, classify_general
from direct_dfa_observation import endpoint_pairs
from direct_dfa_or_tail_prune import add_nonzero_tail_prune
from direct_dfa_prefix_gates import PrefixGates, check_prefix_depth
from direct_dfa_check import check_gates, value
from direct_dfa_rule90_minimal import model as minimal_rule90_model, DELTA
from direct_dfa_odd_phase_encoding import fix_parameters


def catalog():
    old = json.loads((HERE/'direct-dfa-odd-phase-N3-T40-q8.json').read_text())['records']
    records = []
    for entry in old:
        axis = entry['axis']
        relation = endpoint_pairs(tuple(map(tuple, axis)))
        pairs = [dict(states=[p['left'], p['right']], witness=p['n']) for p in relation['pairs']]
        records.append(dict(states=len(axis), delta=axis, endpoint_pairs=pairs,
                            pre_final_pairs=[[phase, p['left'], p['right']]
                                             for phase in (0, 1) for p in relation['pairs']],
                            exact=relation))
    assert len(records) == 50
    return records


def build(rule=30, depth=3):
    synth = GeneralSynthesis(6, 2, 1, rule)
    # This is exactly one output function on the full six-state core.
    for q in range(6):
        a, b = synth.outputs[0][0][q], synth.outputs[1][0][q]
        synth.cnf.add(-a, b)
        synth.cnf.add(a, -b)
    names = add_bounded_axis_naming(synth, 3)
    composition = add_axis_output_composition(synth, 3)
    records = catalog()
    forests = 0
    for record in records:
        forests += len(add_catalog_record(synth, record)['forest'])
    prune = 0
    if rule == 30:
        for record in records:
            prune += len(add_nonzero_tail_prune(synth, record))
    observation = dict(variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses),
                       naming_clauses=len(names), composition_clauses=len(composition),
                       phase_forest_edges=forests, OR_tail_clauses=prune, axis_records=50)
    for t in range(8):
        for x in range(1, 9):
            synth.add_gate(t, x)
    prefix = PrefixGates(synth).add_depth(depth)
    return synth, dict(full_states=6, maximum_axis_states=3, true_lookup_period=1,
                       encoded_lookup_period=2, spatial_lookup_period=1,
                       output_tables_equated=True, observation=observation, ordinary_seed_gates=64,
                       prefix=prefix, variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses),
                       complete_gate_bound=6**4*8*2)


def controls():
    model = minimal_rule90_model(period=2, spatial=1, full_states=6)
    model['transitions'][0][1] = 3
    model['transitions'][3][1] = 4
    model['transitions'][4][1] = 5
    projection = [0, 1, 2, 2, 2, 2]
    for q in range(6):
        for symbol in range(4):
            assert projection[model['transitions'][q][symbol]] == DELTA[projection[q]][symbol]
    reached = {0}
    for _ in range(6):
        reached |= {v for q in reached for v in model['transitions'][q]}
    assert reached == set(range(6))
    observed = classify_general(model)
    assert observed['R1_countermodel_observation'] and observed['axis_size'] == 3
    gates = check_gates(model, 90, 20736)
    assert gates['valid']
    synth, specification = build(90)
    prefix = check_prefix_depth(model, 3, 90)
    assert prefix == dict(valid=True, gates=252)
    with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
        assert solver.solve(assumptions=fix_parameters(synth, model))
    # Equal output tables have exactly the same values as a genuine T=1
    # model at every coordinate, by the definition of the output lookup.
    single = dict(model, period=1, outputs=model['outputs'][:1])
    for t in range(128):
        for x in range(64):
            assert value(single, t, x) == value(model, t, x)
    target, target_specification = build(30)
    result = dict(rule90_all_six_states_reachable=True, rule90_projection=projection,
                  exact_rule90_observation=observed,
                  complete_rule90_gates={k:v for k,v in gates.items() if k != 'closure'},
                  fixed_rule90_parameters_SAT=True, prefix_control=prefix,
                  output_table_equality_coordinate_checks=8192,
                  rule90_specification=specification, rule30_specification=target_specification,
                  scope='Prepared exact class and controls only; no Rule30 construction search.')
    return result


if __name__ == '__main__':
    result = controls()
    destination = HERE/'direct-dfa-clockfree-N6-R3-controls.json'
    if destination.exists():
        assert json.loads(destination.read_text()) == json.loads(json.dumps(result))
    else:
        destination.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k != 'exact_rule90_observation'}, indent=2))
