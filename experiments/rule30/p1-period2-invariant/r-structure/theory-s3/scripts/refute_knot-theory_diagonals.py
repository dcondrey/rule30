"""Diagonal form of the triangle signature, the wall-free lower bound, and the block-code probes.

Diagonals: D_k(t) = F^t(u)_(k-t), D_k(0) = x_k, D_k(t) = 0 for t >= k (wall), and
D_k(t+1) = D_k(t) XOR (D_(k-1)(t) OR D_(k-2)(t)). E_k = D_k OR D_(k-1), pointwise, length k.

D1  (D_n, E_n) has as many distinct values as the triangle signature (B, C masked), n = 1..NA,
    all prefixes; and #D_n = 2 #E_(n-1).
D2  W(T) = distinct wall-free hypotenuse prefixes D_n(0..T-1), T = floor((n+1)/2), all prefixes.
D3  pure L-bit block codes u = w_1 .. w_m (w_1 at the wall): surviving injective codes per m.
D4  same codes behind a fixed inner guard of length m L (all zero, or seeded random bits).
Usage: uv run --no-project python refute_knot-theory_diagonals.py [NA] [NW]
"""
import itertools
import random
import sys


def diags(u, n):
    D = [(), ()]
    for k in range(1, n + 1):
        a, b = D[-1], D[-2]
        seq = [(u >> (k - 1)) & 1]
        for t in range(k - 1):
            o = (a[t] if t < len(a) else 0) | (b[t] if t < len(b) else 0)
            seq.append(seq[-1] ^ o)
        D.append(tuple(seq))
    return D


def de(u, n):
    D = diags(u, n)
    Dn, Dm = D[-1], D[-2]
    return Dn, tuple(Dn[t] | (Dm[t] if t < len(Dm) else 0) for t in range(n))


def tsig(u, n):
    rows, X = [], u
    for _ in range(n):
        rows.append(X)
        X = (X >> 1) ^ (X | (X << 1))

    def cell(t, j):
        return 0 if j <= 0 else (rows[t] >> (j - 1)) & 1

    B = tuple(cell(t, n - t) for t in range(n))
    C = tuple(-1 if B[t - 1] else cell(t - 1, n - t) for t in range(1, n + 1))
    return B, C


def d1(na):
    known = [1, 2, 4, 7, 12, 21, 35, 60, 100, 168, 279, 465, 775, 1291, 2157, 3605, 6016]
    ne_prev = None
    for n in range(1, na + 1):
        S, SD, SE, ST = set(), set(), set(), set()
        for u in range(1 << n):
            d, e = de(u, n)
            S.add((d, e))
            SD.add(d)
            SE.add(e)
            ST.add(tsig(u, n))
        assert len(S) == len(ST) == known[n], (n, len(S), len(ST))
        if ne_prev is not None:
            assert len(SD) == 2 * ne_prev, (n, len(SD), ne_prev)
        ne_prev = len(SE)
        print(f"D1 n={n}: count={len(S)} #D_n={len(SD)} #E_n={len(SE)}", flush=True)
    print(f"D1 (D_n,E_n) count == triangle count == exact, and #D_n == 2 #E_(n-1), n = 1..{na}: PASS")


def d2(nw):
    out = []
    for n in range(1, nw + 1, 2):
        T = (n + 1) // 2
        out.append(len({diags(u, n)[-1][:T] for u in range(1 << n)}))
    print(f"D2 W(T), T = 1..{len(out)}: {out}")
    print("D2 ratios: " + " ".join(f"{out[i] / out[i - 1]:.4f}" for i in range(1, len(out))), flush=True)


def injective(code, L, m, guard):
    p = len(guard[m])
    g = int(guard[m][::-1], 2) if p else 0
    seen = set()
    for bl in itertools.product(code, repeat=m):
        u = g
        for i, b in enumerate(bl):
            u |= b << (p + i * L)
        s = tsig(u, p + m * L)
        if s in seen:
            return False
        seen.add(s)
    return True


def sweep(label, L, r, M, guard):
    cands = list(itertools.combinations(range(1 << L), r))
    print(f"{label} L={L} r={r}: {len(cands)} codes", flush=True)
    for m in range(1, M + 1):
        cands = [c for c in cands if injective(c, L, m, guard)]
        n = len(guard[m]) + m * L
        print(f"{label} L={L} r={r} m={m} n={n}: {len(cands)} injective, first {cands[:4]}", flush=True)
        if not cands:
            break


if __name__ == "__main__":
    na = int(sys.argv[1]) if len(sys.argv) > 1 else 16
    nw = int(sys.argv[2]) if len(sys.argv) > 2 else 19
    d1(na)
    d2(nw)
    L = 4
    none = {m: "" for m in range(8)}
    sweep("D3 no guard", L, 4, 5, none)
    sweep("D3 no guard", L, 5, 4, none)
    zero = {m: "0" * (m * L) for m in range(8)}
    rng = random.Random(20260918)
    rand = {m: "".join(rng.choice("01") for _ in range(m * L)) for m in range(8)}
    sweep("D4 zero guard", L, 4, 5, zero)
    sweep("D4 random guard", L, 4, 5, rand)
