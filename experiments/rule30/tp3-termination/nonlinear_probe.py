#!/usr/bin/env python3
"""Nonlinear run-structure candidates for an ordinal rank omega*a + b.

For every u in L_P of length <= N with two accepted transitions (u -> D(u)
-> D^2(u)), test whether each candidate statistic a(u) is nonincreasing on
u -> D(u); for the nonincreasing ones, whether it is strict often enough to
matter (count of tight transitions), and whether a second candidate b is
strictly decreasing on the tight set.  Writes ``nonlinear-probe.json``.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from itertools import groupby
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from census import PREFIXES, residual_words  # noqa: E402
from tp3_dual import RULE30, Dual  # noqa: E402


def runs(w):
    return [(a, len(list(g))) for a, g in groupby(w)]


def max_run(w, a):
    return max([n for x, n in runs(w) if x == a], default=0)


def num_runs(w, a):
    return sum(1 for x, _ in runs(w) if x == a)


def longest_suffix(w, a):
    n = 0
    for x in reversed(w):
        if x != a:
            break
        n += 1
    return n


def zero_blocks_ge(w, r):
    return sum(1 for x, n in runs(w) if x == 0 and n >= r)


def two_blocks_ge(w, r):
    return sum(1 for x, n in runs(w) if x == 2 and n >= r)


def ones(w):
    return w.count(1)


def sum_run_squares(w, a):
    return sum(n * n for x, n in runs(w) if x == a)


def max_gap_between_ones(w):
    idx = [i for i, x in enumerate(w) if x == 1]
    return max([b - a for a, b in zip(idx, idx[1:])], default=len(w))


CANDIDATES = {
    "max_run_0": lambda w: max_run(w, 0),
    "max_run_2": lambda w: max_run(w, 2),
    "num_runs_0": lambda w: num_runs(w, 0),
    "num_runs_2": lambda w: num_runs(w, 2),
    "ones": ones,
    "suffix_0": lambda w: longest_suffix(w, 0),
    "suffix_2": lambda w: longest_suffix(w, 2),
    "zero_blocks_ge2": lambda w: zero_blocks_ge(w, 2),
    "zero_blocks_ge3": lambda w: zero_blocks_ge(w, 3),
    "two_blocks_ge2": lambda w: two_blocks_ge(w, 2),
    "two_blocks_ge3": lambda w: two_blocks_ge(w, 3),
    "sumsq_run_0": lambda w: sum_run_squares(w, 0),
    "sumsq_run_2": lambda w: sum_run_squares(w, 2),
    "max_gap_ones": max_gap_between_ones,
    "len_minus_3ones": lambda w: len(w) - 3 * ones(w),
    "zeros_minus_twos": lambda w: w.count(0) - w.count(2),
    "first_1_position": lambda w: w.index(1) if 1 in w else len(w),
    "last_1_from_end": lambda w: (len(w) - 1 - max(i for i, x in enumerate(w) if x == 1)) if 1 in w else len(w),
}


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 15
    out = {}
    for period, prefixes in PREFIXES.items():
        dual = Dual.build(RULE30, period)
        transitions = []
        for n in range(3, N + 1):
            for p in prefixes:
                for u in residual_words(p, n):
                    s1 = dual.step(u)
                    if s1 is None:
                        continue
                    if dual.step(s1[1]) is None:
                        continue
                    transitions.append((u, s1[1]))
        res = {"transitions": len(transitions)}
        verdict = {}
        for name, f in CANDIDATES.items():
            up = tight = down = 0
            witness = None
            for u, v in transitions:
                a, b = f(u), f(v)
                if b > a:
                    up += 1
                    if witness is None:
                        witness = ("".join(map(str, u)), "".join(map(str, v)), a, b)
                elif b == a:
                    tight += 1
                else:
                    down += 1
            verdict[name] = {"increase": up, "tight": tight, "decrease": down, "first_increase": witness}
        res["candidates"] = verdict
        # second component on the tight set of each nonincreasing first component
        pairs = {}
        for name, f in CANDIDATES.items():
            if verdict[name]["increase"]:
                continue
            tight_set = [(u, v) for u, v in transitions if f(u) == f(v)]
            for name2, g in CANDIDATES.items():
                if name2 == name:
                    continue
                up = sum(1 for u, v in tight_set if g(v) > g(u))
                strict = sum(1 for u, v in tight_set if g(v) < g(u))
                if up == 0:
                    pairs[f"{name}>{name2}"] = {"tight_first": len(tight_set), "strict_second": strict,
                                               "tight_both": len(tight_set) - strict}
        res["lexicographic_pairs_without_increase"] = pairs
        out["".join(map(str, period))] = res
        print("".join(map(str, period)), len(transitions), "transitions")
        for name, v in verdict.items():
            print(f"  {name:18s} up={v['increase']:7d} tight={v['tight']:7d} down={v['decrease']:7d} {v['first_increase']}")
        for k, v in pairs.items():
            print("  pair", k, v)
    (HERE / "nonlinear-probe.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
