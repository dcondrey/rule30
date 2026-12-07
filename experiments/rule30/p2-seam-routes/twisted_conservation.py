"""T3 of PREREGISTRATION.md: spatially twisted local additive conservation laws.

For an elementary CA, window m and a p-th root of unity omega, solve
    rho(y_0..y_(m-1)) - rho(x_1..x_m) = J(x_0..x_m) - omega J(x_1..x_(m+1))
over every word x_0..x_(m+1), by exact rank over GF(q). The density dimension
d = (unknowns - rank) - [p == 1]; the trivial part is 2^(m-1) for every omega.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
PRIMES = (1000000009, 1000000033)


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    f = 2
    while f * f <= n:
        if n % f == 0:
            return False
        f += 1
    return True


def prime_factors(n: int) -> list[int]:
    out, f = [], 2
    while f * f <= n:
        if n % f == 0:
            out.append(f)
            while n % f == 0:
                n //= f
        f += 1
    if n > 1:
        out.append(n)
    return out


def root_of_unity(p: int, q: int) -> int:
    if (q - 1) % p:
        raise ValueError(f"{p} does not divide {q}-1")
    rs = prime_factors(p)
    for a in range(2, q):
        w = pow(a, (q - 1) // p, q)
        if all(pow(w, p // r, q) != 1 for r in rs):
            return w
    raise AssertionError("no root found")


def local(rule: int, a: int, b: int, c: int) -> int:
    return (rule >> (4 * a + 2 * b + c)) & 1


def system(rule: int, m: int, w: int, q: int) -> np.ndarray:
    """Rows: words x_0..x_(m+1), MSB = x_0. Columns: rho (2^m) then J (2^(m+1))."""
    n_rho, n_j = 1 << m, 1 << (m + 1)
    A = np.zeros((1 << (m + 2), n_rho + n_j), dtype=np.int64)
    for word in range(1 << (m + 2)):
        x = [(word >> (m + 1 - i)) & 1 for i in range(m + 2)]
        y = 0
        for j in range(m):
            y = (y << 1) | local(rule, x[j], x[j + 1], x[j + 2])
        mid = (word >> 1) & (n_rho - 1)
        left = word >> 1
        right = word & (n_j - 1)
        A[word, y] += 1
        A[word, mid] -= 1
        A[word, n_rho + left] -= 1
        A[word, n_rho + right] += w
    return A % q


def rank_mod(A: np.ndarray, q: int) -> int:
    A = A.copy()
    rows, cols = A.shape
    r = 0
    for c in range(cols):
        if r == rows:
            break
        nz = np.nonzero(A[r:, c])[0]
        if nz.size == 0:
            continue
        piv = r + int(nz[0])
        if piv != r:
            A[[r, piv]] = A[[piv, r]]
        inv = pow(int(A[r, c]), q - 2, q)
        A[r] = (A[r] * inv) % q
        below = r + 1 + np.nonzero(A[r + 1 :, c])[0]
        if below.size:
            f = A[below, c][:, None]
            A[below] = (A[below] - (f * A[r]) % q) % q
        r += 1
    return r


def density_dim(rule: int, m: int, p: int, q: int) -> int:
    w = root_of_unity(p, q) if p > 1 else 1
    A = system(rule, m, w, q)
    return A.shape[1] - rank_mod(A, q) - (1 if p == 1 else 0)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mmax", type=int, default=10)
    ap.add_argument("--out", type=pathlib.Path, default=HERE / "twisted-conservation.json")
    args = ap.parse_args()
    for q in PRIMES:
        assert is_prime(q) and (q - 1) % 24 == 0, q
    q = PRIMES[0]

    controls = []
    for rule, p, expect in ((30, 1, lambda m: 1 << (m - 1)),
                            (184, 1, lambda m: (1 << (m - 1)) + 1),
                            (204, 1, lambda m: 1 << m),
                            (204, 4, lambda m: 1 << m),
                            (204, 3, lambda m: 1 << m),
                            (236, 4, lambda m: (1 << (m - 1)) + max(m - 1, 0))):
        for m in range(1, 5 if rule == 236 else 7):
            d = density_dim(rule, m, p, q)
            ok = d == expect(m)
            controls.append({"rule": rule, "p": p, "m": m, "d": d, "expected": expect(m), "ok": ok})
            print(f"control rule {rule} p={p} m={m}: d={d} expected {expect(m)} {'ok' if ok else 'FAIL'}", flush=True)
            if not ok:
                args.out.write_text(json.dumps({"controls": controls, "stopped": "control failed"}, indent=1) + "\n")
                sys.exit(1)

    results = []
    for m in range(1, args.mmax + 1):
        for p in (1, 2, 3, 4, 6, 8):
            t0 = time.time()
            d = density_dim(30, m, p, q)
            row = {"m": m, "p": p, "q": q, "d": d, "trivial": 1 << (m - 1), "excess": d - (1 << (m - 1)),
                   "seconds": round(time.time() - t0, 1)}
            if row["excess"]:
                row["d_second_prime"] = density_dim(30, m, p, PRIMES[1])
            results.append(row)
            print(json.dumps(row), flush=True)
            args.out.write_text(json.dumps({"controls": controls, "rule30": results}, indent=1) + "\n")


if __name__ == "__main__":
    main()
