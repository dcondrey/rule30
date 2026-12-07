"""Exact finite-memory controls for Lemma A's cocycle. Unknowns: s_j(w),
j in Z/q, w in {0,1}^m. Equations for every z in {0,1}^(m+2):
  s_j(G(z)[0:m]) = sign(z) * s_(j-1)(z[0:m]).
Reports the solution-space dimension (rank via sympy over Q) for
sign = chi (Rule 30), sign = +1 (control: constants survive), and
sign = -chi (twisted control). Also beta with beta^3 = beta + 2."""
import itertools, sympy as sp

def G(z):  # characteristic map on a finite word, output length len(z)-2
    return tuple(z[i] ^ (z[i + 1] | z[i + 2]) for i in range(len(z) - 2))

def dim(m, q, sgn):
    idx = {}
    for j in range(q):
        for w in itertools.product((0, 1), repeat=m):
            idx[(j, w)] = len(idx)
    rows = []
    for j in range(q):
        for z in itertools.product((0, 1), repeat=m + 2):
            r = [0] * len(idx)
            r[idx[(j, G(z))]] += 1
            r[idx[((j - 1) % q, z[:m])]] -= sgn(z)
            rows.append(r)
    return len(idx) - sp.Matrix(rows).rank()

chi = lambda z: -1 if (z[0] | z[1]) else 1
for m in range(1, 7):
    for q in (1, 2, 3, 4):
        print(f"m={m} q={q} dim[chi]={dim(m, q, chi)} "
              f"dim[+1]={dim(m, q, lambda z: 1)} dim[-chi]={dim(m, q, lambda z: -chi(z))}")
b = sp.nsolve(sp.Symbol('b')**3 - sp.Symbol('b') - 2, 1.5)
print("beta =", b, " sqrt(5) =", sp.sqrt(5).evalf())
