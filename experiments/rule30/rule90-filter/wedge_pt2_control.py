#!/usr/bin/env python3
"""Does any finite row have a nonconstant period-two centre trace under the controls?

PT2 (node pt2) is the route's target: no nonzero finite row has a nonconstant
period-two centre trace.  The filter's premise that the target is false for the
controls is checked here directly: every nonzero row with support inside
[-a, a] is evolved for T steps under each rule p XOR g(q,r) and the length of
the longest prefix of the centre column that alternates (x_0(t)=x_0(0)+t mod 2)
is recorded, together with the count of rows alternating over the whole horizon.

For Rule 90 and Rule 150 the row at time 2^m is the seed shifted by +-2^m (and
the seed itself for 150), so for 2^m > a the centre at 2^m and 2^m+1 repeats
x_0(0), x_0(1) up to far-away terms and alternation to horizon T >= 2a+4 already
decides the question for those widths; for Rule 210 the check is finite evidence.

    uv run --no-project python wedge_pt2_control.py --max-a 8 --T 64
"""
from __future__ import annotations

import argparse

import numpy as np

RULES = {
    30: lambda q, r: q | r,
    210: lambda q, r: (1 - q) & r,
    90: lambda q, r: r,
    150: lambda q, r: q ^ r,
}


def run(rule, a, T):
    g = RULES[rule]
    w = 2 * a + 1
    n = 1 << w
    seeds = ((np.arange(n)[:, None] >> np.arange(w)[None, :]) & 1).astype(np.uint8)
    width = w + 2 * T + 2
    rows = np.zeros((n, width), dtype=np.uint8)
    rows[:, T + 1: T + 1 + w] = seeds
    centre = T + 1 + a
    trace = np.zeros((n, T + 1), dtype=np.uint8)
    trace[:, 0] = rows[:, centre]
    for t in range(1, T + 1):
        p = np.zeros_like(rows); p[:, 1:] = rows[:, :-1]
        r = np.zeros_like(rows); r[:, :-1] = rows[:, 1:]
        rows = p ^ g(rows, r).astype(np.uint8)
        trace[:, t] = rows[:, centre]
    alt = trace ^ ((np.arange(T + 1)[None, :] & 1).astype(np.uint8) ^ trace[:, :1])
    # alt[:,t]==0 while alternating; prefix length = first nonzero index
    nz = alt != 0
    first = np.where(nz.any(axis=1), nz.argmax(axis=1), T + 1)
    first[0] = 0  # zero row
    full = int((first[1:] > T).sum())
    return int(first[1:].max()), full


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--max-a", type=int, default=7)
    ap.add_argument("--T", type=int, default=64)
    args = ap.parse_args()
    for rule in (30, 210, 90, 150):
        print(f"== rule {rule}  (T={args.T})")
        for a in range(1, args.max_a + 1):
            mx, full = run(rule, a, args.T)
            print(f"  support [-{a},{a}] ({(1 << (2*a+1)) - 1} rows): longest alternating prefix {mx}, rows alternating to T: {full}", flush=True)


if __name__ == "__main__":
    main()
