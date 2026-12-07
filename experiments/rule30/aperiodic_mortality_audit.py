"""Bounded, exact controls for aperiodic zero-cost mortality arguments.

The one-bit history bound tested here is a conjecture. A completed finite
census does not establish it for arbitrary initial lengths. No seed evolution
is simulated. The frozen frontier engine is used as an independent oracle.
"""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import importlib.util
from itertools import product
import json
from math import comb
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ORACLE = HERE / "panel" / "cert33.py"


def step(word):
    u = v = previous_a = 0
    output = []
    for symbol in word:
        a, b = divmod(symbol, 2)
        v ^= previous_a | b
        u ^= v | a
        output.append(2 * u + v)
        previous_a = a
    return (tuple(output + [3 - v]), v) if u == v else None


def load_oracle():
    spec = importlib.util.spec_from_file_location("aperiodic_cert33", ORACLE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.direct_step


def oracle_step(word, oracle):
    a, b, alive, scalar = oracle(
        [x >> 1 for x in word], [x & 1 for x in word], 1
    )
    return (tuple(2 * x + y for x, y in zip(a, b)), scalar) if alive else None


def repeats(tape):
    return sum(a == b for a, b in zip(tape, tape[1:]))


def census(max_length, seconds):
    oracle = load_oracle()
    started = time.monotonic()
    checked = starts = 0
    rows = []
    plateau = {tape: [] for tape in ("101", "1011", "10111", "101110", "1011100")}
    for r in range(1, max_length + 1):
        counts = Counter()
        for first in (2, 3):
            for tail in product(range(4), repeat=r - 1):
                initial = word = (first,) + tail
                starts += 1
                if starts % 1024 == 0 and time.monotonic() - started > seconds:
                    raise RuntimeError("Time cap reached; census incomplete")
                tape = ""
                for _ in range(64):
                    result = step(word)
                    if r <= 7:
                        assert result == oracle_step(word, oracle), (initial, tape)
                        checked += 1
                    if result is None:
                        break
                    word, scalar = result
                    tape += str(scalar)
                    counts[tape] += 1
                    if r == 6 and tape in plateau:
                        plateau[tape].append("".join(map(str, initial)))
                    if len(tape) >= 2:
                        assert word[:3] != (3, 2, 0)
                else:
                    raise RuntimeError("Lifetime cap reached; census incomplete")
        total = 2 ** (2 * r - 1)
        best = max(counts, key=lambda tape: (counts[tape] << repeats(tape), tape))
        weighted = counts[best] << repeats(best)
        mass = Counter({0: total})
        for tape, count in counts.items():
            mass[len(tape)] += count << repeats(tape)
        rows.append({
            "initial_length": r,
            "legal_starts": total,
            "maximizing_nonempty_tape": best,
            "ancestor_count": counts[best],
            "repeat_count": repeats(best),
            "maximum_weighted_count": weighted,
            "maximum_ratio": str(Fraction(weighted, total)),
            "one_bit_bound_holds": weighted <= total,
            "weighted_mass_by_time": dict(sorted(mass.items())),
        })
    if max_length >= 6:
        assert all(value == plateau["101"] for value in plateau.values())
        assert len(plateau["1011100"]) == 36
        assert repeats("1011100") == 3
        assert 36 * 4**3 > 2**11
    if max_length >= 4:
        assert rows[3]["weighted_mass_by_time"][1] == 56
        assert rows[3]["weighted_mass_by_time"][2] == 60
    return {
        "complete": True,
        "max_initial_length": max_length,
        "legal_starts": starts,
        "oracle_checked_attempts": checked,
        "oracle_max_initial_length": min(7, max_length),
        "one_bit_bound_proved": False,
        "one_bit_bound_holds_on_census": all(row["one_bit_bound_holds"] for row in rows),
        "by_length": rows,
        "three_repeat_plateau_original_starts": plateau,
    }


def moving_tip_control(horizon=256):
    """Check the separate linear control, including the delayed-birth boundary."""
    row = [1]
    tips = []
    histories = []
    for t in range(horizon + 1):
        expected = [comb(t, k // 3) & 1 if k % 3 == 0 else 0
                    for k in range(t + 1)]
        assert row == expected, t
        histories.append(row)
        tips.append(row[-1])
        old = row
        row = [(old[k] if k < len(old) else 0)
               ^ (old[k - 3] if 0 <= k - 3 < len(old) else 0)
               for k in range(t + 2)]
    for k in range(1, horizon + 1):
        if k % 3 == 0:
            assert comb(k - 1, k // 3) % 2 == 0
    prefix_checks = 0
    for width in range(1, 33):
        period = 1
        while 3 * period <= width - 1:
            period *= 2
        for t in range(width - 1, horizon + 1 - period):
            assert histories[t][:width] == histories[t + period][:width]
            prefix_checks += 1
    one_times = []
    zero_intervals = []
    for j in range(horizon.bit_length()):
        one = 3 * 2**j
        if one <= horizon:
            assert tips[one] == 1
            one_times.append(one)
        lo, hi = 9 * 2**j, 12 * 2**j
        if hi <= horizon + 1:
            assert not any(tips[lo:hi])
            zero_intervals.append([lo, hi])
    return {"horizon": horizon, "prefix_return_checks": prefix_checks,
            "one_times": one_times, "zero_intervals_half_open": zero_intervals}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-length", type=int, default=9, choices=range(1, 13))
    parser.add_argument("--seconds", type=float, default=60)
    parser.add_argument("--output", type=Path,
                        default=HERE / "aperiodic-mortality-audit.json")
    args = parser.parse_args()
    interface = tuple(map(int, "320303032"))
    expected = (tuple(map(int, "3030303032")), 1)
    assert step(interface) == oracle_step(interface, load_oracle()) == expected
    result = {"census": census(args.max_length, args.seconds),
              "moving_tip_control": moving_tip_control(),
              "seed_reachability_claimed": False,
              "source_sha256": {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                                for path in (Path(__file__).resolve(), ORACLE)}}
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"complete": True,
                      "legal_starts": result["census"]["legal_starts"],
                      "oracle_checked_attempts": result["census"]["oracle_checked_attempts"],
                      "max_initial_length": args.max_length,
                      "one_bit_bound_proved": False,
                      "one_bit_bound_holds_on_census": result["census"]["one_bit_bound_holds_on_census"],
                      "output": str(args.output)}, indent=2))


if __name__ == "__main__":
    main()
