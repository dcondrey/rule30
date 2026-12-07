"""Hidden assumptions under (P1)/(P2): the Moore-machine form of CONE, on ALL 16 (l, r) pairs.
  (M1) (H, E)(CONE[l][r]) = (H(r) + 1 + [l == 0],  E(r) + H(r) [Lo(l) == 0])   mod 2
  (M2) CONE[l][r] depends on l only through the quotient (a, b) = ([l == 0], [Lo(l) == 0]): CONE[1] == CONE[3]
  (M3) for a fixed letter, r -> CONE[l][r] is a bijection of the four cells
  (M4) binary symbols have E = 0; the initial state (H, E)(e XOR 3) = (1 - H(e), 0) for e in {1, 2}
  (M5) the difference of two trajectories under the same letters evolves by the shear power S^beta
  (M6) referee triangle == psi_kernel.Endpoint column/diagonal on random four-letter sequences
Exit 1 on any failure."""
import random
import sys
from ref_core import CONE, BND, Hb, Lo, Eb, qa, qb, triangle, cell, Endpoint

fails = []
for l in range(4):
    for r in range(4):
        x = CONE[l][r]
        if Hb(x) != (Hb(r) ^ 1 ^ qa(l)):
            fails.append(("M1.H", l, r, x))
        if Eb(x) != (Eb(r) ^ (Hb(r) & qb(l))):
            fails.append(("M1.E", l, r, x))
if CONE[1] != CONE[3]:
    fails.append(("M2", CONE[1], CONE[3]))
for l in range(4):
    if sorted(CONE[l]) != [0, 1, 2, 3]:
        fails.append(("M3", l, CONE[l]))
for e in (1, 2):
    if Eb(e) != 0 or (Hb(e ^ 3), Eb(e ^ 3)) != (1 - Hb(e), 0) or BND[e] != e ^ 3:
        fails.append(("M4", e))
# M5: iterate the affine step on (h,F) and (h+1,F) over random letter words, compare with (1, beta mod 2)
rng = random.Random(1)
for trial in range(2000):
    word = [(rng.randint(0, 1), rng.randint(0, 1)) for _ in range(rng.randint(0, 12))]
    h0 = rng.randint(0, 1)
    x = (h0, 0)
    y = (h0 ^ 1, 0)
    beta = 0
    for (a, b) in word:
        if (x[0] ^ y[0], x[1] ^ y[1]) != (1, beta & 1):
            fails.append(("M5", word, x, y, beta))
            break
        x = (x[0] ^ 1 ^ a, x[1] ^ (x[0] & b))
        y = (y[0] ^ 1 ^ a, y[1] ^ (y[0] & b))
        beta += b
    if (x[0] ^ y[0], x[1] ^ y[1]) != (1, beta & 1):
        fails.append(("M5.end", word, x, y, beta))
# M6
for trial in range(500):
    L = rng.randint(1, 30)
    seq = [rng.randint(0, 3) for _ in range(L)] if trial % 2 else [rng.randint(1, 2) for _ in range(L)]
    e = Endpoint()
    T = triangle(seq)
    for u, x in enumerate(seq):
        e.append(x)
        col = [cell(T, u, -k) for k in range(u + 2)]
        diag = [cell(T, u, k) for k in range(u + 1)]
        if col != e.column or diag != e.diagonal:
            fails.append(("M6", seq, u))
            break
print("CONE =", CONE)
print("quotient letters of l=0..3:", [(qa(l), qb(l)) for l in range(4)])
print("checks M1..M6:", "ALL PASS" if not fails else f"FAILURES {fails[:5]}")
sys.exit(1 if fails else 0)
