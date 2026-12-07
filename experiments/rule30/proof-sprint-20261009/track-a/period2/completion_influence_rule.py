"""Influence of one response bit on the left completion, by distance, for a left-permutive rule with a pin (addendum 5,
section 7; the rule-general form of the measurement of addendum 3, completion_dependency.py).

Random responses h(0..n-1) (for rule 30 with the no-11 constraint every realisable response obeys); L(k) = x_(-k)(0)
is built from (c, h) as in prefix_overhang_rule.py; the bit h(j) is flipped and the fraction of samples in which
L(k) changes is printed for k from the first position that depends on h(j) upward, by even and odd offset. Rule 30
is known to give 1/2 at every distance (addendum 3). Usage: completion_influence_rule.py rule phase j n samples"""
import sys, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..", "finite-row-sustain")))
from sustain_sat import truth_table
rule, F, j, n, N = (int(x) for x in sys.argv[1:6])
random.seed(1)
tt = truth_table(rule); g = {(c, r): tt[(0, c, r)] for c in (0, 1) for r in (0, 1)}
cstar = [c for c in (0, 1) if g[(c, 0)] != g[(c, 1)]][0]; R = (cstar + F) % 2
def gb(A, B, mask):
    o = 0
    for (c, r), v in g.items():
        if v: o |= (A if c else ~A) & (B if r else ~B)
    return o & mask
def comp(h, kmax):
    T = 2 * len(h) + 2 + R; mask = (1 << T) - 1
    C0 = sum((((t + F) % 2) << t) for t in range(T)); X1 = sum((h[s] << (2 * s + R)) for s in range(len(h)))
    Bv, A = C0, ((C0 >> 1) ^ gb(C0, X1, mask)) & mask; out = []
    for k in range(1, kmax + 1):
        out.append(A & 1); A, Bv = ((A >> 1) ^ gb(A, Bv, mask)) & mask, A
    return out
kmax = 2 * n - 1; flips = [0] * kmax
for _ in range(N):
    h = [random.randint(0, 1) for _ in range(n)]
    if rule == 30:
        for s in range(1, n):
            if h[s] and h[s - 1]: h[s] = 0
    a = comp(h, kmax); h2 = list(h); h2[j] ^= 1; b = comp(h2, kmax)
    for k in range(kmax):
        if a[k] != b[k]: flips[k] += 1
k0 = 2 * j + 1 + R
print(f"rule {rule} phase {F}: influence of h({j}) on L(k), {N} samples, n = {n}; first dependent position k0 = {k0}")
print("  even offsets k = k0, k0+2, ...: " + " ".join(f"{flips[k - 1] / N:.2f}" for k in range(k0, kmax + 1, 2)))
print("  odd offsets  k = k0+1, k0+3, ...: " + " ".join(f"{flips[k - 1] / N:.2f}" for k in range(k0 + 1, kmax + 1, 2)))
