"""Topological entropy estimate of the empty seed's response h_0: p(n) for n up to 300 on N samples, with
h_n = log2 p(n) / n and the increments log2(p(n+10)/p(n)) / 10; saturation sets in where p(n) approaches N.
Usage: response_entropy.py N"""
import sys, math
from cone import step
N = int(sys.argv[1]); R = 0; h = []
for t in range(2 * N):
    if t % 2 == 0: h.append((R >> 1) & 1)
    R = step(R, (t + 1) % 2)
def pn(seq, n):
    seen = set(); v = 0; m = (1 << n) - 1
    for i, b in enumerate(seq):
        v = ((v << 1) | b) & m
        if i >= n - 1: seen.add(v)
    return len(seen)
prev = None
print(f"h_0, N = {N}:  n | p(n) | log2 p(n)/n | local rate")
for n in (10, 20, 30, 40, 50, 60, 70, 80, 100, 120, 140, 160, 180, 200, 250, 300):
    p = pn(h, n)
    rate = "" if prev is None else f"{(math.log2(p) - math.log2(prev[1])) / (n - prev[0]):.3f}"
    print(f"  {n:3d} | {p:7d} | {math.log2(p)/n:.3f} | {rate}", flush=True)
    prev = (n, p)
