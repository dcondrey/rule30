#!/usr/bin/env python3
"""Explicit integer maps for the period-three pinned signature dynamics.

Rule 30 on a finite left half-line with wall bit ``c`` (bit 0 is the cell next
to the wall) is ``H_c(x) = (x>>1) XOR (x OR (x<<1)) XOR c*(1-low(x))``; the pin
at a centre-one time is ``low(x_t) = 1 XOR c_(t+1)``.  Rule 210 replaces the OR
by ``NOT x AND (x<<1)`` and its pin is ``low(x_t) = c_(t+1)``.

``crosscheck`` verifies (a) the Rule 30 map against the repository's
``signature_driven_step`` and (b) the number of accepted three-step macros from
``I(u) = S(J(u))`` against the zero-tail dual lifetime ``tau(u)`` for every
word ``u`` through a given length, for both schedules.  Writes
``integer-map-certificate.json``.
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "tp3-001-dual"))

SCHEDULES = {"001": (0, 0, 1), "011": (0, 1, 1)}


def h30(x: int, c: int) -> int:
    return (x >> 1) ^ (x | (x << 1)) ^ (c & (1 - (x & 1)))


def h210(x: int, c: int) -> int:
    # NOT x restricted to the bits of x<<1 (all positions >= 1 are relevant; bit 0 of x<<1 is 0).
    return (x >> 1) ^ ((~x) & (x << 1)) ^ (c & (1 - (x & 1)))


def pin_ok(x: int, c_now: int, c_next: int, rule: int) -> bool:
    if c_now == 0:
        return True
    if rule == 30:
        return (x & 1) == 1 - c_next
    return (x & 1) == c_next


def step(x: int, phase: int, sched: tuple[int, int, int], rule: int) -> int | None:
    c = sched[phase % 3]
    c_next = sched[(phase + 1) % 3]
    if not pin_ok(x, c, c_next, rule):
        return None
    return h30(x, c) if rule == 30 else h210(x, c)


def lifetime(x: int, phase: int, sched, rule: int, cap: int) -> int | None:
    """Number of accepted steps before the first pin failure; None if the cap is reached."""
    for t in range(cap):
        y = step(x, phase + t, sched, rule)
        if y is None:
            return t
        x = y
    return None


def macro_count(x: int, sched, rule: int, cap: int) -> int | None:
    """Complete accepted phase-0 macros (three steps each) before a pin failure."""
    life = lifetime(x, 0, sched, rule, 3 * cap + 3)
    return None if life is None else life // 3


def check_against_signature_step(limit: int) -> dict:
    from period3_signature import signature_driven_step  # noqa: E402

    count = 0
    for name, sched in SCHEDULES.items():
        for phase in range(3):
            for x in range(limit):
                ours = step(x, phase, sched, 30)
                theirs = signature_driven_step(x, sched, phase)
                if ours != theirs:
                    raise AssertionError((name, phase, x, ours, theirs))
                count += 1
    return {"limit": limit, "comparisons": count}


def dual_maps():
    from period3_011_zero_tail_dual import BRANCH_BLOCK, BRANCH_SECTION, word_action  # noqa: E402
    from tp3_001_dual import BLOCK, PREFIX  # noqa: E402

    def make(block, prefix):
        def tau(word, cap=400):
            steps = 0
            while steps < cap:
                choices = []
                for d, v in enumerate(block):
                    out, sec = word_action(word, v)
                    if out == 0:
                        choices.append(prefix[d] + sec)
                if not choices:
                    return steps
                assert len(choices) == 1
                word = choices[0]
                steps += 1
            return None
        return tau

    return {"001": make(BLOCK, PREFIX), "011": make(BRANCH_BLOCK, BRANCH_SECTION)}


def check_dual_lifetimes(max_length: int, log) -> dict:
    from period3_signature import signature  # noqa: E402

    taus = dual_maps()
    summary = {}
    for name, sched in SCHEDULES.items():
        tau = taus[name]
        per_length = []
        cache: dict[int, int | None] = {}
        for length in range(max_length + 1):
            t0 = time.time()
            words = 0
            longest = -1
            for u in product(range(3), repeat=length):
                x = signature(tuple(reversed(u)))  # I(u) = S(J(u))
                if x not in cache:
                    cache[x] = macro_count(x, sched, 30, 400)
                integer = cache[x]
                dual = tau(u)
                if integer != dual:
                    raise AssertionError(("lifetime mismatch", name, u, x, integer, dual))
                words += 1
                if dual is not None:
                    longest = max(longest, dual)
            per_length.append({"length": length, "words": words, "max_macros": longest,
                               "seconds": round(time.time() - t0, 1)})
            print(name, per_length[-1], file=log, flush=True)
        summary[name] = {"per_length": per_length, "distinct_signatures": len(cache)}
    return summary


def main() -> None:
    max_length = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    log = open(HERE / "integer_map.log", "a")
    cert = {
        "date": "2026-09-29",
        "maps": {
            "rule30": "H_c(x) = (x>>1) XOR (x OR (x<<1)) XOR c*(1-low(x)); pin c_t=1 => low(x_t)=1-c_(t+1)",
            "rule210": "H'_c(x) = (x>>1) XOR (NOT x AND (x<<1)) XOR c*(1-low(x)); pin c_t=1 => low(x_t)=c_(t+1)",
        },
        "signature_step_agreement": check_against_signature_step(1 << 16),
        "dual_lifetime_agreement": check_dual_lifetimes(max_length, log),
    }
    cert["sha256_self"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    (HERE / "integer-map-certificate.json").write_text(json.dumps(cert, indent=1) + "\n")
    print(json.dumps(cert["signature_step_agreement"]))
    for name, s in cert["dual_lifetime_agreement"].items():
        print(name, "distinct signatures", s["distinct_signatures"])
        for row in s["per_length"]:
            print(" ", row)


if __name__ == "__main__":
    main()
