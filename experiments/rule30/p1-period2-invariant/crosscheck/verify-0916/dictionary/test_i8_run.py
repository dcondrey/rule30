"""I8: run_c(W) = S_n(seed(W)), random binary W of length 11..13 (document: n <= 10),
against seam_history_inheritance.run. My seed, my evolution, my S. Also the forced word,
the junction at k = n (against W's last symbol, W's interior unchecked), and that the
leading 11 for c = 3 is load-bearing (a leading-10 seed breaks the identity)."""
import random
import sys

from mine import S, endpoint_word, evolve, halfplane, pair, random_binary
from psi_kernel import Endpoint
from seam_history_inheritance import run as sh_run


def my_seed(W, c):
    n = len(W)
    col = {-1: 1}
    for k, s in enumerate(W):
        col[2 * k] = s >> 1
        col[2 * k + 1] = (s >> 1) ^ (s & 1)
    hits = []
    for b0 in (0, 1):
        for b1 in (0, 1):
            c2 = dict(col)
            c2[2 * n], c2[2 * n + 1] = b0, b1
            X = halfplane(c2)
            if pair(X, -1, -(2 * n + 2)) == c:
                hits.append((b0, b1, X))
    assert len(hits) == 1, (W, c, [(h[0], h[1]) for h in hits])
    b0, b1, X = hits[0]
    inner = [X[(0, i)] for i in range(-(2 * n + 2), 0)]
    return ([1] if c == 2 else [1, 1]) + inner, (b0, b1)


rng = random.Random(1213)
fails = 0
bad = None
words = 0
runs_hist = {}
junction_stops = 0
pin_stops = 0
interior11 = 0
for n in (11, 12, 13):
    for _ in range(60):
        W = random_binary(n, rng)
        if any(a == b == 1 for a, b in zip(W, W[1:])):
            interior11 += 1
        for c in (2, 3):
            words += 1
            row0, (b0, b1) = my_seed(W, c)
            cap = 3 * n + 8
            rows, col = evolve(row0, 2 * (n + cap) + 2)
            e = endpoint_word(col)
            if tuple(e[:n]) != W or (col[2 * n], col[2 * n + 1]) != (b0, b1):
                bad = bad or ("prefix", W, c)
            r_mine = S(e, n)
            f_mine = tuple(e[n:n + r_mine])
            st = Endpoint()
            for s in W:
                st.append(s)
            r_ref, f_ref = sh_run(st, W, n, c, "wide", cap)
            runs_hist[r_ref] = runs_hist.get(r_ref, 0) + 1
            if (r_mine, f_mine) != (r_ref, f_ref):
                bad = bad or ("run", W, c, r_mine, f_mine, r_ref, f_ref)
            # why the run stopped, in the seed: pin or junction
            k = n + r_ref
            if e[k] not in (1, 2):
                pin_stops += 1
            elif e[k - 1] == 1 and e[k] == 1:
                junction_stops += 1
            else:
                bad = bad or ("stop reason", W, c, k, e[k - 1], e[k])
            # the seed's cut_0 recomputed from the finite row by backward extension
            from mine import backward_row
            xm = backward_row(row0, 2 * n + 4)
            if 2 * xm[-(2 * n + 2)] + xm[-(2 * n + 3)] != c:
                bad = bad or ("cut0", W, c)
print(f"{words} (W, c) pairs, n = 11..13 ({interior11} W with interior 11); run histogram {dict(sorted(runs_hist.items()))}")
print(f"stops: {pin_stops} by broken pin, {junction_stops} by 11 junction")
print("PASS" if bad is None else f"FAIL {bad}", "I8 run_c(W) = S_n(seed(W)) with the same forced word")
fails += bad is not None

# junction at k = n: W ending in 1 whose forced e_n is 1 gives run 0 in both
bad = None
seen = 0
for n in (11, 12):
    for _ in range(200):
        W = random_binary(n - 1, rng) + (1,)
        for c in (2, 3):
            row0, (b0, b1) = my_seed(W, c)
            if b0 == 0 and b1 == 1:  # e_n = 1
                seen += 1
                rows, col = evolve(row0, 2 * n + 4)
                e = endpoint_word(col)
                st = Endpoint()
                for s in W:
                    st.append(s)
                r_ref, _ = sh_run(st, W, n, c, "wide", 10)
                if S(e, n) != 0 or r_ref != 0:
                    bad = bad or (W, c, S(e, n), r_ref)
print(f"{seen} cases with W[-1] = 1 and forced e_n = 1")
print("PASS" if bad is None else f"FAIL {bad}", "junction at k = n against W's last symbol stops both at 0")
fails += (bad is not None) or seen == 0

# leading 11 is load-bearing for c = 3: leading-10 seed of width 2n+4 disagrees with run whenever run >= 2
bad = None
disagree = agree = 0
for n in (11, 12):
    for _ in range(80):
        W = random_binary(n, rng)
        row0, _ = my_seed(W, 3)
        row10 = [1, 0] + row0[2:]
        rows, col = evolve(row10, 2 * (n + 20) + 2)
        e = endpoint_word(col)
        st = Endpoint()
        for s in W:
            st.append(s)
        r_ref, _ = sh_run(st, W, n, 3, "wide", 3 * n + 8)
        if r_ref >= 2:
            if S(e, n) == r_ref:
                agree += 1
            else:
                disagree += 1
print(f"leading-10 seeds, c = 3, run >= 2: {disagree} disagree with S_n, {agree} agree")
print("PASS" if disagree > 0 else "FAIL", "leading 11 is load-bearing (leading-10 seed breaks I8)")
fails += disagree == 0

print("I8 RESULT:", "ALL PASS" if fails == 0 else f"{fails} FAILURES")
sys.exit(1 if fails else 0)
