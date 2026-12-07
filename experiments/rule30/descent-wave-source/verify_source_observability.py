#!/usr/bin/env python3
"""Check the new two-time source decoder, without rerunning wave controls."""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path


def gate(a: int, b: int, c: int) -> int:
    return (30 >> (4 * a + 2 * b + c)) & 1


def step(row: set[int]) -> set[int]:
    if not row:
        return set()
    return {
        i
        for i in range(min(row) - 1, max(row) + 2)
        if gate(int(i - 1 in row), int(i in row), int(i + 1 in row))
    }


def source(row: set[int]) -> set[int]:
    return {i for i in row if i + 1 not in row}


def decode(first: set[int], second: set[int]) -> set[int]:
    marks = first | second
    if not marks:
        return set()
    out: set[int] = set()
    carry = 0
    for i in range(min(marks) - 1, max(marks) + 3):
        carry = int(i - 1 not in first) & (
            carry | int(i in first) | int(i in second)
        )
        if carry:
            out.add(i)
    if carry:
        raise ValueError("source pair does not terminate with a zero tail")
    return out


def decode_next(first: set[int], second: set[int], third: set[int], i: int) -> int:
    """Decode (F x)_i using sources A,B,C on [i-3,i+1]."""
    resets = any(j in first for j in (i - 3, i - 2, i - 1)) or any(
        j in second for j in (i - 2, i - 1)
    )
    if resets:
        carry = 0
        parents = []
        for j in range(i - 2, i + 2):
            carry = int(j - 1 not in first) & (
                carry | int(j in first) | int(j in second)
            )
            if j >= i - 1:
                parents.append(carry)
        return gate(*parents)
    carry = 0  # The true next row is zero at i-2 in this branch.
    for j in (i - 1, i):
        carry = int(j - 1 not in second) & (
            carry | int(j in second) | int(j in third)
        )
    return carry


def advance_source(first: set[int], second: set[int], third: set[int], i: int) -> int:
    """Compute a(F^3 x)_i by local decoding of F x, then two gates."""
    next_row = {j: decode_next(first, second, third, j) for j in range(i - 2, i + 4)}
    row_two = {j: gate(next_row[j - 1], next_row[j], next_row[j + 1])
               for j in range(i - 1, i + 3)}
    row_three = {j: gate(row_two[j - 1], row_two[j], row_two[j + 1])
                 for j in (i, i + 1)}
    return row_three[i] * (1 - row_three[i + 1])


def verify() -> dict:
    changed_decoder_failures = 0
    rows = []
    for a, b, c, d in itertools.product((0, 1), repeat=4):
        prior = a * (1 - b)
        current = b * (1 - c)
        future = gate(a, b, c) * (1 - gate(b, c, d))
        recovered = (1 - prior) * (a | current | future)
        assert recovered == b, (a, b, c, d)
        changed_decoder_failures += ((1 - prior) * (a | current)) != b
        rows.append([a, b, c, d, prior, current, future, recovered])
    assert changed_decoder_failures > 0

    # Same current source, different next sources: no one-layer evolution.
    single = {0}
    double = {-1, 0}
    assert source(single) == source(double) == {0}
    assert source(step(single)) == {1}
    assert source(step(double)) == {-1, 1}
    for row in (set(), single, double):
        assert decode(source(row), source(step(row))) == row

    # One representative of the symbolic long-solid-run family. This
    # checks indexing, not the all-radius conclusion proved in RESULTS.
    radius = 3
    solid = set(range(-radius - 2, radius + 3))
    observed_window = set(range(-radius, radius + 1))
    assert not source(solid) & observed_window
    assert not source(step(solid)) & observed_window
    assert 0 in solid
    assert decode(source(solid), source(step(solid))) == solid

    local_next_checks = 0
    next_branches = {"reset": 0, "no_reset": 0}
    for word in itertools.product((0, 1), repeat=10):
        initial = {i for i, value in zip(range(-5, 5), word) if value}
        row_one = step(initial)
        row_two = step(row_one)
        first, second, third = source(initial), source(row_one), source(row_two)
        # Only the stated source window is supplied to the decoder.
        window = set(range(-3, 2))
        assert decode_next(first & window, second & window, third & window, 0) == int(0 in row_one)
        resets = any(j in first for j in (-3, -2, -1)) or any(j in second for j in (-2, -1))
        next_branches["reset" if resets else "no_reset"] += 1
        local_next_checks += 1

    # A finite index check for the all-radius two-layer obstruction.
    radius = 3
    length = radius + 4
    interval = set(range(-length, 1))
    window = set(range(-1 - radius, -1 + radius + 1))
    assert source(single) & window == source(interval) & window
    assert source(step(single)) & window == source(step(interval)) & window
    assert -1 in source(step(step(single)))
    assert -1 not in source(step(step(interval)))

    # These are compositional checks, not an exhaustive third-source cone
    # census: the all-input claim follows by composing the local identity.
    closure_examples = [set(), single, double, solid, interval]
    for initial in closure_examples:
        row_one = step(initial)
        row_two = step(row_one)
        target = source(step(row_two))
        first, second, third = source(initial), source(row_one), source(row_two)
        for i in range(-12, 13):
            source_window = set(range(i - 5, i + 5))
            assert advance_source(first & source_window, second & source_window,
                                  third & source_window, i) == int(i in target)

    return {
        "local_assignments": len(rows),
        "local_truth_rows": rows,
        "decoder_without_next_source_failures": changed_decoder_failures,
        "one_layer_collision": {
            "inputs": [sorted(single), sorted(double)],
            "common_source": [0],
            "next_sources": [[1], [-1, 1]],
        },
        "finite_scan_examples": 4,
        "local_inverse_family_index_check_radius": radius,
        "next_row_decoder_complete_cones": local_next_checks,
        "next_row_decoder_branches": next_branches,
        "two_layer_no_local_closure_index_check_radius": radius,
        "three_layer_composition_checks": len(closure_examples) * 25,
        "proof_scope": "All-width conclusions use the accompanying symbolic proof.",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = verify()
    result["checker_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "local_truth_rows"}))


if __name__ == "__main__":
    main()
