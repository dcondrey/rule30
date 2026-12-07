"""Observation-only positive controls outside the former centre-clock class.

These controls are automatic coordinate models, not Rule30 diagrams.
They test the broadened observation predicate before a construction run.
"""
import copy
import json
from pathlib import Path

from pysat.solvers import Glucose3
from direct_dfa_ternary_epcentre_synthesis import EventualCentreSynthesis, observation
from direct_dfa_radix_check import value

HERE = Path(__file__).resolve().parent


def fixed(synth, model):
    result = [synth.delta[q][symbol][target] for q, row in enumerate(model['transitions'])
              for symbol, target in enumerate(row)]
    result += [variable if model['outputs'][p][x][q] else -variable
               for p, row in enumerate(synth.outputs) for x, words in enumerate(row)
               for q, variable in enumerate(words)]
    return result


def main():
    synth = EventualCentreSynthesis()
    controls = []
    # A two-periodic centre with a source signal on its odd/zero positions.
    # A is the even state; B,C are the two odd states.
    axis = ((0, 1, 0), (1, 0, 2), (2, 0, 1))
    delta = [[axis[q][t] for t in range(3) for x in range(3)] for q in range(3)]
    output = [[[1, 0, 0] if x == 0 else ([0, 0, 1] if x == 1 else [0]*3)
               for x in range(7)] for p in range(3)]
    period_two = dict(radix=3, period=3, spatial=7, transitions=delta, outputs=output)
    assert all(value(period_two, t, 0) == 1-t % 2 for t in range(256))
    controls.append(('centre_period_two', period_two))
    # Root0 occurs only at n=0. Recurrent states1/2 toggle on digit2,
    # and digit1 resets them to2. Centre phase1 has its sole exception
    # at t=1, since root digit1 goes to1 but every recurrent digit1 goes2.
    axis = ((0, 1, 2), (1, 2, 2), (2, 2, 1))
    delta = [[axis[q][t] if x == 0 else (q if x == 1 else 0)
              for t in range(3) for x in range(3)] for q in range(3)]
    centres = ([1]*3, [0, 1, 0], [0]*3)
    output = [[list(centres[p]) if x == 0 else ([0, 1, 0] if x == 1 else [0]*3)
               for x in range(7)] for p in range(3)]
    transient = dict(radix=3, period=3, spatial=7, transitions=delta, outputs=output)
    assert all(value(transient, t, 0) == int(t % 3 == 0 or t == 1) for t in range(256))
    controls.append(('centre_transient_at_time_one', transient))
    results = []
    with Glucose3(bootstrap_with=sorted(synth.cnf.clauses)) as solver:
        for name, model in controls:
            observed = observation(model)
            assert observed['centre_eventually_periodic'] and observed['masked_neighbour_aperiodic']
            assert solver.solve(assumptions=fixed(synth, model))
            assignment = set(solver.get_model())
            for p in range(3):
                for x in (0, 1):
                    for q in range(3):
                        expected = model['outputs'][p][x][model['transitions'][q][3*p+x]]
                        assert int(synth.composed[p, x, q] in assignment) == expected
            constant_right = copy.deepcopy(model)
            for p in range(3):
                constant_right['outputs'][p][1] = [0]*3
            assert not observation(constant_right)['masked_neighbour_aperiodic']
            assert not solver.solve(assumptions=fixed(synth, constant_right))
            results.append(dict(name=name, scalar_centre_checks=256, observation=observed,
                                exact_composition_bits=18, accepted=True,
                                same_core_constant_neighbour_rejected=True))
    report = dict(evidence='C observation-only regression, with symbolic centre formulas',
                  variables=len(synth.cnf.variables), clauses=len(synth.cnf.clauses), controls=results,
                  scope='Neither positive control is claimed to satisfy Rule30 gates; they test centre periods and transients that the previous class excluded')
    path = HERE/'direct-dfa-ternary-epcentre-controls.json'
    if path.exists():
        assert json.loads(path.read_text()) == report
    else:
        path.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
