#!/usr/bin/env python3
"""Independent finite controls for the arbitrary-diagonal extension proof."""
from hashlib import sha256
from itertools import product
import json
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TABLE = (0, 1, 1, 1, 1, 0, 0, 0)


def gate(a, b, c):
    return TABLE[4 * a + 2 * b + c]


def choose(t, k):
    return comb(t, k) % 2 if 0 <= k <= t else 0


def coefficients(values):
    """Forward differences, independently of the subset/product formula."""
    values = list(values)
    out = []
    while values:
        out.append(values[0])
        values = [a ^ b for a, b in zip(values, values[1:])]
    return out


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def main():
    for r, s, t in product(range(8), repeat=3):
        assert choose(t, r) * choose(t, s) == choose(t, r | s)

    horizon = 8
    physical, packed = [{0}], [1]
    for t in range(horizon):
        row = physical[-1]
        physical.append({i for i in range(-t - 1, t + 2)
                         if gate(int(i - 1 in row), int(i in row), int(i + 1 in row))})
        w = packed[-1]
        packed.append(w ^ ((w << 1) | (w << 2)))
        assert packed[-1] == sum(1 << (t + 1 - i) for i in physical[-1])

    def original(j, t):
        return int(t - j in physical[t]) if j >= 0 else 0

    def extend(N, target):
        def at(j, t):
            if j < 0:
                return 0
            value = original(j, t)
            if N <= j <= t:
                value ^= (target(j) ^ original(j, j)) * choose(t, j)
            return value
        return at

    tail_cases = [(2, lambda t: 0), (2, lambda t: t % 2),
                  (4, lambda t: int(t < 6) if t < 6 else (1, 1, 0)[(t - 6) % 3])]
    preserved_checks = 0
    for N, target in tail_cases:
        modified = extend(N, target)
        for t in range(horizon + 1):
            for j in range(2 * horizon + 1):
                if j < N or j > t or t < N:
                    assert modified(j, t) == original(j, t)
                    preserved_checks += 1
                if j > 2 * t:
                    assert modified(j, t) == 0
            assert modified(0, t) == 1
            assert modified(2 * t, t) == 1
            if t:
                assert modified(2 * t - 1, t) == 1
            if t >= N:
                assert modified(t, t) == target(t)
        for t in range(horizon):
            for i in range(-horizon - 1, -1):
                at = lambda site, time: modified(time - site, time)
                assert at(i, t + 1) == gate(at(i - 1, t), at(i, t), at(i + 1, t))

    # The period of the inserted binomial term follows from bit dependence.
    for j in range(2, 9):
        period = 1 << j.bit_length()
        assert (1 << j) % period == 0
        for t in range(16):
            assert choose(t + period, j) == choose(t, j)

    # Check the actual recurrence with coefficients obtained by differences.
    A = {j: coefficients(original(j, t) for t in range(horizon + 1))
         for j in range(-2, 2 * horizon + 1)}
    recurrence_checks = 0
    for j in range(2 * horizon + 1):
        for k in range(horizon):
            rhs = A[j - 1][k] ^ A[j - 2][k]
            for r in range(k + 1):
                for s in range(k + 1):
                    if r | s == k:
                        rhs ^= A[j - 1][r] * A[j - 2][s]
            assert A[j][k + 1] == rhs
            recurrence_checks += 1

    modified = extend(2, lambda t: 0)
    modified_a3 = coefficients(modified(3, t) for t in range(horizon + 1))
    assert A[3][3] == 0 and modified_a3[3] == 1
    assert A[1][2] == A[2][2] == 0
    assert A[1][1] == A[2][1] == 1
    assert (1 | 1) != 2

    # The protected half-plane is i<=-2, not the seam i=-1.
    t, i = 3, -1
    at = lambda site, time: modified(time - site, time)
    assert at(i, t + 1) != gate(at(i - 1, t), at(i, t), at(i + 1, t))
    # N>=2 protects the first-birth value at j=1,t=1.
    early = extend(1, lambda t: 0)
    assert early(1, 1) != original(1, 1)

    sources = [
        'experiments/rule30/quarter-wave-global-energy/RESULTS.md',
        'experiments/rule30/one-way-rise-wave/RESULTS-POLAR-TRANSFER.md',
        'experiments/rule30/additive-width-growth/CONTROL-210.md',
    ]
    result = {
        'status': 'pass',
        'binomial_product_controls': 512,
        'independent_physical_vs_right_frame_steps': horizon,
        'prescribed_tail_cases': len(tail_cases),
        'protected_cell_checks': preserved_checks,
        'binomial_period_controls': 7 * 16,
        'actual_newton_recurrence_controls': recurrence_checks,
        'first_altered_coefficient': {'j': 3, 'k': 3, 'actual': 0, 'modified': 1},
        'negative_controls': ['equations_do_not_extend_to_site_minus_one',
                              'N_one_can_change_first_birth'],
        'scope': 'Finite controls of a written all-index counterconstruction; modified array is not a Rule30 orbit.',
        'report_sha256': digest(HERE / 'RESULTS.md'),
        'verifier_sha256': digest(Path(__file__)),
        'source_hashes': {s: digest(ROOT / s) for s in sources},
    }
    (HERE / 'verification.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
