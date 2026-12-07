#!/usr/bin/env python3
"""Exact small controls for R1 pin, torus scope, and mismatch recurrence.

The companion report supplies the symbolic infinite-time arguments.
Only standard-library code is used; no existing experiment is modified.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

TORI = {
    "001": ("000100111110", "001111100001", "111000010011"),
    "0001": ("0000100", "0001110", "0011001", "1110111"),
}
ARCHIVE_TORI = {
    "001": ("010011111000", "111110000100", "100001001111"),
    "0001": ("0000001", "1000011", "0100110", "1111101"),
}


def lookup(rule: int, left: int, centre: int, right: int) -> int:
    return (rule >> (4 * left + 2 * centre + right)) & 1


def scalar_lhp(drive: tuple[int, ...], rule: int) -> tuple[int, ...]:
    """Direct space-time evolution with zero negative initial cells."""
    row: dict[int, int] = {}
    trace = []
    for t, boundary in enumerate(drive):
        trace.append(row.get(-1, 0))
        row = {
            x: lookup(rule, row.get(x - 1, 0), row.get(x, 0),
                      boundary if x == -1 else row.get(x + 1, 0))
            for x in range(-t - 1, 0)
        }
        if drive[0]:
            assert row[-t - 1] == 1
    return tuple(trace)


def packed_lhp(drive: tuple[int, ...], rule: int) -> tuple[int, ...]:
    row = 0  # bit k means spatial coordinate -(k+1)
    trace = []
    for boundary in drive:
        trace.append(row & 1)
        right = (row << 1) | boundary
        row = (row >> 1) ^ ((row | right) if rule == 30 else right)
    return tuple(trace)


def packed_rhp(drive: tuple[int, ...]) -> tuple[int, ...]:
    row = 0  # bit k means spatial coordinate k+1
    trace = []
    for boundary in drive:
        trace.append(row & 1)
        row = ((row << 1) | boundary) ^ (row | (row >> 1))
    return tuple(trace)


def torus_audit() -> dict:
    result = {}
    for drive, strings in TORI.items():
        rows = [tuple(map(int, row)) for row in strings]
        period, width = len(rows), len(rows[0])
        for t, x in product(range(period), range(width)):
            a, b, c = rows[t][(x - 1) % width], rows[t][x], rows[t][(x + 1) % width]
            assert lookup(30, a, b, c) == (a ^ (b | c)) == rows[(t + 1) % period][x]
        centre = "".join(str(row[0]) for row in rows)
        right = "".join(str(row[1]) for row in rows)
        assert centre == right == drive
        assert all(row[1] == 0 for row in rows if row[0] == 0)
        # Explicitly identify these as recentered EXISTING archive tori.
        old = ARCHIVE_TORI[drive]
        shifts = [s for s in range(width)
                  if tuple(row[s:] + row[:s] for row in old) == strings]
        assert len(shifts) == 1
        result[drive] = {
            "rows_x0_first": strings, "spatial_period": width,
            "time_period": period, "forward_cells_checked": period * width,
            "centre": centre, "right": right,
            "zero_time_samples": "0^infinity",
            "archive_spatial_shift": shifts[0], "new_torus_claim": False,
        }
    return result


def pin_audit() -> dict:
    drive = (1, 1) + (0,) * 14
    left = scalar_lhp(drive, 30)
    assert left == packed_lhp(drive, 30)
    right = packed_rhp(drive)
    pin_times = [t for t in range(len(drive) - 1) if drive[t]]
    assert pin_times == [0, 1]
    assert all(left[t] == (1 ^ drive[t + 1]) for t in pin_times)
    glue_failures = [t for t in range(len(drive) - 1)
                     if drive[t + 1] != lookup(30, left[t], drive[t], right[t])]
    assert glue_failures[0] == 2
    assert (left[2], drive[2], right[2]) == (1, 0, 0)
    return {"drive": "110^infinity", "all_nonvacuous_pin_times": pin_times,
            "left_first_three": left[:3], "right_first_three": right[:3],
            "first_glue_failure_update_time": 2,
            "prescribed_c3": 0, "rule_requires_c3": 1}


def mismatch_audit(rule: int) -> dict:
    checked = eligible = total_hits = 0
    for suffix in product((0, 1), repeat=11):
        drive = (1,) + suffix
        left = scalar_lhp(drive, rule)
        assert left == packed_lhp(drive, rule)
        for onset in range(6):
            for period in range(1, 7 - onset):
                checked += 1
                last_c_test = 2 * onset + period - 2
                if not all(drive[t + period] == drive[t]
                           for t in range(onset, last_c_test + 1)):
                    continue
                eligible += 1
                hits = [t for t in range(onset, 2 * onset + period)
                        if left[t + period] != left[t]]
                assert hits, (rule, drive, onset, period)
                total_hits += len(hits)
    return {"rule": rule, "length_12_drives_c0_one": 2048,
            "T_P_checks": checked, "eligible_finite_centre_hypotheses": eligible,
            "total_witness_mismatches": total_hits, "failures": 0}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=HERE / "r1-periodic-realization-scope-audit.json")
    args = parser.parse_args()
    results = {"status": "PASS", "pin_counterexample": pin_audit(),
               "recentered_archive_tori": torus_audit(),
               "quantitative_mismatch_controls": [mismatch_audit(30), mismatch_audit(90)],
               "scope": "Symbolic corollaries and finite certificates; no P1 or mortality proof.",
               "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    args.output.write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps({"status": results["status"],
                      "mismatch_controls": results["quantitative_mismatch_controls"]}))


if __name__ == "__main__":
    main()
