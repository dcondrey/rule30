"""Check the exact Thue-Morse response of Rule 30's mandatory left defects.

All-length proofs: docs/rule30/RESULTS-duhamel-left-edge-thue-morse.md.
Uses no third-party dependencies; prints a finite verification report.
"""

from __future__ import annotations

import json


def linear(row: int, mask: int) -> int:
    return ((row << 1) ^ row ^ (row >> 1)) & mask


def scalar_rows(rule: int, horizon: int) -> list[set[int]]:
    """Independent truth-table evolution from the lone seed."""
    rows = [{0}]
    for t in range(horizon):
        old = rows[-1]
        new = set()
        for i in range(-t - 1, t + 2):
            neighborhood = 4 * (i - 1 in old) + 2 * (i in old) + (i + 1 in old)
            if (rule >> neighborhood) & 1:
                new.add(i)
        rows.append(new)
    return rows


def walsh(values: list[int]) -> list[int]:
    result = values.copy()
    stride = 1
    while stride < len(result):
        for start in range(0, len(result), 2 * stride):
            for j in range(start, start + stride):
                a, b = result[j], result[j + stride]
                result[j], result[j + stride] = a + b, a - b
        stride *= 2
    return result


def main() -> None:
    horizon = 8192
    convolution_horizon = 512
    scalar_horizon = 128
    offset = horizon + 2
    mask = (1 << (2 * offset + 1)) - 1
    seed = 1 << offset
    x = g = seed
    edge_response = residual_response = 0
    scalar = {rule: scalar_rows(rule, scalar_horizon) for rule in (30, 150)}
    kernels = []
    defects = []
    centers = []
    residual_ones = 0
    pair_disagreements = 0
    residual_bits = []
    all_center_bits = []
    for t in range(horizon + 1):
        c = (x >> offset) & 1
        edge = (edge_response >> offset) & 1
        residual = (residual_response >> offset) & 1
        assert ((g >> offset) & 1) == 1
        assert x == (g ^ edge_response ^ residual_response)
        h = (g >> (offset + 1)).bit_count() & 1
        tm = t.bit_count() & 1
        assert h == tm
        if t:
            assert ((x >> (offset - t)) & 3) == 3
            assert edge == (1 ^ tm)
            assert c == (tm ^ residual)
            residual_ones += residual
        residual_bits.append(residual)
        all_center_bits.append(c)
        if t >= 3 and t % 2:
            pair_disagreements += residual_bits[t - 1] != residual
        if t <= scalar_horizon:
            for rule, packed in ((30, x), (150, g)):
                expected = sum(1 << (offset + i) for i in scalar[rule][t])
                assert packed == expected
        defect = x & (x >> 1)
        edge_source = (1 << (offset - t)) if t else 0
        assert defect & edge_source == edge_source
        if t <= convolution_horizon:
            kernels.append(g)
            defects.append(defect)
            centers.append(c)
        x = ((x << 1) ^ (x | (x >> 1))) & mask
        g = linear(g, mask)
        edge_response = linear(edge_response, mask) ^ edge_source
        residual_response = linear(residual_response, mask) ^ (defect ^ edge_source)

    # Independent explicit sums over all injection times and source positions.
    # Kernel symmetry turns each spatial dot product into a bit intersection.
    for t in range(1, convolution_horizon + 1):
        projected = edge_sum = residual_sum = 0
        for s in range(t):
            kernel = kernels[t - 1 - s]
            edge_source = (1 << (offset - s)) if s else 0
            projected ^= (kernel & defects[s]).bit_count() & 1
            edge_sum ^= (kernel & edge_source).bit_count() & 1
            residual_sum ^= (kernel & (defects[s] ^ edge_source)).bit_count() & 1
        assert centers[t] == (1 ^ projected)
        assert edge_sum == (1 ^ (t.bit_count() & 1))
        assert centers[t] == ((t.bit_count() & 1) ^ residual_sum)

    kernel_three = kernels[3]
    support_three = [i for i in range(-3, 4) if (kernel_three >> (offset + i)) & 1]
    assert support_three == [-3, -2, 0, 2, 3]
    assert len(support_three) != 3 ** (3).bit_count()

    walsh_coefficients = 0
    for k in range(1, 13):
        size = 1 << k
        center_spectrum = walsh([1 - 2 * bit for bit in all_center_bits[size:2 * size]])
        residual_spectrum = walsh([1 - 2 * bit for bit in residual_bits[size:2 * size]])
        assert all(
            residual_spectrum[u] == -center_spectrum[u ^ (size - 1)]
            for u in range(size)
        )
        walsh_coefficients += size

    periodic_correlation = 0
    for t in range(horizon + 1):
        theta = t.bit_count() & 1
        periodic_residual = t & 1
        assert theta ^ periodic_residual == ((t // 2).bit_count() & 1)
        periodic_correlation += 1 - 2 * (theta ^ periodic_residual)
        assert abs(periodic_correlation) <= 2

    # A hypothetical sequence with exactly the observed residual one-count
    # can still give a very biased center. This is not Rule 30 simulation.
    comparison = [t.bit_count() & 1 for t in range(1, horizon + 1)]
    changes = residual_ones - sum(comparison)
    assert changes == 50
    remaining = changes
    for i, bit in enumerate(comparison):
        if remaining and bit == 0:
            comparison[i] = 1
            remaining -= 1
    assert remaining == 0
    assert sum(comparison) == residual_ones
    hypothetical_center_ones = sum(
        bit ^ (t.bit_count() & 1) for t, bit in enumerate(comparison, 1)
    )
    assert hypothetical_center_ones == changes
    print(json.dumps({
        "status": "PASS",
        "scope": "Exact finite checks; all-length proofs in accompanying report; no prize solution",
        "edge_and_half_kernel_horizon": horizon,
        "full_row_decomposition_horizon": horizon,
        "explicit_duhamel_sum_horizon": convolution_horizon,
        "independent_truth_table_horizon": scalar_horizon,
        "residual_ones_times_1_through_horizon": residual_ones,
        "residual_pair_disagreements_pairs_n_1_through_4095": pair_disagreements,
        "rule150_time3_support": support_three,
        "walsh_permutation_coefficients_checked": walsh_coefficients,
        "periodic_residual_discrepancy_bound": 2,
        "matching_marginal_hypothetical_center_ones": hypothetical_center_ones,
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
