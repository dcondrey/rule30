"""Algebraic normal form over GF(2) of the sideways completion L_g(k) = x_(-k)(0) in the free bits g(s) = x_(-1)(2s)
of the pinned pair (column 0 = t mod 2, column -1 = (g(0), 1, g(1), 1, ...)), the left-only setting of addendum 2.

For each k the truth table over g(0..nv-1) is computed by the left-permutive recurrence
x_(-k-1)(t) = x_(-k)(t+1) XOR (x_(-k)(t) OR x_(-k+1)(t)) and Moebius-transformed; printed are the number of monomials,
the degree, the variables involved, the variables that occur linearly, whether the function is permutive in its newest variable (that variable occurs in
its linear monomial only) and the constant term. Pre-registered reading:
a bounded degree, a sparse support or a linear structure beyond the newest variable would give an algebraic handle on
the left-only statement (no finite left row keeps the odd-time pin); generic growth of degree and support kills that
route at this size. Usage: completion_anf.py nv kmax"""
import sys, itertools
nv, kmax = int(sys.argv[1]), int(sys.argv[2])
def completion(g, kmax):
    T = 2 * len(g)
    col = [[t % 2 for t in range(T)], [g[t // 2] if t % 2 == 0 else 1 for t in range(T)]]
    L = [None, col[1][0]]
    for k in range(1, kmax):
        a, b = col[-2], col[-1]
        new = [b[t + 1] ^ (b[t] | a[t]) for t in range(len(b) - 1)]
        col.append(new); L.append(new[0])
    return L
def anf(tt, n):
    tt = list(tt)
    for i in range(n):
        for x in range(1 << n):
            if x & (1 << i): tt[x] ^= tt[x ^ (1 << i)]
    return [m for m in range(1 << n) if tt[m]]
tables = {k: [0] * (1 << nv) for k in range(1, kmax + 1)}
for g in itertools.product((0, 1), repeat=nv):
    L = completion(list(g), kmax); x = sum(b << i for i, b in enumerate(g))
    for k in range(1, kmax + 1): tables[k][x] = L[k]
for k in range(1, kmax + 1):
    mons = anf(tables[k], nv)
    deg = max((bin(m).count("1") for m in mons), default=0)
    used = sorted(set(i for m in mons for i in range(nv) if m >> i & 1))
    lin = [i for i in range(nv) if (1 << i) in mons]
    newest = used[-1]; perm = (1 << newest) in mons and not any(m >> newest & 1 and m != (1 << newest) for m in mons)
    print(f"k={k:2d}: {len(mons):4d} monomials, degree {deg}, variables g{used[0]}..g{used[-1]} ({len(used)}), linear in {lin}, "
          f"permutive in the newest g{newest}: {'yes' if perm else 'no'}, constant {1 if 0 in mons else 0}")
