"""Greatest fixed point of the column game: upper bounds on the trace entropy, the horseshoe refuted.

G(y)_j = y_j XOR (y_(j-1) OR y_(j-2)); e = increments of the cell-0 trace; game as in
refute_knot-theory_trace_entropy.py (symbols 0,1,2; legal = every 1 followed by 2; move OPTS).
X_0 = legal bi-infinite words, X_(n+1) = X_n cap CPre(X_n), CPre(X) = {v : some move-image of v is in X}.
X* = cap X_n = words with an infinite chain, and the OR words are exactly L(e(X*)), so h(trace) <= h(e(X_n)).

F1  X_n as minimal right-resolving automata, n = 0..NF: size, h(X_n), h(e(X_n)) in bits, whether the
    horseshoe shift H (zeros isolated, odd gaps: every other symbol forced 1) lies in e(X_n), and whether
    X_n = X_(n+1) (a closed family). Missing transitions mean forbidden; h = log2 Perron root.
F2  shortest H word outside L(e(X_8)).
F3  exact, by the doc's own trace enumeration at T = 20: forced-1 OR words of length 19 that are missing.
F4  the finite game is a relaxation: the F2 word has a move chain down to length 1, but z3 on G itself says
    it is not an OR word.
F5  greatest fixed point inside legal cap (a nonempty set of forbidden 2-blocks), every such set: STABLE/empty/other.
F6  Monte Carlo (seeded) block entropies of the trace under uniform Bernoulli data: an estimate of h_mu, not
    a bound.
Usage: uv run --no-project --with numpy --with z3-solver python refute_knot-theory_trace_fixpoint.py
"""
import importlib.util
import itertools
import pathlib
from collections import Counter, deque

import numpy as np
from z3 import Bools, Or, Solver, Xor, sat

_spec = importlib.util.spec_from_file_location(
    "te", pathlib.Path(__file__).with_name("refute_knot-theory_trace_entropy.py"))
te = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(te)

OPTS = {(0, 0): (0,), (0, 1): (0,), (0, 2): (1,), (1, 2): (2,), (2, 0): (1, 2), (2, 1): (1, 2), (2, 2): (0,)}
H_NFA = {0: [(1, 1)], 1: [(1, 2), (0, 0)], 2: [(1, 1)]}
NF, CAP = 11, 1_000_000


def determinize(n, edges, alphabet):
    start = frozenset(range(n))
    idx, order, trans = {start: 0}, [start], []
    i = 0
    while i < len(order):
        row = {}
        for a in alphabet:
            T = frozenset(q2 for q in order[i] for (s, q2) in edges.get(q, ()) if s == a)
            if T:
                if T not in idx:
                    idx[T] = len(order)
                    order.append(T)
                    assert len(order) <= CAP, "subset cap"
                row[a] = idx[T]
        trans.append(row)
        i += 1
    return trans


def essential(trans):
    alive = set(range(len(trans)))
    while True:
        indeg = Counter(q2 for q in alive for q2 in trans[q].values() if q2 in alive)
        keep = {q for q in alive if indeg[q] and any(q2 in alive for q2 in trans[q].values())}
        if keep == alive:
            break
        alive = keep
    m = {q: i for i, q in enumerate(sorted(alive))}
    return [{a: m[q2] for a, q2 in trans[q].items() if q2 in alive} for q in sorted(alive)]


def minimize(trans, alphabet):
    n, part, k = len(trans), [0] * len(trans), 1
    while True:
        sig, new = {}, []
        for q in range(n):
            key = (part[q],) + tuple(part[trans[q][a]] if a in trans[q] else -1 for a in alphabet)
            new.append(sig.setdefault(key, len(sig)))
        if len(sig) == k:
            break
        part, k = new, len(sig)
    out = [dict() for _ in range(k)]
    for q in range(n):
        for a, q2 in trans[q].items():
            out[part[q]][a] = part[q2]
    return out


def reduce_(n, edges, alphabet):
    return minimize(essential(determinize(n, edges, alphabet)), alphabet)


def from_dfa(X):
    return reduce_(len(X), {q: list(r.items()) for q, r in enumerate(X)}, (0, 1, 2))


