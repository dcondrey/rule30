"""Exact three-state Moore quotient of the existing Rule90 diagram.

Minimality here concerns the ordinary constant-output paired-binary
DFAO.  No claim is made about minimality with extra clock lookups.
"""
import itertools
import json

from direct_dfa_check import HERE, value, check_gates

DELTA = [[0, 2, 1, 0], [2, 1, 1, 0], [2, 2, 2, 2]]
OUTPUT = [1, 0, 0]
BLOCKS = [[0], [2, 4], [1, 3]]


def model(period=40, spatial=8, full_states=3):
    assert period >= 1 and spatial >= 1 and full_states >= 3
    return dict(period=period, spatial=spatial,
                transitions=[row[:] for row in DELTA]+[[q]*4 for q in range(3, full_states)],
                outputs=[[(OUTPUT+[0]*(full_states-3))[:] for _ in range(spatial)]
                         for _ in range(period)])


def verify():
    old = json.loads((HERE/'direct-dfa-rule90-control.json').read_text())['model']
    projection = {q:index for index, block in enumerate(BLOCKS) for q in block}
    assert projection[0] == 0 and set(projection) == set(range(5))
    transition_checks = output_checks = 0
    for q in range(5):
        for symbol in range(4):
            assert projection[old['transitions'][q][symbol]] == DELTA[projection[q]][symbol]
            transition_checks += 1
        for row in old['outputs']:
            for labels in row:
                assert labels[q] == OUTPUT[projection[q]]
                output_checks += 1
    quotient = model()
    gates = check_gates(quotient, 90, 207360)
    assert gates['valid']
    for t, x in itertools.product(range(128), repeat=2):
        assert value(quotient, t, x) == value(old, t, x)
    # Reachability: states0,1,2 are reached by epsilon, symbol2, symbol1.
    assert DELTA[0][2] == 1 and DELTA[0][1] == 2
    # States0 vs1 and0 vs2 differ on the empty suffix; states1 vs2
    # differ on suffix symbol3.  Hence the three states are inequivalent.
    assert OUTPUT[0] != OUTPUT[1] == OUTPUT[2]
    assert OUTPUT[DELTA[1][3]] != OUTPUT[DELTA[2][3]]
    from direct_dfa_odd_phase_observation import classify
    observed = classify(quotient)
    assert observed['R1_countermodel_observation'] and observed['axis_order'] == [0, 1, 2]
    report = dict(evidence='U exact DFAO quotient and distinguishability; C full-coordinate control',
                  old_state_blocks=BLOCKS, transitions=DELTA, output=OUTPUT,
                  transition_projection_checks=transition_checks, output_projection_checks=output_checks,
                  all_coordinate_equality_by_projection=True, numeric_coordinate_checks=16384,
                  minimal_ordinary_Moore_states=3, reachable_time_axis_states=3,
                  full_gate_states=gates['states'], exact_observation=observed,
                  scope='Rule90 positive control only; ordinary DFAO minimality does not cover extra lookup clocks.')
    destination = HERE/'direct-dfa-rule90-minimal.json'
    normalized = json.loads(json.dumps(report))
    if destination.exists():
        assert json.loads(destination.read_text()) == normalized
    else:
        destination.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))
    return report


if __name__ == '__main__':
    verify()
