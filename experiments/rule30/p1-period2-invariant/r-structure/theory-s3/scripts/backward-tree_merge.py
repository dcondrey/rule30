"""Merging under the forward map F of the zero-wall half-line (Angle B, section 2 of the attempt).

D  |F^t(Fin_w)|: the number of distinct rows at time t among all 2^(w-1) width-w seeds, to see how far
   the two-to-one merging collapses orbits (a value 1 would mean all seeds share one orbit tail).
E  the joint automaton of the two candidate preimages x^0, x^1 of a row y read from the wall outward:
   state ((p,q),(p',q')) = ((x_(m-1),x_m),(x'_(m-1),x'_m)), input y_m, both advance by
   (p,q) -> (q, y_m XOR (p OR q)); merged states (p,q) = (p',q') are absorbing.  The unmerged
   sub-automaton's spectral radius is the growth rate of in-degree-1 rows.
F  merge times among (L1)-survivors: for each width w, the first time t at which two survivor seeds
   share a row, and the distribution of pairwise merge times relative to the seed's arrival time w-1.
Usage: uv run --no-project --with numpy python backward-tree_merge.py [W_MAX=14]
"""
import sys
from collections import Counter
import numpy as np

W_MAX = int(sys.argv[1]) if len(sys.argv) > 1 else 14


def F(X):
    return (X >> 1) ^ (X | (X << 1))


def C(X):
    return (X & 1) ^ ((X >> 1) & 1)


# ---------------------------------------------------------------- D: |F^t(Fin_w)|
print("=== D. distinct rows |F^t(Fin_w)| among all width-w seeds, t = 0..3w (lower bound 2^(w-1-t))")
for w in range(3, W_MAX + 1):
    rows = set(range(1 << (w - 1), 1 << w))
    counts = [len(rows)]
    for t in range(1, 3 * w + 1):
        rows = {F(X) for X in rows}
        counts.append(len(rows))
    print(f"w={w:2d} | " + " ".join(map(str, counts)))

# ---------------------------------------------------------------- E: joint preimage automaton
print()
print("=== E. joint automaton of the two candidate preimages")
states = [((p, q), (pp, qq)) for p in (0, 1) for q in (0, 1) for pp in (0, 1) for qq in (0, 1)]
idx = {s: i for i, s in enumerate(states)}


def step(s, a):
    (p, q), (pp, qq) = s
    return ((q, a ^ (p | q)), (qq, a ^ (pp | qq)))


unmerged = [s for s in states if s[0] != s[1]]
print(f"unmerged states: {len(unmerged)}")
# reachable unmerged states from the two start states ((0,b),(1,1-b))
starts = [((0, b), (1, 1 - b)) for b in (0, 1)]
reach = set()
frontier = list(starts)
while frontier:
    s = frontier.pop()
    if s in reach or s[0] == s[1]:
        continue
    reach.add(s)
    for a in (0, 1):
        frontier.append(step(s, a))
reach = sorted(reach)
print(f"reachable unmerged states from the starts: {len(reach)}: {reach}")
for s in reach:
    print(f"  {s} --0--> {step(s, 0)}{'  [merge]' if step(s, 0)[0] == step(s, 0)[1] else ''}"
          f"   --1--> {step(s, 1)}{'  [merge]' if step(s, 1)[0] == step(s, 1)[1] else ''}")
ri = {s: i for i, s in enumerate(reach)}
Mtx = np.zeros((len(reach), len(reach)))
for s in reach:
    for a in (0, 1):
        t = step(s, a)
        if t in ri:
            Mtx[ri[s], ri[t]] += 1
ev = np.linalg.eigvals(Mtx)
print(f"spectral radius of the unmerged sub-automaton: {max(abs(ev)):.6f}")
print(f"characteristic polynomial coefficients: {np.round(np.poly(Mtx), 6)}")
# words of length n keeping the pair unmerged, from each start, exact count
for b in (0, 1):
    vec = np.zeros(len(reach)); vec[ri[starts[b]]] = 1
    cnts = []
    for n in range(1, 21):
        vec = vec @ Mtx
        cnts.append(int(round(vec.sum())))
    print(f"start b={b}: unmerged-after-n-symbols counts n=1..20: {cnts}")

# ---------------------------------------------------------------- F: merge times among survivors
print()
print("=== F. merge times among (L1)-survivors (seeds surviving the controllable phase)")
level = [X for X in range(4) if C(X) == 1]
levels = {2: level}
L = 2
while L < W_MAX + 2:
    k = L // 2
    new = []
    for X in level:
        for hi in range(4):
            Z = X | (hi << L)
            Y = Z
            for _ in range(k):
                Y = F(F(Y))
            if C(Y) == 1:
                new.append(Z)
    L += 2
    level = new
    levels[L] = level
print("w | survivors of the controllable phase | distinct rows at t = w-1, 2w, 3w | first merge time (t - (w-1))")
for w in range(6, W_MAX + 1):
    Lw = w if w % 2 == 0 else w + 1
    seeds = [X for X in levels[Lw] if X.bit_length() == w]
    cur = {X: X for X in seeds}
    first_merge = None
    dist = {}
    for t in range(1, 3 * w + 1):
        cur = {X: F(Y) for X, Y in cur.items()}
        n = len(set(cur.values()))
        if first_merge is None and n < len(seeds):
            first_merge = t
        if t in (w - 1, 2 * w, 3 * w):
            dist[t] = n
    print(f"{w:2d} | {len(seeds):5d} | {dist.get(w - 1)} {dist.get(2 * w)} {dist.get(3 * w)} | "
          f"{first_merge} ({None if first_merge is None else first_merge - (w - 1)})")
