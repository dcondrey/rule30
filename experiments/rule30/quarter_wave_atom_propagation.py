#!/usr/bin/env python3
"""Exact periodic controls for Rule 30 quarter-wave atom propagation.

The coordinate can have no quarter-wave atom although a later coordinate
observable detects a latent quarter-periodic factor. This is not seed data.
The accompanying report proves an all-k finite-observable obstruction;
the explicit finite examples below are checked without numerical spectra.
"""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import random


def quarter_sum(word: tuple[int, ...]) -> tuple[int, int]:
    assert len(word) % 4 == 0
    return (sum(word[0::4]) - sum(word[2::4]),
            sum(word[1::4]) - sum(word[3::4]))


def spectral_atom(word: tuple[int, ...]) -> Fraction:
    real, imag = quarter_sum(word)
    return Fraction(real * real + imag * imag, len(word) ** 2)


def step(word: tuple[int, ...]) -> tuple[int, ...]:
    size = len(word)
    return tuple(word[(j - 1) % size] ^ (word[j] | word[(j + 1) % size])
                 for j in range(size))


def packed_step(word: tuple[int, ...]) -> tuple[int, ...]:
    """Independent cyclic integer update, bit j representing cell j."""
    size = len(word)
    row = sum(bit << j for j, bit in enumerate(word))
    mask = (1 << size) - 1
    left = ((row << 1) & mask) | (row >> (size - 1))
    right = (row >> 1) | ((row & 1) << (size - 1))
    result = left ^ (row | right)
    return tuple((result >> j) & 1 for j in range(size))


def phase_balanced_cycle(k: int, seed: int = 0) -> tuple[int, ...]:
    """Euler tour containing each (k-block, spatial phase) exactly once.

    The fixed shuffle only selects an Euler tour; no probabilistic premise
    enters the verification or the all-k theorem.
    """
    generator = random.Random(seed)
    mask = (1 << (k - 1)) - 1
    outgoing = {(word, phase): [0, 1]
                for word in range(1 << (k - 1)) for phase in range(4)}
    for choices in outgoing.values():
        generator.shuffle(choices)
    stack: list[tuple[tuple[int, int], int | None]] = [((0, 0), None)]
    reversed_bits: list[int] = []
    while stack:
        (word, phase), incoming_bit = stack[-1]
        if outgoing[(word, phase)]:
            bit = outgoing[(word, phase)].pop()
            following = (((word << 1) | bit) & mask, (phase + 1) % 4)
            stack.append((following, bit))
        else:
            stack.pop()
            if incoming_bit is not None:
                reversed_bits.append(incoming_bit)
    assert all(not choices for choices in outgoing.values())
    return tuple(reversed(reversed_bits))


def block_phase_counts(word: tuple[int, ...], k: int) -> Counter:
    size = len(word)
    return Counter((j % 4, tuple(word[(j + r) % size] for r in range(k)))
                   for j in range(size))


