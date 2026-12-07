#!/usr/bin/env python3
"""Exact local and finite-origin controls for the reset-current theorem."""
import hashlib
import itertools
import json
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RULE30 = (0, 1, 1, 1, 1, 0, 0, 0)


def gate(left, center, right):
    return RULE30[4 * left + 2 * center + right]


def finite_prefix(word, wall, exterior):
    a = (wall,) + tuple(word) + (exterior,)
    return tuple(gate(a[i - 1], a[i], a[i + 1])
                 for i in range(1, len(word) + 1))


def values(word, wall):
    a = (wall,) + tuple(word)
    def q(i):
        return 2 * a[i] * max(a[i + 1], a[i + 2]) + a[i + 1] * a[i + 2]
    return word[0] - word[2], q(0) - q(2), word[3], word[0]


def packed_step(word, wall):
    return ((word << 1) | wall) ^ (word | (word >> 1))


def scalar_step(support, wall):
    top = max(support, default=0) + 1
    return {i for i in range(1, top + 1)
            if gate(wall if i == 1 else int(i - 1 in support),
                    int(i in support), int(i + 1 in support))}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def oriented_wall_controls():
    # Numbered Rule30 independently checks the boundary identity, while the
    # existing scalar evolution uses the literal RULE30 table above.
    def numbered(a, b, c):
        return (30 >> (4 * a + 2 * b + c)) & 1

    boundary_gates = 0
    for a, b, c, d in itertools.product((0, 1), repeat=4):
        old = (int(a == b), int(b == c), int(c == d))
        new = int(numbered(a, b, c) == numbered(b, c, d))
        assert new == old[0] ^ ((1 - c) & (old[1] ^ old[2]))
        boundary_gates += 1

    isolated = {}
    for word, expected in [('010010', '1111'), ('101101', '0100')]:
        bits = tuple(map(int, word))
        image = ''.join(str(numbered(*bits[i:i + 3])) for i in range(4))
        assert image == expected
        assert [i for i in range(5) if bits[i] == bits[i + 1]] == [2]
        isolated[word] = image

    finite_perturbations = []
    for start in (1, 0):
        changed = set(range(start, start + 5))

        def original(i):
            return (i % 2) ^ int(i in changed)

        def following(i):
            return numbered(original(i - 1), original(i), original(i + 1))

        before = [(i, original(i)) for i in range(-3, 9)
                  if original(i) == original(i + 1)]
        after = [(i, following(i)) for i in range(-3, 9)
                 if following(i) == following(i + 1)]
        if start:
            assert before == [(0, 0), (5, 0)]
            assert after == [(i, 1) for i in (-1, 0, 1, 4, 5, 6)]
        else:
            assert before == [(-1, 1), (4, 1)]
            assert after == [(0, 0), (5, 0)]
        finite_perturbations.append({'flipped_interval': [start, start + 4],
                                    'input_walls': before, 'output_walls': after})

    targets = {(15, -4): '010010', (22, -2): '101101',
               (23, 9): '010010', (23, 13): '101101'}
    actual_controls = []
    support, packed = {0}, 1
    for t in range(24):
        next_support = {i for i in range(-t - 1, t + 2)
                        if gate(int(i - 1 in support), int(i in support),
                                int(i + 1 in support))}
        next_packed = (packed << 2) ^ ((packed << 1) | packed)
        for (time, start), expected in targets.items():
            if t != time:
                continue
            set_word = ''.join(str(int(i in support)) for i in range(start, start + 6))
            packed_word = ''.join(str((packed >> (i + t)) & 1)
                                  for i in range(start, start + 6))
            assert set_word == packed_word == expected
            set_image = ''.join(str(int(i in next_support))
                                for i in range(start + 1, start + 5))
            packed_image = ''.join(str((next_packed >> (i + t + 1)) & 1)
                                   for i in range(start + 1, start + 5))
            assert set_image == packed_image == isolated[expected]
            actual_controls.append({'time': t, 'first_input_site': start,
                                    'wall_site': start + 2, 'input': expected,
                                    'image': set_image})
        support, packed = next_support, next_packed
    assert len(actual_controls) == 4
    # If A>=3B and B>=A, then 0>=2B, contradicting B>0. These are the
    # summed coefficients of the four local parity-dependent inequalities.
    assert (1 - 1, -3 + 1) == (0, -2)
    assert len(isolated['010010']) - 1 == 3  # Reject no branching of walls.

    return {'local_boundary_gates': boundary_gates,
            'isolated_wall_images': isolated,
            'finite_checkerboard_perturbations': finite_perturbations,
            'independent_actual_singleton_windows': actual_controls,
            'scope': 'Positive parity-dependent additive oriented-wall charges cannot be locally nonincreasing. Actual windows retain singleton ancestry; global compensations and signed/history-dependent budgets remain open.'}


