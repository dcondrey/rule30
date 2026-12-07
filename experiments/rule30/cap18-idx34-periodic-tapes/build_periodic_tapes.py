"""Terminal signatures of eventually periodic scalar tapes and their H-tail orbits.

Signature rows: W_d(m) = y_(d+m)(m), where y_j(k) is the pair after the
incoming signature pair x_j has crossed k symbols of the birth suffix.
Inverting one scan step gives the right-looking second-order rule

    W_d(m) = (U ^ (V | a), V ^ (p | b)),
    (U,V) = W_(d-1)(m+1), (a,b) = W_(d-2)(m+1), p = high bit of W_(d-1)(m),

with W_0(m) = 3 t_m, W_(-1)(m) = 3 - t_(m-1) (m >= 1; the appended birth symbol), and x_d = W_d(0).
H = A^-1 is the left-looking block map
    u_i = U_i ^ (V_i | U_(i-1)),  v_i = V_i ^ (V_(i-1) | (U_(i-1) ^ U_(i-2))),
zero-padded on the left.
"""
from __future__ import annotations

import argparse
import hashlib
from itertools import product
import json
from pathlib import Path
import time

HERE = Path(__file__).resolve().parent


def inv(nxt, older, p_src):
    U, V = nxt >> 1, nxt & 1
    a, b = older >> 1, older & 1
    p = p_src >> 1
    return 2 * (U ^ (V | a)) + (V ^ (p | b))


def row_step(r1, r2):
    """Cyclic rows (tuples of length p): W_d from W_(d-1)=r1, W_(d-2)=r2."""
    n = len(r1)
    return tuple(inv(r1[(m + 1) % n], r2[(m + 1) % n], r1[m]) for m in range(n))


def primitive(v):
    n = len(v)
    return all(v != v[k:] + v[:k] for k in range(1, n) if n % k == 0)


def least_rotation(c):
    """Booth's algorithm: start index of the lexicographically least rotation."""
    s = c + c
    f = [-1] * len(s)
    k = 0
    for j in range(1, len(s)):
        sj = s[j]
        i = f[j - k - 1]
        while i != -1 and sj != s[k + i + 1]:
            if sj < s[k + i + 1]:
                k = j - i - 1
            i = f[i]
        if sj != s[k + i + 1]:
            if sj < s[k]:
                k = j
            f[j - k] = -1
        else:
            f[j - k] = i + 1
    return k


def canonical_cycle(c):
    """Minimal period word, rotated to its lexicographic minimum."""
    c = tuple(c)
    n = len(c)
    for k in range(1, n + 1):
        if n % k == 0 and c == c[:k] * (n // k):
            c = c[:k]
            break
    r = least_rotation(c)
    return c[r:] + c[:r]


def signature_tail(w, v):
    """Exact eventually periodic signature of the tape w v^inf.

    Rows are stored on positions 0..M-1, M = L+1+p, and extended by
    W(m) = W(L+1 + (m-L-1) % p) for m >= M. Every row is periodic from L+1
    with period p: W_0 and W_(-1) are, and the rule at m reads only m, m+1.
    Returns (prefix, cycle, d0): x_d = prefix[d] for d < d0 and
    x_d = cycle[(d - d0) % len(cycle)] for d >= d0.
    """
    L, p = len(w), len(v)
    M = L + 1 + p
    tape = lambda m: w[m] if m < L else v[(m - L) % p]
    ext = lambda m: m if m < M else L + 1 + (m - L - 1) % p
    rm1 = tuple([0] + [3 - tape(m - 1) for m in range(1, M)])  # index 0 unused
    r0 = tuple(3 * tape(m) for m in range(M))
    nxt_idx = [ext(m + 1) for m in range(M)]
    xs, seen, state, d = [], {}, (rm1, r0), 0
    while state not in seen:
        seen[state] = d
        xs.append(state[1][0])
        r2, r1 = state
        cur = tuple(inv(r1[nxt_idx[m]], r2[nxt_idx[m]], r1[m]) for m in range(M))
        state = (r1, cur)
        d += 1
    d0 = seen[state]
    return xs[:d0], tuple(xs[d0:]), d0


def f_cyclic(c):
    n = len(c)
    out = []
    for i in range(n):
        U, V = c[i] >> 1, c[i] & 1
        U1, V1 = c[i - 1] >> 1, c[i - 1] & 1
        U2 = c[i - 2] >> 1
        out.append(2 * (U ^ (V | U1)) + (V ^ (V1 | (U1 ^ U2))))
    return tuple(out)


def tail_orbit(cycle):
    """f-orbit of the periodic tail: (hits_zero_at or None, transient, cycle)."""
    seq, seen = [], {}
    c = canonical_cycle(cycle)
    while c not in seen:
        seen[c] = len(seq)
        seq.append(c)
        if set(c) == {0}:
            return len(seq) - 1, seq, None
        c = canonical_cycle(f_cyclic(c))
    start = seen[c]
    return None, seq[:start], seq[start:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--max-period', type=int, default=8)
    ap.add_argument('--max-preperiod', type=int, default=6)
    ap.add_argument('--out', default=str(HERE / 'periodic_tapes.json'))
    args = ap.parse_args()
    t0 = time.time()
    tails = {}
    tail_ids = {}
    tapes = []
    exceptions = []
    for p in range(1, args.max_period + 1):
        for v in product((0, 1), repeat=p):
            if not primitive(v):
                continue
            for L in range(args.max_preperiod + 1):
                for w in product((0, 1), repeat=L):
                    if L and w[-1] == v[-1]:
                        continue  # w v^inf = w[:-1] (rotated v)^inf: shorter preperiod
                    prefix, cycle, d0 = signature_tail(w, v)
                    key = canonical_cycle(cycle)
                    if key not in tails:
                        z, trans, cyc = tail_orbit(key)
                        tails[key] = dict(zero_at=z, transient=[''.join(map(str, c)) for c in trans],
                                          cycle=None if cyc is None else [''.join(map(str, c)) for c in cyc])
                    if key not in tail_ids:
                        tail_ids[key] = len(tail_ids)
                    n = len(key)
                    offset = (''.join(map(str, key)) * 2).find(''.join(map(str, cycle[:n])))
                    assert cycle == (key[offset:] + key[:offset]) * (len(cycle) // n)
                    # cycle = rotation of the tail word by offset, repeated q/len(tail) times
                    rec = dict(w=''.join(map(str, w)), v=''.join(map(str, v)), d0=d0,
                               prefix=''.join(map(str, prefix)), q=len(cycle),
                               tail_id=tail_ids[key], offset=offset)
                    tapes.append(rec)
                    if tails[key]['zero_at'] is not None:
                        exceptions.append(rec)
    summary = dict(max_period=args.max_period, max_preperiod=args.max_preperiod,
                   tapes=len(tapes), distinct_tails=len(tails), exceptions=len(exceptions),
                   tail_periods=sorted({len(k) for k in tails}),
                   orbit_cycle_lengths=sorted({len(t['cycle']) for t in tails.values() if t['cycle']}),
                   seconds=round(time.time() - t0, 1),
                   source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    data = dict(summary=summary,
                tails=[dict(id=tail_ids[k], word=''.join(map(str, k)), **tails[k])
                       for k in sorted(tails, key=tail_ids.get)],
                exceptions=exceptions, tapes=tapes)
    Path(args.out).write_text(json.dumps(data, indent=1) + '\n')
    print(json.dumps(summary))


if __name__ == '__main__':
    main()
