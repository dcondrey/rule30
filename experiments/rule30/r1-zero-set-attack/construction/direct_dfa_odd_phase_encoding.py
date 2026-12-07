"""Concrete T40/q8 observation CNF, with no synthesis search.

The lookup period need not be a power of two.  This separate constructor
installs only the common paired-binary DFA parameters and ordinary ground
gate helpers, without calling a legacy clock/aperiodicity constructor.
"""
import itertools
import json
from pathlib import Path

from pysat.solvers import Glucose3
from memory2_pair_extension import Formula
from direct_dfa_synthesis import Synthesis
from direct_dfa_general_observation import (
    GeneralSynthesis, add_general_composition, add_catalog_record,
)
from direct_dfa_axis_canonical import add_axis_canonical, rename_model
from direct_dfa_odd_phase_observation import classify, lifted_relation

HERE = Path(__file__).resolve().parent


class OddPhaseSynthesis(Synthesis):
    """Parameter-only binary model; no clock or witness variables exist."""

    def __init__(self, states=3, period=40, spatial=8, rule=30):
        assert states >= 2 and period >= 2 and period % 2 == 0
        self.states, self.period, self.spatial, self.rule = states, period, spatial, rule
        self.cnf = Formula()
        self.true = self.cnf.var(('true',))
        self.cnf.add(self.true)
        self.delta = [[[self.cnf.var(('delta', q, symbol, target))
                        for target in range(states)] for symbol in range(4)]
                      for q in range(states)]
        for row in self.delta:
            for options in row:
                self.onehot(options)
        self.cnf.add(self.delta[0][0][0])
        self.outputs = [[[self.cnf.var(('output', phase, x, q)) for q in range(states)]
                         for x in range(spatial)] for phase in range(period)]
        self.start = [self.true] + [-self.true] * (states-1)
        self.ground_states = {(0, 0): self.start}
        self.ground_outputs = {}

    extract = GeneralSynthesis.extract


def observation_base():
    synth = OddPhaseSynthesis()
    parameters = dict(variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses))
    naming = add_axis_canonical(synth)
    composition = add_general_composition(synth)
    catalog = json.loads((HERE/'direct-dfa-odd-phase-N3-T40-q8.json').read_text())
    count = forest_edges = 0
    before = len(synth.cnf.clauses)
    for record in catalog['records']:
        added = add_catalog_record(synth, dict(states=record['axis_states'], delta=record['axis'],
                                               pre_final_pairs=record['pre_final_pairs']))
        count += 1
        forest_edges += len(added['forest'])
    assert count == 50
    assert not hasattr(synth, 'clock')
    assert not any(key[0] == 'clock' for key in synth.cnf.variables)
    specification = dict(parameters=parameters, axis_records=count,
                         axis_naming_clauses=len(naming), composition_clauses=len(composition),
                         phase_forest_edges=forest_edges,
                         catalog_clauses=len(synth.cnf.clauses)-before,
                         variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses),
                         clock_variables=0, early_centre_equations=0, seed_gates=0)
    return synth, specification


def fix_parameters(synth, model):
    assert (synth.states, synth.period, synth.spatial) == (
        len(model['transitions']), model['period'], model['spatial'])
    literals = [synth.delta[q][symbol][target]
                for q, row in enumerate(model['transitions'])
                for symbol, target in enumerate(row)]
    literals.extend(synth.outputs[p][x][q] if bit else -synth.outputs[p][x][q]
                    for p, row in enumerate(model['outputs'])
                    for x, word in enumerate(row) for q, bit in enumerate(word))
    return literals


def regression():
    synth, specification = observation_base()
    assert specification['variables'] == 1360 and specification['clauses'] == 4733
    # This is an observation-only calibration.  It is not a Rule30 diagram.
    thue_morse = dict(period=40, spatial=8,
                      transitions=[[(q % 2) ^ (symbol >> 1) for symbol in range(4)]
                                   for q in range(3)],
                      outputs=[[[q % 2 if x == 1 else 0 for q in range(3)]
                                for x in range(8)] for _ in range(40)])
    assert classify(thue_morse)['R1_countermodel_observation']
    constant = dict(thue_morse, outputs=[[[0]*3 for _ in range(8)] for _ in range(40)])
    with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
        assert solver.solve(assumptions=fix_parameters(synth, thue_morse))
        assert not solver.solve(assumptions=fix_parameters(synth, constant))

    # Reuse the exact Rule90 construction without pretending its full core
    # has three states: it has five full states and three axis states.
    source = json.loads((HERE/'direct-dfa-rule90-control.json').read_text())['model']
    additive = dict(period=40, spatial=8, transitions=source['transitions'],
                    outputs=[[source['outputs'][p % source['period']][x % source['spatial']][:]
                              for x in range(8)] for p in range(40)])
    additive, permutation = rename_model(additive)
    observed = classify(additive)
    assert observed['R1_countermodel_observation'] and len(observed['axis_order']) == 3
    control = OddPhaseSynthesis(5, 40, 8, 90)
    add_axis_canonical(control)
    add_general_composition(control)
    axis = tuple(tuple(additive['transitions'][q][symbol] for symbol in (0, 2)) for q in range(3))
    relation = lifted_relation(axis, 40)
    add_catalog_record(control, dict(states=3, delta=axis, pre_final_pairs=relation['pre_final_pairs']))
    with Glucose3(bootstrap_with=sorted(control.cnf.clauses)) as solver:
        assert solver.solve(assumptions=fix_parameters(control, additive))
    report = dict(evidence='C observation-CNF construction and controlled-label checks only',
                  specification=specification, thue_morse_observation_accepted=True,
                  same_core_constant_neighbour_rejected=True,
                  rule90=dict(full_states=5, axis_states=3, permutation=permutation,
                              exact_observation_accepted=True, witness=observed['masked_witness']),
                  scope='No Rule30 synthesis run, construction, or class refutation.')
    destination = HERE/'direct-dfa-odd-phase-encoding.json'
    normalized = json.loads(json.dumps(report))
    if destination.exists():
        assert json.loads(destination.read_text()) == normalized
    else:
        destination.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    regression()
