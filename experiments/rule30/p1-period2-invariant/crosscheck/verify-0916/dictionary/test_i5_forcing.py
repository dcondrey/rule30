"""I5: the H-forcing Q_n(W)_j is the unique l_{2(n+j)} making x(j-1, -(2n+j+2)) = 1, and
Psi_j = x(j-1, -(2n+j+3)). Random binary W of length 11..13 (document: n <= 8), compared
with psi_kernel.psi. Also the affine claim: flipping l_{t-i-1} flips x(t,i); flipping
l_{t-i} does not change x(t,i)."""
import random
import sys

from mine import halfplane, random_binary
from psi_kernel import psi

rng = random.Random(1609)
fails = 0
bad = None
steps = 0
words = 0
for n in (11, 12, 13):
    for _ in range(40):
        W = random_binary(n, rng)
        Q, Psi = psi(W)
        col = {-1: 1}
        for k, s in enumerate(W):
            col[2 * k] = s >> 1
            col[2 * k + 1] = 1
        for j in range(n + 2):
            t, i = j - 1, -(2 * n + j + 2)
            hits = []
            for b0 in (0, 1):
                c2 = dict(col)
                c2[2 * (n + j)] = b0
                c2[2 * (n + j) + 1] = 1
                X = halfplane(c2)
                if X[(t, i)] == 1:
                    hits.append((b0, X[(t, i - 1)]))
                # independence from l_{2(n+j)+1}: the high cell must not move
                c3 = dict(c2)
                c3[2 * (n + j) + 1] = 0
                if halfplane(c3)[(t, i)] != X[(t, i)]:
                    bad = bad or ("depends on l_2k+1", W, j)
            if len(hits) != 1:
                bad = bad or ("not unique", W, j, hits)
                break
            b0, low = hits[0]
            sym = 1 if b0 == 0 else 2
            if sym != Q[j] or low != Psi[j]:
                bad = bad or ("mismatch", W, j, sym, Q[j], low, Psi[j])
                break
            col[2 * (n + j)] = b0
            col[2 * (n + j) + 1] = 1
            steps += 1
        words += 1
print(f"{words} random binary W, n = 11..13, {steps} forced steps")
print("PASS" if bad is None else f"FAIL {bad}", "I5 H-forcing = unique l_2k with cell 1; Psi = cell to the left")
fails += bad is not None

# affine coefficient claim on random columns, all cells of the cone
bad = None
for _ in range(30):
    t_max = 25
    col = {t: rng.randint(0, 1) for t in range(-1, t_max + 1)}
    X = halfplane(col)
    for (t, i), v in X.items():
        if i >= -1:
            continue
        k = t - i - 1
        c2 = dict(col)
        c2[k] ^= 1
        if halfplane(c2)[(t, i)] == v:
            bad = bad or ("coefficient not 1", t, i)
        if k + 1 <= t_max:
            c3 = dict(col)
            c3[k + 1] ^= 1
            if halfplane(c3)[(t, i)] != v:
                bad = bad or ("depends on later l", t, i)
    if bad:
        break
print("PASS" if bad is None else f"FAIL {bad}", "x(t,i) = l_(t-i-1) XOR f(l_t..l_(t-i-2)) on random unpinned columns")
fails += bad is not None
print("I5 RESULT:", "ALL PASS" if fails == 0 else f"{fails} FAILURES")
sys.exit(1 if fails else 0)
