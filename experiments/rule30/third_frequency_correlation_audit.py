"""Exact finite checks for the phase-sensitive third-frequency criterion.

Exhausts finite sign words through length ten and four translation scales.
No Rule 30 data scan is performed. Pairs represent a+b*omega exactly,
where omega=exp(-2*pi*i/3) and omega**2=-1-omega.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path


OMEGA_POWERS = ((1, 0), (0, 1), (-1, -1))


def norm_squared(z):
    a, b = z
    return a * a - a * b + b * b


def correlation(word, lag):
    assert lag >= 0
    return sum(word[t] * word[t + lag] for t in range(max(0, len(word) - lag)))


def twice_filtered_correlation(word, lag):
    assert lag >= 3
    return (6 * correlation(word, lag)
            - 2 * correlation(word, lag - 1)
            - 2 * correlation(word, lag + 1)
            - correlation(word, lag - 2)
            - correlation(word, lag + 2))


def fourier_pair(word):
    residues = [0, 0, 0]
    for t, sign in enumerate(word):
        residues[t % 3] += sign
    return residues[0] - residues[2], residues[1] - residues[2]


def cyclic_correlation(word, lag):
    return sum(sign * word[(t + lag) % len(word)] for t, sign in enumerate(word))


def twice_cyclic_filtered_correlation(word, lag):
    return (6 * cyclic_correlation(word, lag)
            - 2 * cyclic_correlation(word, lag - 1)
            - 2 * cyclic_correlation(word, lag + 1)
            - cyclic_correlation(word, lag - 2)
            - cyclic_correlation(word, lag + 2))


def check_word(word, m):
    n = len(word)
    centers = [4 ** j - 1 for j in range(m)]
    shifts = [center + phase for center in centers for phase in range(3)]
    radius = 4 ** (m - 1) + 1
    assert shifts[0] == 0 and shifts[-1] == radius
    z = [(sign * OMEGA_POWERS[t % 3][0], sign * OMEGA_POWERS[t % 3][1])
         for t, sign in enumerate(word)]
    total = fourier_pair(word)
    energy = 0
    translated_sum = [0, 0]
    for t in range(-radius, n):
        y = [0, 0]
        for shift in shifts:
            if 0 <= t + shift < n:
                y[0] += z[t + shift][0]
                y[1] += z[t + shift][1]
        energy += norm_squared(y)
        translated_sum[0] += y[0]
        translated_sum[1] += y[1]
    assert translated_sum == [3 * m * total[0], 3 * m * total[1]]

    diagonal = 3 * n - 2 * correlation(word, 1) - correlation(word, 2)
    assert 0 <= diagonal <= 4 * n
    bracket = m * diagonal
    for i in range(m):
        for j in range(i + 1, m):
            bracket += twice_filtered_correlation(word, centers[j] - centers[i])
    assert energy == bracket
    assert 9 * m * m * norm_squared(total) <= (n + radius) * bracket
    return diagonal


def main():
    words = identities = 0
    diagonal_maximizers = 0
    for n in range(1, 11):
        for word in itertools.product((-1, 1), repeat=n):
            words += 1
            diagonal = None
            for m in range(1, 5):
                diagonal = check_word(word, m)
                identities += 1
            diagonal_maximizers += diagonal == 4 * n

    controls = []
    for n in (96, 384):
        constant = (-1,) * n
        period_three = tuple((-1, 1, 1)[t % 3] for t in range(n))
        alternating = tuple((-1) ** t for t in range(n))
        rule90_center_signs = (-1,) + (1,) * (n - 1)
        for name, word, lag, expected_twice_k in (
            ("constant_minus_one", constant, 3, 0),
            ("period_three_minus_plus_plus", period_three, 3, 8 * (n - 3)),
            ("alternating", alternating, 12, 8 * (n - 12)),
            ("rule90_singleton_center", rule90_center_signs, 3, 0),
        ):
            assert twice_filtered_correlation(word, lag) == expected_twice_k
            check_word(word, 3)
            total = fourier_pair(word)
            expected_sum = {
                "constant_minus_one": (0, 0),
                "period_three_minus_plus_plus": (-2 * n // 3, 0),
                "alternating": (0, 0),
                "rule90_singleton_center": (-2, 0),
            }[name]
            assert total == expected_sum
            controls.append({
                "name": name, "N": n, "lag": lag,
                "ordinary_mean": sum(word) / n,
                "fourier_eisenstein_pair": list(total),
                "twice_filtered_correlation": expected_twice_k,
            })

    # A nonconstant periodic sequence passing the aggregate upper criterion.
    # Center bits (111000000)^infinity have equal counts in all three time
    # residues, despite density 1/3. Cyclic numerators establish the limits
    # of the corresponding finite-prefix correlations exactly.
    period_nine = (-1, -1, -1, 1, 1, 1, 1, 1, 1)
    assert fourier_pair(period_nine) == (0, 0)
    diagonal_nine = (3 * 9 - 2 * cyclic_correlation(period_nine, 1)
                     - cyclic_correlation(period_nine, 2))
    assert diagonal_nine == 16
    aggregate_controls = []
    for m in (3, 6, 9, 12):
        centers = [4 ** j - 1 for j in range(m)]
        residues = [(center + r) % 9 for center in centers for r in range(3)]
        assert [residues.count(r) for r in range(9)] == [m // 3] * 9
        twice_aggregate = sum(
            twice_cyclic_filtered_correlation(period_nine, centers[j] - centers[i])
            for i in range(m) for j in range(i + 1, m)
        )
        assert twice_aggregate == -m * diagonal_nine
        aggregate_controls.append({
            "m": m, "cyclic_diagonal_numerator": diagonal_nine,
            "twice_cyclic_aggregate_numerator": twice_aggregate,
            "normalizing_period": 9,
        })
    # Pointwise hypothesis still fails at the difference 4^3-4^0=63.
    assert twice_cyclic_filtered_correlation(period_nine, 63) == 32

    report = {
        "status": "PASS",
        "words_checked": words,
        "maximum_word_length": 10,
        "translation_scales_m": [1, 2, 3, 4],
        "exact_energy_identities_and_inequalities": identities,
        "diagonal_upper_bound_equality_words": diagonal_maximizers,
        "controls": controls,
        "aggregate_periodic_control": {
            "center_bit_period": "111000000", "center_one_density": "1/3",
            "fourier_sum_over_one_period": [0, 0],
            "anchor_residue_cycle_modulo_9": [0, 3, 6],
            "aggregate_checks": aggregate_controls,
            "pointwise_failing_lag": 63,
            "pointwise_filtered_correlation_limit": "16/9",
            "scope": "Aggregate hypothesis permits this periodic biased control; pointwise hypothesis does not.",
        },
        "translation_offsets": "4^j-1+r, 0<=j<m, r=0,1,2",
        "correlation_definition": "C_N(h)=sum_(0<=t<N-h) s_t*s_(t+h), zero if h>=N",
        "filtered_correlation_definition": "K_N(h)=3*C_N(h)-C_N(h-1)-C_N(h+1)-(C_N(h-2)+C_N(h+2))/2",
        "exact_inequality": "9*m^2*|S_N|^2 <= (N+4^(m-1)+1)*(m*(3*N-2*C_N(1)-C_N(2))+2*sum_(i<j)K_N(4^j-4^i))",
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "scope": "Finite proof controls; no actual-seed filtered-correlation bound or enlarged data scan.",
    }
    Path(__file__).with_name("third-frequency-correlation-audit.json").write_text(
        json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
