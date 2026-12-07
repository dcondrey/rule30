"""Exhaustive N2 exactness check and Rule90 control for composed outputs."""
from functools import lru_cache
import itertools
import json
import random
import sys

from direct_dfa_check import HERE, value, check_gates, check_centre
from direct_dfa_observation import LeanSynthesis, observe
from direct_dfa_composed_observation import add_composed_base, add_composed_cut, composed_value
from direct_dfa_synthesis import Glucose3

sys.path.insert(0, str(HERE.parents[1] / 'r1-isolated-column'))
from msb_automatic_period_bound import mismatch


@lru_cache(None)
def independent_aper(axis, labels):
    return not mismatch(axis, labels)['eventually_periodic']


def fix_model(synth, model):
    fixed = [synth.delta[q][a][target] for q, row in enumerate(model['transitions'])
             for a, target in enumerate(row)]
    fixed += [v if model['clock'][p] else -v for p, v in enumerate(synth.clock)]
    fixed += [v if model['outputs'][p][s][q] else -v for p, row in enumerate(synth.outputs)
              for s, words in enumerate(row) for q, v in enumerate(words)]
    return fixed


def check_auxiliary(synth, model, assignment):
    for p in range(synth.period):
        for q in range(synth.states):
            expected = model['outputs'][p][1 % synth.spatial][model['transitions'][q][2*(p & 1)+1]]
            assert int(composed_value(synth, p, q) in assignment) == expected


def run():
    counts = dict(axis_tables=0, padded_cores=0, full_parameter_assignments=0,
                  aperiodic_assignments_accepted=0, periodic_assignments_rejected=0)
    for tail in itertools.product(range(2), repeat=3):
        axis = ((0, tail[0]), (tail[1], tail[2]))
        delta = [[axis[q][0], 0, axis[q][1], 0] for q in range(2)]
        reference = dict(period=2, spatial=1, transitions=delta,
                         outputs=[[[0, 0]], [[0, 0]]], clock=[0, 0])
        observation = observe(reference)
        synth = LeanSynthesis(2, 2, 1, 16, 90, bound_mode='msb', symmetry=False)
        add_composed_base(synth)
        add_composed_cut(synth, reference, observation)
        counts['axis_tables'] += 1
        with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
            for odd in itertools.product(range(2), repeat=4):
                delta = [[axis[q][0], odd[2*q], axis[q][1], odd[2*q+1]] for q in range(2)]
                counts['padded_cores'] += 1
                for bits in itertools.product((0, 1), repeat=6):
                    clock, output = bits[:2], [bits[2:4], bits[4:6]]
                    model = dict(period=2, spatial=1, transitions=delta,
                                 outputs=[[list(output[p])] for p in range(2)], clock=list(clock))
                    expected = any(not clock[p] and independent_aper(
                        axis, tuple(output[p][delta[q][2*p+1]] for q in range(2))) for p in range(2))
                    actual = solver.solve(assumptions=fix_model(synth, model))
                    assert actual == expected
                    if actual:
                        check_auxiliary(synth, model, set(solver.get_model()))
                    counts['full_parameter_assignments'] += 1
                    counts['aperiodic_assignments_accepted' if actual else 'periodic_assignments_rejected'] += 1
    # The T4 check independently exercises the nonempty upper suffix.
    # Each fixed axis clause is tested after changing every odd-symbol
    # transition and the output labels, which its guard leaves free.
    rng = random.Random(20909)
    t4_checks = t4_aper = 0
    for _ in range(64):
        axis = tuple((0 if q == 0 else rng.randrange(3), rng.randrange(3)) for q in range(3))
        delta = [[axis[q][0], 0, axis[q][1], 0] for q in range(3)]
        reference = dict(period=4, spatial=1, transitions=delta,
                         outputs=[[[0]*3] for _ in range(4)], clock=[0]*4)
        synth = LeanSynthesis(3, 4, 1, 36, 90, bound_mode='msb', symmetry=False)
        add_composed_base(synth)
        add_composed_cut(synth, reference, observe(reference))
        with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
            for _ in range(64):
                delta = [[axis[q][0], rng.randrange(3), axis[q][1], rng.randrange(3)] for q in range(3)]
                clock = [rng.randrange(2) for _ in range(4)]
                outputs = [[rng.randrange(2) for _ in range(3)] for _ in range(4)]
                model = dict(period=4, spatial=1, transitions=delta,
                             outputs=[[word] for word in outputs], clock=clock)
                expected = any(not clock[p] and independent_aper(axis, tuple(
                    outputs[p][delta[axis[q][p >> 1]][2*(p & 1)+1]] for q in range(3))) for p in range(4))
                actual = solver.solve(assumptions=fix_model(synth, model))
                assert actual == expected
                if actual:
                    check_auxiliary(synth, model, set(solver.get_model()))
                t4_checks += 1
                t4_aper += actual
    rule90 = json.loads((HERE / 'direct-dfa-rule90-control.json').read_text())['model']
    excluded = json.loads(json.dumps(rule90))
    excluded['outputs'] = [[[0]*5] for _ in range(2)]
    synth = LeanSynthesis(5, 2, 1, 100, 90, bound_mode='msb', symmetry=True)
    add_composed_base(synth)
    add_composed_cut(synth, excluded, observe(excluded))
    with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
        assert solver.solve(assumptions=fix_model(synth, rule90))
        check_auxiliary(synth, rule90, set(solver.get_model()))
        assert not solver.solve(assumptions=fix_model(synth, excluded))
    observation = observe(rule90)
    assert observation['aperiodic']
    centre, gates = check_centre(rule90), check_gates(rule90, rule=90)
    assert centre['valid'] and gates['valid']
    row = {0: 1}
    scalar = 0
    for t in range(128):
        for x in range(128):
            assert value(rule90, t, x) == row.get(x, 0)
            scalar += 1
        row = {x: row.get(x-1, 0) ^ row.get(x+1, 0) for x in range(-t-1, t+2)}
    report = dict(evidence='C exhaustive exact-classifier and SAT comparison; U composition identity',
                  counts=counts, independent_classifier_calls=independent_aper.cache_info().currsize,
                  T4_random_changed_core_checks=dict(seed=20909, states=3, reference_axes=64,
                                                    parameter_assignments=t4_checks,
                                                    aperiodic_assignments_accepted=t4_aper),
                  rule90_control=dict(composed_cut_accepts_actual_aperiodic_model=True,
                                      composed_cut_rejects_constant_labels=True,
                                      observation=observation, centre=centre, gates=gates,
                                      scalar_forward_checks=scalar))
    (HERE / 'direct-dfa-composed-observation-regression.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'rule90_control'}, indent=2))
    print(json.dumps(dict(rule90_witness=observation['witness'], scalar_checks=scalar)))


if __name__ == '__main__':
    run()
