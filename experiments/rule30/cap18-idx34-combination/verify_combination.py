"""Independent re-check of combination_checks.json and RESULTS.md's finite claims.

Does not import build_combination.py. Columns come from the retained spatial
cascade column_seam_intertwining.{initial, cascade_step, local_step};
signatures from cumulative_history_transfer.signature; Z is re-implemented
from the Lean definition (Rule30SurvivalBridge.lean, lines 48-79).
Writes verification.json with status and sha256 of RESULTS.md and artifacts.
Corrupted controls must fail: a pair 3-cycle (not unitriangular, order 3),
birth symbol 3t instead of 3-t, letters applied in reverse spatial order, and
a tampered saved order.
"""
from __future__ import annotations

import copy
import hashlib
import json
from itertools import product
from math import lcm
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from column_seam_intertwining import cascade_step, initial, local_step  # noqa: E402
from cumulative_history_transfer import signature  # noqa: E402


def sig_pairs(tape):
    q = signature(list(tape))
    return [(q >> (2 * i + 1)) & 3 for i in range(len(tape))]


def column(word, depth, reverse=False):
    states = initial(''.join(map(str, word)), 0)
    if reverse:
        states = tuple(reversed(states))
    out = []
    for _ in range(depth):
        states, x = cascade_step(states, 0)
        out.append(x)
    return out


def letter_map(prev, sym):
    """Temporal column map of one spatial letter, via local_step (8-state form)."""
    def f(col):
        state, out = 4 * prev + sym, []
        for x in col:
            state, y = local_step(state, x)
            out.append(y)
        return out
    return f


def inverse_of(f, m):
    table = {tuple(f(list(c))): list(c) for c in product(range(4), repeat=m)}
    return lambda col: table[tuple(col)]


def unitriangular(f, m):
    def bitv(col):
        return [b for x in col for b in (x & 1, x >> 1)]
    for col in product(range(4), repeat=m):
        ib, ob = bitv(list(col)), bitv(f(list(col)))
        for k in range(2 * m):
            jb = ib[:]
            jb[k] ^= 1
            c2 = [jb[2 * i] + 2 * jb[2 * i + 1] for i in range(m)]
            o2 = bitv(f(c2))
            if o2[:k] != ob[:k] or o2[k] == ob[k]:
                return False
    return True


def order(f, m):
    cols = list(product(range(4), repeat=m))
    idx = {c: i for i, c in enumerate(cols)}
    img = [idx[tuple(f(list(c)))] for c in cols]
    seen, o = set(), 1
    for i in range(len(cols)):
        n, j = 0, i
        while j not in seen:
            seen.add(j)
            j = img[j]
            n += 1
        if n:
            o = lcm(o, n)
    return o


def Z(w, birth=lambda s: 3 - s):
    u = v = al = 0
    em = []
    for s in w:
        a, b = s >> 1, s & 1
        v = v ^ (al | b)
        u = u ^ (v | a)
        al = a
        em.append(2 * u + v)
    return (em + [birth(u)], u) if u == v else None


def zrun(w, cap, birth=lambda s: 3 - s):
    tape = []
    for _ in range(cap):
        r = Z(w, birth)
        if r is None:
            return tape, True
        w, s = r
        tape.append(s)
    return tape, False


# spatial letters (previous high, symbol) realising A,B,D: A=(0,0) B=(0,1) D=(1,3)
LET = {"A": (0, 0), "B": (0, 1), "C": (1, 2), "D": (0, 3)}


