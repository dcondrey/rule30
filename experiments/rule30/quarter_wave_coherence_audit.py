#!/usr/bin/env python3
"""Exact independent checks for RESULTS-quarter-wave-coherence-barrier.md.

No floating-point arithmetic, fitted spectra, or stochastic assumptions.
The all-length statements follow from the proofs in the report.
"""

import itertools
import json


def add(a, b):
    return a[0] + b[0], a[1] + b[1]


def sub(a, b):
    return a[0] - b[0], a[1] - b[1]


def scale(k, a):
    return k * a[0], k * a[1]


def norm(a):
    return a[0] * a[0] + a[1] * a[1]


PHASE = ((1, 0), (0, 1), (-1, 0), (0, -1))


def amplitudes(row, length):
    """Globally phased A_(L,j), using positive j=1,...,t."""
    return [
        tuple(sum(row[q] * PHASE[(q + 1) % 4][c]
                  for q in range(j, min(len(row), j + length)))
              for c in (0, 1))
        for j in range(len(row))
    ]


def addpoly(a, b, sign=1):
    out = a.copy()
    for exponent, coefficient in b.items():
        out[exponent] = out.get(exponent, 0) + sign * coefficient
        if out[exponent] == 0:
            del out[exponent]
    return out


def polynomial_checks():
    """p_n(2+z+z^-1)=sum_{-n}^n z^r, by exact recurrence."""
    previous = {0: 1}
    current = {-1: 1, 0: 1, 1: 1}
    for n in range(1, 33):
        assert current == {j: 1 for j in range(-n, n + 1)}
        shifted = addpoly({j + 1: c for j, c in current.items()},
                          {j - 1: c for j, c in current.items()})
        previous, current = current, addpoly(shifted, previous, -1)
    return 32


def variance_checks():
    cases = 0
    persistence_cases = 0
    for width in range(1, 9):
        for row in itertools.product((0, 1), repeat=width):
            if not any(row):
                continue
            for length in range(1, width + 3):
                a = amplitudes(row, length)
                energy = sum(map(norm, a))
                q = sum(map(norm, a[:length]))
                contrast = sum(norm(sub(a[j], a[j + length]
                                       if j + length < width else (0, 0)))
                               for j in range(width))
                doubled = amplitudes(row, 2 * length)
                assert sum(map(norm, doubled)) == 4 * energy - 2 * q - contrast
                assert 0 < 2 * q + contrast < 4 * energy
                if length >= width:
                    assert sum(map(norm, doubled)) == energy
                cases += 1
                for multiplier in range(1, 6):
                    extended = amplitudes(row, multiplier * length)
                    for j in range(width):
                        expected = (0, 0)
                        for k in range(multiplier):
                            if j + k * length < width:
                                expected = add(expected, a[j + k * length])
                        assert extended[j] == expected
                    error = sum(norm(sub(extended[j], scale(multiplier, a[j])))
                                for j in range(width))
                    coefficient = multiplier * (multiplier - 1) // 2
                    assert error <= coefficient * coefficient * contrast
                    persistence_cases += 1
    return cases, persistence_cases


def hamming_checks():
    cases = 0
    for length in (4, 8):
        for row in itertools.product((0, 1), repeat=length):
            counts = [sum(row[r::4]) for r in range(4)]
            a, b = counts[0] - counts[2], counts[1] - counts[3]
            formula = length // 2 - abs(a) - abs(b)
            actual = min(sum(bit != int((j - phase) % 4 < 2)
                             for j, bit in enumerate(row))
                         for phase in range(4))
            assert formula == actual
            deficit = length * length // 8 - a * a - b * b
            assert length * actual <= 4 * deficit
            cases += 1
    return cases


def rule30(row, cyclic=False):
    if cyclic:
        return tuple(row[(j - 1) % len(row)] ^
                     (row[j] | row[(j + 1) % len(row)])
                     for j in range(len(row)))
    return tuple((row[j - 1] if j else 0) ^
                 (row[j] | (row[j + 1] if j + 1 < len(row) else 0))
                 for j in range(len(row)))


def history_checks():
    row = (1, 1, 0, 0)
    expected = ('1011', '0010', '0111', '0100',
                '1110', '1000', '1101', '0001')
    cycle = []
    for word in expected:
        row = rule30(row, cyclic=True)
        assert row == tuple(map(int, word))
        cycle.append(row)
    assert rule30(row, cyclic=True) == cycle[0]
    assert all(sum(row[j] for row in cycle) == 4 for j in range(4))
    width = 64
    cases = 0
    for phase in range(4):
        template = tuple(int((j - phase) % 4 < 2) for j in range(width))
        mismatch_sets = [()] + [(j,) for j in range(width)]
        mismatch_sets += [(j, width - 1 - j) for j in range(width // 2)]
        for mismatches in mismatch_sets:
            row = tuple(bit ^ int(j in mismatches)
                        for j, bit in enumerate(template))
            histories = [[] for _ in range(width)]
            for _ in range(8):
                row = rule30(row)
                for j, bit in enumerate(row):
                    histories[j].append(bit)
            for j in range(8, width - 8):
                if all(abs(j - error) > 8 for error in mismatches):
                    assert sum(histories[j]) == 4
            discrepancy = sum(1 - 2 * bit for j in range(8, width - 8)
                              for bit in histories[j])
            assert abs(discrepancy) <= 136 * len(mismatches)
            cases += 1
    return cases


if __name__ == '__main__':
    chain_polynomials = polynomial_checks()
    finite_row_cases, persistence_cases = variance_checks()
    hamming_windows = hamming_checks()
    perturbed_history_cases = history_checks()
    print(json.dumps(dict(
        status='passed', chain_polynomials=chain_polynomials,
        finite_row_cases=finite_row_cases,
        persistence_cases=persistence_cases, hamming_windows=hamming_windows,
        perturbed_history_cases=perturbed_history_cases), indent=2))
