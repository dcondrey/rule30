"""Finite implementation checks behind RESULTS.md (seam 34, periodic-tape combination).

Every check here tests an identity that the written proofs use; none is a
sampled lifetime or a claim about an unbounded family. Writes
combination_checks.json.

  1. triangular: each column letter F_(a,c) and its inverse is unitriangular in
     the bit order v_0,u_0,v_1,u_1,...: flipping input bit k flips output bit k
     and no earlier output bit (depths 1..5, exhaustive);
  2. orders: the depth-m restrictions of A, B, D are permutations of 2-power
     order (m = 1..8), and their exact orders;
  3. frontier_columns: for every legal frontier of length r <= 6, the column
     F_(s_(r-1)) ... F_(s_0)(0) agrees with sig(tape) through the Z lifetime and
     fails the next guard;
  4. zero_continuation: for every guarded history of length L <= 12, one zero
     step later the zero-input guard process equals the Z run of the birth
     suffix, symbol for symbol, until death (cap 200 updates);
  5. strip: Z(0^k w) has the lifetime of Z(w), and a frontier headed by 1 is
     headed by 3 after one successful update (all words of length <= 7);
  6. seam34_prefix_period: the depth-m prefix of the family-34 column depends
     only on (a mod ord_m(D), b mod ord_m(A)), m = 1..6.
"""
from __future__ import annotations

import hashlib
import json
from itertools import product
from math import lcm
from pathlib import Path

HERE = Path(__file__).resolve().parent


def letter_apply(state, col, inverse=False):
    a, c = state
    out = []
    for x in col:
        hi, lo = x >> 1, x & 1
        if inverse:
            u = hi ^ (lo | a)
            v = lo ^ c
            a, c = hi, u | lo
            out.append(2 * u + v)
        else:
            V = lo ^ c
            U = hi ^ (V | a)
            a, c = U, hi | V
            out.append(2 * U + V)
    return out


LETTERS = {"A": (0, 0), "B": (0, 1), "C": (1, 0), "D": (1, 1)}


def bits(col):
    out = []
    for x in col:
        out += [x & 1, x >> 1]  # v_i then u_i
    return out


