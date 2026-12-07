"""Independent checks of the level telescope and of cross_levels.c.

1. Exhaustive: every +-1 word of length 2^m, m = 1..4, satisfies
   I(w) = 2^m + sum_j Lambda(m, j), with D, A computed by direct summation
   (not by the four-coordinate law).
2. Centre column, shells K = 10..20: P(K, j), Y(K, j) recomputed with numpy by
   direct summation over reshaped blocks and compared with cross_levels.c.
3. I_K for K = 10..28: cross_levels.c direct energy and telescope sum against
   I recorded in ../shell-maximum-o-n/shell-screen.json (direct squaring there).
4. Top-level coupling Y(K, K-1) against Y in ../shell-maximum-o-n/seam-profile.json.
5. Controls with closed forms: all-ones I = N(N+1)(2N+1)/6; Thue-Morse
   P = Y = 0 for j >= 1 and I = N/2.
"""
import itertools
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
WDR = REPO / "experiments/attack-series/frontier_attack/a20_deep_simulation/ref/wdr_billion.bin"
WITNESS = "11011100110001011001001110101"


def load_levels(path):
    L, I = {}, {}
    for line in open(path):
        f = line.split()
        if f[0] == "L":
            L[(int(f[1]), int(f[2]))] = (int(f[3]), int(f[4]))
        else:
            I[int(f[1])] = int(f[2])
    return L, I


def direct_I(w):
    s = tot = 0
    for x in w:
        s += x
        tot += s * s
    return tot


def telescope_I(w):
    n = len(w)
    total = n
    j = 1
    while j < n:  # child length j, pairs of length 2j
        for p in range(0, n, 2 * j):
            u, v = w[p:p + j], w[p + j:p + 2 * j]
            Du = sum(u)
            Av = sum(sum(v[:r + 1]) for r in range(j))
            total += j * Du * Du + 2 * Du * Av
        j *= 2
    return total


def fail(msg):
    print("FAIL:", msg)
    sys.exit(1)


def main():
    words = 0
    for m in range(1, 5):
        for w in itertools.product((1, -1), repeat=1 << m):
            words += 1
            if direct_I(w) != telescope_I(list(w)):
                fail(f"telescope on {w}")
    print(f"1. telescope exhaustive on {words} words of length 2,4,8,16: 0 failures")

    L, I = load_levels(HERE / "levels/centre.txt")
    raw = np.memmap(WDR, dtype=np.uint8, mode="r")[239:239 + (1 << 21) // 8]
    bits = np.unpackbits(raw)
    if "".join(map(str, bits[:29])) != WITNESS:
        fail("witness")
    x = bits.astype(np.int64) * 2 - 1
    checked = 0
    for K in range(10, 21):
        sh = x[1 << K:1 << (K + 1)]
        for j in range(K):
            n = 1 << j
            blocks = sh.reshape(-1, 2, n)
            Du = blocks[:, 0, :].sum(axis=1)
            Av = np.cumsum(blocks[:, 1, :], axis=1).sum(axis=1)
            Pp = int(n * (Du.astype(object) ** 2).sum())
            Yp = int(2 * (Du.astype(object) * Av.astype(object)).sum())
            if (Pp, Yp) != L[(K, j)]:
                fail(f"K={K} j={j}: numpy {(Pp, Yp)} vs C {L[(K, j)]}")
            checked += 1
    print(f"2. numpy direct-summation P, Y equal cross_levels.c at {checked} (K, j) pairs, K = 10..20")

    ref = {r["k"]: r for r in json.load(open(REPO / "experiments/rule30/shell-maximum-o-n/shell-screen.json"))["centre"]}
    for K in range(10, 29):
        tel = (1 << K) + sum(P + Y for (k, j), (P, Y) in L.items() if k == K)
        if not (tel == I[K] == ref[K]["I"]) or ref[K]["partial"]:
            fail(f"I at K={K}: telescope {tel} direct {I[K]} recorded {ref[K]['I']}")
    print("3. I_K: telescope sum = C direct = shell-screen.json for K = 10..28")

    seam = {r["k"]: r for r in json.load(open(REPO / "experiments/rule30/shell-maximum-o-n/seam-profile.json"))["centre"]}
    for K in range(10, 29):
        if L[(K, K - 1)][1] != seam[K]["Y"]:
            fail(f"Y top at K={K}")
    print("4. Y(K, K-1) = seam-profile.json Y for K = 10..28")

    Lo, Io = load_levels(HERE / "levels/ones.txt")
    Lt, It = load_levels(HERE / "levels/tm.txt")
    for K in range(10, 29):
        N = 1 << K
        if Io[K] != N * (N + 1) * (2 * N + 1) // 6:
            fail(f"ones I at {K}")
        if It[K] != N // 2 or any(Lt[(K, j)] != (0, 0) for j in range(1, K)):
            fail(f"tm at {K}")
        if (1 << K) + sum(P + Y for (k, j), (P, Y) in Lo.items() if k == K) != Io[K]:
            fail(f"ones telescope at {K}")
    print("5. all-ones I = N(N+1)(2N+1)/6; Thue-Morse I = N/2, P = Y = 0 for j >= 1; K = 10..28")


if __name__ == "__main__":
    main()
