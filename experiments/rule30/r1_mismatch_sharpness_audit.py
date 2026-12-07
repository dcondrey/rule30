#!/usr/bin/env python3
"""Bounded independent controls for the exact R1 Rule 90 mismatch formulas."""
from __future__ import annotations

import argparse
import hashlib
import json
from itertools import product
from math import comb
from pathlib import Path


def neighbour_formula(t: int) -> int:
    return int(t >= 1 and ((t + 1) & t) == 0)


def overlap_time(period: int) -> int | None:
    low_bit = period & -period
    odd_part = period // low_bit
    if low_bit >= 2 and (odd_part & (odd_part + 1)) == 0:
        return low_bit - 1
    return None


def exact_count(period: int, horizon: int) -> int:
    overlap = overlap_time(period)
    return ((horizon.bit_length() - 1)
            + ((horizon + period).bit_length() - 1)
            - (period.bit_length() - 1)
            - 2 * int(overlap is not None and overlap < horizon))


def orbit_controls() -> dict:
    horizon = 4096
    # Fixed spatial origin, sufficiently far from the right-shift cutoff.
    row = 1 << horizon
    for t in range(horizon + 1):
        assert ((row >> horizon) & 1) == int(t == 0)
        assert ((row >> (horizon + 1)) & 1) == neighbour_formula(t)
        assert ((row >> (horizon - 1)) & 1) == neighbour_formula(t)
        row = (row << 1) ^ (row >> 1)
    for t in range(400):
        centre = comb(t, t // 2) % 2 if t % 2 == 0 else 0
        right = comb(t, (t + 1) // 2) % 2 if t % 2 else 0
        assert centre == int(t == 0)
        assert right == neighbour_formula(t)
    return {"packed_rule90_time_range": [0, horizon],
            "binomial_parity_time_range": [0, 399]}


def count_and_gap_controls() -> dict:
    count_checks = gap_checks = 0
    examples = []
    for period in range(1, 65):
        prefix_count = 0
        for horizon in range(1, 1025):
            t = horizon - 1
            prefix_count += neighbour_formula(t) ^ neighbour_formula(t + period)
            assert prefix_count == exact_count(period, horizon)
            masked = prefix_count - neighbour_formula(period)
            assert masked >= 0
            count_checks += 1
        # Each inspected interval lies above every possible overlap.
        for a in range(period.bit_length() + 2, period.bit_length() + 10):
            u, v = (1 << a) - 1 - period, (1 << a) - 1
            next_u = (1 << (a + 1)) - 1 - period
            assert neighbour_formula(u) ^ neighbour_formula(u + period)
            assert neighbour_formula(v) ^ neighbour_formula(v + period)
            assert neighbour_formula(next_u) ^ neighbour_formula(next_u + period)
            # Exact prefix counts prove these three mismatches consecutive.
            assert exact_count(period, v) == exact_count(period, u + 1)
            assert exact_count(period, next_u) == exact_count(period, v + 1)
            assert next_u - v == (1 << a) - period
            gap_checks += 1
        if period in (1, 2, 3, 6, 12):
            examples.append({"P": period, "overlap_time": overlap_time(period),
                             "mismatches_before_32": [
                                 t for t in range(32)
                                 if neighbour_formula(t) ^ neighbour_formula(t + period)],
                             "mismatches_before_1024": prefix_count})
    return {"P_range": [1, 64], "N_range": [1, 1024],
            "exact_count_checks": count_checks,
            "paired_gap_checks": gap_checks, "examples": examples}


def pin_defect_controls() -> dict:
    checks = 0
    # c and c_next agree across the period. l/l_shift obey the pin.
    for c, c_next, l, l_shift, l_next, l_next_shift in product((0, 1), repeat=6):
        if c and (l != 1 - c_next or l_shift != 1 - c_next):
            continue
        a = l_next ^ (l | c)
        a_shift = l_next_shift ^ (l_shift | c)
        d = l ^ l_shift
        d_next = l_next ^ l_next_shift
        assert a ^ a_shift == d_next ^ ((1 - c) * d) == d_next ^ d
        checks += 1
    return {"pin_compatible_local_assignments": checks, "failures": 0}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).with_name("r1-mismatch-sharpness-audit.json"))
    args = parser.parse_args()
    result = {"status": "PASS", "orbit_controls": orbit_controls(),
              "mismatch_controls": count_and_gap_controls(),
              "rule30_pin_defect_controls": pin_defect_controls(),
              "scope": "Rule 90 order/gap control; no Rule 30 strengthening or P1 proof.",
              "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"],
                      "count_checks": result["mismatch_controls"]["exact_count_checks"],
                      "gap_checks": result["mismatch_controls"]["paired_gap_checks"],
                      "pin_defect_checks": result["rule30_pin_defect_controls"]}))


if __name__ == "__main__":
    main()
