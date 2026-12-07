"""I3: symbols 0 and 3 are 'a broken pin'. Two questions.
(a) In the pinned half-plane (l_odd = 1, x(t,0) = t mod 2) is any 0 or 3 ever produced as
    e_u = pair(2u,-1)?  Uniform: e_u = (l_2u, l_2u XOR 1) in {1,2}. Checked on random columns.
(b) Is a four-state endpoint containing a 0 or 3 the pair-reading of ANY column l
    (odd pins free, centre still t mod 2)?  Exhaustive over endpoints of length <= 4 and all
    2^(2L+1) columns; sampled at length 5. If none: 0/3 are not configurations at all, pinned
    or not, and 'broken pin' names the edge reading only.
(c) Where a broken-pin endpoint's triangle disagrees with the half-plane built by
    l_2k+1 = h XOR lo: recount the document's D2 numbers on length <= 6."""
import itertools
import random
import sys

from mine import chart, col_from_endpoint, halfplane, pair, triangle

fails = 0
rng = random.Random(3)

# (a)
bad = None
for _ in range(200):
    col = {-1: 1}
    for t in range(0, 30):
        col[t] = rng.randint(0, 1) if t % 2 == 0 else 1
    X = halfplane(col)
    for u in range(15):
        if pair(X, 2 * u, -1) not in (1, 2):
            bad = bad or (col, u)
print("PASS" if bad is None else f"FAIL {bad}", "(a) pinned half-plane never produces symbol 0 or 3 at (2u,-1)")
fails += bad is not None


# (b)
def matches_some_column(e):
    L = len(e)
    T = triangle(e)
    for bits in itertools.product((0, 1), repeat=2 * L + 1):
        col = {t: b for t, b in zip(range(-1, 2 * L), bits)}
        X = halfplane(col)
        if all(pair(X, *chart(u, d)) == v for (u, d), v in T.items()):
            return col
    return None


n_broken = n_match = 0
examples = []
for L in (1, 2, 3, 4):
    for e in itertools.product(range(4), repeat=L):
        if all(s in (1, 2) for s in e):
            continue
        n_broken += 1
        col = matches_some_column(e)
        if col is not None:
            n_match += 1
            if len(examples) < 8:
                examples.append((e, [col[t] for t in range(-1, 2 * L)]))
print(f"(b) four-state endpoints with a 0 or 3, length <= 4: {n_broken}; matched by some unpinned column: {n_match}")
for e, c in examples:
    print("    example", e, "column l_-1..:", c)
# length 5 sampled
n5 = m5 = 0
for _ in range(60):
    e = tuple(rng.randrange(4) for _ in range(5))
    if all(s in (1, 2) for s in e):
        continue
    n5 += 1
    if matches_some_column(e) is not None:
        m5 += 1
print(f"(b) length 5 sampled: {n5} broken endpoints, {m5} matched by some unpinned column")

# which broken endpoints match? hypothesis: only those where a 0/3 sits at the last position
# (no BOUNDARY feed after it), since row u+1 feeds INVERSE[3] but the true symbol is (l_2u+1, 1) = 1
hyp_ok = True
for L in (1, 2, 3, 4):
    for e in itertools.product(range(4), repeat=L):
        if all(s in (1, 2) for s in e):
            continue
        m = matches_some_column(e) is not None
        last_only = all(s in (1, 2) for s in e[:-1])
        if m != last_only:
            hyp_ok = False
            print("    hypothesis 'matches iff the only 0/3 is the last symbol' fails at", e, m)
            break
print("(b) 'unpinned match iff the only broken symbol is e_(L-1)':", hyp_ok)

# (c) recount D2 on length <= 6 with my objects
def window_intact(e, u, d):
    lo = max(0, (u - d - 1) // 2)
    return all(e[k] in (1, 2) for k in range(lo, u))


ok_i = bad_i = ok_b = bad_b = 0
first = None
for L in range(1, 7):
    for e in itertools.product(range(4), repeat=L):
        X = halfplane(col_from_endpoint(e))
        T = triangle(e)
        for (u, d), v in T.items():
            got = pair(X, *chart(u, d))
            if window_intact(e, u, d):
                if got == v:
                    ok_i += 1
                else:
                    bad_i += 1
                    first = first or (e, u, d, v, got)
            else:
                if got == v:
                    ok_b += 1
                else:
                    bad_b += 1
print(f"(c) four-state endpoints length <= 6: intact-window cells {ok_i} agree / {bad_i} disagree (first {first}); "
      f"broken-window cells {ok_b} agree / {bad_b} disagree")
print("PASS" if bad_i == 0 and bad_b > 0 else "FAIL", "(c) identity holds exactly on the intact window, fails on broken windows")
fails += not (bad_i == 0 and bad_b > 0)

print("I3 RESULT:", "ALL PASS" if fails == 0 else f"{fails} FAILURES")
sys.exit(1 if fails else 0)
