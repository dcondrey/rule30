"""Order sequences of runs with a length-0 predecessor (and, for comparison, by predecessor length) at large periods,
from random cascades.  Usage: python rzero_ords.py N PMAX seed"""
import sys, random
from collections import Counter
from cascade_pairs import minper
from run_structure_probe_lib import ord_div
N = int(sys.argv[1]); PMAX = int(sys.argv[2]); random.seed(int(sys.argv[3]))
def expand(x, p, L):
    while p < L: x |= x << p; p <<= 1
    return x
def step(A, pa, B, pb, bit):
    L = max(pa, pb); s = expand(A, pa, L) | expand(B, pb, L)
    P = L << 1 if (s.bit_count() & 1) else L
    s = expand(s, L, P); M = (1 << P) - 1
    px = s; sh = 1
    while sh < P: px ^= (px << sh) & M; sh <<= 1
    d = (px << 1) & M
    if bit: d ^= M
    p = minper(d, P); return d & ((1 << p) - 1), p
seqs = Counter()
for trial in range(N):
    levels = [(0, 1), (1, 1)]
    while True:
        (B, pb), (A, pa) = levels[-2], levels[-1]
        d, p = step(A, pa, B, pb, random.getrandbits(1))
        if p > PMAX: break
        levels.append((d, p))
    # runs with their predecessor length
    k = 1
    while k < len(levels):
        P = levels[k][1]
        if P >= 8 and levels[k - 1][1] == P // 2:
            j = k; e = k
            while e + 1 < len(levels) and levels[e + 1][1] == P: e += 1
            # predecessor run length: levels below j with period P/2
            m = j - 1
            while m - 1 >= 0 and levels[m - 1][1] == P // 2: m -= 1
            Rp = j - 1 - m
            ords = tuple(ord_div(expand(levels[i][0], P, P), P) for i in range(j, e + 1))
            seqs[(P, Rp, ords[:6])] += 1
            k = e + 1
        else: k += 1
for (P, Rp, o), n in sorted(seqs.items()):
    if P >= 64 and Rp <= 1: print(f"P={P} R'={Rp} ord prefix {o} x{n}")
