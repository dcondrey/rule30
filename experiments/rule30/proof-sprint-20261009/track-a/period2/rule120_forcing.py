"""Forcing algebra of the left completion for a left-permutive rule under the alternating column (task 4).

For f = l XOR g(c, r) the left input is l = o XOR g(c, r), so x_{-k}(t) = x_{-k+1}(t+1) XOR g(x_{-k+1}(t), x_{-k+2}(t))
with x_0(t) = t mod 2 and x_1 the half-line's column 1. For random column-1 sequences (both parities of t, since
for Rule 120 the odd-time values are the ones read: g(c, r) = c AND r vanishes at even t where c = 0) this reports
every cell x_{-k}(t), k <= kmax, t <= tmax, that takes one value over all samples (a forced cell), and the forced
cells of the row t = 0, which bound the overhang: a row supported in [-W, W] needs x_{-k}(0) = 0 for k > W, so a
forced 1 at x_{-k}(0) for every k in some residue class would bound K(W) by the class spacing (PERIOD2_DECISION.md
addendum 3). Usage: rule120_forcing.py rule kmax tmax samples"""
import sys, random
rule, kmax, tmax, N = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
g = {(c, r): ((rule >> (2 * c + r)) & 1) for c in (0, 1) for r in (0, 1)}   # f(0,c,r) = g(c,r)
assert all(((rule >> (4 + 2 * c + r)) & 1) == 1 ^ g[(c, r)] for c in (0, 1) for r in (0, 1)), "not left-permutive l XOR g"
T = kmax + tmax + 2
rng = random.Random(5)
seen = {}
for _ in range(N):
    cols = {0: [t % 2 for t in range(T)], 1: [rng.randint(0, 1) for _ in range(T)]}
    for k in range(1, kmax + 1):
        prev1, prev2 = cols[1 - k], cols[2 - k]
        cols[1 - k - 1 + 1 - 1] = None  # placeholder to keep dict keys clear
        col = [prev1[t + 1] ^ g[(prev1[t], prev2[t])] for t in range(T - k)]
        cols[-k] = col
    for k in range(1, kmax + 1):
        for t in range(min(tmax + 1, T - k)):
            seen.setdefault((k, t), set()).add(cols[-k][t])
forced = sorted((k, t, next(iter(v))) for (k, t), v in seen.items() if len(v) == 1)
print(f"rule {rule}: g(c,r) table {g}; {N} random column-1 samples; forced cells (k, t, value) for k <= {kmax}, t <= {tmax}:")
by_k = {}
for k, t, v in forced: by_k.setdefault(k, []).append((t, v))
for k in sorted(by_k): print(f"  x_(-{k})(t): " + " ".join(f"t={t}:{v}" for t, v in by_k[k]))
row0 = [(k, v) for k, t, v in forced if t == 0]
print("forced cells of the row t = 0:", row0)
