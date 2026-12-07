#!/usr/bin/env python3
"""Companion to source_residuals.py: the reduced-state count and two families that do not
carry a non-regularity proof of L_1(c).  Reported in RESULTS-SOURCE-RESIDUALS.md.

  uv run --no-project python source_residual_families.py [M=3000] [P=11]

Part 1: E(p) raw endpoint states and E13(p) states after identifying 1 with 3 in every
        column and diagonal entry except the last symbol, p = 4..11 (compare S_1(p)).
Part 2: membership b(m) = [u_m in L_1(c)] along prefixes of periodic drives and along
        2^m v, m <= M: least (preperiod, period) with both <= M/3.
Part 3: the single-defect family u_a = 2^a 1 2^(p-a-1): which prefixes share a reduced
        state, and the shortest separating suffix (<= Q) for the rest.
"""
import sys
import time
from itertools import product

sys.dont_write_bytecode = True
import os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import seam_history_inheritance as shi  # noqa: E402
from psi_kernel import Endpoint  # noqa: E402

M = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
P = int(sys.argv[2]) if len(sys.argv) > 2 else 11


def q13(t):
    return tuple(1 if x == 3 else x for x in t)


def reduced(st):
    col, dia = tuple(st.column), tuple(st.diagonal)
    return q13(col[:-1]) + col[-1:], q13(dia)


def member(st, w, c):
    return shi.run(st, w, len(w), c, "wide", 1)[0]


def part1():
    raw = {p: set() for p in range(4, P + 1)}
    red = {p: set() for p in range(4, P + 1)}

    def rec(st, L):
        if L in raw:
            raw[L].add((tuple(st.column), tuple(st.diagonal)))
            red[L].add(reduced(st))
        if L == P:
            return
        for s in (1, 2):
            n = st.clone()
            n.append(s)
            rec(n, L + 1)

    rec(Endpoint(), 0)
    print("== part 1: raw and reduced endpoint states ==")
    print(" p   E(p)  E13(p)")
    for p in range(4, P + 1):
        print(f"{p:2d} {len(raw[p]):6d} {len(red[p]):7d}")


def least_period(b):
    n, lim = len(b), len(b) // 3
    for per in range(1, lim + 1):
        t = 0
        for m in range(n - per - 1, -1, -1):
            if b[m] != b[m + per]:
                t = m + 1
                break
        if t <= lim:
            return t, per
    return None


def part2():
    print("\n== part 2: membership along one-parameter families, m <= %d ==" % M)

    def drive(pattern):
        st, w = Endpoint(), ()
        for m in range(1, M + 1):
            s = pattern[(m - 1) % len(pattern)]
            st.append(s)
            w = w + (s,)
            yield st, w

    def const_then(v):
        st, w = Endpoint(), ()
        for m in range(1, M + 1):
            st.append(2)
            w = w + (2,)
            s2 = st.clone()
            for x in v:
                s2.append(x)
            yield s2, w + v

    fams = [("(12)^m", drive((1, 2))), ("(21)^m", drive((2, 1))), ("2^m", drive((2,))), ("1^m", drive((1,))),
            ("(122)^m", drive((1, 2, 2))), ("(1222)^m", drive((1, 2, 2, 2))), ("(112)^m", drive((1, 1, 2))),
            ("(12222)^m", drive((1, 2, 2, 2, 2)))]
    for v in ((1,), (1, 2), (1, 1, 2), (1, 2, 1), (1, 1, 2, 1), (1, 2, 2, 1, 2)):
        fams.append(("2^m " + "".join(map(str, v)), const_then(v)))
    for name, gen in fams:
        seqs = {2: [], 3: []}
        for st, w in gen:
            for c in (2, 3):
                seqs[c].append(member(st, w, c))
        for c in (2, 3):
            lp = least_period(seqs[c])
            print(f"{name:12s} c={c}: " + (f"preperiod {lp[0]} period {lp[1]}" if lp else "no (preperiod, period) <= M/3")
                  + f"  head={''.join(map(str, seqs[c][:40]))}", flush=True)


def part3(p, Q, c):
    vecs, states = {}, {}
    lens = []
    for a in range(p):
        w = tuple(2 if i != a else 1 for i in range(p))
        st = Endpoint()
        for s in w:
            st.append(s)
        states[a] = reduced(st)
        bits = []
        lens = []

        def rec(st, word, L):
            if L > 0:
                bits.append(member(st, word, c))
                lens.append(L)
            if L == Q:
                return
            for s in (1, 2):
                n = st.clone()
                n.append(s)
                rec(n, word + (s,), L + 1)

        rec(st, w, 0)
        vecs[a] = bits
    same_state, unsep, seps = [], [], {}
    for a in range(p):
        for b in range(a + 1, p):
            if states[a] == states[b]:
                same_state.append((a, b))
                continue
            best = None
            for x, y, L in zip(vecs[a], vecs[b], lens):
                if x != y and (best is None or L < best):
                    best = L
            if best is None:
                unsep.append((a, b))
            else:
                seps[(a, b)] = best
    shallow = sorted({x for pr in same_state for x in pr})
    print(f"p={p} Q={Q} c={c}: pairs sharing a reduced state {len(same_state)} (defect depths {shallow}); "
          f"distinct reduced states unseparated within Q: {len(unsep)}; "
          f"max shortest separator among the rest {max(seps.values()) if seps else None}")


def main():
    t0 = time.monotonic()
    part1()
    part2()
    print("\n== part 3: single-defect family 2^a 1 2^(p-a-1) ==")
    for p in (12, 20, 28):
        for c in (2, 3):
            part3(p, 12, c)
    print(f"elapsed {time.monotonic() - t0:.1f}s")


if __name__ == "__main__":
    main()
