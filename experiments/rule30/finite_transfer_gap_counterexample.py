#!/usr/bin/env python3
"""Exact finite-memory transfer-gap counterexamples, not Rule 30 seed data.

For every k >= 1, take a binary de Bruijn cycle of order k+1 and choose
its phase uniformly. All blocks through length k+1 have fair frequencies.
The fitted k-block transition appends a fair bit, so T**k has identical
uniform rows: its modulus spectral gap is 1 and its k-step Dobrushin
coefficient is 0. The actual process is periodic, with covariance 1/4 at
every multiple of its period. Its exact (k+1)-block transition is a cycle.

Existence at every k follows from an Euler tour of the binary k-block
de Bruijn graph: each vertex has two incoming and two outgoing edges,
and appending any target word proves strong connectivity. The finite
checks below verify explicit examples; they are not an all-k extrapolation.

Run without --output for a read-only verification. Passing --output writes
the exact JSON record. No floating-point eigensolver or random samples.
"""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path


def de_bruijn(order: int) -> tuple[int, ...]:
    """Canonical binary cycle; its defining property is checked below."""
    work = [0] * (2 * order + 1)
    result: list[int] = []

    def visit(position: int, period: int) -> None:
        if position > order:
            if order % period == 0:
                result.extend(work[1:period + 1])
            return
        work[position] = work[position - period]
        visit(position + 1, period)
        for bit in range(work[position - period] + 1, 2):
            work[position] = bit
            visit(position + 1, position)

    visit(1, 1)
    return tuple(result)


def cyclic_block(word: tuple[int, ...], start: int, length: int) -> int:
    value = 0
    for offset in range(length):
        value = 2 * value + word[(start + offset) % len(word)]
    return value


def verify(k: int) -> dict:
    word = de_bruijn(k + 1)
    period = 1 << (k + 1)
    states = 1 << k
    mask = states - 1
    assert len(word) == period

    for length in range(1, k + 2):
        counts = Counter(cyclic_block(word, start, length)
                         for start in range(period))
        assert len(counts) == 1 << length
        assert set(counts.values()) == {period // (1 << length)}

    # Empirical conditional counts: every k-block has exactly one extension
    # by 0 and exactly one by 1. These identify the fitted matrix exactly.
    extensions = [[0, 0] for _ in range(states)]
    true_next: dict[int, int] = {}
    for start in range(period):
        state = cyclic_block(word, start, k)
        extensions[state][word[(start + k) % period]] += 1
        full_state = cyclic_block(word, start, k + 1)
        true_next[full_state] = cyclic_block(word, start + 1, k + 1)
    assert all(row == [1, 1] for row in extensions)

    # Integer path counts for every row of T**k. Every terminal state has
    # exactly one of the 2**k equiprobable append-bit histories.
    for initial in range(states):
        path_counts = {initial: 1}
        for _ in range(k):
            following: Counter[int] = Counter()
            for state, count in path_counts.items():
                following[(state << 1) & mask] += count
                following[((state << 1) | 1) & mask] += count
            path_counts = following
        assert len(path_counts) == states
        assert set(path_counts.values()) == {1}

    # The actual order-(k+1) transition is a single permutation cycle.
    assert set(true_next) == set(true_next.values()) == set(range(period))
    current = cyclic_block(word, 0, k + 1)
    initial = current
    visited = set()
    for _ in range(period):
        assert current not in visited
        visited.add(current)
        current = true_next[current]
    assert current == initial and len(visited) == period

    mean = Fraction(sum(word), period)
    assert mean == Fraction(1, 2)

    def covariance(lag: int) -> Fraction:
        pair_mean = Fraction(sum(bit * word[(j + lag) % period]
                                 for j, bit in enumerate(word)), period)
        return pair_mean - mean * mean

    assert all(covariance(lag) == 0 for lag in range(1, k + 1))
    assert all(covariance(lag) == Fraction(1, 4)
               for lag in (period, 2 * period, 3 * period))

    # Exact Fourier coefficient at a quarter turn. Nonzero values here are
    # finite observations about these canonical cycles, not an all-k claim.
    phase_ones = [sum(word[phase::4]) for phase in range(4)]
    real = phase_ones[0] - phase_ones[2]
    imag = phase_ones[1] - phase_ones[3]
    atom = Fraction(real * real + imag * imag, period * period)
    return {
        "k": k,
        "de_bruijn_order": k + 1,
        "period": period,
        "cycle": "".join(map(str, word)),
        "uniform_block_lengths_verified": list(range(1, k + 2)),
        "fitted_k_block_states": states,
        "fitted_k_step_entry": str(Fraction(1, states)),
        "fitted_k_step_rank": 1,
        "fitted_modulus_spectral_gap": 1,
        "fitted_k_step_dobrushin_coefficient": 0,
        "actual_exact_markov_order": k + 1,
        "actual_transition_cycle_length": period,
        "actual_modulus_spectral_gap": 0,
        "actual_covariance_at_period_multiples": "1/4",
        "actual_entropy_rate": 0,
        "quarter_turn_fourier_sum": {"real": real, "imag": imag},
        "coordinate_spectral_mass_at_each_of_i_and_minus_i": str(atom),
        "verified": True,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-k", type=int, default=8)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not 1 <= args.max_k <= 10:
        parser.error("max-k must be in [1,10]; the all-k theorem is symbolic")
    report = {
        "status": "PASS",
        "scope": "Stationary periodic controls; no claim about the Rule 30 lone seed",
        "all_k_theorem": (
            "For each finite k there is a stationary periodic binary process "
            "with fair block frequencies through k+1 and a fitted k-block "
            "matrix with gap 1 and k-step Dobrushin coefficient 0. "
            "The actual process is not mixing."
        ),
        "quantifiers": (
            "The counterexample process depends on k. This does not claim "
            "one nonmixing process has fair blocks of every finite length."
        ),
        "quarter_turn_scope": (
            "Quarter-turn atoms are computed exactly for the listed cycles; "
            "no nonvanishing assertion is extrapolated to all k."
        ),
        "examples": [verify(k) for k in range(1, args.max_k + 1)],
    }
    encoded = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.write_text(encoded)
    print(encoded, end="")


if __name__ == "__main__":
    main()
