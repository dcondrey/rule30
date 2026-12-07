"""Follow-up checks for refute-knot-theory.md.

X1  the non-cyclic R1 YBE witness (x=y=000000, z=000010), embedded as the first 6 symbols of a
    cyclic word of length n (rest zero), violates YBE for R1 and R2 at n = 6..12.
X2  conjugacy c o F = sigma o c on the zero-wall half-line, checked on all words of length 16.
X3  tail-only recurrence screen on the exact section counts (n >= 5), order <= 5.
Usage: uv run --no-project --with numpy python refute_knot-theory_extra.py C0 C1 ... (exact counts)
"""
import itertools
import sys


def T(a, b, n):
    return (((a >> 1) | ((a & 1) << (n - 1))) ^ (a | b))


def ybe_holds(R, x, y, z):
    a, b = R(x, y); b, c = R(b, z); a, b = R(a, b)
    p, q = R(y, z); x2, p = R(x, p); p, q = R(p, q)
    return (a, b, c) == (x2, p, q)


def x1():
    z = 1 << 4  # z_4 = 1, bit t = z[t]
    for n in range(6, 13):
        R1 = lambda p, q: (q, T(q, p, n))
        R2 = lambda p, q: (T(p, q, n), p)
        print(f"X1 n={n}: R1 YBE holds={ybe_holds(R1, 0, 0, z)} R2 YBE holds={ybe_holds(R2, 0, 0, z)}")


def x2(N=16):
    W = N + 2
    m = (1 << W) - 1
    F = lambda X: ((X >> 1) ^ (X | (X << 1))) & m
    def tr(X, L):
        out = []
        for _ in range(L):
            out.append(X & 1); X = F(X)
        return out
    L = N - 2
    for x in range(1 << N):
        assert tr(F(x), L) == tr(x, L + 1)[1:]
    print(f"X2 c(F(x))_(0..{L-1}) = c(x)_(1..{L}) for all x of length {N}: PASS")


def x3(c, start=5):
    hits = []
    for order in range(1, 6):
        for coef in itertools.product(range(-3, 4), repeat=order):
            for const in range(-5, 6):
                if all(c[i] == sum(coef[k] * c[i - 1 - k] for k in range(order)) + const
                       for i in range(max(start, order), len(c))):
                    free = len(c) - max(start, order)
                    hits.append((order, coef, const, f"{free} terms checked"))
    print(f"X3 recurrences on n>={start}, order<=5, coef in [-3,3], const in [-5,5]: "
          f"{[h for h in hits if int(h[3].split()[0]) > h[0] + 1]}")


if __name__ == "__main__":
    x1()
    x2()
    x3([int(v) for v in sys.argv[1:]])
