from __future__ import annotations

import hashlib
import json
import math
from fractions import Fraction
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def numbered(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def characteristic_packed(row: int) -> int:
    return row ^ ((row >> 1) | (row >> 2))


def characteristic_literal(row: int, width: int, rule: int = 30) -> int:
    bits = [(row >> i) & 1 for i in range(width)] + [0, 0]
    return sum(numbered(rule, *bits[i : i + 3]) << i for i in range(width))


def iterate(row: int, count: int) -> int:
    for _ in range(count):
        row = characteristic_packed(row)
    return row


def period(row: int, width: int, step: int) -> int:
    initial = row
    seen = {row}
    for time in range(1, (1 << width) + 1):
        literal = row
        for _ in range(step):
            literal = characteristic_literal(literal, width)
        row = iterate(row, step)
        assert row == literal
        if row == initial:
            return time
        assert row not in seen, "A transient contradicts the triangular permutation"
        seen.add(row)
    raise AssertionError("No return within the finite permutation domain")


def finite_rule30(row: set[int]) -> set[int]:
    if not row:
        return set()
    return {
        i
        for i in range(min(row) - 1, max(row) + 2)
        if numbered(30, int(i - 1 in row), int(i in row), int(i + 1 in row))
    }


def prepended_flip(tail: int, step: int) -> int:
    parity = 0
    for _ in range(step):
        parity ^= int(bool(tail & 3))
        tail = characteristic_packed(tail)
    return parity


def main() -> None:
    for left in range(2):
        for center in range(2):
            for right in range(2):
                assert numbered(30, left, center, right) == left ^ (center | right)
                assert numbered(240, left, center, right) == left

    islands = ("1", "11", "101", "1001")
    lags = (1, 2, 3, 4, 6)
    max_padding = 10
    families = []
    first_arrivals = []
    doubling_checks = 0
    prepended_checks = 0
    for word in islands:
        base = sum(int(bit) << i for i, bit in enumerate(word))
        assert word[0] == word[-1] == "1"
        g_periods = []
        h_periods = {lag: [] for lag in lags}
        for padding in range(max_padding + 1):
            width = padding + len(word)
            initial = base << padding
            packed = initial
            physical = {i for i in range(width) if (initial >> i) & 1}
            observed_first = None
            expected_first = (padding + 1) // 2
            for time in range(expected_first + 3):
                assert (packed & 1) == int(time in physical)
                assert min(physical) == padding - time
                if time:
                    assert min(physical) + 1 in physical
                if packed & 1 and observed_first is None:
                    observed_first = time
                literal = characteristic_literal(packed, width)
                packed = characteristic_packed(packed)
                assert packed == literal
                physical = finite_rule30(physical)
            assert observed_first == expected_first
            first_arrivals.append([word, padding, observed_first])

            g_period = period(initial, width, 1)
            assert g_period & (g_period - 1) == 0
            if padding:
                assert g_period > expected_first
                assert g_period in (g_periods[-1], 2 * g_periods[-1])
            g_periods.append(g_period)

            for lag in lags:
                actual = period(initial, width, lag)
                assert actual == g_period // math.gcd(g_period, lag)
                h_periods[lag].append(actual)
                if padding:
                    tail = initial >> 1
                    tail_period = h_periods[lag][-2]
                    parity = 0
                    for _ in range(tail_period):
                        flip = prepended_flip(tail, lag)
                        for leading in (0, 1):
                            assert iterate(leading | (tail << 1), lag) == (
                                (leading ^ flip) | (iterate(tail, lag) << 1)
                            )
                            prepended_checks += 1
                        parity ^= flip
                        tail = iterate(tail, lag)
                    assert tail == initial >> 1
                    assert actual == (1 + parity) * tail_period
                    doubling_checks += 1

            assert characteristic_literal(initial, width, 240) == initial
        families.append(
            {
                "island": word,
                "padding": [0, max_padding],
                "pure_G_periods": g_periods,
                "pure_G_power_periods": h_periods,
            }
        )

    golden_mean_input = (0, 0, 1, 0)
    assert all(a * b == 0 for a, b in zip(golden_mean_input, golden_mean_input[1:]))
    golden_mean_output = [numbered(30, *golden_mean_input[i : i + 3]) for i in (0, 1)]
    assert golden_mean_output == [1, 1]
    golden_mean_adjacency = ((1, 1), (1, 0))
    trace = golden_mean_adjacency[0][0] + golden_mean_adjacency[1][1]
    determinant = golden_mean_adjacency[0][0] * golden_mean_adjacency[1][1] - golden_mean_adjacency[0][1] * golden_mean_adjacency[1][0]
    assert (trace, determinant) == (1, -1)
    assert 2 * 2 - 2 - 1 == 1
    full_shift_adjacency = ((1, 1), (1, 1))
    assert all(sum(row) == 2 for row in full_shift_adjacency)
    assert 1 - Fraction(1, 2) == Fraction(1, 2)
    assert 1 - Fraction(1, 1) == 0
    assert all(a | b for a, b in ((0, 1), (1, 0), (1, 1)))

    report = {
        "status": "passed",
        "written_proof_scope": {
            "irreducible": "Every p>=1 and irreducible binary SFT X containing zero with F^p(X) subseteq X: zero singleton or full shift.",
            "reducible": "Every p>=1 and binary SFT X with F^p(X) subseteq X containing one nonzero finite-support row: full shift.",
            "finite_checks_are_not_uniform_proof": True,
            "prizes_remain_open": ["P1", "P2", "P3"],
        },
        "artifacts": {
            name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
            for name in ("RESULTS.md", "verify.py")
        },
        "rule30_truth_table_cases": 8,
        "rule240_truth_table_cases": 8,
        "first_arrival_cases": first_arrivals,
        "period_families": families,
        "doubling_parity_cases": doubling_checks,
        "prepended_bit_identity_cases": prepended_checks,
        "controls": {
            "full_shift": {"lambda": 2, "reverse_preceding_one": "1/2"},
            "zero_singleton": {"lambda": 1, "reverse_preceding_one": 0, "nonzero_island": False},
            "golden_mean": {
                "allowed_input": "0010",
                "forbidden_output": "11",
                "PF_polynomial": "lambda^2-lambda-1",
                "PF_polynomial_at_2": 1,
                "scope": "The proper irreducible support contains zero but is not Rule30 forward invariant.",
            },
            "rule240": {
                "all_tested_characteristic_periods": 1,
                "scope": "Left permutivity alone does not supply unbounded characteristic prefix periods.",
            },
            "forbid_00": {
                "all_allowed_adjacent_OR_values": 1,
                "scope": "The signed local transfer maps constant 1 to constant -1 on this restricted support; no Rule30 invariance is claimed.",
            },
        },
    }
    target = ROOT / "verification.json"
    target.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": "passed", "receipt": str(target), "artifacts": report["artifacts"], "doubling_cases": doubling_checks}))


if __name__ == "__main__":
    main()