def entropy_bits(trans):
    if not trans:
        return 0.0
    A = np.zeros((len(trans), len(trans)))
    for q, r in enumerate(trans):
        for q2 in r.values():
            A[q, q2] += 1
    return float(np.log2(max(max(abs(np.linalg.eigvals(A))), 1e-300)))


def step(X):
    """X cap CPre(X). State (p, q, a): p reads v in X, q reads the image in X, a = last v symbol."""
    states, idx, edges = [], {}, {}

    def get(s):
        if s not in idx:
            idx[s] = len(states)
            states.append(s)
        return idx[s]

    stack = [get((p, q, a)) for p in range(len(X)) for q in range(len(X)) for a in (0, 1, 2)]
    seen = set(stack)
    while stack:
        i = stack.pop()
        p, q, a = states[i]
        out = []
        for b in X[p]:
            for s in OPTS.get((a, b), ()):
                if s in X[q]:
                    j = get((X[p][b], X[q][s], b))
                    out.append((b, j))
                    if j not in seen:
                        seen.add(j)
                        stack.append(j)
        edges[i] = out
    return reduce_(len(states), edges, (0, 1, 2))


def e_image(X):
    return reduce_(len(X), {q: [(min(a, 1), q2) for a, q2 in X[q].items()] for q in range(len(X))}, (0, 1))


def first_escape(A, B, alphabet):
    """Shortest word in L(A) \\ L(B) (A, B deterministic from the full state set; A may be the H NFA)."""
    def succ(M, S, a):
        return frozenset(q2 for q in S for (s, q2) in (M[q] if isinstance(M, dict) else M[q].items()) if s == a)
    start = (frozenset(range(len(A))), frozenset(range(len(B))))
    prev, dq = {start: None}, deque([start])
    while dq:
        cur = dq.popleft()
        for a in alphabet:
            SA = succ(A, cur[0], a)
            if not SA:
                continue
            nxt = (SA, succ(B, cur[1], a))
            if nxt in prev:
                continue
            prev[nxt] = (cur, a)
            if not nxt[1]:
                w, c = [], nxt
                while prev[c] is not None:
                    c, x = prev[c]
                    w.append(x)
                return w[::-1]
            dq.append(nxt)
    return None


def fixpoint(X, nmax, report):
    for n in range(nmax + 1):
        E = e_image(X)
        Y = step(X)
        stable = first_escape(X, Y, (0, 1, 2)) is None
        report(n, X, E, stable)
        if not Y:
            return n + 1, Y, False
        if stable:
            return n, X, stable
        X = Y
    return nmax, X, False


def f1_f2():
    X = from_dfa([{0: 0, 1: 1, 2: 2}, {2: 2}, {0: 0, 1: 1, 2: 2}])
    kept = {}

    def report(n, X, E, stable):
        kept[n] = E
        print(f"F1 n={n:2d} |X_n|={len(X):5d} h(X_n)={entropy_bits(X):.5f} |e(X_n)|={len(E):5d} "
              f"h(e(X_n))={entropy_bits(E):.5f} H in e(X_n): {first_escape(H_NFA, E, (0, 1)) is None} "
              f"X_n=X_(n+1): {stable}", flush=True)

    n, _, stable = fixpoint(X, NF, report)
    assert not stable and n == NF
    w = first_escape(H_NFA, kept[8], (0, 1))
    assert first_escape(H_NFA, kept[7], (0, 1)) is None and w is not None
    print(f"F2 shortest H word outside L(e(X_8)): length {len(w)} {''.join(map(str, w))}", flush=True)
    return w


def f3():
    L = te.trace_lang(20)
    E = {sum((((c >> t) & 1) ^ ((c >> (t + 1)) & 1)) << t for t in range(19)) for c in L}
    for par in (0, 1):
        forced = sum(1 << t for t in range(19) if t % 2 == par)
        free = [t for t in range(19) if t % 2 != par]
        miss = [forced | sum(1 << free[i] for i in range(len(free)) if (m >> i) & 1) for m in range(1 << len(free))]
        miss = ["".join(str((e >> t) & 1) for t in range(19)) for e in miss if e not in E]
        print(f"F3 exact, length 19, 1 forced at {'even' if par == 0 else 'odd'} positions: "
              f"{len(miss)} of {1 << len(free)} missing {miss}", flush=True)


