"""Negative results on proving exponential growth of the wall-trace section count.

G1  outermost differing bit among same-section prefix pairs, n = 2..NMAX (exact criterion).
G2  sparse prefix families (ones separated by gap >= g) are not section-injective: first collision.
G3  iterated images of length-n rows contract: |F^k({0,1}^n 0^inf)|, k = 0..n, n = 20.
G4  tails beyond n of the 2^n points of F^(-n)(0^inf): distinct count, n <= 14.
G5  GF(2) ANF of K_(n+t)(u; y) in y: coefficient functions affine in u, and the rank of their
    linear parts, n <= 7.
Usage: uv run --no-project --with numpy python refute_knot-theory_growth.py NMAX
"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location(
    "rk", pathlib.Path(__file__).with_name("refute_knot-theory_recheck.py"))
rk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rk)


def step(X):
    return (X >> 1) ^ (X | (X << 1))


def fmt(w, n):
    return format(w, f"0{n}b")[::-1]


def g1(nmax):
    for n in range(2, nmax + 1):
        cls = {}
        for u in range(1 << n):
            cls.setdefault(rk.sig(u, n), []).append(u)
        maxq, ex, big = 0, None, 0
        for mem in cls.values():
            big = max(big, len(mem))
            for i in range(len(mem)):
                for j in range(i + 1, len(mem)):
                    q = (mem[i] ^ mem[j]).bit_length()
                    if q > maxq:
                        maxq, ex = q, (mem[i], mem[j])
        wit = f"{fmt(ex[0], n)} ~ {fmt(ex[1], n)}" if ex else "-"
        print(f"G1 n={n}: classes={len(cls)} max class={big} max outermost difference q={maxq} "
              f"witness (x_1 first) {wit}", flush=True)


def g2(nmax=10):
    for g in (2, 3, 4):
        for n in range(2, nmax + 1):
            fam = [u for u in range(1 << n)
                   if all(b - a >= g for a, b in zip(*(lambda o: (o, o[1:]))(
                       [i for i in range(n) if u >> i & 1])))]
            cls = {}
            for u in fam:
                cls.setdefault(rk.sig(u, n), []).append(u)
            col = [v for v in cls.values() if len(v) > 1]
            if col:
                print(f"G2 gap>={g}: first collision n={n}, |family|={len(fam)}, "
                      f"distinct sections={len(cls)}, witness {fmt(col[0][0], n)} ~ {fmt(col[0][1], n)}",
                      flush=True)
                break
        else:
            print(f"G2 gap>={g}: no collision to n={nmax}")


def g3(n=20):
    S = np.arange(1 << n, dtype=np.uint64)
    sizes = [len(S)]
    for _ in range(n):
        S = np.unique((S >> np.uint64(1)) ^ (S | (S << np.uint64(1))))
        sizes.append(len(S))
    print(f"G3 n={n} |F^k(W_n)| k=0..{n}: {sizes}")
    print(f"G3 step ratios: {[round(sizes[i + 1] / sizes[i], 3) for i in range(n)]}")


def g4(nmax=14, M=400):
    Y = np.zeros((1, M), np.uint8)
    out = []
    for n in range(1, nmax + 1):
        k, Mm = Y.shape
        parts = []
        for a in (0, 1):
            X = np.zeros((k, Mm), np.uint8)
            X[:, 0] = a
            X[:, 1] = Y[:, 0] ^ a
            for m in range(1, Mm - 1):
                X[:, m + 1] = Y[:, m] ^ (X[:, m] | X[:, m - 1])
            parts.append(X[:, :Mm - 1])
        Y = np.concatenate(parts)
        out.append(len({bytes(r[n:]) for r in Y}))
    print(f"G4 distinct tails beyond n of F^(-n)(0), n=1..{nmax} (window {M}): {out}")


def mobius(T, k):
    T = T.copy()
    for i in range(k):
        s = 1 << i
        T = T.reshape(*T.shape[:-1], -1, 2 * s)
        T[..., s:] ^= T[..., :s]
        T = T.reshape(*T.shape[:-2], -1)
    return T


def gf2rank(vecs):
    basis = []
    for v in vecs:
        for b in basis:
            v = min(v, v ^ b)
        if v:
            basis.append(v)
    return len(basis)


def g5(nmax=7):
    for n in range(2, nmax + 1):
        T = 2 * n
        U = np.arange(1 << n, dtype=np.uint64)
        Y = np.arange(1 << T, dtype=np.uint64)
        X = (Y[None, :] << np.uint64(n)) | U[:, None]
        m = np.uint64((1 << (3 * n + 1)) - 1)
        tr = []
        for s in range(n + T):
            if s >= n:
                tr.append((X & np.uint64(1)).astype(np.uint8))
            X = ((X >> np.uint64(1)) ^ (X | (X << np.uint64(1)))) & m
        lin, aff, tot = [], 0, 0
        for t in range(T):
            A = mobius(tr[t][:, :1 << t], t)
            Au = mobius(A.T.copy(), n)
            for f in Au:
                if not f.any():
                    continue
                tot += 1
                idx = np.nonzero(f)[0]
                if all(bin(int(i)).count("1") <= 1 for i in idx):
                    aff += 1
                    lin.append(sum(int(i) for i in idx if i))
        print(f"G5 n={n}: nonzero coefficient functions={tot}, affine in u={aff}, "
              f"rank of linear parts={gf2rank(lin)}", flush=True)


if __name__ == "__main__":
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 11
    g3()
    g4()
    g5()
    g2()
    g1(nmax)
