"""Exact H jumps under chronological zero-driver corridor conditions.

The complete local tables have 32 and512 inputs. Arbitrary-length dyadic
jumps follow from a guarded linear recurrence, not from extending a census.
No existing P3 kernel or affine-summary implementation is modified.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import time


def H(x):
    return (x >> 2) ^ ((x >> 1) | x)


def C(x):
    return x ^ ((x << 1) | (x << 2)) ^ (3-2*(x & 1))


def trajectory(x, count):
    result = [x]
    for _ in range(count):
        result.append(H(result[-1]))
    return result


def bit(x, j):
    return (x >> j) & 1


def staircase_certificate(x, j, exponent):
    """Explicit bounded guard check, not an accelerated trajectory builder."""
    assert j >= 0 and exponent >= 1
    half = 1 << (exponent-1)
    rows = trajectory(x, 2*half)
    guards = [(2*b+offset, j+1+4*a)
              for b in range(half) for a in range(half-b)
              for offset in (0, 1)]
    good = all(bit(rows[t], column) == 0 for t, column in guards)
    if good:
        assert bit(rows[-1], j) == (bit(x, j) ^ bit(x, j+4*half))
    return {"input": x, "column": j, "dyadic_exponent": exponent,
            "time_steps": 2*half, "guard_cells": len(guards),
            "all_guards_zero": good,
            "actual_bit": bit(rows[-1], j),
            "jump_prediction": bit(x, j) ^ bit(x, j+4*half)}


def audit():
    started = time.monotonic()
    local = []
    for steps, width in ((2, 5), (4, 9)):
        accepted = 0
        for x in range(1 << width):
            rows = trajectory(x, steps)
            if any(bit(y, 1) for y in rows[:-1]):
                continue
            accepted += 1
            predicted = bit(x, 0) ^ bit(x, 2*steps)
            if steps == 4:
                predicted ^= bit(x, 4) & (1 ^ bit(x, 6))
            assert bit(rows[-1], 0) == predicted
        local.append({"steps": steps, "input_width": width,
                      "all_local_inputs_checked": 1 << width,
                      "zero_corridor_inputs": accepted})
    x = 0
    for _ in range(5):
        x = C(x)
    assert x == 891
    rows = trajectory(x, 4)
    assert rows == [891, 801, 889, 803, 891]
    assert all(bit(y, 2) == 0 for y in rows)
    assert bit(rows[-1], 1) == 1
    naive = bit(x, 1) ^ bit(x, 9)
    residual = bit(x, 5) & (1 ^ bit(x, 7))
    assert (naive, residual) == (0, 1)
    # The same four edges prove a permanent zero corridor, not just four steps.
    for a, b in zip(rows[:-1], rows[1:]):
        assert H(a) == b
    assert C(C(0)) == 12 and H(12) == 13 and H(13) == 12
    assert bit(12, 1) == bit(13, 1) == 0
    staircase = [staircase_certificate(x, j, exponent)
                 for x, j in ((12, 0), (13, 0), (891, 1))
                 for exponent in (1, 2, 3, 4)]
    assert all(row["all_guards_zero"] for row in staircase if row["input"] in (12, 13))
    assert staircase_certificate(891, 1, 1)["all_guards_zero"]
    assert not staircase_certificate(891, 1, 2)["all_guards_zero"]
    # Initial zero alone is insufficient: the chronological guard must remain.
    short = trajectory(9, 2)
    assert bit(9, 1) == 0 and bit(short[1], 1) == 1
    assert bit(short[2], 0) != (bit(9, 0) ^ bit(9, 4))
    return {"schema": "rule30.p3-zero-corridor-jump.v1",
            "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "complete_local_certificates": local,
            "actual_core_four_step_residual": {
                "core": "C^5", "input": x, "target_column": 1,
                "zero_driver_column": 2, "rows": rows,
                "predicted_without_residual": naive, "residual": residual,
                "actual_output": 1, "permanent_zero_driver_cycle_verified": True},
            "no_finite_corridor_length_bound": {
                "actual_core": "C^2", "cycle": [12, 13, 12],
                "width_bits": 4, "permanently_zero_driver_column": 1},
            "dyadic_staircase_controls": staircase,
            "initial_only_guard_falsifier": {"input": 9, "rows": short},
            "all_length_dyadic_statement": "For M=2^(s-1), zero guards at (t+2b+e,j+1+4a), a+b<=M-1 and e=0,1, imply x_j(t+2M)=x_j(t) XOR x_(j+4M)(t).",
            "explicit_guard_count": "M(M+1), excluding the cost of obtaining the cells",
            "scope": "Exact guarded jumps and actual-core counterexamples; no compact general guard certificate or sublinear singleton query is supplied.",
            "seconds": time.monotonic()-started}


if __name__ == "__main__":
    result = audit()
    Path(__file__).with_name("p3-zero-corridor-jump.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"verified": True, "local_inputs": 544,
                      "seconds": result["seconds"]}))
