#!/usr/bin/env python3
"""Exact small witnesses for the all-length local phase observation theorem.

Constructs one Eulerian periodic row per phase order q. The same row has
uniform k-block counts at every phase, but its Rule 30 output has nonzero
Fourier coefficient at every nontrivial qth root of unity. No seed claim.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

from quarter_wave_atom_propagation import (
    packed_step, real_multilinear_coefficients, step,
)


def cyclic_block(word: tuple[int, ...], start: int, width: int) -> int:
    return sum(word[(start + j) % len(word)] << j for j in range(width))


def witness(q: int, time: int = 3) -> dict:
    n, d = 2 * time + 1, 2 * time - 1
    k = d - 1
    baseline = 1 + (3 + q - 1) // q
    signed: Counter = Counter()
    for subset in range(1 << d):
        sign = -1 if (d - subset.bit_count()) % 2 else 1
        for start in range(3):
            signed[(subset << (2 - start), start % q)] += sign
    assert sum(signed.values()) == 0
    assert max(map(abs, signed.values())) <= (3 + q - 1) // q
    flow = {(block, phase): baseline + signed[(block, phase)]
            for block in range(1 << n) for phase in range(q)}
    assert min(flow.values()) > 0

    vertex_mask = (1 << (n - 1)) - 1
    divergence: Counter = Counter()
    for (block, phase), count in flow.items():
        divergence[(block & vertex_mask, phase)] += count
        divergence[(block >> 1, (phase + 1) % q)] -= count
    assert not any(divergence.values())
    # Verify phase-specific annihilation before constructing the Euler word.
    for width in range(1, k + 1):
        projected: Counter = Counter()
        for (block, phase), count in signed.items():
            projected[(block & ((1 << width) - 1), phase)] += count
        assert not any(projected.values())

    remaining = dict(flow)
    stack = [((0, 0), None)]
    reversed_bits = []
    while stack:
        (prefix, phase), incoming_bit = stack[-1]
        for bit in (0, 1):
            edge = (prefix | (bit << (n - 1)), phase)
            if remaining[edge]:
                remaining[edge] -= 1
                stack.append(((edge[0] >> 1, (phase + 1) % q), edge[0] & 1))
                break
        else:
            stack.pop()
            if incoming_bit is not None:
                reversed_bits.append(incoming_bit)
    word = tuple(reversed(reversed_bits))
    assert len(word) == baseline * q * (1 << n)
    assert not any(remaining.values())
    observed = Counter((cyclic_block(word, j, n), j % q)
                       for j in range(len(word)))
    assert dict(observed) == flow
    counts = Counter((cyclic_block(word, j, k), j % q)
                     for j in range(len(word)))
    assert len(counts) == q * (1 << k)
    assert set(counts.values()) == {baseline * (1 << (n - k))}

    output = word
    for _ in range(time):
        following = step(output)
        assert following == packed_step(output)
        output = following
    coefficients = real_multilinear_coefficients(time)
    local = [coefficients[((1 << d) - 1) << shift] for shift in (2, 1, 0)]
    assert local[0] % 2 == 1
    assert local[1] % 2 == local[2] % 2 == 0
    phase_counts = [sum(output[a::q]) for a in range(q)]
    expected = [baseline * (1 << (n - 1))] * q
    for offset, value in enumerate(local):
        expected[(time + offset) % q] += value
    assert phase_counts == expected
    # The residue-parity certificate proves every nontrivial qth-root value
    # is nonzero: the output Fourier sum is z**time*(odd+2*integer polynomial).
    return {
        "phase_order": q, "time": time, "input_block_width": k,
        "lightcone_width": n, "baseline_edge_multiplicity": baseline,
        "period": len(word),
        "input_count_of_each_k_block_at_each_phase": baseline * (1 << (n - k)),
        "output_one_counts_by_phase": phase_counts,
        "three_integer_output_coefficients": local,
        "nonzero_at_every_nontrivial_qth_root": True,
        "input_word": "".join(map(str, word)),
        "verified": True,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = {
        "status": "PASS",
        "scope": "Other periodic inputs, not the lone seed",
        "all_length_proof": "docs/rule30/RESULTS-local-phase-observation-theorem.md",
        "examples": [witness(q) for q in range(2, 6)],
    }
    rendered = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered)
    print(rendered, end="")


if __name__ == "__main__":
    main()
