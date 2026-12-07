"""Independent re-check of attempt-knot-theory.md (Angle E).

Written without reading knot_bridges.py. Conventions: zero-wall half-line, x_j = s(0,-j), j >= 1,
s(t,0) = 0. Rule 30: s(t+1,i) = s(t,i-1) XOR (s(t,i) OR s(t,i+1)). As an int with bit j-1 = x_j:
F(X) = (X >> 1) ^ (X | (X << 1)); cell -1 reads x_2 ^ x_1 since x_0 = 0.

Parts:
  E1  entropy of F: cell-1 trace hits all 2^n words (lower bound log 2).
  E2  R1(p,q) = (q, T(q,p)), R2(p,q) = (T(p,q), p) image sizes and YBE violation counts, n = 1..7,
      plus a local (non-cyclic) YBE violation that embeds in every cyclic n >= its window.
  E3  exact section counts of the wall-trace automorphism by the criterion
      F^n(uy)_(1..2n) equal for all y in {0,1}^(2n), iterated over class representatives
      (g|_(ua) = (g|_u)|_a), plus a brute-force trace comparison for n <= 5.
  E4  recurrence screen on the counts.
Usage: uv run --no-project --with numpy python refute_knot-theory_recheck.py NMAX
"""
import hashlib
import itertools
import sys

import numpy as np


def F(X, width):
    m = (1 << width) - 1
    return ((X >> 1) ^ (X | (X << 1))) & m


def trace(x_bits, T, width):
    X, out = x_bits, []
    for _ in range(T):
        out.append(X & 1)
        X = F(X, width)
    return out


def e1(nmax=14):
    for n in range(1, nmax + 1):
        seen = set()
        for x in range(1 << n):
            seen.add(tuple(trace(x, n, n + 1)))
        assert len(seen) == 1 << n, n
    print(f"E1 cell-1 trace of length n takes all 2^n values, n=1..{nmax}: PASS (h_top(F) >= log 2)")


def T_col(a, b, n):
    a1 = ((a >> 1) | ((a & 1) << (n - 1)))  # a[t+1], cyclic
    return a1 ^ (a | b)


def e2(nmax=7):
    for n in range(1, nmax + 1):
        N = 1 << n
        A = np.arange(N, dtype=np.int64)
        P, Q = np.meshgrid(A, A, indexing="ij")
        P, Q = P.ravel(), Q.ravel()
        r1 = (Q, T_col(Q, P, n))
        r2 = (T_col(P, Q, n), P)
        im1 = len(np.unique(r1[0] * N + r1[1]))
        im2 = len(np.unique(r2[0] * N + r2[1]))
        line = f"E2 n={n}: |im R1|={im1} |im R2|={im2} 3^n={3**n}"
        assert im1 == im2 == 3 ** n
        if n <= 7:
            x, y, z = [g.ravel() for g in np.meshgrid(A, A, A, indexing="ij")]
            for name, R in (("R1", lambda p, q: (q, T_col(q, p, n))),
                            ("R2", lambda p, q: (T_col(p, q, n), p))):
                a, b = R(x, y); c = z                      # R12
                b, c = R(b, c)                             # R23
                a, b = R(a, b)                             # R12
                lhs = (a, b, c)
                a, (b, c) = x, R(y, z)                     # R23
                a, b = R(a, b)                             # R12
                b, c = R(b, c)                             # R23
                bad = int(np.sum((lhs[0] != a) | (lhs[1] != b) | (lhs[2] != c)))
                line += f" {name} YBE violations={bad}/{N**3}"
        print(line)


def e2_local():
    """Non-cyclic columns on t = 0..W-1; component t of each YBE side reads a bounded window.
    Search for (x,y,z) and t0 where both sides are defined (window inside range) and differ."""
    W = 6
    def T_lin(a, b):  # defined on t = 0..len-2
        return [a[t + 1] ^ (a[t] | b[t]) for t in range(len(a) - 1)]
    def R1(p, q):
        return q[:len(q) - 1], T_lin(q, p)
    for bits in itertools.product((0, 1), repeat=3 * W):
        x, y, z = list(bits[:W]), list(bits[W:2 * W]), list(bits[2 * W:])
        a, b = R1(x, y); c = z[:len(b)]
        b, c = R1(b, c); a = a[:len(b)]
        a, b = R1(a, b); c = c[:len(b)]
        L = (a, b, c)
        a = x
        b, c = R1(y, z); a = a[:len(b)]
        a, b = R1(a, b); c = c[:len(b)]
        b, c = R1(b, c); a = a[:len(b)]
        R = (a, b, c)
        k = min(len(L[0]), len(R[0]))
        if any(L[i][t] != R[i][t] for i in range(3) for t in range(k)):
            print(f"E2-local R1 YBE violation on non-cyclic columns of length {W}: "
                  f"x={x} y={y} z={z}; every component read lies in t=0..{W-1}, so it embeds "
                  f"in every cyclic n >= {W}")
            return
    print(f"E2-local: no violation at W={W}")


def sig(u, n):
    """Signature of section g|_u: F^n(u y)_(1..2n) for all y in {0,1}^(2n)."""
    width = 3 * n
    y = np.arange(1 << (2 * n), dtype=np.uint64)
    X = (y << np.uint64(n)) | np.uint64(u)
    m = np.uint64((1 << width) - 1)
    for _ in range(n):
        X = ((X >> np.uint64(1)) ^ (X | (X << np.uint64(1)))) & m
    X &= np.uint64((1 << (2 * n)) - 1)
    return hashlib.sha256(X.astype(np.uint32 if n <= 16 else np.uint64).tobytes()).hexdigest()


def e3(nmax):
    reps = {"": 0}  # prefix string -> int with bit j-1 = x_j
    counts = [1]
    for n in range(1, nmax + 1):
        new = {}
        for p, u in reps.items():
            for a in (0, 1):
                uu = u | (a << (n - 1))
                s = sig(uu, n)
                if s not in new:
                    new[s] = (p + str(a), uu)
        reps = {p: uu for p, uu in new.values()}
        counts.append(len(reps))
        print(f"E3 n={n}: distinct sections = {len(reps)}", flush=True)
    return counts


def e3_brute(nmax=5, depth=14):
    out = []
    for n in range(nmax + 1):
        classes = set()
        for u in range(1 << n):
            key = []
            for y in range(1 << depth):
                X = u | (y << n)
                key.append(tuple(trace(X, n + depth, n + depth + 1)[n:]))
            classes.add(tuple(key))
        out.append(len(classes))
    print(f"E3-brute trace comparison to depth {depth}, n=0..{nmax}: {out}")
    return out


def e4(c):
    hits = []
    for order in range(1, 5):
        for coef in itertools.product(range(-2, 3), repeat=order):
            for const in (0,) + tuple(range(-3, 4)):
                if all(c[i] == sum(coef[k] * c[i - 1 - k] for k in range(order)) + const
                       for i in range(order, len(c))):
                    hits.append((order, coef, const))
    print(f"E4 integer recurrences order<=4, coef in [-2,2], const in [-3,3], fitting all terms: {hits}")
    r = [c[i] / c[i - 1] for i in range(5, len(c))]
    print(f"E4 ratios n=5..: {[round(v, 4) for v in r]}")


if __name__ == "__main__":
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    e1()
    e2()
    e2_local()
    b = e3_brute()
    c = e3(nmax)
    assert c[: len(b)] == b, (c, b)
    print("E3 criterion vs brute trace comparison: PASS")
    print(f"E3 counts n=0..{nmax}: {c}")
    e4(c)