def verify_example(k: int) -> dict:
    steps = max(3, (k + 3) // 2)
    assert 2 * steps - 1 > k
    for tour_seed in range(100):
        initial = phase_balanced_cycle(k, tour_seed)
        counts = block_phase_counts(initial, k)
        assert len(initial) == 4 * (1 << k)
        assert len(counts) == 4 * (1 << k)
        assert set(counts.values()) == {1}
        current = initial
        trajectory = [quarter_sum(current)]
        for _ in range(steps):
            following = step(current)
            assert following == packed_step(current)
            current = following
            trajectory.append(quarter_sum(current))
        if quarter_sum(current) != (0, 0):
            break
    else:
        raise AssertionError("The finite tour search did not find a witness")
    assert quarter_sum(initial) == (0, 0)
    # A shorter cylinder is the disjoint union of its k-block extensions.
    for width in range(1, k + 1):
        shorter = block_phase_counts(initial, width)
        assert len(shorter) == 4 * (1 << width)
        assert set(shorter.values()) == {1 << (k - width)}
    return {
        "k": k,
        "time": steps,
        "period": len(initial),
        "tour_seed": tour_seed,
        "initial_word": "".join(map(str, initial)),
        "output_word": "".join(map(str, current)),
        "each_k_block_count_at_each_phase": 1,
        "all_local_observable_widths_with_zero_input_quarter_atoms": list(range(1, k + 1)),
        "quarter_sum_trajectory": trajectory,
        "output_coordinate_atom_at_each_of_i_and_minus_i": str(spectral_atom(current)),
        "scalar_and_packed_evolution_agree": True,
    }


def real_multilinear_coefficients(time: int) -> list[int]:
    """Exact integer Mobius transform; this is not an ANF transform."""
    width = 2 * time + 1
    coefficients = []
    for state in range(1 << width):
        row = [(state >> j) & 1 for j in range(width)]
        for _ in range(time):
            row = [row[j - 1] ^ (row[j] | row[j + 1])
                   for j in range(1, len(row) - 1)]
        coefficients.append(row[0])
    for bit in range(width):
        for state in range(1 << width):
            if state & (1 << bit):
                coefficients[state] -= coefficients[state ^ (1 << bit)]
    return coefficients


def verify_surviving_coefficient(time: int) -> dict:
    coefficients = real_multilinear_coefficients(time)
    degree = 2 * time - 1
    odd_supports = [mask for mask, coefficient in enumerate(coefficients)
                    if coefficient % 2 and mask.bit_count() >= degree]
    top_mask = ((1 << degree) - 1) << 2
    assert odd_supports == [top_mask]
    # A fixed contiguous support of size 2t-1 fits in exactly three translated
    # light cones, centered at t, t+1, t+2. These are their local coefficients.
    local = [coefficients[((1 << degree) - 1) << shift]
             for shift in (2, 1, 0)]
    gaussian_units = ((1, 0), (0, 1), (-1, 0), (0, -1))
    real = sum(value * gaussian_units[(time + offset) % 4][0]
               for offset, value in enumerate(local))
    imag = sum(value * gaussian_units[(time + offset) % 4][1]
               for offset, value in enumerate(local))
    assert local[0] % 2 == 1 and local[1] % 2 == local[2] % 2 == 0
    assert (real, imag) != (0, 0)
    return {"time": time, "monomial_degree": degree,
            "three_integer_local_coefficients": local,
            "quarter_sum_real_multilinear_coefficient": [real, imag]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-k", type=int, default=8)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not 1 <= args.max_k <= 10:
        parser.error("max-k must be between 1 and 10")
    initial = tuple(map(int, "00001111"))
    following = step(initial)
    assert following == packed_step(initial) == tuple(map(int, "10011000"))
    assert quarter_sum(initial) == (0, 0)
    assert quarter_sum(following) == (2, -1)
    assert spectral_atom(following) == Fraction(5, 64)
    report = {
        "status": "PASS",
        "scope": "Periodic controls and a universal finite-observable obstruction; no seed conclusion",
        "one_step_example": {
            "input": "00001111", "output": "10011000",
            "input_coordinate_atom_at_each_of_i_and_minus_i": "0",
            "output_coordinate_atom_at_each_of_i_and_minus_i": "5/64",
            "input_quarter_sum": [0, 0], "output_quarter_sum": [2, -1],
        },
        "all_k_theorem_source": "docs/rule30/RESULTS-quarter-wave-atom-propagation.md",
        "finite_examples": [verify_example(k) for k in range(1, args.max_k + 1)],
        "finite_checks_of_surviving_integer_coefficient": [
            verify_surviving_coefficient(time) for time in range(3, 7)
        ],
        "all_k_quantifier": "The witnessing periodic row may depend on k and t",
        "finite_evidence_limit": "The finite examples do not establish the all-k theorem; its separate proof uses the established all-length ANF theorem",
    }
    rendered = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered)
    print(rendered, end="")


if __name__ == "__main__":
    main()