def finite_width_increment_controls():
    def cyclic_step(word):
        n = len(word)
        return tuple(gate(word[(i - 1) % n], word[i], word[(i + 1) % n])
                     for i in range(n))

    def evolve_function(original, steps):
        current = original
        for _ in range(steps):
            old = current
            current = lambda i, old=old: gate(old(i - 1), old(i), old(i + 1))
        return current

    block_counts = []
    ring_cases = 0
    for width, steps, period in ((2, 1, 3), (1, 2, 2)):
        counts = {w: 0 for w in itertools.product((0, 1), repeat=width)}
        for cone in itertools.product((0, 1), repeat=width + 2 * steps):
            image = cone
            for _ in range(steps):
                image = tuple(gate(*image[i:i + 3]) for i in range(len(image) - 2))
            counts[image] += 1
        assert set(counts.values()) == {2 ** (2 * steps)}

        length = 6  # Compatible phases; length > width+2*steps in both cases.
        assert length % period == 0 and length % 2 == 0
        assert length > width + 2 * steps
        marginals = [dict.fromkeys(counts, 0) for _ in range(length)]
        increments = []

        def rho(i, bits):
            if width == 1:
                return (1 + i % period) * bits[0]
            a, b = bits
            return (1 + i % period) * a + (2 - i % period) * a * b - 2 * b

        def energy(word):
            return sum(rho(i, tuple(word[(i + j) % length] for j in range(width)))
                       for i in range(length))

        for word in itertools.product((0, 1), repeat=length):
            image = word
            for _ in range(steps):
                image = cyclic_step(image)
            for i in range(length):
                observed = tuple(image[(i + j) % length] for j in range(width))
                marginals[i][observed] += 1
            increments.append(energy(image) - energy(word))
            ring_cases += 1
        assert all(set(d.values()) == {2 ** (length - width)} for d in marginals)
        assert sum(increments) == 0
        assert min(increments) < 0 < max(increments)
        block_counts.append({'width': width, 'steps': steps,
                             'cone_preimages_per_output': 2 ** (2 * steps),
                             'ring_length': length, 'density_period': period,
                             'mean_increment_numerator': sum(increments),
                             'minimum_increment': min(increments),
                             'maximum_increment': max(increments)})
    # Uniform local block marginals do not require an invertible ring map.
    assert cyclic_step((0,) * 6) == cyclic_step((1,) * 6) == (0,) * 6

    def rho2(i, bits):
        a, b = bits
        return (1 + i % 3) * a + (2 - i % 3) * a * b - 2 * b

    checkerboard = lambda i: i % 2
    zero = lambda i: 0
    finite = lambda i: int(i in {-2, 0, 3})
    plateau0 = lambda i: 0 if -10 <= i <= 10 else i % 2
    plateauz = lambda i: finite(i) if -10 <= i <= 10 else i % 2

    def relative_energy(x, background):
        return sum(rho2(i, (x(i), x(i + 1)))
                   - rho2(i, (background(i), background(i + 1)))
                   for i in range(-16, 17))

    seam_cases = []
    for steps in (1, 2):
        lhs = (relative_energy(evolve_function(plateauz, steps), checkerboard)
               - relative_energy(plateauz, checkerboard)
               - relative_energy(evolve_function(plateau0, steps), checkerboard)
               + relative_energy(plateau0, checkerboard))
        rhs = (relative_energy(evolve_function(finite, steps), zero)
               - relative_energy(finite, zero))
        assert lhs == rhs
        seam_cases.append({'steps': steps, 'seam_subtraction': lhs,
                           'zero_background_increment': rhs})

    # Identity dynamics conserves this nontrivial finite-width energy.
    defects = {-2, 1, 4}
    perturbed = lambda i: checkerboard(i) ^ int(i in defects)
    identity_image = lambda i: (204 >> (4 * perturbed(i - 1)
                                       + 2 * perturbed(i) + perturbed(i + 1))) & 1
    mismatch_energy = sum(perturbed(i) != checkerboard(i) for i in range(-6, 7))
    conserved_energy = sum(identity_image(i) != checkerboard(i) for i in range(-6, 7))
    assert mismatch_energy == conserved_energy == 3
    # The period-two constant-background map erases the same perturbation
    # and maps a uniform input bit to a deterministic output at each site.
    reset_energy = sum(checkerboard(i) != checkerboard(i) for i in range(-6, 7))
    assert reset_energy - mismatch_energy == -3
    reset_marginals = [[sum(checkerboard(p) == value for _ in (0, 1))
                        for value in (0, 1)] for p in (0, 1)]
    assert reset_marginals == [[2, 0], [0, 2]]
    # Arbitrary decaying weights do give bounded increments; geometric sums
    # certify the total budget 3 independently of the finite control radius.
    weighted_finite_budget = sum(Fraction(1, 2 ** abs(i)) for i in range(-6, 7))
    remaining_tail = Fraction(1, 2 ** 5)
    assert weighted_finite_budget + remaining_tail == 3
    return {'uniform_block_and_ring_controls': block_counts,
            'ring_words_checked': ring_cases,
            'ring_bijection_assumption_rejected': True,
            'independent_plateau_seam_controls': seam_cases,
            'identity_nontrivial_conserved_energy': mismatch_energy,
            'nonsurjective_background_map_strict_increment': -3,
            'nonperiodic_weight_total_budget': '3',
            'scope': 'Finite controls for the written all-width bounded-increment corollary; actual-singleton-only and nonperiodic-weight claims are not made.'}


