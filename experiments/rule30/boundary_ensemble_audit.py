"""Exact checks for the boundary-ensemble transfer obstruction.

The all-length arguments are in RESULTS-boundary-ensemble-transfer-obstruction.md.
Finite enumerations here check indexing, the claimed bijections and moments,
and the Rule 90 control. They do not test or establish lone-seed P1/P2/P3.
Run with Python 3; no third-party dependencies are required.
"""

from __future__ import annotations

import json
from fractions import Fraction
from itertools import product

from inverse_trace_probe import reconstruct_left


def update(rule: int, p: int, q: int, r: int) -> int:
    return (rule >> (4 * p + 2 * q + r)) & 1


def finite_rows(rule: int, occupied: set[int], horizon: int) -> list[set[int]]:
    """Independent finite-support truth-table evaluator, for quiescent rules."""
    assert update(rule, 0, 0, 0) == 0
    rows = [set(occupied)]
    for _ in range(horizon):
        row = rows[-1]
        candidates = {i + j for i in row for j in (-1, 0, 1)}
        rows.append({
            i for i in candidates
            if update(rule, int(i - 1 in row), int(i in row), int(i + 1 in row))
        })
    return rows


def driven_trace(
    rule: int, left_distance: int, right_distance: int,
    tape: tuple[int, ...], seed_rows: list[set[int]],
) -> tuple[int, ...]:
    """Endpoint values are prescribed at positive times; t=0 is the seed."""
    row = {i: int(i == 0) for i in range(-left_distance, right_distance + 1)}
    trace = [row[0]]
    for time in range(1, left_distance + len(tape) + 1):
        next_row = {
            i: update(rule, row[i - 1], row[i], row[i + 1])
            for i in range(-left_distance + 1, right_distance)
        }
        # Bits after the enumerated tape cannot reach the observed center yet.
        next_row[-left_distance] = tape[time - 1] if time <= len(tape) else 0
        next_row[right_distance] = int(right_distance in seed_rows[time])
        row = next_row
        trace.append(row[0])
    return tuple(trace)


def damage_check() -> dict[str, int]:
    failures = 0
    for p, q, r, a, b, c in product((0, 1), repeat=6):
        actual = update(30, p, q, r) ^ update(30, p ^ a, q ^ b, r ^ c)
        linear = a ^ (b & (1 ^ r)) ^ (c & (1 ^ q))
        assert actual == (linear ^ (b & c))
        failures += actual != linear
    assert failures == 16
    return {"exact_cases": 64, "linear_formula_failures": failures}


def boundary_checks() -> dict[str, int]:
    cases = histories = first_differences = involutions = 0
    for rule in (30, 90):
        seed = finite_rows(rule, {0}, 11)
        for left, right, n in product(range(1, 4), range(1, 4), range(1, 9)):
            forward = {}
            inverse = {}
            sums = []
            prefix = tuple(int(0 in row) for row in seed[:left + 1])
            for tape in product((0, 1), repeat=n):
                trace = driven_trace(rule, left, right, tape, seed)
                assert trace[:left + 1] == prefix
                tail = trace[left + 1:]
                assert len(tail) == n
                assert tail not in inverse
                forward[tape] = tail
                inverse[tail] = tape
                sums.append(sum(1 - 2 * bit for bit in trace))
            assert len(inverse) == 2 ** n
            prefix_sum = sum(1 - 2 * bit for bit in prefix)
            assert sum(sums) == (2 ** n) * prefix_sum
            assert sum(s * s for s in sums) == (2 ** n) * (prefix_sum ** 2 + n)
            autonomous_tape = tuple(int(-left in seed[s]) for s in range(1, n + 1))
            assert forward[autonomous_tape] == tuple(
                int(0 in seed[t]) for t in range(left + 1, left + n + 1)
            )
            for tape, tail in forward.items():
                complement = tuple(1 ^ bit for bit in tail)
                partner = inverse[complement]
                assert partner[0] != tape[0]
                assert inverse[tuple(1 ^ bit for bit in forward[partner])] == tape
                involutions += 1
                for k in range(n):
                    other = tape[:k] + (tape[k] ^ 1,) + tape[k + 1:]
                    first = next(j for j in range(n) if tail[j] != forward[other][j])
                    assert first == k
                    first_differences += 1
            cases += 1
            histories += len(forward)
    return {
        "window_horizon_cases": cases,
        "enumerated_histories": histories,
        "earliest_difference_checks": first_differences,
        "complement_involution_checks": involutions,
        "exact_moment_cases": cases,
    }


def prescribed_tail_checks() -> dict[str, int]:
    horizon = 48
    cases = 0
    for rule in (30, 90):
        seed = finite_rows(rule, {0}, horizon)
        actual_trace = tuple(int(0 in row) for row in seed)
        for prefix_depth, q in product((0, 4, 8, 16), (0, 1)):
            target = actual_trace[:prefix_depth + 1] + (q,) * (horizon - prefix_depth)
            left = reconstruct_left(rule, target, (1,) + (0,) * horizon)
            assert left[:prefix_depth] == (0,) * prefix_depth
            initial = {0} | {-k for k, bit in enumerate(left, 1) if bit}
            replay = finite_rows(rule, initial, horizon)
            assert tuple(int(0 in row) for row in replay) == target
            cases += 1
        if rule == 90:
            assert actual_trace == (1,) + (0,) * horizon
    return {"reconstruction_replay_cases": cases, "horizon": horizon}


def stochastic_counterexample() -> dict[str, str]:
    transition = ((Fraction(1, 2), Fraction(1, 2)), (Fraction(1), Fraction(0)))
    stationary = (Fraction(2, 3), Fraction(1, 3))
    assert tuple(
        sum(stationary[i] * transition[i][j] for i in range(2))
        for j in range(2)
    ) == stationary
    return {"fixed_left_one_fair_right_stationary_density": str(stationary[1])}


def main() -> None:
    report = {
        "status": "PASS",
        "scope": "Finite exact checks of proved identities; no prize problem solved",
        "damage": damage_check(),
        "boundary": boundary_checks(),
        "prescribed_tails": prescribed_tail_checks(),
        "stochastic_counterexample": stochastic_counterexample(),
    }
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