def is_or_word(e):
    row = list(Bools(" ".join(f"y{i}" for i in range(2 * len(e) + 1))))
    rows, s = [row], Solver()
    for _ in e:
        r = rows[-1]
        rows.append([Xor(r[i], Or(r[i - 1], r[i - 2])) for i in range(2, len(r))])
    for t, b in enumerate(e):
        s.add(Xor(rows[t][-1], rows[t + 1][-1]) == bool(b))
    return s.check() == sat


def f4(w):
    cur = [()]
    for x in w:
        cur = [v + (s,) for v in cur for s in ((0,) if x == 0 else (1, 2)) if te.win(v + (s,))]
    assert is_or_word([1, 0] * 10) and not is_or_word([int(c) for c in "0111010111110111010"])
    print(f"F4 F2 word: finite game chain to length 1 exists: {bool(cur)}; z3 on G says OR word: {is_or_word(w)} "
          "(controls: (10)^10 sat, F3 word unsat)", flush=True)


def f5():
    st = {p: i for i, p in enumerate(itertools.product(range(3), repeat=2))}
    two = [p for p in st if p not in ((1, 0), (1, 1))]
    res = {}
    for k in range(1, len(two) + 1):
        for forb in itertools.combinations(two, k):
            X = [dict() for _ in st]
            for (a, b), i in st.items():
                for c in range(3):
                    if (a, b) in OPTS and (b, c) in OPTS and (a, b) not in forb and (b, c) not in forb:
                        X[i][c] = st[(b, c)]
            X = from_dfa(X)
            if not X:
                res[forb] = ("empty", 0.0)
                continue
            out = {}
            n, Xf, stable = fixpoint(X, 12, lambda n, X, E, s: out.update(h=entropy_bits(E), size=len(X)))
            if not Xf:
                res[forb] = (f"empty at n={n}", 0.0)
            else:
                res[forb] = ("STABLE" if stable else f"not stable, |X_{n}|={out['size']}", round(out["h"], 5))
            if res[forb][0].startswith("not") or res[forb][1] > 1e-9:
                print(f"F5 forbid {forb}: {res[forb]}", flush=True)
    print(f"F5 {len(res)} restrictions: {Counter(r[0].split(',')[0].split(' at')[0] for r in res.values())}; "
          f"stable with h(e) > 0: {[f for f, r in res.items() if r[0] == 'STABLE' and r[1] > 1e-9]}", flush=True)


def f6(T=26, lanes=1 << 20, reps=16):
    rng = np.random.default_rng(20260918)
    cnt = {n: Counter() for n in range(12, T + 1)}
    for _ in range(reps):
        y = rng.integers(0, 1 << 63, size=(2 * T + 1, lanes), dtype=np.uint64) ^ (
            rng.integers(0, 2, size=(2 * T + 1, lanes), dtype=np.uint64) << np.uint64(63))
        tr = np.zeros((T, lanes), dtype=np.uint64)
        for t in range(T):
            tr[t] = y[-1]
            y = y[2:] ^ (y[1:-1] | y[:-2])
        bits = np.unpackbits(tr.view(np.uint8).reshape(T, lanes, 8), axis=2, bitorder="little").reshape(T, -1)
        word = np.zeros(bits.shape[1], dtype=np.int64)
        for t in range(T):
            word |= bits[t].astype(np.int64) << t
            if t + 1 >= 12:
                u, c = np.unique(word, return_counts=True)
                cnt[t + 1].update(dict(zip(u.tolist(), c.tolist())))
    N = reps * lanes * 64
    H = {n: float(-sum(c / N * np.log2(c / N) for c in cnt[n].values())) for n in cnt}
    print(f"F6 Bernoulli block entropies, {N} samples, seed 20260918: " + " ".join(
        f"h_{n}={H[n + 1] - H[n]:.4f}" for n in range(12, T)), flush=True)
    W = dict(zip(range(12, 21), (1576, 2670, 4518, 7626, 12840, 21542, 36048, 60258, 100592)))
    print("F6 sampler check, distinct sampled traces / exact W(T) from E1: " + " ".join(
        f"T={n}:{len(cnt[n])}/{W[n]}" for n in W), flush=True)


if __name__ == "__main__":
    w = f1_f2()
    f3()
    f4(w)
    f5()
    f6()