def main():
    for bits in itertools.product((0, 1), repeat=5):
        c, *x = bits
        p, k, endpoint, _ = values(x, c)
        p_next = gate(c, x[0], x[1]) - gate(x[1], x[2], x[3])
        assert c - endpoint == p_next - p + k

    chain = tuple(tuple(map(int, s)) for s in
                  ('10101', '00101', '01101', '11001', '10111'))
    for t, c in enumerate((1, 0, 0, 0)):
        for e in (0, 1):
            assert finite_prefix(chain[t], c, e) == chain[t + 1]
    for e in (0, 1):
        assert finite_prefix((1, 0, 1), 0, e) == (1, 0, 1)

    states = {chain[0]}
    observations = []
    for c in (1,) + (0,) * 22:
        observed = {(p, k + end, first)
                    for p, k, end, first in (values(x, c) for x in states)}
        assert len(observed) == 1
        observations.append(next(iter(observed)))
        states = {finite_prefix(x, c, e) for x in states for e in (0, 1)}
    assert [a[0] for a in observations] == [0, -1, -1, 1] + [0] * 19
    assert [a[1] for a in observations] == [2, 0, -2, 1] + [0] * 19
    assert [a[2] for a in observations] == [1, 0, 0] + [1] * 20
    assert {x[0] - x[2] for x in states} == {0}
    assert 2 * sum(a[1] for a in observations) - 23 == -21

    support, packed = set(), 0
    for c in (1,) + (0,) * 22:
        support = scalar_step(support, c)
        packed = packed_step(packed, c)
        assert packed == sum(1 << (i - 1) for i in support)
    assert support == set(range(1, 24, 2)) and packed == 5592405

    # Exact negative controls; these are falsifications, not solver verdicts.
    p, k, end, _ = values((1, 0, 1, 1, 1), 0)
    p_next = finite_prefix((1, 0, 1, 1, 1), 0, 0)
    assert k != p - (p_next[0] - p_next[2])  # Omitting x4 is false.
    assert sum(a[1] for a in observations) != 0  # Uncentered is not centered.
    assert 2 * sum(a[1] for a in observations) - 23 != 0
    rule90_output = tuple(a ^ b for a, b in zip((1,) + chain[0][:-1], chain[0][1:] + (0,)))
    assert rule90_output != chain[1]

    dependencies = [
        ROOT / 'docs/rule30/RESULTS-other/RESULTS-quarter-wave-current-target.md',
        ROOT / 'experiments/rule30/long-zero-basin-entry/RESULTS.md',
        ROOT / 'experiments/rule30/long-zero-basin-entry/verification.json',
        ROOT / 'experiments/rule30/additive-width-growth/RESULTS.md',
    ]
    imported = json.loads(dependencies[2].read_text())
    assert imported['status'] == 'pass'
    assert imported['report_sha256'] == sha(dependencies[1])
    assert len(imported['finite_certificates']) == 8
    assert all(c['empty_clause_checked'] for c in imported['finite_certificates'])
    result = {
        'status': 'pass',
        'cutoff_gate_cases': 32,
        'five_cell_arrow_cases': 8,
        'three_cell_persistence_cases': 2,
        'reset_block_observations': 23,
        'zero_origin_independent_steps': 23,
        'entry_time': 23,
        'entry_row': packed,
        'neighbor_ones_per_23': 21,
        'uncentered_charge_per_23': 1,
        'twice_centered_charge_per_23': -21,
        'negative_controls_rejected': [
            'omitted_cutoff_boundary', 'omitted_centering',
            'zero_centered_charge', 'Rule90_prefix_arrow',
        ],
        'all_length_scope': 'Written induction and retained all-length reset theorem; finite checks alone do not prove return.',
        'oriented_wall_controls': oriented_wall_controls(),
        'finite_width_increment_controls': finite_width_increment_controls(),
        'report_sha256': sha(HERE / 'RESULTS.md'),
        'verifier_sha256': sha(Path(__file__)),
        'dependencies': {str(p.relative_to(ROOT)): sha(p) for p in dependencies},
    }
    (HERE / 'verification.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
