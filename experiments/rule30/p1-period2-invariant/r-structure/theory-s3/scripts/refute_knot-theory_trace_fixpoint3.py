"""F7: greatest fixed point of the column game inside legal cap (forbidden 3-blocks), every set keeping all 2-blocks.

Game, step, e_image and entropy from refute_knot-theory_trace_fixpoint.py. Y_S = legal words avoiding the 3-blocks in S.
Only S whose essential graph keeps all 7 legal 2-blocks (F5 showed any 2-block loss leaves h(e) = 0).
Sound prunes: h(e(X_n)) = 0 at any n kills S (the fixed point lies in X_n); gfp(Y_S) is inside gfp(Y_S') for S' inside S, so a dead S' kills S.
Dead = empty, or h(e(X_n)) = 0 at some n (exact: every SCC of the e-automaton is at most a cycle). Iterate X_(n+1) = X_n cap CPre(X_n) to n = NMAX or |X_n| > SCAP (unresolved).
Usage: uv run --no-project --with numpy --with z3-solver python refute_knot-theory_trace_fixpoint3.py
"""
import importlib.util
import pathlib
from collections import Counter
from multiprocessing import Pool

_spec = importlib.util.spec_from_file_location(
    "fx", pathlib.Path(__file__).with_name("refute_knot-theory_trace_fixpoint.py"))
fx = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fx)

NMAX, SCAP = 12, 600
TWO = list(fx.OPTS)
THREE = [(a, b, c) for (a, b) in TWO for c in range(3) if (b, c) in fx.OPTS]


def allowed(m):
    return {t for i, t in enumerate(THREE) if not (m >> i) & 1}


def keeps_all_2blocks(m):
    ok = allowed(m)
    succ = {p: [q for q in TWO if p[1] == q[0] and (p[0], p[1], q[1]) in ok] for p in TWO}
    alive = set(TWO)
    while True:
        keep = {p for p in alive if any(q in alive for q in succ[p]) and any(p in succ[r] for r in alive)}
        if keep == alive:
            return len(alive) == len(TWO)
        alive = keep


def sft(m):
    ok, st = allowed(m), {p: i for i, p in enumerate(TWO)}
    X = [dict() for _ in TWO]
    for (a, b), i in st.items():
        for c in range(3):
            if (a, b, c) in ok:
                X[i][c] = st[(b, c)]
    return fx.from_dfa(X)


def zero_entropy(trans):
    """Exact: h = 0 iff every strongly connected component carries at most as many edges as states."""
    n, order, seen = len(trans), [], [False] * len(trans)
    for s in range(n):
        if seen[s]:
            continue
        seen[s], stack = True, [(s, iter(trans[s].values()))]
        while stack:
            q, it = stack[-1]
            nxt = next((r for r in it if not seen[r]), None)
            if nxt is None:
                order.append(q)
                stack.pop()
            else:
                seen[nxt] = True
                stack.append((nxt, iter(trans[nxt].values())))
    rev = [[] for _ in range(n)]
    for q, r in enumerate(trans):
        for q2 in r.values():
            rev[q2].append(q)
    comp = [-1] * n
    for s in reversed(order):
        if comp[s] < 0:
            comp[s], stack = s, [s]
            while stack:
                q = stack.pop()
                for p in rev[q]:
                    if comp[p] < 0:
                        comp[p] = s
                        stack.append(p)
    nodes, edges = Counter(comp), Counter(comp[q] for q, r in enumerate(trans) for q2 in r.values() if comp[q2] == comp[q])
    return all(edges[c] <= nodes[c] for c in nodes)


def run(m):
    X = sft(m)
    for n in range(NMAX + 1):
        E = fx.e_image(X)
        h = fx.entropy_bits(E)
        if zero_entropy(E):
            return m, "h0", n, len(X), 0.0
        Y = fx.step(X)
        if not Y:
            return m, "empty", n + 1, 0, 0.0
        if fx.first_escape(X, Y, (0, 1, 2)) is None:
            return m, "STABLE+", n, len(X), h
        if len(Y) > SCAP:
            return m, "unresolved-cap", n + 1, len(Y), fx.entropy_bits(fx.e_image(Y))
        X = Y
    return m, "unresolved-n", NMAX, len(X), fx.entropy_bits(fx.e_image(X))


def name(m):
    return " ".join("".join(map(str, t)) for i, t in enumerate(THREE) if (m >> i) & 1)


def main():
    surv = [m for m in range(1, 1 << len(THREE)) if keeps_all_2blocks(m)]
    print(f"F7 {len(THREE)} legal 3-blocks; {len(surv)} forbidden sets keep all 7 2-blocks", flush=True)
    print(f"F7 filtered singletons (lose a 2-block): {[name(1 << i) for i in range(len(THREE)) if (1 << i) not in surv]}", flush=True)
    res, dead = {}, set()
    with Pool() as pool:
        for k in range(1, len(THREE) + 1):
            level = [m for m in surv if bin(m).count("1") == k]
            todo = []
            for m in level:
                if any((m & ~(1 << i)) in dead for i in range(len(THREE)) if (m >> i) & 1):
                    res[m] = ("pruned",)
                    dead.add(m)
                else:
                    todo.append(m)
            for m, kind, n, size, h in pool.imap_unordered(run, todo):
                res[m] = (kind, n, size, h)
                if kind in ("h0", "empty"):
                    dead.add(m)
                if kind not in ("h0", "empty") or k == 1:
                    print(f"F7 forbid [{name(m)}]: {kind} n={n} |X|={size} h(e)={h:.5f}", flush=True)
            if level:
                c = Counter(res[m][0] for m in level)
                print(f"F7 size {k}: {len(level)} sets {dict(c)}", flush=True)
    pos = [m for m, r in res.items() if r[0] == "STABLE+"]
    print(f"F7 total {dict(Counter(r[0] for r in res.values()))}; stable with h(e) > 0: {[name(m) for m in pos]}",
          flush=True)


if __name__ == "__main__":
    main()
