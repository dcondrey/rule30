"""Graph-closed (restricted) block languages for f(x)_i = x_i ^ (x_(i+1) | x_(i+2)).

See refute_knot-theory_trace_graph_blocks.prereg.md. Bit i of an integer is x_i.
Modes: "f" (the map under test), "coven" (x0 + x1 (1 + x2)), "shift" (x_(i+1)).
"""
import itertools
import math
import random
import sys

import numpy as np

CAP = 4
WMAX = 3
CYCLE_BITS = 24


def step_words(w, n, mode):
    m = (1 << (n - 2)) - 1
    if mode == "f":
        return (w ^ ((w >> 1) | (w >> 2))) & m
    if mode == "coven":
        return (w ^ ((w >> 1) & ~(w >> 2))) & m
    return (w >> 1) & m


def window_len(k, s, p):
    return -(-(s + k + 2 * p) // k)


def phi_words(w, k, s, p, W, mode):
    n = W * k
    for t in range(p):
        w = step_words(w, n - 2 * t, mode)
    return (w >> s) & ((1 << k) - 1)


def f_seq(x, mode):
    if mode == "f":
        return [x[i] ^ (x[i + 1] | x[i + 2]) for i in range(len(x) - 2)]
    if mode == "coven":
        return [x[i] ^ (x[i + 1] & (1 - x[i + 2])) for i in range(len(x) - 2)]
    return [x[i + 1] for i in range(len(x) - 2)]


def bits(w, k):
    return [(w >> i) & 1 for i in range(k)]


class Rule:
    def __init__(self, k, s, p, mode):
        self.k, self.s, self.p, self.mode = k, s, p, mode
        self.W = window_len(k, s, p)
        self.cache = {}

    def phi(self, blocks):
        v = self.cache.get(blocks)
        if v is None:
            w = sum(b << (j * self.k) for j, b in enumerate(blocks))
            v = int(phi_words(w, self.k, self.s, self.p, self.W, self.mode))
            self.cache[blocks] = v
        return v


def succ_map(E):
    out = {}
    for a, b in E:
        out.setdefault(a, set()).add(b)
    return out


def paths(E, length):
    out = succ_map(E)
    stack = [(v,) for v in {a for a, _ in E}]
    while stack:
        path = stack.pop()
        if len(path) == length:
            yield path
            continue
        for b in out.get(path[-1], ()):
            stack.append(path + (b,))


def closure(E, rule, cap=CAP):
    E = set(E)
    while True:
        new = set()
        for path in paths(E, rule.W + 1):
            e = (rule.phi(path[:-1]), rule.phi(path[1:]))
            if e not in E:
                new.add(e)
        if not new:
            return frozenset(E)
        E |= new
        if len({v for e in E for v in e}) > cap:
            return None


def essential(E):
    E = set(E)
    while True:
        heads = {b for _, b in E}
        tails = {a for a, _ in E}
        keep = {(a, b) for a, b in E if a in heads and b in tails}
        if keep == E:
            return frozenset(E)
        E = keep


def perron(E):
    V = sorted({v for e in E for v in e})
    if not V:
        return 0.0
    idx = {v: i for i, v in enumerate(V)}
    A = np.zeros((len(V), len(V)))
    for a, b in E:
        A[idx[a], idx[b]] = 1
    return float(max(abs(np.linalg.eigvals(A))))


def orbit_pool(rule, L):
    """L-cycles (as block tuples) whose periodic Phi-orbit touches at most CAP blocks."""
    k, W = rule.k, rule.W
    N = 1 << (L * k)
    idx = np.arange(N, dtype=np.uint64)
    cur = np.stack([(idx >> np.uint64(j * k)) & np.uint64((1 << k) - 1) for j in range(L)], axis=1)
    rows = np.arange(N)
    seen = np.full((N, CAP), -1, dtype=np.int32)
    count = np.zeros(N, dtype=np.int64)
    alive = np.ones(N, dtype=bool)

    def absorb(cols, alive, count):
        for j in range(L):
            v = cols[:, j].astype(np.int32)
            present = (seen == v[:, None]).any(axis=1)
            add = ~present
            over = add & (count >= CAP)
            alive &= ~over
            put = add & ~over
            seen[rows[put], count[put]] = v[put]
            count[put] += 1
        return alive, count

    alive, count = absorb(cur, alive, count)
    for _ in range(CAP ** L):
        keep = np.nonzero(alive)[0]
        if keep.size == 0:
            break
        cur, seen, count, rows = cur[keep], seen[keep], count[keep], np.arange(keep.size)
        idx = idx[keep]
        win = [sum(cur[:, (j + m) % L] << np.uint64(m * k) for m in range(W)) for j in range(L)]
        nxt = np.stack([phi_words(w, k, rule.s, rule.p, W, rule.mode) for w in win], axis=1)
        alive = np.ones(keep.size, dtype=bool)
        alive, count = absorb(nxt, alive, count)
        cur = nxt
    return [tuple(int((i >> (j * k)) & ((1 << k) - 1)) for j in range(L)) for i in idx[alive]]


def cycle_edges(cyc):
    L = len(cyc)
    return frozenset((cyc[j], cyc[(j + 1) % L]) for j in range(L))


def canonical_cycle(cyc):
    return min(cyc[j:] + cyc[:j] for j in range(len(cyc)))


def closed_graphs(rule, unions=True):
    Lmax = min(CAP, CYCLE_BITS // rule.k)
    cycles = set()
    for L in range(1, Lmax + 1):
        for cyc in orbit_pool(rule, L):
            cycles.add(canonical_cycle(cyc))
    singles = set()
    for cyc in cycles:
        c = closure(cycle_edges(cyc), rule)
        if c is not None:
            singles.add(essential(c))
    # One level suffices for the kill: a closed E with lambda > 1 and |V| <= CAP contains two
    # cycles through one vertex, and the closure of their union is the closure of the union of
    # their two pooled closures, which shares that vertex.
    family = set(singles)
    tried = set()
    pool = sorted(singles, key=sorted) if unions else []
    for X, Y in itertools.combinations(pool, 2):
        vx = {v for e in X for v in e}
        vy = {v for e in Y for v in e}
        if vx.isdisjoint(vy) or len(vx | vy) > CAP:
            continue
        u = X | Y
        if u in tried:
            continue
        tried.add(u)
        c = closure(u, rule)
        if c is not None:
            family.add(essential(c))
    return family, (Lmax, len(cycles), len(singles), len(tried))


def effective_width(E, rule):
    W = rule.W
    while W > 1:
        groups = {}
        for path in paths(E, rule.W):
            groups.setdefault(path[:W - 1], set()).add(rule.phi(path))
        if all(len(g) == 1 for g in groups.values()):
            W -= 1
        else:
            break
    return W


def right_injective(E, rule, Weff):
    out = succ_map(E)
    fill = {}
    for path in paths(E, rule.W):
        fill.setdefault(path[:Weff], path)
    for prefix in {p[:Weff - 1] for p in fill}:
        succ = out.get(prefix[-1], set()) if prefix else {v for e in E for v in e}
        imgs = set()
        for c in succ:
            full = fill.get(prefix + (c,))
            if full is None:
                return False
            imgs.add(rule.phi(full))
        if len(imgs) != len(succ):
            return False
    return True


def left_injective(E, rule):
    pred = {}
    for a, b in E:
        pred.setdefault(b, set()).add(a)
    for path in paths(E, rule.W):
        tail = path[1:]
        if tail and len({rule.phi((c,) + tail) for c in pred.get(tail[0], ())}) != len(pred.get(tail[0], ())):
            return False
    return True


def certify(E, rule):
    lam = perron(E)
    if lam <= 1 + 1e-9:
        return 0.0, "lambda=1", lam
    Weff = effective_width(E, rule)
    b = Weff - 1
    best, why = 0.0, "none"
    k, s, p = rule.k, rule.s, rule.p
    if k * b - s > 0 and right_injective(E, rule, Weff):
        best, why = (k * b - s) * math.log(lam) / (p * k), f"right@{b}"
    if s > 0 and rule.W > 1 and left_injective(E, rule):
        left = s * math.log(lam) / (p * k)
        if left > best:
            best, why = left, "left@0"
    return best, why, lam


def random_path(E, n, rng):
    out = {a: sorted(bs) for a, bs in succ_map(E).items()}
    v = rng.choice(sorted(out))
    seq = [v]
    for _ in range(n - 1):
        v = rng.choice(out[v])
        seq.append(v)
    return seq


def verify(E, rule, rng, trials=200, blocks=14):
    for _ in range(trials):
        seq = random_path(E, blocks, rng)
        y = [b for blk in seq for b in bits(blk, rule.k)]
        for _ in range(rule.p):
            y = f_seq(y, rule.mode)
        out, j = [], 0
        while rule.s + (j + 1) * rule.k <= len(y):
            out.append(sum(b << i for i, b in enumerate(y[rule.s + j * rule.k:rule.s + (j + 1) * rule.k])))
            j += 1
        if any((a, b) not in E for a, b in zip(out, out[1:])):
            return False
    return True


def trace_growth(E, rule, n_max):
    """log #(width-b block traces of Phi over n steps) / n, exhaustive over paths."""
    Weff = effective_width(E, rule)
    b = max(Weff - 1, 1)
    rates = []
    for n in range(1, n_max + 1):
        length = b + n * (rule.W - 1)
        traces = set()
        for path in paths(E, length):
            cur, tr = list(path), []
            for _ in range(n):
                tr.append(tuple(cur[:b]))
                cur = [rule.phi(tuple(cur[i:i + rule.W])) for i in range(len(cur) - rule.W + 1)]
            traces.add(tuple(tr))
        rates.append(math.log(len(traces)) / n)
    return rates, b


def controls(rng):
    for mode in ("f", "coven"):
        for k in (3, 5):
            for s in range(k):
                for p in (1, 2):
                    rule = Rule(k, s, p, mode)
                    if rule.W > WMAX:
                        continue
                    for _ in range(20):
                        L = rng.randrange(1, 4)
                        cyc = [rng.randrange(1 << k) for _ in range(L)]
                        reps = rule.W + 4
                        y = [b for blk in cyc * reps for b in bits(blk, k)]
                        for _ in range(p):
                            y = f_seq(y, mode)
                        direct = sum(b << i for i, b in enumerate(y[s:s + k]))
                        assert rule.phi(tuple(cyc[j % L] for j in range(rule.W))) == direct
    print("control 1: Phi on periodic block words matches bitwise f^p")
    for _ in range(500):
        x = [rng.randrange(2) for _ in range(30)]
        g = [x[i] ^ ((1 - x[i + 1]) & (1 - x[i + 2])) for i in range(28)]
        gg = [g[i] ^ (g[i + 1] & g[i + 2]) for i in range(26)]
        assert gg == f_seq(f_seq(x, "f"), "f")
    print("control 2: f^2 = g' o g with g = x0+(1+x1)(1+x2), g' = x0+x1x2")
    rule = Rule(2, 0, 1, "coven")
    fam, _ = closed_graphs(rule)
    target = frozenset((a, b) for a in (1, 3) for b in (1, 3))
    assert target in fam, sorted(map(sorted, fam))
    h, why, lam = certify(target, rule)
    assert h >= math.log(2) - 1e-9 and verify(target, rule, rng), (h, why)
    print(f"control 3: Coven k=2 s=0 p=1 finds complete graph on {{10, 11}}, {why} h>={h:.4f}")
    # p = 2 moves the shift by one whole block; at p = 1 the block map reads one bit of C_1 and
    # is not block-permutive, so the certificate is strictly weaker than the true entropy.
    rule = Rule(2, 0, 2, "shift")
    fam, _ = closed_graphs(rule, unions=False)
    hits = []
    for E in fam:
        V = {v for e in E for v in e}
        if len(E) < len(V) ** 2:
            h, why, lam = certify(E, rule)
            if h > 0 and verify(E, rule, rng):
                hits.append((h, E, why, lam))
    assert hits, "control 4: no restricted certified graph for the shift"
    h, E, why, lam = min(hits, key=lambda t: (t[3], sorted(t[1])))
    rates, b = trace_growth(E, rule, 5)
    step = 5 * rates[-1] - 4 * rates[-2]
    assert step >= b * math.log(lam) * 0.95, (rates, lam)
    print(f"control 4: shift k=2 p=2 finds {len(hits)} certified restricted graphs; smallest-lambda "
          f"E={sorted((bits(a, 2), bits(c, 2)) for a, c in E)} lambda={lam:.4f} {why} h>={h:.4f}, "
          f"exhaustive Phi trace growth log(N_5/N_4) {step:.4f} against b log(lambda) {b * math.log(lam):.4f}")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    kmax = int(args[0]) if args else 12
    rng = random.Random(20260919)
    controls(rng)
    closed_pos = certified = 0
    for k in range(2, kmax + 1):
        for s in range(k):
            p = 1
            while window_len(k, s, p) <= WMAX:
                rule = Rule(k, s, p, "f")
                fam, (Lmax, ncyc, nsingle, nunion) = closed_graphs(rule)
                pos = 0
                for E in sorted(fam, key=sorted):
                    lam = perron(E)
                    if lam <= 1 + 1e-9 or len(E) == 1 << (2 * k):
                        continue
                    pos += 1
                    h, why, _ = certify(E, rule)
                    ok = verify(E, rule, rng)
                    certified += h > 0 and ok
                    print(f"CLOSED k={k} s={s} p={p} W={rule.W} lambda={lam:.4f} "
                          f"E={sorted((bits(a, k), bits(c, k)) for a, c in E)} cert={why} h>={h:.4f} verified={ok}")
                closed_pos += pos
                print(f"k={k} s={s} p={p} W={rule.W} Lmax={Lmax} pool_cycles={ncyc} "
                      f"cycle_closures={nsingle} unions={nunion} closed={len(fam)} lambda>1={pos}", flush=True)
                p += 1
    print(f"total closed graphs lambda>1, excluding the complete graph on all k-words: {closed_pos}; certified and verified: {certified}")


if __name__ == "__main__":
    main()
