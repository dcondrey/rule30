"""Exact certificates and LP checks for Rule 30 defect frequencies.

The stationary bound is proved algebraically in the accompanying report;
floating-point LPs only cross-check its sharpness at finite block sizes.
Run with uv run python experiments/rule30/defect_frequency_polytope.py.
"""

from __future__ import annotations

import json
from fractions import Fraction
from itertools import product

import numpy as np
from scipy.optimize import linprog


def f(p: int, q: int, r: int) -> int:
    return p ^ (q | r)


def preimages(length: int) -> list[str]:
    return ["".join(map(str, w)) for w in product((0, 1), repeat=length + 2)
            if all(f(*w[i:i + 3]) for i in range(length))]


def ring_step(word: tuple[int, ...]) -> tuple[int, ...]:
    n = len(word)
    return tuple(f(word[(i - 1) % n], word[i], word[(i + 1) % n]) for i in range(n))


def lp_constraints(k: int) -> tuple[np.ndarray, np.ndarray]:
    rows = [np.ones(1 << k, dtype=np.int64)]
    # Shift consistency of all (k-1)-block marginals.
    shift = np.zeros((1 << (k - 1), 1 << k), dtype=np.int64)
    for w in range(1 << k):
        shift[w >> 1, w] += 1
        shift[w & ((1 << (k - 1)) - 1), w] -= 1
    rows.extend(shift)
    # Exact time stationarity through the largest available output length.
    for length in range(1, k - 1):
        evolution = np.zeros((1 << length, 1 << k), dtype=np.int64)
        for w in range(1 << k):
            bits = tuple((w >> (k - 1 - i)) & 1 for i in range(k))
            out = 0
            for i in range(length):
                out = 2 * out + f(*bits[i:i + 3])
            evolution[w >> (k - length), w] += 1
            evolution[out, w] -= 1
        rows.extend(evolution)
    matrix = np.asarray(rows)
    rhs = np.zeros(len(matrix), dtype=np.int64)
    rhs[0] = 1
    return matrix, rhs


def stationary_checks() -> list[dict]:
    orbit = tuple(map(int, "00111"))
    trajectory = []
    current = orbit
    for _ in range(5):
        trajectory.append("".join(map(str, current)))
        current = ring_step(current)
    assert current == orbit
    assert trajectory == ["00111", "11100", "10011", "01110", "11001"]
    result = []
    for k in range(3, 11):
        matrix, rhs = lp_constraints(k)
        # Integer cylinder counts of the actual invariant five-shift measure.
        witness = np.zeros(1 << k, dtype=np.int64)
        for phase in range(5):
            w = 0
            for i in range(k):
                w = 2 * w + orbit[(phase + i) % 5]
            witness[w] += 1
        assert np.array_equal(matrix @ witness, 5 * rhs)
        values = {}
        for block, numerator in (("1", 3), ("11", 2)):
            objective = np.array([int(w >> (k - len(block)) == int(block, 2))
                                  for w in range(1 << k)], dtype=np.int64)
            assert int(objective @ witness) == numerator
            lp = linprog(-objective, A_eq=matrix, b_eq=rhs,
                         bounds=(0, None), method="highs")
            assert lp.success, lp.message
            assert abs(-lp.fun - numerator / 5) < 1e-10
            values[block] = str(Fraction(numerator, 5))
        result.append({"k": k, "maxima": values, "exact_witness_denominator": 5})
    return result


def finite_row_counts(row: int) -> tuple[int, int, int]:
    defect = (row & (row >> 1)).bit_count()
    isolated_zero = (row & ~(row >> 1) & (row >> 2)).bit_count()
    occupied_triples = (row | (row << 1) | (row << 2)).bit_count()
    return defect, isolated_zero, occupied_triples


def row_checks() -> dict:
    count = 0
    for width in range(1, 15):
        for row in range(1 << width):
            next_row = (row << 2) ^ ((row << 1) | row)
            d, h, u = finite_row_counts(row)
            assert 5 * d + 4 * h == 2 * u - 3 * (next_row.bit_count() - row.bit_count())
            count += 1
    row = 1
    sum_d = sum_h = sum_u = 0
    for t in range(1024):
        d, h, u = finite_row_counts(row)
        assert u <= 2 * t + 3
        sum_d += d
        sum_h += h
        sum_u += u
        row = (row << 2) ^ ((row << 1) | row)
        T = t + 1
        assert 5 * sum_d + 4 * sum_h == 2 * sum_u - 3 * (row.bit_count() - 1)
        assert 5 * sum_d <= 2 * T * T + 4 * T - 6
    return {"finite_rows_checked": count, "seed_horizon": T,
            "seed_total_defects": sum_d,
            "seed_bound": str(Fraction(2 * T * T + 4 * T - 6, 5))}


def main() -> None:
    assert preimages(2) == ["0010", "0011", "0100", "1001"]
    assert preimages(3) == ["00100", "01001", "10010", "10011"]
    assert ring_step((0, 0, 1)) == (1, 1, 1)
    print(json.dumps({
        "status": "PASS",
        "scope": "Exact algebraic certificates plus finite LP cross-checks; no P2 proof",
        "preimages_11": preimages(2),
        "preimages_111": preimages(3),
        "stationary_lps": stationary_checks(),
        "finite_rows": row_checks(),
    }, indent=2))


if __name__ == "__main__":
    main()
