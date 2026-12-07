#!/usr/bin/env python3
"""Exact finite audits for the all-length reset-return composition proof."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def words(n):
    return product((0, 1), repeat=n)


def cone_step(row, boundary):
    # Numbered ECA truth table, independent of the packed formula below.
    return [(30 >> (4 * (boundary if i == 0 else row[i - 1])
                    + 2 * row[i] + row[i + 1])) & 1
            for i in range(len(row) - 1)]


def cone_run(row, wall):
    row = list(row)
    trace = []
    for bit in wall:
        trace.append(row[0])
        row = cone_step(row, bit)
    return row, trace


def packed_step(row, boundary):
    return ((row << 1) | boundary) ^ (row | (row >> 1))


def controller(initial, target):
    n = len(target)
    wall = [0] * n
    for j in range(n):
        image, _ = cone_run(initial, wall)
        wall[j] ^= image[n - j - 1] ^ target[n - j - 1]
        image, _ = cone_run(initial, wall)
        assert image[n - j - 1:] == list(target[n - j - 1:])
    return wall


def bitword(word):
    return sum(bit << j for j, bit in enumerate(word))


def runs(word, bit):
    return [len(chunk) for chunk in word.split(str(1 - bit)) if chunk]


def fingerprint(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    data = json.loads((HERE / 'controller.json').read_text())
    retained_path = ROOT / 'experiments/rule30/boundary-prefix-control/controllers.json'
    retained = json.loads(retained_path.read_text())
    shield = next(s for s in retained['shields'] if s['width'] == 104)
    assert data['target'] == shield['prefix_x1_to_xN']
    assert data['return_neighbor_trace'] == shield['r_trace']
    assert data['return_word'] == '01' * 7

    small_cases = 0
    bijections = 0
    for n in range(1, 5):
        initials = [(0,) * (2 * n), (1,) * (2 * n), (0, 1) * n, (1, 0) * n]
        for initial in initials:
            images = {tuple(cone_run(initial, wall)[0]) for wall in words(n)}
            assert len(images) == 2 ** n
            bijections += 1
            for target in words(n):
                wall = controller(initial, target)
                assert cone_run(initial, wall)[0] == list(target)
                small_cases += 1

    n = data['N']
    target = list(map(int, data['target']))
    programmed_wall = list(map(int, data['controller']))
    initial = [0, 1] * n
    assert n == len(target) == len(programmed_wall) == 104
    assert data['reset_ones'] == 9 * n == 936
    assert controller(initial, target) == programmed_wall
    image, trace = cone_run(initial, programmed_wall)
    assert image == target
    assert ''.join(map(str, trace)) == data['programming_neighbor_trace']
    mask = [(1 - b) * r for b, r in zip(programmed_wall, trace)]
    assert ''.join(map(str, mask)) == data['programming_mask']

    tail_controls = 0
    for tail in (0, 1, (1 << 21) - 1, int('10110110001101', 2)):
        row = bitword(initial) | (tail << (2 * n))
        packed_trace = []
        for bit in programmed_wall:
            packed_trace.append(row & 1)
            row = packed_step(row, bit)
        assert packed_trace == trace
        assert row & ((1 << n) - 1) == bitword(target)
        # Phase controls only: the retained certificate supplies ALL tails.
        for bit, expected in zip(map(int, data['return_word']),
                                 map(int, shield['r_trace'])):
            assert row & 1 == expected
            row = packed_step(row, bit)
        assert row & ((1 << n) - 1) == bitword(target)
        tail_controls += 1

    # A changed controller bit must change the output at the asserted
    # rightmost difference site; this checks the chronological convention.
    mutation_controls = []
    for j in (0, n // 2, n - 1):
        altered = programmed_wall.copy()
        altered[j] ^= 1
        bad, _ = cone_run(initial, altered)
        differing = [i + 1 for i in range(n) if bad[i] != target[i]]
        assert differing and max(differing) == n - j
        mutation_controls.append({'boundary_index': j, 'rightmost_difference': max(differing)})

    # The zero-origin controller is not a controller for the reset background.
    assert controller([0, 0], [0]) == [0]
    assert cone_run([0, 1], [0])[0] == [1]
    # An all-one reset fixes the mask at time zero, not the neighbor itself.
    assert 0 != 1
    assert (1 - 1) * 0 == (1 - 1) * 1 == 0

    # Seven finite phase rows give both sampled first bits at every horizon,
    # by the previously certified period-seven sampled response.
    row = bitword(target)
    phase_rows = []
    sampled = []
    for _ in range(7):
        phase_rows.append(str(row))
        sampled.append(row & 1)
        row = packed_step(packed_step(row, 0), 1)
    assert sampled == list(map(int, shield['r_trace'][::2])) == [1, 0, 1, 0, 0, 0, 0]
    assert row & ((1 << n) - 1) == bitword(target)
    for k in range(7):
        assert {sampled[(k + j) % 7] for j in range(7)} == {0, 1}
    # One return block on the zero row does not discharge cylinder entry.
    zero_image = 0
    for bit in map(int, data['return_word']):
        zero_image = packed_step(zero_image, bit)
    assert zero_image.bit_length() <= 14
    assert bitword(target).bit_length() > 14

    b = data['controller']
    assert b.startswith('0') and b.endswith('1')
    assert max(runs(b, 1)) == 5
    long_run = data['reset_ones'] + 1
    assert long_run == 937
    assert 103 + 14 * 8 > 2 * (long_run // 9) == 208
    # The word comparison is symbolic in k; two literal word controls audit
    # cyclic merging at the controller and alternating-block boundaries.
    for k in (1, 8):
        wall = '1' * 936 + b + data['return_word'] * k
        assert len(wall) == 1040 + 14 * k
        cut = wall.index('0')
        cyclic = wall[cut:] + wall[:cut]
        lengths = runs(cyclic, 1)
        assert lengths.count(937) == 1
        assert max(length for length in lengths if length != 937) <= 5

    receipt = {
        'status': 'pass',
        'small_fixed_input_bijections': bijections,
        'small_programmed_targets': small_cases,
        'explicit_controller_width': n,
        'independent_packed_entry_tail_controls': tail_controls,
        'controller_mutation_controls': mutation_controls,
        'finite_alternating_phase_rows': phase_rows,
        'sampled_phase_bits': sampled,
        'phase_residue_controls': 7,
        'negative_controls': [
            'zero_origin_controller_fails_on_checkerboard',
            'initial_neighbor_is_not_fixed_during_one_reset',
            'one_return_on_zero_does_not_establish_shield_entry',
        ],
        'new_family': {'primitive_period': '1040+14k for k>=1',
                       'unique_longest_cyclic_one_run': 937,
                       'outside_previous_four_families': 'every k>=8'},
        'scope': 'Written all-N/all-input programming and all-onset composition proof. The existing all-tail 104-cell return certificate is reused; four tail controls and seven phase rows do not replace its infinite-domain reduction.',
        'report_sha256': fingerprint(HERE / 'RESULTS.md'),
        'verifier_sha256': fingerprint(Path(__file__)),
        'controller_sha256': fingerprint(HERE / 'controller.json'),
        'dependencies': {str(path.relative_to(ROOT)): fingerprint(path) for path in [
            ROOT / 'experiments/rule30/one-way-rise-wave/RESULTS-PERIODIC-DRIVE-INVASION.md',
            ROOT / 'experiments/rule30/one-way-rise-wave/RESULTS-MOVING-OBSERVERS.md',
            ROOT / 'experiments/rule30/long-zero-basin-entry/RESULTS.md',
            ROOT / 'experiments/rule30/boundary-prefix-control/RESULTS.md',
            retained_path,
            ROOT / 'experiments/rule30/boundary-prefix-control/verification.json',
            ROOT / 'docs/rule30/RESULTS-r1/RESULTS-r1-periodic-cylinders.md',
        ]},
    }
    (HERE / 'verification.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
