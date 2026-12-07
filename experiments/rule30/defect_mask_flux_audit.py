"""Exact local currents, Rule 150 mask variation, and finite seed diagnostics.

Run: uv run python experiments/rule30/defect_mask_flux_audit.py
The proofs and scope are in RESULTS-defect-mask-flux.md.
"""

from __future__ import annotations

import argparse
import json
from itertools import product
from pathlib import Path


def current(p: int, q: int) -> int:
    return p - q - 4 * p * q


def flux(row: int, mask: int) -> int:
    rise = (mask >> 1) & ~mask
    fall = mask & ~(mask >> 1)

    def selected_current(selected: int) -> int:
        return ((row & selected).bit_count()
                - ((row >> 1) & selected).bit_count()
                - 4 * (row & (row >> 1) & selected).bit_count())

    return selected_current(rise) - selected_current(fall)


def local_checks() -> dict:
    for p, q, r in product((0, 1), repeat=3):
        y = p ^ (q | r)
        d = q * r
        h = p * (1 - q) * r
        occupied = p | q | r
        assert (3 * (y - q) + 5 * d + 4 * h
                == 2 * occupied + current(p, q) - current(q, r))
        assert (y + q + d - p - r) % 2 == 0
    checked = 0
    for width in range(1, 13):
        for bits in range(1 << width):
            # Padding preserves the left endpoint of the spatial difference.
            mask = bits << 1
            variation = (mask ^ (mask >> 1)).bit_count()
            assert flux(mask, mask) == -variation
            checked += 1
    return {"local_patterns": 8, "extremizer_masks": checked}


def kernel_checks(horizon: int = 16384) -> list[dict]:
    kernels = []
    row = 1
    for _ in range(horizon):
        kernels.append(row)
        row = (row << 2) ^ (row << 1) ^ row
    weight = [row.bit_count() for row in kernels]
    runs = [(row & ~(row << 1)).bit_count() for row in kernels]
    for n in range(horizon // 2):
        assert weight[2 * n] == weight[n]
        assert weight[2 * n + 1] == weight[n] + 2 * runs[n]
        assert runs[2 * n] == runs[2 * n + 1] == weight[n]
    totals = []
    prior = []
    for k in range(horizon.bit_length()):
        T = 1 << k
        support = sum(weight[:T])
        variation = 2 * sum(runs[:T])
        prior.append(support)
        if k >= 2:
            assert support == 2 * prior[k - 1] + 4 * prior[k - 2]
        if k >= 1:
            assert variation == 4 * prior[k - 1]
        totals.append({"T": T, "support": support, "total_variation": variation})
    return totals


def seed_checks(horizon: int = 8192) -> list[dict]:
    seed, kernels = [], []
    row = kernel = 1
    for t in range(horizon):
        # Common index i+horizon; all derivative endpoints remain in range.
        seed.append(row << (horizon - t))
        kernels.append(kernel << (horizon - t))
        row = (row << 2) ^ ((row << 1) | row)
        kernel = (kernel << 2) ^ (kernel << 1) ^ kernel
    results = []
    for k in range(4, horizon.bit_length()):
        T = 1 << k
        signed = absolute = 0
        for t in range(T):
            value = flux(seed[t], kernels[T - 1 - t])
            signed += value
            absolute += abs(value)
        assert abs(signed) <= absolute
        results.append({"T": T, "signed_flux": signed,
                        "sum_absolute_row_flux": absolute})
    return results


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = {
        "status": "PASS",
        "scope": "Exact flux and mask identities; finite seed observations; no P2 bound",
        "local_checks": local_checks(),
        "kernel_totals": kernel_checks(),
        "seed_flux": seed_checks(),
    }
    encoded = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(encoded)
    print(encoded, end="")


if __name__ == "__main__":
    main()
