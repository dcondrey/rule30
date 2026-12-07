"""Entropy of the cell-0 trace of G(y)_j = y_j XOR (y_(j-1) OR y_(j-2)): counts, the column game, killed routes.

Columns c_k = trace of cell -k (k >= 1), e = c_1 OR c_2 = increments of the cell-0 trace.
G holds iff Delta c_k = c_(k+1) OR c_(k+2) for every k (Delta c(t) = c(t) XOR c(t+1)).

E1  W(T) = # length-T traces, T = 1..TW, by the truncated column recursion c_(j+1) = x XOR S(c_j OR c_(j-1)).
E2  every OR word e of length T-1 with e = 1 at even (resp. odd) positions and free elsewhere occurs, T <= TH.
E3  column game: symbols v = 0 (c_k = c_(k+1) = 0), 1 (c_k = 0, c_(k+1) = 1), 2 (c_k = 1); legal = every 1 is
    followed by 2; move (v_t, v_(t+1)) -> 00,01:0  02:1  12:2  22:0  20,21:{1,2}. e-prefixes of length 8 of
    finite-winning words of length LG must number W(9)/2 = 151.
E4  Z(p,k) = {y : G^p y = sigma^k y} has zero entropy for p <= PS (all k).
E5  deterministic choice at "21" (always 2; 1 unless preceded by 0): orbit-legal word counts to length LD.
E6  how many {20,21}^6 words extend to finite-winning words of length 16.
Usage: uv run --no-project --with numpy python refute_knot-theory_trace_entropy.py
"""
import functools
import itertools

import numpy as np

TW, TH, LG, PS, LD = 20, 18, 14, 6, 26


def S(c, T):
    out, acc = 0, 0
    for t in range(T):
        out |= acc << t
        acc ^= (c >> t) & 1
    return out


def trace_lang(T):
    full, pairs = (1 << T) - 1, {(0, 0)}
    for _ in range(2 * T + 2):
        new = set()
        for a, b in pairs:
            s = S(a | b, T)
            new.add((s, a))
            new.add((full ^ s, a))
        pairs = new
    return {a for a, _ in pairs}


def e1_e2():
    langs, W = {}, []
    for T in range(1, TW + 1):
        langs[T] = trace_lang(T)
        W.append(len(langs[T]))
    assert W[:10] == [2, 4, 8, 16, 30, 54, 96, 170, 302, 536], W
    print(f"E1 W(T), T = 1..{TW}: {W}")
    print("E1 ratios: " + " ".join(f"{W[i] / W[i - 1]:.4f}" for i in range(1, len(W))), flush=True)
    for T in range(3, TH + 1):
        n = T - 1
        E = {sum((((c >> t) & 1) ^ ((c >> (t + 1)) & 1)) << t for t in range(n)) for c in langs[T]}
        for par in (0, 1):
            forced = sum(1 << t for t in range(n) if t % 2 == par)
            free = [t for t in range(n) if t % 2 != par]
            for m in range(1 << len(free)):
                e = forced | sum(1 << free[i] for i in range(len(free)) if (m >> i) & 1)
                assert e in E, (T, par, e)
    print(f"E2 all OR words forced 1 on even (and on odd) positions occur, lengths 2..{TH - 1}: PASS", flush=True)
    return W


def legal(v):
    return all(v[i + 1] == 2 for i in range(len(v) - 1) if v[i] == 1)


def opts(a, b):
    if a == 0:
        return (1,) if b == 2 else (0,)
    if a == 1:
        return (2,) if b == 2 else ()
    return (0,) if b == 2 else (1, 2)


@functools.lru_cache(None)
def win(v):
    if not legal(v):
        return False
    if len(v) <= 1:
        return True
    return any(win(w) for w in itertools.product(*[opts(v[i], v[i + 1]) for i in range(len(v) - 1)]))


def winning(L):
    cur = [(v,) for v in range(3)]
    for _ in range(2, L + 1):
        cur = [v + (s,) for v in cur for s in range(3) if win(v + (s,))]
    return cur


def e3(W):
    words = winning(LG)
    E = {tuple(1 if x else 0 for x in v[:8]) for v in words}
    assert len(E) == W[8] // 2, (len(E), W[8])
    print(f"E3 column game: e-prefixes of length 8 from winning words of length {LG} = {len(E)} = W(9)/2: PASS",
          flush=True)


def e4():
    for p in range(1, PS + 1):
        Wd = 2 * p + 1
        tab = np.zeros(1 << Wd, dtype=np.uint8)
        for w in range(1 << Wd):
            c = [(w >> i) & 1 for i in range(Wd)]
            for _ in range(p):
                c = [c[i] ^ (c[i - 1] | c[i - 2]) for i in range(2, len(c))]
            tab[w] = c[0]
        for k in range(-2 * p, 2 * p + 1):
            m = max(0, -k)
            Wk = Wd + m
            ok = [w for w in range(1 << Wk) if tab[w & ((1 << Wd) - 1)] == (w >> (2 * p - k)) & 1]
            E = [(w & ((1 << (Wk - 1)) - 1), w >> 1) for w in ok]
            while True:
                outs, ins = {a for a, _ in E}, {b for _, b in E}
                E2 = [(a, b) for a, b in E if a in ins and b in outs]
                if len(E2) == len(E):
                    break
                E = E2
            lam = 0.0
            if E:
                V = sorted({a for a, _ in E})
                idx = {v: i for i, v in enumerate(V)}
                A = np.zeros((len(V), len(V)))
                for a, b in E:
                    A[idx[a], idx[b]] += 1
                lam = max(abs(np.linalg.eigvals(A)))
            assert lam <= 1 + 1e-9, (p, k, lam)
    print(f"E4 G^p = sigma^k solutions have zero entropy, p = 1..{PS}, all k: PASS", flush=True)


def e5():
    F = {(0, 0): 0, (0, 1): 0, (0, 2): 1, (1, 2): 2, (2, 0): 2, (2, 2): 0}

    def rule(ch):
        def D(v):
            out = []
            for i in range(len(v) - 1):
                p = (v[i], v[i + 1])
                if p == (2, 1):
                    out.append(2 if ch == 2 or (i > 0 and v[i - 1] == 0) else 1)
                else:
                    out.append(F.get(p))
            return tuple(out)
        return D

    for ch, name in ((2, "always 2"), (1, "1 unless preceded by 0")):
        D = rule(ch)

        @functools.lru_cache(None)
        def ok(v):
            if not legal(v) or None in v:
                return False
            return len(v) <= 1 or ok(D(v))

        cur, counts = [(0,), (1,), (2,)], []
        for _ in range(2, LD + 1):
            cur = [v + (s,) for v in cur for s in range(3) if ok(v + (s,))]
            counts.append(len(cur))
        print(f"E5 rule '{name}': orbit-legal words, lengths 2..{LD}: {counts}", flush=True)


def e6():
    pref = {v[:12] for v in winning(16)}
    tg = [sum(b, ()) for b in itertools.product(((2, 0), (2, 1)), repeat=6)]
    print(f"E6 {{20,21}}^6 words extending to winning words of length 16: {sum(t in pref for t in tg)} of {len(tg)}")


if __name__ == "__main__":
    W = e1_e2()
    e3(W)
    e4()
    e5()
    e6()
