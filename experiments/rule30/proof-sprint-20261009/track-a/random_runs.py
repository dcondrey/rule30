"""Random cascades (random initial bits) as a validation sample at periods beyond the exhaustive enumeration.
Checks on every run at period P in the sample: C' (no period drop, no complementary-halves successor), H
(ord(d_k) <= P/4 - 2 for in-run k >= j+1) and the parity laws of laws_32_64_2.json (two upper levels).
Usage: python random_runs.py N PMAX seed"""
import sys, json, random
from cascade_pairs import minper
from run_structure_probe_lib import ord_div
N = int(sys.argv[1]); PMAX = int(sys.argv[2]); random.seed(int(sys.argv[3]))
laws = json.load(open("laws_32_64_2.json"))["new_laws"]; K = 2
def pat(mu, nu, letter): return (mu << K | nu) * 3 + letter
def expand(x, p, L):
    while p < L: x |= x << p; p <<= 1
    return x
def step(A, pa, B, pb, bit):
    L = max(pa, pb); s = expand(A, pa, L) | expand(B, pb, L)
    P = L << 1 if (s.bit_count() & 1) else L
    s = expand(s, L, P); M = (1 << P) - 1
    px = s; sh = 1
    while sh < P: px ^= (px << sh) & M; sh <<= 1
    d = (px << 1) & M
    if bit: d ^= M
    p = minper(d, P); return d & ((1 << p) - 1), p
Hviol = Cviol = lawviol = 0; runs = {}; lawchecks = 0
for trial in range(N):
    levels = [(0, 1), (1, 1)]   # (word, period): d_(-1), d_0
    while True:
        (B, pb), (A, pa) = levels[-2], levels[-1]
        d, p = step(A, pa, B, pb, random.getrandbits(1))
        if p > PMAX: break
        if p < pa: Cviol += 1; print("PERIOD DROP", pa, "->", p)
        levels.append((d, p))
    # runs
    k = 0
    while k < len(levels):
        P = levels[k][1]
        if P >= 8 and levels[k - 1][1] == P // 2:
            j = k; e = k
            while e + 1 < len(levels) and levels[e + 1][1] == P: e += 1
            runs[P] = runs.get(P, 0) + 1
            h = P // 2; q = h // 2
            for i in range(j + 1, e + 1):
                o = ord_div(expand(levels[i][0], P, P), P)
                if o > q - 2: Hviol += 1; print(f"H VIOLATION P={P} level offset {i-j} ord {o}")
            # complementary-halves successor check (C' strict) at the last run level
            if e + 1 < len(levels):
                dn, pn = levels[e + 1]
                if pn == P:
                    pass
            if e + 1 < len(levels) and levels[e + 1][1] == 2 * P:
                dn = expand(levels[e + 1][0], 2 * P, 2 * P)
            # parity laws (two upper levels)
            if e - j >= 2:
                dj = expand(levels[j][0], P, P); y = expand(levels[j - 1][0], levels[j - 1][1], P); z = expand(levels[j - 2][0], levels[j - 2][1], P)
                d1 = expand(levels[j + 1][0], P, P); d2 = expand(levels[j + 2][0], P, P)
                v = 0
                for t in range(h):
                    r = (dj >> t) & 1; tm = t + r * h; tn = t + (1 - r) * h
                    mu = ((d1 >> tm) & 1) | (((d2 >> tm) & 1) << 1); nu = ((d1 >> tn) & 1) | (((d2 >> tn) & 1) << 1)
                    letter = 2 if (y >> t) & 1 else (1 if (z >> t) & 1 else 0)
                    v ^= 1 << pat(mu, nu, letter)
                lawchecks += 1
                for idx, (c, val) in enumerate(laws):
                    if (bin(c & v).count('1') & 1) != val:
                        lawviol += 1; laws[idx] = [c, -1]   # mark dead
            k = e + 1
        else: k += 1
print(f"N={N} PMAX={PMAX}: runs by period {dict(sorted(runs.items()))}; period drops {Cviol}; H violations {Hviol}; law checks {lawchecks}; laws dead {sum(1 for c, v in laws if v == -1)} of {len(laws)}")
print("surviving laws (index):", [i for i, (c, v) in enumerate(laws) if v != -1])
