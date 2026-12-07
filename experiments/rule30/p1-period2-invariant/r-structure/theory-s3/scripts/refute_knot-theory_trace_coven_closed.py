"""Closed block alphabets with offset for f(x)_i = x_i ^ (x_(i+1) | x_(i+2)).

See refute_knot-theory_trace_coven_closed.prereg.md. Bit i of an integer is x_i.
Coven's control map is x_0 + x_1 (1 + x_2).
"""
import itertools
import math
import random
import sys

import numpy as np

CAP = 4
WMAX = 3


def step_words(w, n, coven):
    m = (1 << (n - 2)) - 1
    if coven:
        return (w ^ ((w >> 1) & ~(w >> 2))) & m
    return (w ^ ((w >> 1) | (w >> 2))) & m


def window_len(k, s, p):
    return -(-(s + k + 2 * p) // k)


def phi_words(w, k, s, p, W, coven):
    n = W * k
    for t in range(p):
        w = step_words(w, n - 2 * t, coven)
    return (w >> s) & ((1 << k) - 1)


def pack(blocks, k):
    return sum(b << (j * k) for j, b in enumerate(blocks))


def phi(blocks, k, s, p, coven):
    return int(phi_words(pack(blocks, k), k, s, p, len(blocks), coven))


def f_seq(x, coven):
    if coven:
        return [x[i] ^ (x[i + 1] & (1 - x[i + 2])) for i in range(len(x) - 2)]
    return [x[i] ^ (x[i + 1] | x[i + 2]) for i in range(len(x) - 2)]


def bits(w, k):
    return [(w >> i) & 1 for i in range(k)]


def closure(start, k, s, p, W, coven, cap=CAP):
    S = set(start)
    frontier = set(start)
    while frontier:
        new = set()
        for t in itertools.product(S, repeat=W):
            if frontier.isdisjoint(t):
                continue
            v = phi(t, k, s, p, coven)
            if v not in S:
                new.add(v)
        S |= new
        if len(S) > cap:
            return None
        frontier = new
    return frozenset(S)


def small_orbit_mask(k, s, p, W, coven):
    A = np.arange(1 << k, dtype=np.uint64)
    orbit = [A]
    for _ in range(CAP):
        x = orbit[-1]
        win = np.zeros_like(x)
        for j in range(W):
            win |= x << np.uint64(j * k)
        orbit.append(phi_words(win, k, s, p, W, coven))
    repeat = np.zeros(A.shape, dtype=bool)
    for i in range(CAP + 1):
        for j in range(i + 1, CAP + 1):
            repeat |= orbit[i] == orbit[j]
    return repeat


def closed_sets(k, s, p, coven):
    W = window_len(k, s, p)
    pool = np.nonzero(small_orbit_mask(k, s, p, W, coven))[0]
    singles = set()
    for A in pool:
        c = closure([int(A)], k, s, p, W, coven)
        if c is not None:
            singles.add(c)
    family = set(singles)
    tried = set()
    unions = 0
    changed = True
    while changed:
        changed = False
        for X, Y in itertools.combinations(sorted(family, key=sorted), 2):
            u = X | Y
            if len(u) > CAP or u in tried:
                continue
            tried.add(u)
            unions += 1
            c = closure(u, k, s, p, W, coven)
            if c is not None and c not in family:
                family.add(c)
                changed = True
    stats = (W, len(pool), len(singles), unions)
    # The set of all k-words is closed trivially (X_S is the whole space) and is excluded.
    return sorted((S for S in family if 2 <= len(S) < 1 << k), key=sorted), stats


def permutive_at(S, j, k, s, p, W, coven):
    Sl = sorted(S)
    for others in itertools.product(Sl, repeat=W - 1):
        img = {phi(others[:j] + (c,) + others[j:], k, s, p, coven) for c in Sl}
        if len(img) != len(Sl):
            return False
    return True


def depends_on(S, j, k, s, p, W, coven):
    Sl = sorted(S)
    for others in itertools.product(Sl, repeat=W - 1):
        img = {phi(others[:j] + (c,) + others[j:], k, s, p, coven) for c in Sl}
        if len(img) > 1:
            return True
    return False


def certify(S, k, s, p, coven):
    """Lower bound on h_top(f) from permutivity at an extreme of beta^(-s) Phi^k, or 0."""
    W = window_len(k, s, p)
    deps = [j for j in range(W) if depends_on(S, j, k, s, p, W, coven)]
    if not deps:
        return 0.0, "constant", deps
    b = max(deps)
    best, why = 0.0, "none"
    if k * b - s > 0 and permutive_at(S, b, k, s, p, W, coven):
        best, why = (k * b - s) * math.log(len(S)) / (p * k), f"right@{b}"
    if s > 0 and 0 in deps and permutive_at(S, 0, k, s, p, W, coven):
        left = s * math.log(len(S)) / (p * k)
        if left > best:
            best, why = left, "left@0"
    return best, why, deps


def verify(S, k, s, p, coven, rng, trials=200, blocks=14):
    Sl = sorted(S)
    for _ in range(trials):
        seq = [rng.choice(Sl) for _ in range(blocks)]
        y = [b for blk in seq for b in bits(blk, k)]
        for _ in range(p):
            y = f_seq(y, coven)
        j = 0
        while s + (j + 1) * k <= len(y):
            blk = sum(b << i for i, b in enumerate(y[s + j * k:s + (j + 1) * k]))
            if blk not in S:
                return False
            j += 1
    return True


def controls(rng):
    for coven in (False, True):
        for k in (3, 5, 8):
            for s in range(k):
                for p in (1, 2, 3):
                    W = window_len(k, s, p)
                    if W > WMAX:
                        continue
                    for _ in range(40):
                        blocks = [rng.randrange(1 << k) for _ in range(W)]
                        y = [b for blk in blocks for b in bits(blk, k)]
                        for _ in range(p):
                            y = f_seq(y, coven)
                        direct = sum(b << i for i, b in enumerate(y[s:s + k]))
                        assert phi(blocks, k, s, p, coven) == direct, (coven, k, s, p, blocks)
    print("control 1: vectorized Phi matches direct f^p at every offset s")
    found, _ = closed_sets(2, 0, 1, True)
    certs = [(S, *certify(S, 2, 0, 1, True)) for S in found]
    good = [(S, h, why) for S, h, why, _ in certs if h > 0]
    target = [g for g in good if sorted(bits(a, 2) for a in g[0]) == [[1, 0], [1, 1]]]
    assert target, ("control 2: Coven's subshift not recovered", certs)
    S2, h, why = target[0]
    assert all(verify(S, 2, 0, 1, True, rng) for S, _, _ in good)
    print(f"control 2: Coven k=2 p=1 s=0 closed sets {[[bits(a, 2) for a in sorted(S)] for S in found]}, "
          f"certified {[[bits(a, 2) for a in sorted(S)] for S, _, _ in good]}; F10's set {why} h>={h:.4f}")
    A, B = sorted(S2)
    S4 = frozenset(x | (y << 2) for x in (A, B) for y in (A, B))
    for s in (0, 2):
        W = window_len(4, s, 1)
        c = closure(S4, 4, s, 1, W, True)
        assert c == S4, ("control 3", s, c)
        found4, _ = closed_sets(4, s, 1, True)
        assert S4 in found4, ("control 3 search", s)
        assert verify(S4, 4, s, 1, True, rng)
    print("control 3: Coven pairs S' closed and found by search at k=4, s=0 and s=2")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    kmax = int(args[0]) if args else 12
    rng = random.Random(20260919)
    controls(rng)
    total = certified = 0
    for k in range(2, kmax + 1):
        for s in range(k):
            p = 1
            while window_len(k, s, p) <= WMAX:
                found, (W, pool, singles, unions) = closed_sets(k, s, p, False)
                for S in found:
                    total += 1
                    h, why, deps = certify(S, k, s, p, False)
                    ok = verify(S, k, s, p, False, rng)
                    certified += h > 0 and ok
                    print(f"CLOSED k={k} s={s} p={p} W={W} S={[bits(a, k) for a in sorted(S)]} "
                          f"deps={deps} cert={why} h>={h:.4f} verified={ok}")
                print(f"k={k} s={s} p={p} W={W} pool={pool} small_singletons={singles} "
                      f"unions={unions} closed={len(found)}", flush=True)
                p += 1
    print(f"total closed sets |S|>=2: {total}; certified and verified: {certified}")


if __name__ == "__main__":
    main()
