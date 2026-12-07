"""Referee's independent test of the eleven identities (P0, P1.H/E/b/a, P2.H/Hc/E/Hu/cone/prod/ext) on every
binary W of length n in [N1, N2] and on W Q_2(W), W Q_3(W) (forced run, wide grammar, maxrows n + 4), flipping
every position i of every sequence.  Formulas are written from the prose of section 2, not from
propagation_law.py.  P2.ext is tested in the STRONGER letter form the prose states ((da, db)(u-1, d) != 0),
not the cell form the document's script tests (T[u-1][d] differs).  Also counts how often the two differ.
usage: check_p1p2.py N1 N2.  Exit 1 on any failure."""
import sys
from itertools import product
from ref_core import triangle, cell, Hb, Lo, Eb, qa, qb, forced_run

N1, N2 = int(sys.argv[1]), int(sys.argv[2])


def beta_i(T, i, d):
    if i == 0 or d == -i - 1:
        return 0
    return sum(1 for dp in range(-i, d) if Lo(cell(T, i - 1, dp)) == 0) & 1


def check_seq(S, cnt, fails):
    L = len(S)
    T = triangle(S)
    for i in range(L):
        Sp = list(S)
        Sp[i] = 3 - Sp[i]
        Tp = triangle(Sp)
        for u in range(i):
            cnt["P0"] += 1
            if T[u] != Tp[u]:
                fails.append(("P0", S, i, u))
        # P1 on column i, depths [-i-1, i]
        for d in range(-i - 1, i + 1):
            x, y = cell(T, i, d), cell(Tp, i, d)
            bt = beta_i(T, i, d)
            cnt["P1"] += 1
            if Hb(y) != Hb(x) ^ 1:
                fails.append(("P1.H", S, i, d))
            if Eb(y) != Eb(x) ^ bt:
                fails.append(("P1.E", S, i, d))
            if qb(y) != qb(x) ^ 1 ^ bt:
                fails.append(("P1.b", S, i, d))
            if qa(y) != (Hb(x) & (Eb(x) ^ bt)):
                fails.append(("P1.a", S, i, d))
            if (qa(y) ^ qa(x)) != (Eb(x) ^ (Hb(x) & bt)):
                fails.append(("P1.da", S, i, d))
        # P2.H, P2.Hc, P2.E on column i+1, depths [-i-2, i+1]
        if i + 1 < L:
            u = i + 1
            if Hb(cell(T, u, -u - 1)) ^ Hb(cell(Tp, u, -u - 1)) != 0 or Eb(cell(T, u, -u - 1)) ^ Eb(cell(Tp, u, -u - 1)) != 0:
                fails.append(("P2.src", S, i))
            if Eb(cell(T, u, -u)) ^ Eb(cell(Tp, u, -u)) != 0:
                fails.append(("P2.E.init", S, i))
            acc = 0
            accc = 0
            for d in range(-u, u + 1):
                cnt["P2.H"] += 1
                dh = Hb(cell(T, u, d)) ^ Hb(cell(Tp, u, d))
                if dh != acc:
                    fails.append(("P2.H", S, i, d))
                if dh != accc:
                    fails.append(("P2.Hc", S, i, d))
                if d < u:
                    acc ^= qa(cell(T, i, d)) ^ qa(cell(Tp, i, d))
                    if d >= -i:
                        accc ^= Eb(cell(T, i, d)) ^ (Hb(cell(T, i, d)) & beta_i(T, i, d))
            for d in range(-u, u):
                cnt["P2.E"] += 1
                x, y = cell(T, u, d), cell(Tp, u, d)
                xi, yi = cell(T, i, d), cell(Tp, i, d)
                dF, dh = Eb(x) ^ Eb(y), Hb(x) ^ Hb(y)
                db = qb(xi) ^ qb(yi)
                if db != 1 ^ beta_i(T, i, d):
                    fails.append(("P2.E.db", S, i, d))
                pred = dF ^ (Hb(x) & db) ^ (dh & qb(xi)) ^ (dh & db)
                x1, y1 = cell(T, u, d + 1), cell(Tp, u, d + 1)
                if (Eb(x1) ^ Eb(y1)) != pred:
                    fails.append(("P2.E", S, i, d))
        # P2.Hu, P2.cone, P2.prod, P2.ext(letter) on every column u > i
        for u in range(i + 1, L):
            acc = 0
            for d in range(-u - 1, u + 1):
                x, y = cell(T, u, d), cell(Tp, u, d)
                cnt["P2.Hu"] += 1
                if (Hb(x) ^ Hb(y)) != acc:
                    fails.append(("P2.Hu", S, i, u, d))
                if d < u - 2 * i - 1 and x != y:
                    fails.append(("P2.cone", S, i, u, d))
                if -u <= d < u:
                    xi, yi = cell(T, u - 1, d), cell(Tp, u - 1, d)
                    acc ^= qa(xi) ^ qa(yi)
                    h, F = Hb(x), Eb(x)
                    dh, dF = h ^ Hb(y), F ^ Eb(y)
                    a, b = qa(xi), qb(xi)
                    da, db = a ^ qa(yi), b ^ qb(yi)
                    cnt["P2.prod"] += 1
                    if (qa(x) ^ qa(y)) != (((1 ^ h) & dF) ^ (dh & (F ^ dF))) or (qb(x) ^ qb(y)) != (dh ^ dF):
                        fails.append(("P2.prod.emit", S, i, u, d))
                    x1, y1 = cell(T, u, d + 1), cell(Tp, u, d + 1)
                    if (Hb(x1) ^ Hb(y1)) != (dh ^ da) or (Eb(x1) ^ Eb(y1)) != (dF ^ (h & db) ^ (dh & b) ^ (dh & db)):
                        fails.append(("P2.prod.step", S, i, u, d))
                    z0 = (x == y)
                    z1 = (x1 == y1)
                    cnt["P2.ext"] += 1
                    if z0 != z1 and (da, db) == (0, 0):
                        fails.append(("P2.ext.letter", S, i, u, d))
                    if (da, db) == (0, 0) and xi != yi:
                        cnt["cell-differs-letter-equal"] += 1
                        if z0 != z1:
                            cnt["ext-would-pass-cell-form-only"] += 1


total = {}
allfails = []
nseq = 0
for n in range(N1, N2 + 1):
    cnt = {}
    for k in ("P0", "P1", "P2.H", "P2.E", "P2.Hu", "P2.prod", "P2.ext", "cell-differs-letter-equal", "ext-would-pass-cell-form-only"):
        cnt[k] = 0
    fails = []
    seqs = set()
    for W in product((1, 2), repeat=n):
        seqs.add(W)
        for c in (2, 3):
            r, Q, _ = forced_run(W, c)
            seqs.add(W + Q)
    for S in sorted(seqs):
        check_seq(S, cnt, fails)
    nseq += len(seqs)
    print(f"n={n}: {len(seqs)} sequences, max length {max(map(len, seqs))}; " + ", ".join(f"{k} {v}" for k, v in cnt.items()) + f"; failures {len(fails)}", flush=True)
    if fails:
        print("   first failure:", fails[0])
    for k, v in cnt.items():
        total[k] = total.get(k, 0) + v
    allfails += fails
print(f"TOTAL sequences {nseq}; " + ", ".join(f"{k} {v}" for k, v in total.items()))
print("ALL PASS" if not allfails else f"FAILURES {len(allfails)}: first {allfails[0]}")
sys.exit(1 if allfails else 0)