def unbits(bs):
    return [bs[2 * i] + 2 * bs[2 * i + 1] for i in range(len(bs) // 2)]


def is_unitriangular(f, m):
    for col in product(range(4), repeat=m):
        base = bits(f(list(col)))
        ib = bits(list(col))
        for k in range(2 * m):
            flipped = ib[:]
            flipped[k] ^= 1
            out = bits(f(unbits(flipped)))
            if out[:k] != base[:k] or out[k] == base[k]:
                return False
    return True


def perm_order(f, m):
    cols = list(product(range(4), repeat=m))
    index = {c: i for i, c in enumerate(cols)}
    image = [index[tuple(f(list(c)))] for c in cols]
    assert sorted(image) == list(range(len(cols)))
    seen, order = [False] * len(cols), 1
    for i in range(len(cols)):
        if not seen[i]:
            n, j = 0, i
            while not seen[j]:
                seen[j] = True
                j = image[j]
                n += 1
            order = lcm(order, n)
    return order


def z_step(w):
    """Lean Z: scan memory (u,v,alpha) from (0,0,0); pass iff u == v; append 3-s."""
    u = v = al = 0
    out = []
    for s in w:
        a, b = s >> 1, s & 1
        v ^= al | b
        u ^= v | a
        al = a
        out.append(2 * u + v)
    if u != v:
        return None
    return out + [3 - u], u


def z_run(w, cap):
    tape, traj = [], []
    for _ in range(cap):
        r = z_step(w)
        if r is None:
            return tape, traj, True
        w, s = r
        tape.append(s)
        traj.append(tuple(w))
    return tape, traj, False


def guard_step(suffix, prev_high, x):
    u, v, p = x >> 1, x & 1, prev_high
    out = []
    for s in suffix:
        a, b = s >> 1, s & 1
        v ^= p | b
        u ^= v | a
        p = a
        out.append(2 * u + v)
    if u != v:
        return None
    return out + [3 - u], x >> 1, u


def sig(tape):
    suffix, ph, col = [], 0, []
    for s in tape:
        for x in range(4):
            r = guard_step(suffix, ph, x)
            if r and r[2] == s:
                col.append(x)
                suffix, ph = r[0], r[1]
                break
    return col


def frontier_letters(word):
    prev, states = 0, []
    for s in word:
        states.append((s >> 1, prev | (s & 1)))
        prev = s >> 1
    return states


def frontier_column(word, depth):
    col = [0] * depth
    for st in frontier_letters(word):
        col = letter_apply(st, col)
    return col


def check_frontiers(rmax=6, cap=64):
    count, maxlife = 0, 0
    for r in range(1, rmax + 1):
        for w in product(range(4), repeat=r):
            if w[0] < 2:
                continue
            tape, _, died = z_run(list(w), cap)
            assert died, w
            n = len(tape)
            col = frontier_column(list(w), n + 1)
            assert col[:n] == sig(tape), (w, 'column differs from signature')
            # Death: the next pair passes neither scalar's guard.
            suffix, ph = [], 0
            for x in col[:n]:
                suffix, ph, _ = guard_step(suffix, ph, x)
            assert guard_step(suffix, ph, col[n]) is None, (w, 'did not die')
            count += 1
            maxlife = max(maxlife, n)
    return dict(frontiers=count, max_lifetime=maxlife, r_max=rmax)


def check_zero_continuation(lmax=12, cap=200):
    checked, legal_heads, one_heads, zero_heads = 0, 0, 0, 0
    for L in range(0, lmax + 1):
        for h in product(range(2), repeat=L):
            suffix, ph = [], 0
            for s in h:
                for x in range(4):
                    r = guard_step(suffix, ph, x)
                    if r and r[2] == s:
                        suffix, ph = r[0], r[1]
                        break
            first = guard_step(suffix, ph, 0)
            if first is None:
                continue
            suffix = first[0]
            head = next((s for s in suffix if s), None)
            if head is None:
                zero_heads += 1
            elif head >= 2:
                legal_heads += 1
            else:
                one_heads += 1
            # zero-input continuation from prev_high = 0 vs the Z run of suffix
            zt, ztraj, zdied = z_run(list(suffix), cap)
            g, gph, gtape, gtraj = list(suffix), 0, [], []
            for _ in range(cap):
                r = guard_step(g, gph, 0)
                if r is None:
                    break
                g, gph, s = r
                gtape.append(s)
                gtraj.append(tuple(g))
            assert zt == gtape and ztraj == gtraj, h
            checked += 1
    return dict(histories_checked=checked, L_max=lmax,
                suffix_heads=dict(legal=legal_heads, one=one_heads,
                                  all_zero=zero_heads))


def check_strip(nmax=7, cap=80):
    n_strip = n_one = 0
    for n in range(1, nmax + 1):
        for w in product(range(4), repeat=n):
            w = list(w)
            t1, _, d1 = z_run(w, cap)
            for k in (1, 2):
                t2, _, d2 = z_run([0] * k + w, cap)
                assert (t1, d1) == (t2, d2), w
                n_strip += 1
            if w[0] == 1:
                r = z_step(w)
                if r is not None:
                    assert r[0][0] == 3, w
                n_one += 1
    return dict(strip_checks=n_strip, one_headed_words=n_one, n_max=nmax)


def seam34_word(a, b):
    return [3, 0, 3, 2, 2] + [2] * a + [1, 0, 0] + [0] * b + [3, 2]


def check_seam34_period(mmax=6):
    rows = []
    for m in range(1, mmax + 1):
        oD = perm_order(lambda c: letter_apply(LETTERS["D"], c), m)
        oA = perm_order(lambda c: letter_apply(LETTERS["A"], c), m)
        span_a, span_b = 2 * oD, 2 * oA
        for a in range(span_a):
            for b in range(span_b):
                col = frontier_column(seam34_word(a, b), m)
                ref = frontier_column(seam34_word(a % oD, b % oA), m)
                assert col == ref, (m, a, b)
        rows.append(dict(depth=m, order_D=oD, order_A=oA,
                         pairs_checked=span_a * span_b))
    return rows


def main():
    tri = {}
    for name, st in LETTERS.items():
        for inv in (False, True):
            key = name + ("^-1" if inv else "")
            tri[key] = all(is_unitriangular(
                lambda c, st=st, inv=inv: letter_apply(st, c, inv), m)
                for m in range(1, 6))
    orders = []
    for m in range(1, 9):
        row = {"depth": m}
        for name in ("A", "B", "D"):
            o = perm_order(lambda c, st=LETTERS[name]: letter_apply(st, c), m)
            assert o & (o - 1) == 0, (name, m, o)
            row[name] = o
        orders.append(row)
    out = dict(
        date="2026-09-29",
        triangular=tri,
        orders=orders,
        frontier_columns=check_frontiers(),
        zero_continuation=check_zero_continuation(),
        strip=check_strip(),
        seam34_prefix_period=check_seam34_period(),
    )
    assert all(tri.values())
    path = HERE / "combination_checks.json"
    path.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    print("sha256", hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
