#!/usr/bin/env python3
"""Independent lower-bound re-proof used by the verifier.

Different algorithm from bnb.c / bnb_proto.py: branches on EVERY initial bit
(no forced even bits), evolves each depth column by an explicit per-time
recurrence over a Python list of time-bitsets built with a separate
prefix-parity routine, and rejects at even depths whose time-n bit misses the
target. Returns the number of initial rows (depth-order, a_0 = 1) of mass
<= k that are fully coherent at time n.
"""

def prefix_parity_exclusive(g, n):
    # bit t of result = parity of bits 0..t-1 of g, for t = 0..n; computed by
    # a running scan over 64-bit chunks rather than a doubling cascade.
    out = 0; par = 0
    for t in range(n + 1):
        if par:
            out |= 1 << t
        par ^= (g >> t) & 1
    return out

def count_le(n, k):
    full = (1 << (n + 1)) - 1
    total = 0
    def rec(j, c1, c2, m):
        nonlocal total
        if j == n:
            total += 1; return
        base = prefix_parity_exclusive(c1 | c2, n)
        for a in (0, 1):
            if j == 0 and a == 0:
                continue
            if m + a > k:
                continue
            col = base ^ full if a else base
            if j % 2 == 0 and ((col >> n) & 1) != (1 if j % 4 == 0 else 0):
                continue
            rec(j + 1, col, c1, m + a)
    rec(0, 0, 0, 0)
    return total
