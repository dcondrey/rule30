"""Prefix return permutations R_n of z_n = 0^n w 0^infinity under H = G^p, and
transitivity of the group they generate, for Rules 30, 90, 150, 210.

Replays equation (4) of conditional-entropy-rigidity/RESULTS-CONTINUOUS-INVARIANTS.md
(the arbitrary-island cutoff theorem, invariant-sofic-zero-rigidity/
RESULTS-ALL-ITERATE-RETURNS.md section 6), the depth-one odd anchors of its
section 3, and the unbounded pure periods / doublings of
invariant-sft-zero-rigidity/RESULTS.md section 4, on each control rule.

Encoding: a right-infinite row with finite support is a Python integer with bit i = z_i.
G(z)_i = z_i XOR g(z_(i+1), z_(i+2)). The r past bits occupy positions 0..r-1
(position r-1 nearest the tail); the tail 0^n w starts at position r.

Run: uv run --no-project python experiments/rule30/rule90-filter/energy_return_transitivity.py
"""
from __future__ import annotations

import sys
import time

import numpy as np

G = {
    30: lambda b, c: b | c,
    90: lambda b, c: c,
    150: lambda b, c: b ^ c,
    210: lambda b, c: (~b) & c,
}


def step(z, g, mask):
    b = z >> 1
    c = z >> 2
    return (z ^ g(b, c)) & mask


def returns(rule, p, w, r, nmax):
    g = G[rule]
    W = r + nmax + len(w) + 2
    mask = (1 << W) - 1
    wint = 0
    for i, ch in enumerate(w):
        if ch == "1":
            wint |= 1 << i
    out = {}
    us = np.array([int(u) for u in range(1 << r)], dtype=object)
    for n in range(nmax + 1):
        tail = wint << (r + n)
        z = us | tail
        tailmask = mask & ~((1 << r) - 1)
        q = 0
        t0 = time.time()
        while True:
            for _ in range(p):
                z = step(z, g, mask)
            q += 1
            if (z[0] & tailmask) == tail:
                break
            if q > (1 << (n + len(w) + 2)):
                raise RuntimeError("period bound exceeded")
        R = [int(v) & ((1 << r) - 1) for v in z]
        assert sorted(R) == list(range(1 << r)), "return is not a permutation"
        out[n] = (q, R)
    return out


def restrict(R, r, s):
    """Restrict a depth-r permutation to the s bits nearest the tail (positions r-s..r-1)."""
    sh = r - s
    sub = {}
    for u in range(1 << r):
        key = u >> sh
        val = R[u] >> sh
        if key in sub:
            assert sub[key] == val
        else:
            sub[key] = val
    return [sub[k] for k in range(1 << s)]


def orbit_size(perms, s):
    seen = {0}
    stack = [0]
    while stack:
        u = stack.pop()
        for P in perms:
            v = P[u]
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return len(seen)


def main():
    r = 6
    words = ["1", "11"]
    for rule in (30, 90, 150, 210):
        nmax = 28 if rule == 30 else 70
        for p in (1, 2):
            for w in words:
                t0 = time.time()
                res = returns(rule, p, w, r, nmax)
                periods = [res[n][0] for n in range(nmax + 1)]
                doublings = [n for n in range(1, nmax + 1) if periods[n] == 2 * periods[n - 1]]
                same = [n for n in range(1, nmax + 1) if periods[n] == periods[n - 1]]
                assert all(periods[n] in (periods[n - 1], 2 * periods[n - 1]) for n in range(1, nmax + 1))
                depth1_swaps = [n for n in range(nmax + 1) if restrict(res[n][1], r, 1) == [1, 0]]
                line = f"Rule {rule} p={p} w={w}: least H-periods q_n n=0..{nmax}: {periods}; doublings at n={doublings}; depth-1 exchanges at n={depth1_swaps}"
                print(line)
                for N in (0, 8, 17, 33):
                    if N > nmax:
                        continue
                    sizes = []
                    for s in range(1, r + 1):
                        perms = [restrict(res[n][1], r, s) for n in range(N, nmax + 1)]
                        sizes.append(orbit_size(perms, s))
                    trans = all(sizes[s - 1] == (1 << s) for s in range(1, r + 1))
                    print(f"   <R_n : {N}<=n<={nmax}> orbit of 0^s for s=1..{r}: {sizes} (full would be {[1<<s for s in range(1,r+1)]}); transitive at all depths <= {r}: {trans}")
                print(f"   ({time.time()-t0:.1f}s)")
                sys.stdout.flush()


if __name__ == "__main__":
    main()
