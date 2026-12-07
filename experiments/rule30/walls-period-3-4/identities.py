"""Exact zero-phase sample identities for the driven right half-line at 001, 011, 0011, 0001 (and 0111 as check).

Usage: uv run --offline --no-project --with numpy python identities.py
Row y: cell j in bit j-1. U_b(y) = ((y << 1) | b) ^ (y | (y >> 1)); a block from phase 0 of the word
w = w_0..w_(p-1) is G_w = U_(w_(p-1)) o ... o U_(w_0). For each cyclic rotation of each word, the next block's
phase-0 sample G_w(y) mod 2 depends on cells 1..p+1 only; it is 1_H(y) with H a set of residues mod 2^(p+1).
The script gives H (minimised to the cells it actually reads), the GF(2) algebraic normal form, and checks the
identity on every y < 2^20 against the unbounded update. Writes identities.json.
"""
import json
import numpy as np

WORDS = ["001", "011", "0011", "0001", "0111"]
NB = 20


def U(y, b):
    return ((y << 1) | b) ^ (y | (y >> 1))


def G(y, w):
    for b in w:
        y = U(y, b)
    return y


def rotations(w):
    return sorted({w[i:] + w[:i] for i in range(len(w))})


def anf(tt, m):
    a = list(tt)
    for i in range(m):
        for x in range(1 << m):
            if x >> i & 1:
                a[x] ^= a[x ^ (1 << i)]
    terms = []
    for x in range(1 << m):
        if a[x]:
            terms.append("1" if x == 0 else "".join(f"x{i+1}" for i in range(m) if x >> i & 1))
    return " + ".join(terms) if terms else "0"


def cover(H, m):
    """Prime implicants (Quine-McCluskey) and a greedy irredundant cover; cubes as strings over x1..xm, '-' free."""
    on = set(H)
    cubes = {(y, 0) for y in on}  # (value, dontcare mask)
    primes = set()
    while cubes:
        nxt = set(); used = set()
        for a in cubes:
            for i in range(m):
                if a[1] >> i & 1:
                    continue
                b = (a[0] ^ (1 << i), a[1])
                if b in cubes:
                    nxt.add((a[0] & ~(1 << i), a[1] | (1 << i))); used.add(a); used.add(b)
        primes |= cubes - used
        cubes = nxt
    def covers(c):
        return {y for y in on if (y & ~c[1]) == c[0]}
    left = set(on); chosen = []
    for c in sorted(primes, key=lambda c: -len(covers(c))):
        if covers(c) & left:
            chosen.append(c); left -= covers(c)
    def fmt(c):
        return "".join("-" if c[1] >> i & 1 else str(c[0] >> i & 1) for i in range(m))
    return [fmt(c) for c in chosen]


def table(w):
    p = len(w); m = p + 1
    bw = [int(c) for c in w]
    tt = [G(y, bw) & 1 for y in range(1 << m)]
    # cells actually read
    reads = [i for i in range(m) if any(tt[y] != tt[y ^ (1 << i)] for y in range(1 << m))]
    mm = max(reads) + 1 if reads else 0
    H = [y for y in range(1 << mm) if tt[y]]
    return tt, reads, mm, H


def verify(w, H, mm):
    bw = [int(c) for c in w]
    y = np.arange(1 << NB, dtype=np.uint64)
    g = y.copy()
    for b in bw:
        g = ((g << np.uint64(1)) | np.uint64(b)) ^ (g | (g >> np.uint64(1)))
    lhs = (g & np.uint64(1)).astype(bool)
    rhs = np.isin(y & np.uint64((1 << mm) - 1), np.array(H, dtype=np.uint64)) if H else np.zeros_like(lhs)
    # spot check against python ints including a long random tail
    import random
    rnd = random.Random(7)
    for _ in range(2000):
        v = rnd.getrandbits(200)
        assert (G(v, bw) & 1) == (1 if (v & ((1 << mm) - 1)) in set(H) else 0)
    return int((lhs != rhs).sum())


if __name__ == "__main__":
    out = {}
    for word in WORDS:
        entry = {}
        for r in rotations(word):
            if r[0] != "0":
                continue  # zero phases are exactly the rotations starting with 0
            tt, reads, mm, H = table(r)
            bad = verify(r, H, mm)
            ttm = [tt[y] for y in range(1 << mm)]
            entry[r] = dict(cells_read=[i + 1 for i in reads], modulus=1 << mm, H=H,
                            H_bits_x1_first=[format(h, f"0{mm}b")[::-1] for h in H],
                            anf=anf(ttm, mm), cubes_x1_first=cover(H, mm), mismatches_below_2_20=bad)
            print(word, r, "reads", [i + 1 for i in reads], f"mod 2^{mm}", "H =", H, "| cubes (x1 first):", cover(H, mm), "| bad", bad)
        out[word] = entry
    assert out["0111"]["0111"]["H"] == [8, 16, 24], "phase convention does not reproduce the 0111 trigger identity"
    json.dump(out, open("identities.json", "w"), indent=1)
    print("0111 trigger identity reproduced: H = {8,16,24} mod 32")
