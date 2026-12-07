"""Entropy growth of the responses of several width-10 seeds (not the empty seed): p(n) over N samples after a burn-in,
local rate log2(p(n+20)/p(n))/20 at n = 40..100, and density. Seeds are given as integers (bit i-1 = x_(i)(0)).
Usage: response_entropy_seeds.py N burn seed[,seed...]"""
import sys, math
from cone import step
N, burn = int(sys.argv[1]), int(sys.argv[2]); seeds = [int(x) for x in sys.argv[3].split(",")]
def pn(seq, n):
    seen = set(); v = 0; m = (1 << n) - 1
    for i, b in enumerate(seq):
        v = ((v << 1) | b) & m
        if i >= n - 1: seen.add(v)
    return len(seen)
for y in seeds:
    R = (y << 1); h = []
    for t in range(2 * (N + burn)):
        if t % 2 == 0: h.append((R >> 1) & 1)
        R = step(R, (t + 1) % 2)
    h = h[burn:]
    ps = {n: pn(h, n) for n in (40, 60, 80, 100, 120)}
    rates = [round((math.log2(ps[b]) - math.log2(ps[a])) / (b - a), 3) for a, b in ((40, 60), (60, 80), (80, 100), (100, 120))]
    print(f"seed {y:010b} (x_10..x_1): density {sum(h)/len(h):.5f}; p(40..120) = {list(ps.values())}; local rates {rates}", flush=True)
