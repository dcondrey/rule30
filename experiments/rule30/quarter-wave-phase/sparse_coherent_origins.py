#!/usr/bin/env python3
"""Exact minimum initial mass for fully coherent positive odd sites.

The finite search exhausts all even-site output completions at times
n=1 mod 4. It is not a search over the lone-seed orbit and does not prove
an all-n mass growth bound. A separate closed-prefix certificate proves
the stated all-time result for origins of mass at most two.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import json
from pathlib import Path


def step(row: int) -> int:
    return row ^ ((row << 1) | (row << 2))


def invert_one(target: int, width: int) -> int:
    row = 0
    u = v = 0
    for j in range(width):
        bit = ((target >> j) & 1) ^ (u | v)
        row |= bit << j
        u, v = bit, u
    return row


def invert_word(target: int, width: int) -> int:
    for _ in range(width):
        target = invert_one(target, width)
    return target


def variable_mask(variable: int, assignments: int, universe: int) -> int:
    """Bit a is bit variable of assignment number a."""
    if assignments < 8:
        run = 1 << variable
        return (universe // ((1 << run) + 1)) << run
    if variable < 3:
        byte = (0xAA, 0xCC, 0xF0)[variable]
        return int.from_bytes(bytes([byte]) * (assignments // 8), "little")
    run_bytes = 1 << (variable - 3)
    pattern = bytes(run_bytes) + b"\xff" * run_bytes
    return int.from_bytes(pattern * (assignments // (16 * run_bytes)), "little")


def verify_physical_witness(initial: int, n: int) -> None:
    ones = {-j for j in range(initial.bit_length()) if (initial >> j) & 1}
    assert 0 in ones and max(ones) == 0
    for _ in range(n):
        ones = {
            i for i in range(min(ones) - 1, max(ones) + 2)
            if (i - 1 in ones) ^ ((i in ones) or (i + 1 in ones))
        }
    assert max(ones) == n
    for i in range(1, n + 1, 2):
        assert (i in ones) == (i % 4 == 1)


def scalar_minimum(n: int) -> tuple[int, int]:
    best, count = n + 1, 0
    for assignment in range(1 << (n // 2)):
        target = sum(1 << j for j in range(0, n, 4))
        for variable, j in enumerate(range(1, n, 2)):
            target |= ((assignment >> variable) & 1) << j
        mass = invert_word(target, n).bit_count()
        if mass < best:
            best, count = mass, 1
        elif mass == best:
            count += 1
    return best, count


def minimum_mass(n: int) -> dict:
    assert n > 0 and n % 4 == 1
    assignments = 1 << (n // 2)
    universe = (1 << assignments) - 1
    # One integer holds a fixed-depth bit simultaneously for every output
    # completion. XOR and OR therefore perform exact independent inversions.
    columns = [
        (universe if j % 4 == 0 else 0) if j % 2 == 0
        else variable_mask(j // 2, assignments, universe)
        for j in range(n)
    ]
    for _ in range(n):
        u = v = 0
        previous = columns
        columns = []
        for bit in previous:
            value = bit ^ (u | v)
            columns.append(value)
            u, v = value, u

    # Bit-sliced exact binary addition counts initial ones separately for
    # every assignment, without visiting those assignments individually.
    counts: list[int] = []
    for column in columns:
        carry, j = column, 0
        while carry:
            if j == len(counts):
                counts.append(carry)
                break
            counts[j], carry = counts[j] ^ carry, counts[j] & carry
            j += 1
    for mass in range(n + 1):
        matches = universe
        for j, count_bit in enumerate(counts):
            matches &= count_bit if (mass >> j) & 1 else ~count_bit
        if matches:
            break
    else:
        raise AssertionError("No preimage found for a nonempty completion set")
    assignment = (matches & -matches).bit_length() - 1
    initial = sum(((column >> assignment) & 1) << j for j, column in enumerate(columns))
    assert initial.bit_count() == mass
    assert initial & 1
    final = initial
    for _ in range(n):
        final = step(final)
    for j in range(0, n, 2):
        assert ((final >> j) & 1) == (j % 4 == 0)
    verify_physical_witness(initial, n)
    minimizers = matches.bit_count()
    if n <= 13:
        assert (mass, minimizers) == scalar_minimum(n)
    return {
        "n": n,
        "output_completions_exhausted": assignments,
        "minimum_initial_mass": mass,
        "number_of_minimizers": minimizers,
        "example_initial_word_left_to_right": format(initial, f"0{n}b"),
        "example_initial_width": initial.bit_length(),
        "P_n": (n + 3) // 4,
        "P_squared_over_n_mass": str(Fraction(((n + 3) // 4) ** 2, n * mass)),
        "verified": True,
    }


def two_one_certificate() -> dict:
    width, period, initial = 16, 64, 5
    mask = (1 << width) - 1
    row = initial
    states, witnesses = [], []
    for t in range(period):
        states.append(row)
        if t % 4 == 1:
            mismatches = [
                j for j in range(0, width, 2)
                if ((row >> j) & 1) != (j % 4 == 0)
            ]
            assert mismatches
            witnesses.append({"time_mod_64": t, "mismatching_depth": mismatches[0]})
        row = step(row) & mask
    assert row == initial
    assert states[13] & (1 << 6) != 0  # target at depth six is zero
    allowed = []
    for n in (1, 5, 9, 13):
        row = initial
        for _ in range(n):
            row = step(row)
        coherent = all(((row >> j) & 1) == (j % 4 == 0) for j in range(0, n, 2))
        if coherent:
            allowed.append(n)
    assert allowed == [1, 5, 9]
    return {
        "scope": "All times n=1 mod4; initial support <=0, rightmost bit1, mass<=2.",
        "initial_101_integer": initial,
        "closed_prefix_width": width,
        "closed_prefix_period": period,
        "period_states": states,
        "phase_rejection_witnesses": witnesses,
        "only_possible_coherent_times": allowed,
        "verified": True,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-n", type=int, default=53)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    records = []
    for n in range(1, args.max_n + 1, 4):
        record = minimum_mass(n)
        records.append(record)
        print(json.dumps(record, sort_keys=True), flush=True)
    certificate = two_one_certificate()
    print(json.dumps({k: v for k, v in certificate.items() if k != "period_states"}, sort_keys=True))
    if args.output:
        args.output.write_text(json.dumps({
            "rule": 30,
            "search_scope": "Finite n only; no all-n mass growth or seed density claim.",
            "records": records,
            "all_time_mass_at_most_two_certificate": certificate,
        }, indent=2) + "\n")


if __name__ == "__main__":
    main()
