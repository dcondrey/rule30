"""Checks for the unboundedness lemma in refute-knot-theory.md.

U1  outward edge: for every nonzero u of length <= 14 with last 1 at p, F^t(u 0^inf) has last 1
    at exactly p + t, t = 0..20.
U2  at depth n the prefixes 0^n and 0^(p-1) 1 0^(n-p), p = 1..n, lie in n+1 distinct section
    classes (exact criterion), n = 1..10.
U3  diagnostic: number of distinct F^n(u 0^inf) over u in {0,1}^n versus the exact section count.
Usage: uv run --no-project --with numpy python refute_knot-theory_unbounded.py
"""
import importlib.util
import pathlib

spec = importlib.util.spec_from_file_location(
    "rk", pathlib.Path(__file__).with_name("refute_knot-theory_recheck.py"))
rk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rk)

EXACT = [1, 2, 4, 7, 12, 21, 35, 60, 100, 168, 279, 465, 775]


def step(X):
    return (X >> 1) ^ (X | (X << 1))


def u1(L=14, T=20):
    for u in range(1, 1 << L):
        X, p = u, u.bit_length()
        for t in range(T + 1):
            assert X.bit_length() == p + t, (u, t)
            X = step(X)
    print(f"U1 last 1 of F^t(u) is at p+t for all nonzero u of length <= {L}, t <= {T}: PASS")


def u2(nmax=10):
    for n in range(1, nmax + 1):
        us = [0] + [1 << (p - 1) for p in range(1, n + 1)]
        sigs = {rk.sig(u, n) for u in us}
        assert len(sigs) == n + 1, n
    print(f"U2 0^n and 0^(p-1)10^(n-p) give n+1 distinct sections, n = 1..{nmax}: PASS")


def u3(nmax=12):
    row = []
    for n in range(nmax + 1):
        imgs = set()
        for u in range(1 << n):
            X = u
            for _ in range(n):
                X = step(X)
            imgs.add(X)
        row.append(len(imgs))
    print(f"U3 |{{F^n(u 0^inf)}}| n=0..{nmax}: {row}")
    print(f"U3 exact section counts        : {EXACT[:nmax + 1]}")


if __name__ == "__main__":
    u1()
    u2()
    u3()
