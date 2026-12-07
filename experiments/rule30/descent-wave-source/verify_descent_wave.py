#!/usr/bin/env python3
"""Exact controls for the descent-source algebra; no Rule 30 orbit scan."""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path


def rule_bit(number: int, left: int, center: int, right: int) -> int:
    return (number >> (4 * left + 2 * center + right)) & 1


def source(center: int, right: int) -> int:
    return center * (1 ^ right)


def shift(poly: set[int], amount: int) -> set[int]:
    return {j + amount for j in poly}


def binomial_kernel(n: int) -> set[int]:
    """Expand (z^-1 + z)^n directly with integer binomial coefficients."""
    return {2 * k - n for k in range(n + 1) if math.comb(n, k) % 2}


def numeric_rule90_step(poly: set[int]) -> set[int]:
    """Independent truth-table update of a finite Laurent polynomial."""
    if not poly:
        return set()
    return {
        j
        for j in range(min(poly) - 1, max(poly) + 2)
        if rule_bit(90, int(j - 1 in poly), int(j in poly), int(j + 1 in poly))
    }


def local_algebra() -> dict:
    split_checks = 0
    nonadjacency_checks = 0
    bad_source_witness = None
    for left, center, right in itertools.product((0, 1), repeat=3):
        actual = rule_bit(30, left, center, right)
        assert actual == (left ^ right ^ source(center, right))
        split_checks += 1
        # Consecutive sources on the three sites left, center, right.
        assert source(left, center) * source(center, right) == 0
        nonadjacency_checks += 1
        # The old Rule 150 source must not be attached to this kernel.
        mutated = left ^ right ^ (center * right)
        if mutated != actual and bad_source_witness is None:
            bad_source_witness = {
                "neighborhood": [left, center, right],
                "rule30": actual,
                "wrong_source_output": mutated,
            }
    assert bad_source_witness is not None
    return {
        "split_truth_table_cases": split_checks,
        "source_nonadjacency_cases": nonadjacency_checks,
        "wrong_kernel_source_pair_rejected": bad_source_witness,
    }


def wave_algebra() -> dict:
    exponents = [1, 2, 3, 4, 5, 6, 7, 8, 9, 14, 15, 16, 17,
                 30, 31, 32, 33, 62, 63, 64, 65, 126, 127, 128, 129]
    powers = [{0}]
    for _ in range(max(exponents)):
        powers.append(numeric_rule90_step(powers[-1]))
    records = []
    for t in exponents:
        # Direct sum over injection times, with independently expanded kernels.
        direct: set[int] = set()
        for s in range(t):
            direct ^= shift(binomial_kernel(t - 1 - s), s)
        closed = shift(powers[t], 1) ^ {t + 1}
        assert direct == closed
        assert 0 not in powers[t]
        # (b+z) Q = b^t+z^t, since b+z=z^-1 over F_2.
        assert shift(direct, -1) == (powers[t] ^ {t})
        pulse = int((t + 1) & t == 0)
        assert int(0 in direct) == pulse
        assert int(1 in binomial_kernel(t)) == pulse
        if t & 1:
            m = (t - 1) // 2
            assert int(m & (m + 1) == 0) == pulse
        records.append({"t": t, "center": pulse, "response_terms": len(direct)})
    # A source injected into the wrong row must fail even at t=1.
    wrong_time_shift = binomial_kernel(1)
    assert wrong_time_shift != {0}
    return {
        "laurent_identity_cases": len(exponents),
        "cases": records,
        "wrong_injection_time_rejected_at": 1,
    }


def controlled_sources() -> dict:
    cases = 0
    omitted_right_witness = None
    unisolated_source_witness = None
    for word in itertools.product((0, 1), repeat=7):
        y = dict(zip(range(-3, 4), word))
        for desired in (0, 1):
            u = {j: source(y[j], y[j + 1]) for j in range(-2, 3)}
            u[-1] = u[1] = 0
            u[0] = desired ^ y[-1] ^ y[1]
            assert all(u[j] * u[j + 1] == 0 for j in range(-2, 2))
            output = {j: y[j - 1] ^ y[j + 1] ^ u[j] for j in range(-2, 3)}
            assert output[0] == desired
            for j in (-2, 2):
                assert output[j] == rule_bit(30, y[j - 1], y[j], y[j + 1])
            cases += 1

            # Missing the right input breaks the target-output guarantee.
            bad_u0 = desired ^ y[-1]
            wrong_output = y[-1] ^ y[1] ^ bad_u0
            if wrong_output != desired and omitted_right_witness is None:
                omitted_right_witness = {
                    "sites_minus3_to3": list(word),
                    "desired": desired,
                    "actual": wrong_output,
                }

            # Keeping the original neighboring sources can break nonadjacency.
            bad_u = {j: source(y[j], y[j + 1]) for j in range(-2, 3)}
            bad_u[0] = u[0]
            if any(bad_u[j] * bad_u[j + 1] for j in range(-2, 2)):
                if unisolated_source_witness is None:
                    unisolated_source_witness = {
                        "sites_minus3_to3": list(word),
                        "desired": desired,
                        "sources_minus2_to2": [bad_u[j] for j in range(-2, 3)],
                    }

    assert omitted_right_witness is not None
    assert unisolated_source_witness is not None
    return {
        "seven_site_neighborhood_and_target_cases": cases,
        "omitted_right_input_rejected": omitted_right_witness,
        "unisolated_control_source_rejected": unisolated_source_witness,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = {
        "status": "passed",
        "scope": "Finite algebra controls for the written all-time proofs; no prize solution.",
        "rule30_trajectory_rows_sampled": 0,
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "local_algebra": local_algebra(),
        "wave_algebra": wave_algebra(),
        "controlled_sources": controlled_sources(),
    }
    rendered = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered)
    print(json.dumps({
        "status": result["status"],
        "local_split_cases": result["local_algebra"]["split_truth_table_cases"],
        "wave_identity_cases": result["wave_algebra"]["laurent_identity_cases"],
        "controlled_source_cases": result["controlled_sources"]["seven_site_neighborhood_and_target_cases"],
        "rule30_trajectory_rows_sampled": 0,
    }))


if __name__ == "__main__":
    main()
