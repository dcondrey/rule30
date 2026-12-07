#!/usr/bin/env python3
"""Falsify affine suffix-support dependence using small source subcubes.

This is not a C3 census. At n>20 only the last <=6 source bits vary; all
earlier bits are fixed to symbol 2. For j=n-m, H_j is independent of those
earlier bits because every relevant scenario zeroes them. Stop on the first
hard-core ANF coefficient of degree >=2. No bounded-window proof is claimed.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from c3_boundary_degree import cube, degree, source, transform
from constant_tail_bitsliced_derivative import bitsliced_trace_states
from constant_tail_zero_prefix_bitsliced import zero_prefix_bitsliced_graph


def probe(n, m, tail):
    full, lower, variables, hc, weights = cube(m)
    j = n - m
    previous = None
    support = 0
    for k in range(m + 1):
        states = [(0, 0)] * j + [
            (0, 0) if i < k else (full ^ z, z) for i, z in enumerate(variables)
        ]
        _, affines = bitsliced_trace_states(states, n, tail, full)
        current = affines[j]
        if previous is not None:
            for a, b in zip(previous, current):
                support |= a ^ b
        previous = current
    anf = transform(support, lower) & hc
    d = degree(anf, weights)
    result = {"n": n, "m": m, "tail": tail, "row": j, "hc_degree": d}
    if d >= 2:
        top = anf & weights[d]
        monomial = (top & -top).bit_length() - 1
        result["monomial_positions"] = [j + i for i in range(m) if (monomial >> i) & 1]
        result["coefficient_cube"] = []
        subset = monomial
        while True:
            word = (2,) * j + source(subset, m)
            graph, survival = zero_prefix_bitsliced_graph(word, tail)
            legal = j < survival and (tail == 2 or j + 1 < survival)
            value = (support >> subset) & 1
            if j < survival:
                assert value == int(any(k >= j for k in graph[j]))
            result["coefficient_cube"].append(
                {
                    "word": "".join(map(str, word)),
                    "value": value,
                    "survival": survival,
                    "legal": legal,
                }
            )
            if subset == 0:
                break
            subset = (subset - 1) & monomial
        assert sum(v["value"] for v in result["coefficient_cube"]) % 2 == 1
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first-length", type=int, default=19)
    parser.add_argument("--last-length", type=int, default=80)
    parser.add_argument("--max-suffix", type=int, default=6)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    results = []
    for n in range(args.first_length, args.last_length + 1):
        for tail in (2, 3):
            for m in range(1, min(n, args.max_suffix) + 1):
                result = probe(n, m, tail)
                results.append(result)
                if result["hc_degree"] >= 2:
                    print("AFFINE HYPOTHESIS KILLED", json.dumps(result), flush=True)
                    args.output.write_text(json.dumps(results, indent=2) + "\n")
                    return
        print(
            f"n={n} maximum hc degree={max(r['hc_degree'] for r in results if r['n'] == n)}",
            flush=True,
        )
    args.output.write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
