"""Factor complexity of the three explicit sequences of the empty-seed model problem.

h_0(s) = x_1(2s): response of the empty right half-line to the alternating drive (phase 0); L_0(k) = x_(-k)(0): its
left completion; c(t): the lone seed's actual centre column, for comparison. p(n) = number of distinct factors of
length n in the first N terms. Readings: p(n) ~ n or n^2 marks a structured (morphic-like) sequence; p(n) near the
maximum (2^n, or the Fibonacci count F(n+2) for sequences without 11) marks a sequence that is random-like at this
resolution. Usage: factor_complexity.py N nmax"""
import sys, math
sys.setrecursionlimit(10000)
from left_reconstruct import left_row
from cone import step
N, nmax = int(sys.argv[1]), int(sys.argv[2])
# h_0 and L_0
L = left_row(0, '01', N)
R = 0 | 0; h = []
R = (0 << 1) | 0
for t in range(2 * N + 1):
    if t % 2 == 0: h.append((R >> 1) & 1)
    R = step(R, (t + 1) % 2)
h = h[:N]
# actual centre column c to N
X = 1; c = []
for t in range(N):
    c.append(X & 1) if False else None
# centre column via bigint rows: cell 0 at bit N
X = 1 << N
for t in range(N):
    c.append((X >> N) & 1); X = (X << 1) ^ (X | (X >> 1))
def pn(seq, n):
    seen = set(); v = 0; m = (1 << n) - 1
    for i, b in enumerate(seq):
        v = ((v << 1) | b) & m
        if i >= n - 1: seen.add(v)
    return len(seen)
fib = [1, 1]
for _ in range(nmax + 3): fib.append(fib[-1] + fib[-2])
print(f"N = {N}; densities: h_0 {sum(h)/len(h):.4f}, L_0 {sum(L)/len(L):.4f}, c {sum(c)/len(c):.4f}; h_0 has 11: {any(h[i] and h[i+1] for i in range(len(h)-1))}")
print(" n | p_h0(n) / F(n+2) (no-11 max) | p_L0(n) / 2^n | p_c(n) / 2^n")
for n in list(range(2, 13)) + [14, 16, 18, 20, 22, nmax]:
    if n > nmax: break
    ph, pL, pc = pn(h, n), pn(L, n), pn(c, n)
    print(f"{n:3d} | {ph:7d} / {fib[n+2]:7d} = {ph/fib[n+2]:.3f} | {pL:7d} / {2**n:8d} = {pL/2**n:.3f} | {pc:7d} / {2**n:8d} = {pc/2**n:.3f}", flush=True)
