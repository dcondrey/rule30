#!/usr/bin/env python3
"""Exact arithmetic for the specified real encoding; no trajectory search."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction as Q
from pathlib import Path


def step(row: set[int], rule: int) -> set[int]:
    if not row:
        return set()
    return {
        i
        for i in range(min(row) - 1, max(row) + 2)
        if (rule >> (4 * (i - 1 in row) + 2 * (i in row) + (i + 1 in row))) & 1
    }


def encode(row: set[int]) -> tuple[Q, Q]:
    return (
        sum((Q(4) ** (-i - 1) for i in row if i >= 0), Q(0)),
        sum((Q(4) ** i for i in row if i < 0), Q(0)),
    )


def first(u: Q) -> int:
    return (4 * u).numerator // (4 * u).denominator


def shift(u: Q) -> Q:
    return 4 * u - first(u)


def prepend(b: int, u: Q) -> Q:
    return (b + u) / 4


def digit_op(u: Q, v: Q, op) -> Q:
    # Only finite base-four words enter this arithmetic checker.
    out, weight = Q(0), Q(1, 4)
    while u or v:
        a, b = first(u), first(v)
        assert a in (0, 1) and b in (0, 1)
        out += weight * op(a, b)
        u, v, weight = shift(u), shift(v), weight / 4
    return out


def real_step(u: Q, v: Q) -> tuple[Q, Q]:
    b_or = lambda a, b: a | b
    b_xor = lambda a, b: a ^ b
    return (
        digit_op(prepend(first(v), u), digit_op(u, shift(u), b_or), b_xor),
        digit_op(shift(v), digit_op(v, prepend(first(u), v), b_or), b_xor),
    )


def weight(row: set[int]) -> Q:
    # Laurent weights allow a defect at zero and then exact translation by N.
    return sum((Q(4) ** (-i) for i in row), Q(0))


def main() -> None:
    patterns = [
        (30, {0}, {-1, 0, 1}, Q(21, 4)),
        (30, {0, 1}, {-1, 0, 2}, Q(81, 20)),
        (90, {0}, {-1, 1}, Q(17, 4)),
        (90, {0, 2}, {-1, 3}, Q(257, 68)),
    ]
    witnesses = []
    for rule, source, expected, expected_ratio in patterns:
        result = step(source, rule)
        assert result == expected
        ratio = weight(result) / weight(source)
        assert ratio == expected_ratio
        witnesses.append(
            dict(rule=rule, source=sorted(source), result=sorted(result), slope=str(ratio))
        )
    assert Q(21, 4) != Q(81, 20)
    assert Q(17, 4) != Q(257, 68)

    # A boundary-crossing example checks both half-row formulas independently
    # against the numeric Wolfram rule. It is one new local check, not a sweep.
    mixed = {-3, -1, 0, 4}
    mixed_encoding = encode(mixed)
    encoded_result = real_step(*mixed_encoding)
    assert encoded_result == encode(step(mixed, 30))

    # On either leading-digit component the readout has a nonzero margin.
    readout = lambda u: max(Q(0), min(Q(1), 6 * u - Q(1, 2)))
    assert readout(Q(0)) == readout(Q(1, 12)) == 0
    assert readout(Q(1, 4)) == readout(Q(1, 3)) == 1
    assert encode({0}) == (Q(1, 4), Q(0))

    # These are the exact constants in the all-depth prefix estimate.
    first_difference_lower = Q(1, 4) - Q(1, 12)
    assert first_difference_lower == Q(1, 6)
    tail_upper = Q(1, 3)
    assert tail_upper / first_difference_lower == 2
    assert (4 * tail_upper) / first_difference_lower == 8

    path = Path(__file__)
    receipt = {
        "status": "verified_exact_arithmetic",
        "source": str(path.relative_to(Path.cwd())),
        "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "pattern_witnesses": witnesses,
        "mixed_input": sorted(mixed),
        "mixed_encoding": list(map(str, mixed_encoding)),
        "mixed_output_encoding": list(map(str, encoded_result)),
        "prefix_bound_constants": {"depth_zero": 2, "positive_depth": 8},
        "scope": "Four defect patterns, one boundary-crossing update, and rational constants. No infinite-series, differentiability, finite-window, or prize theorem is inferred from sampling.",
    }
    output = path.with_name("encoding_verification.json")
    output.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
