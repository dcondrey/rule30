"""Forced continuation Q_W of a source W: the unique length-m word with F^n(W Q)=T(c^m).

J(F^n(WQ)) = M_W(J(Q)) and M_W is invertible, so J(Q_W) = M_W^{-1}(J(T(c^m))).
Validation: for random W,Q the inverse recovers J(Q) from J(F^n(WQ)) exactly.
Counts how many distinct forced words exist over a source language (a coarser
invariant than M_W) and how far a forced word can stay binary / hard-core / 12a.
"""
import sys, json, random, time
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'p1-period2-invariant')); sys.path.insert(0, str(ROOT))
from endpoint_section_machine import block_section, J, OUTPUT, SECTION
from rw_homogeneous_source_exclusion import terminal, power, morph
from action_classes import words, ST, OUT, SEC

INV = np.zeros((7, 4), dtype=np.int64)
for s in range(7):
    for x in range(4):
        INV[s, OUT[s, x]] = x

def inverse_apply(secs, y):
    """y: (N,m) J-words. Returns M_W^{-1}(y) row-wise: apply s_1^{-1} first."""
    N, n = secs.shape
    cur = y.copy()
    for i in range(n):
        s = secs[:, i].copy(); nxt = np.empty_like(cur)
        for t in range(cur.shape[1]):
            x = INV[s, cur[:, t]]
            nxt[:, t] = x
            s = SEC[s, x]
        cur = nxt
    return cur

def secs_of(ws):
    return np.array([[ST.index(c) for c in block_section(w)[1]] for w in ws], dtype=np.int64)

def validate(trials=60, seed=3):
    rnd = random.Random(seed); ok = 0
    for _ in range(trials):
        n = rnd.randrange(2, 9); m = rnd.randrange(2, 9)
        W = tuple(rnd.choice((1, 2)) for _ in range(n))
        Q = tuple(rnd.choice((1, 2)) for _ in range(m))
        e = power(morph, W+Q, n)
        assert len(e) == m
        y = inverse_apply(secs_of([W]), np.array([J(e)], dtype=np.int64))[0]
        assert tuple(y.tolist()) == J(Q), (W, Q)
        ok += 1
    return ok

def decode_binary(jw):
    """J^{-1} restricted to binary words: brute lookup table built per length."""
    raise NotImplementedError

def run(lang, n, r, c):
    m = n+r+2
    z = np.array(J(terminal((c,)*m)), dtype=np.int64)
    ws = words(lang, n)
    y = inverse_apply(secs_of(ws), np.tile(z, (len(ws), 1)))
    return ws, y

def forced_stats(lang, n, r, c):
    ws, y = run(lang, n, r, c)
    m = n+r+2
    distinct = len({tuple(row) for row in y.tolist()})
    return {'lang': lang, 'n': n, 'r': r, 'c': c, 'sources': len(ws), 'distinct_forced_J_words': distinct}

if __name__ == '__main__':
    print('validated random (W,Q) inversions:', validate())
    lang, lo, hi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    for n in range(lo, hi+1):
        for c in (2, 3):
            for r in (0, 1, 2):
                print(json.dumps(forced_stats(lang, n, r, c)), flush=True)
