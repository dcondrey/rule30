"""Exact finite exclusion of a single thresholded oscillator for Rule 30.

For a circle rotation coded by one arc, the length-m observation map has
at most 2m distinct phase boundaries. On each complementary open arc it
is constant; each boundary point can contribute one additional word.
Thus it has at most 4m words, including arbitrary endpoint conventions.
If there are no boundaries the coding is constant. For a half-open arc,
endpoint values agree consistently with an adjacent cell, giving at most
2m words. Coincident boundaries and rational rotation angles only reduce
these counts. These statements concern formulas valid from time zero.

A sine/cosine superlevel set is one closed arc when -1 < q < 1. At q=1
it is a singleton (at most m translated boundaries), and at q=-1 it is
the whole circle. Thresholds outside [-1,1] give constant codings. Strict
thresholds and other endpoint choices obey the same conservative bound.

This script certifies a finite witness; it proves no Rule 30 prize claim.
It uses only the standard library and prints deterministic JSON. Writing
the report is optional and requires --output.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


TRUTH_TABLE = {
    (0, 0, 0): 0,
    (0, 0, 1): 1,
    (0, 1, 0): 1,
    (0, 1, 1): 1,
    (1, 0, 0): 1,
    (1, 0, 1): 0,
    (1, 1, 0): 0,
    (1, 1, 1): 0,
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def scalar_center(steps: int) -> bytes:
    """Apply the literal eight-entry gate table at fixed integer positions."""
    occupied = {0}
    result = bytearray()
    for time in range(steps):
        result.append(int(0 in occupied))
        occupied = {
            position
            for position in range(-time - 1, time + 2)
            if TRUTH_TABLE[
                tuple(int(site in occupied) for site in
                      (position - 1, position, position + 1))
            ]
        }
    return bytes(result)


def packed_center(steps: int) -> bytes:
    """Independent packed-integer update, with padding beyond the horizon."""
    origin = steps + 2
    row = 1 << origin
    result = bytearray()
    for _ in range(steps):
        result.append((row >> origin) & 1)
        row = (row << 1) ^ (row | (row >> 1))
    return bytes(result)


def bit_string(bits: bytes) -> str:
    return "".join(str(bit) for bit in bits)


def first_occurrences(bits: bytes, width: int) -> dict[str, int]:
    found: dict[str, int] = {}
    for start in range(len(bits) - width + 1):
        found.setdefault(bit_string(bits[start:start + width]), start)
    return dict(sorted(found.items()))


def factor_record(bits: bytes, width: int) -> dict:
    starts = first_occurrences(bits, width)
    return {
        "prefix_length": len(bits),
        "factor_length": width,
        "distinct_factors": len(starts),
        "first_start_by_factor": starts,
    }


def first_prefix_with_count(bits: bytes, width: int, count: int) -> int:
    found: set[bytes] = set()
    for start in range(len(bits) - width + 1):
        found.add(bits[start:start + width])
        if len(found) >= count:
            return start + width
    raise AssertionError("requested factor count absent within checked horizon")


def build_report() -> dict:
    bits = scalar_center(1024)
    require(bits == packed_center(1024), "independent generators disagree")
    require(bit_string(bits[:29]) == "11011100110001011001001110101",
            "unexpected witness prefix")

    triple = factor_record(bits[:15], 3)
    witness = factor_record(bits[:29], 5)
    complete = factor_record(bits[:120], 5)
    require(triple["distinct_factors"] == 8, "triple witness failed")
    require(witness["distinct_factors"] == 21, "oscillator witness failed")
    require(complete["distinct_factors"] == 32, "complete five-factor witness failed")
    milestones = {
        "all_8_triples": first_prefix_with_count(bits, 3, 8),
        "21_five_bit_factors": first_prefix_with_count(bits, 5, 21),
        "all_32_five_bit_factors": first_prefix_with_count(bits, 5, 32),
    }
    require(milestones == {"all_8_triples": 15,
                           "21_five_bit_factors": 29,
                           "all_32_five_bit_factors": 120},
            "unexpected first-occurrence horizons")

    eight_count = len(first_occurrences(bits, 8))
    require(eight_count == 248, "unexpected length-eight factor count")
    return {
        "schema_version": 1,
        "status": "exact restricted-model exclusion; P1, P2, P3 remain open",
        "initial_condition": "one at spatial zero; zero at all other sites",
        "indexing": "prefix of length N is c_0,...,c_(N-1); starts are zero-based",
        "verification": {
            "independent_generators": ["scalar literal truth table", "packed integer"],
            "matching_center_bits": len(bits),
            "center_bytes_sha256": hashlib.sha256(bits).hexdigest(),
            "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        },
        "model": "c_t = 1{cos(2*pi*alpha*t + phi) >= q}, for every t >= 0",
        "parameter_scope": "all real alpha, phi, q; also sine and either endpoint convention",
        "circle_coding_bounds": {
            "one_arc_arbitrary_endpoints": "p(m) <= 4*m",
            "one_half_open_arc": "p(m) <= 2*m",
            "r_arcs_arbitrary_endpoints": "p(m) <= 4*r*m",
            "r_consistently_half_open_arcs": "p(m) <= 2*r*m",
            "argument": (
                "At most 2*r*m distinct translated boundaries create at most that "
                "many open cells and that many singleton boundary cells. The word "
                "is constant on each open cell. No boundaries means constant coding. "
                "Consistently half-open endpoints add no separate words."
            ),
        },
        "witness_prefix": bit_string(bits[:29]),
        "conservative_exclusion": {"observed_factors": 21, "model_bound": 20},
        "triple_witness": triple,
        "five_bit_witness": witness,
        "all_five_bit_factors": complete,
        "first_prefix_lengths": milestones,
        "finite_union_extension": {
            "prefix_length": 1024,
            "factor_length": 8,
            "distinct_factors": eight_count,
            "minimum_arcs_arbitrary_endpoints": (eight_count + 31) // 32,
            "minimum_arcs_consistently_half_open": (eight_count + 15) // 16,
            "scope": "lower bounds for this fixed partition model from time zero only",
        },
        "limitations": [
            "No exclusion of a representation beginning after an unknown transient.",
            "No exclusion of more complicated observations, digit formulas, or all finite unions of arcs.",
            "No proof of nonperiodicity, density one-half, or a computational lower bound.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="also write the JSON report to this path")
    arguments = parser.parse_args()
    report = json.dumps(build_report(), indent=2, sort_keys=True) + "\n"
    if arguments.output is not None:
        arguments.output.write_text(report, encoding="utf-8")
    print(report, end="")


if __name__ == "__main__":
    main()
