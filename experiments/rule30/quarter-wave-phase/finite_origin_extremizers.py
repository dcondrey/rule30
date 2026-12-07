#!/usr/bin/env python3
"""Construct exact finite-origin quarter-wave extremizers at arbitrary depth.

These initial rows are NOT the lone seed. Their support is in [1-n, 0],
their rightmost bit is one, and their entire initial positive half is zero.
At time n=1 mod 4 they attain P_n=(n+3)/4, after P_(n-1)=0.
No claim about a fixed initial row at infinitely many times is made.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import json
from pathlib import Path


def right_frame_step(row: int) -> int:
    """Bit j is the cell j places left of the moving right edge."""
    return row ^ ((row << 1) | (row << 2))


def inverse_prefix(target: int, width: int) -> int:
    """Unique preimage prefix, solved in increasing depth j."""
    row = 0
    previous = penultimate = 0
    for j in range(width):
        value = ((target >> j) & 1) ^ (previous | penultimate)
        row |= value << j
        previous, penultimate = value, previous
    assert right_frame_step(row) & ((1 << width) - 1) == target
    return row


def construct(n: int, pattern: tuple[int, ...] = (1, 0, 0, 0)) -> int:
    assert n > 0 and n % 4 == 1
    row = sum(pattern[j % len(pattern)] << j for j in range(n))
    for _ in range(n):
        row = inverse_prefix(row, n)
    return row


def potential(row: int, time: int) -> int:
    return sum(
        ((row >> j) & 1)
        * (1 if (time - j) % 4 == 1 else -1 if (time - j) % 4 == 3 else 0)
        for j in range(time)
    )


def cosine_potential(row: int, time: int) -> int:
    return sum(
        ((row >> j) & 1)
        * (1 if (time - j) % 4 == 0 else -1 if (time - j) % 4 == 2 else 0)
        for j in range(time)
    )


def scalar_step(ones: set[int]) -> set[int]:
    result = set()
    for i in range(min(ones) - 1, max(ones) + 2):
        if (i - 1 in ones) ^ ((i in ones) or (i + 1 in ones)):
            result.add(i)
    return result


def audit(n: int) -> dict:
    initial = construct(n)
    assert initial & 1
    assert initial.bit_length() <= n
    row = initial
    scalar = {-j for j in range(n) if (initial >> j) & 1}
    for t in range(n + 1):
        assert scalar == {t - j for j in range(row.bit_length()) if (row >> j) & 1}
        if t == n - 1:
            before = potential(row, t)
            assert before == 0
        if t == n:
            final = potential(row, t)
            assert final == (n + 3) // 4
            assert all((i in scalar) == (i % 4 == 1) for i in range(1, n + 1))
            break
        row = right_frame_step(row)
        scalar = scalar_step(scalar)
    k = (n - 1).bit_length() - 1
    lower_weight = None
    if n >= 5 and n - 1 == 1 << k:
        expected = sum(1 << j for j in range(k + 1) if j == 0 or j % 4)
        assert initial & ((1 << (k + 1)) - 1) == expected
        lower_weight = k + 1 - k // 4
        assert initial.bit_count() >= lower_weight
        assert initial.bit_length() >= k
    mass = initial.bit_count()
    return {
        "n": n,
        "initial_word_left_to_right": format(initial, f"0{n}b"),
        "initial_width": initial.bit_length(),
        "initial_mass": mass,
        "P_previous": before,
        "P_final": final,
        "energy_injection": final * final,
        "energy_injection_over_initial_mass": str(Fraction(final * final, mass)),
        "global_energy_over_time_and_initial_mass": str(Fraction(final * final, n * mass)),
        "power_family_proved_weight_lower_bound": lower_weight,
        "verified": True,
    }


def audit_vector(n: int) -> dict:
    assert n % 8 == 1
    m = (n - 1) // 8
    target = sum((j % 4 in (0, 1)) << j for j in range(n))
    expected_predecessor = sum((j % 8 in (0, 2, 3)) << j for j in range(n))
    assert inverse_prefix(target, n) == expected_predecessor
    initial = construct(n, (1, 1, 0, 0))
    assert initial & 1 and initial.bit_length() <= n
    row = initial
    scalar = {-j for j in range(n) if (initial >> j) & 1}
    for t in range(n + 1):
        assert scalar == {t - j for j in range(row.bit_length()) if (row >> j) & 1}
        if t == n - 1:
            before = (potential(row, t), cosine_potential(row, t))
            assert before == (m, 0)
        if t == n:
            final = (potential(row, t), cosine_potential(row, t))
            assert final == (2 * m + 1, 2 * m)
            break
        row = right_frame_step(row)
        scalar = scalar_step(scalar)
    injection = sum(v * v for v in final) - sum(v * v for v in before)
    assert injection == 7 * m * m + 4 * m + 1
    return {
        "family": "two_quadrature_extremizer",
        "n": n,
        "initial_word_left_to_right": format(initial, f"0{n}b"),
        "initial_width": initial.bit_length(),
        "initial_mass": initial.bit_count(),
        "P_C_previous": list(before),
        "P_C_final": list(final),
        "vector_energy_injection": injection,
        "injection_over_initial_mass": str(Fraction(injection, initial.bit_count())),
        "verified": True,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-power", type=int, default=8)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    sizes = sorted({1, 5, 9, 13, 17, 21} | {2**k + 1 for k in range(2, args.max_power + 1)})
    records = []
    for n in sizes:
        record = audit(n)
        records.append(record)
        print(json.dumps(record, sort_keys=True))
    vector_records = []
    for n in sorted({1, 9, 17} | {2**k + 1 for k in range(3, args.max_power + 1)}):
        record = audit_vector(n)
        vector_records.append(record)
        print(json.dumps(record, sort_keys=True))
    if args.output is not None:
        args.output.write_text(json.dumps({
            "rule": 30,
            "scope": "Other finite initial rows; no lone-seed or P2 counterexample.",
            "records": records,
            "vector_records": vector_records,
        }, indent=2) + "\n")


if __name__ == "__main__":
    main()