def main():
    saved = json.loads((HERE / "combination_checks.json").read_text())
    res, ok = {}, True

    # 1. triangularity, forward and inverse, depths 1..4
    tri = {}
    for name, (p, s) in LET.items():
        for m in range(1, 5):
            f = letter_map(p, s)
            tri.setdefault(name, True)
            tri.setdefault(name + "^-1", True)
            tri[name] &= unitriangular(f, m)
            tri[name + "^-1"] &= unitriangular(inverse_of(f, m), m)
    res["triangular"] = tri
    ok &= all(tri.values()) and all(saved["triangular"].values())

    # 2. orders, depths 1..7, must equal saved and be powers of two
    ords = []
    for m in range(1, 8):
        row = {"depth": m}
        for name in ("A", "B", "D"):
            row[name] = order(letter_map(*LET[name]), m)
        ords.append(row)
    res["orders"] = ords
    ok &= ords == saved["orders"][:7]
    ok &= all(r[k] & (r[k] - 1) == 0 for r in ords for k in "ABD")

    # 3. frontier column equals signature of its Z tape; dies on the next pair
    nf = 0
    for r in range(1, 7):
        for w in product(range(4), repeat=r):
            if w[0] < 2:
                continue
            tape, died = zrun(list(w), 64)
            assert died
            col = column(w, len(tape) + 1)
            assert col[:len(tape)] == sig_pairs(tape), w
            assert all(col[:len(tape) + 1] != sig_pairs(tape + [s]) for s in (0, 1)), w
            nf += 1
    res["frontier_columns"] = nf
    ok &= nf == saved["frontier_columns"]["frontiers"]

    # 4. zero continuation = Z run of the birth suffix (L <= 10 here)
    def zero_cont_matches(birth):
        bad = 0
        for L in range(0, 11):
            for h in product(range(2), repeat=L):
                # rebuild suffix by the signature scan with the retained column
                x = sig_pairs(h)
                suffix, ph = [], 0
                for j, xj in enumerate(x):
                    u, v, p = xj >> 1, xj & 1, ph
                    em = []
                    for s in suffix:
                        a, b = s >> 1, s & 1
                        v ^= p | b; u ^= v | a; p = a
                        em.append(2 * u + v)
                    assert u == v == h[j]
                    suffix, ph = em + [3 - u], xj >> 1
                # one zero step with prev_high ph, then pure zero input
                def gstep(sf, p0):
                    u = v = 0
                    p = p0
                    em = []
                    for s in sf:
                        a, b = s >> 1, s & 1
                        v ^= p | b; u ^= v | a; p = a
                        em.append(2 * u + v)
                    return (em + [3 - u], u) if u == v else None
                first = gstep(suffix, ph)
                if first is None:
                    continue
                sf, gt = first[0], []
                zt, _ = zrun(list(sf), 150, birth)
                for _ in range(150):
                    r2 = gstep(sf, 0)
                    if r2 is None:
                        break
                    sf, s = r2
                    gt.append(s)
                bad += zt != gt
        return bad
    res["zero_continuation_mismatches"] = zero_cont_matches(lambda s: 3 - s)
    ok &= res["zero_continuation_mismatches"] == 0

    # 5. seam-34 prefix periodicity at depth 5 via the cascade
    m = 5
    oD, oA = order(letter_map(*LET["D"]), m), order(letter_map(*LET["A"]), m)
    word = lambda a, b: [3, 0, 3, 2, 2] + [2] * a + [1, 0, 0] + [0] * b + [3, 2]
    per_ok = all(column(word(a, b), m) == column(word(a % oD, b % oA), m)
                 for a in range(0, 2 * oD, 3) for b in range(0, 2 * oA, 5))
    res["seam34_period_depth5"] = dict(order_D=oD, order_A=oA, ok=per_ok)
    ok &= per_ok and saved["seam34_prefix_period"][m - 1]["order_D"] == oD

    # corrupted controls: each must fail
    controls = {}
    cyc = lambda col: [{0: 1, 1: 2, 2: 0, 3: 3}[col[0]]] + col[1:]
    controls["pair_3cycle_not_unitriangular"] = not unitriangular(cyc, 2)
    controls["pair_3cycle_order_not_2power"] = order(cyc, 2) == 3
    controls["birth_3t_breaks_zero_continuation"] = zero_cont_matches(lambda s: 3 * s) > 0
    rev_bad = 0
    for w in product(range(4), repeat=4):
        if w[0] < 2:
            continue
        tape, _ = zrun(list(w), 64)
        rev_bad += column(w, len(tape), reverse=True) != sig_pairs(tape)
    controls["reversed_letter_order_breaks_columns"] = rev_bad > 0
    tampered = copy.deepcopy(saved)
    tampered["orders"][5]["D"] = 96
    controls["tampered_order_detected"] = tampered["orders"][:7] != ords
    res["controls"] = controls
    ok &= all(controls.values())

    arts = {}
    for name in ("RESULTS.md", "combination_checks.json", "build_combination.py",
                 "verify_combination.py", "SCOPE.md"):
        pth = HERE / name
        if pth.exists():
            arts[name] = hashlib.sha256(pth.read_bytes()).hexdigest()
    out = dict(date="2026-09-29", status="pass" if ok else "FAIL",
               checks=res, sha256=arts)
    (HERE / "verification.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
