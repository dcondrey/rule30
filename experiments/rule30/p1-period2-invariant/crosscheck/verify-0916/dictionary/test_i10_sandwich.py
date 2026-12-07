"""I10 sandwiches. Own exhaustive census of all width-w seeds (leftmost 1), w = 5..18, with
own vectorised Rule 30, own S_0 / S_n / S_(n+2); D_n^hc(c) and D_n^wide(c) from
seam_history_inheritance.run (their definition). Checks
  n + D_n^hc <= M_HC^(11) <= M_HC <= n + 2 + D_(n+1)^hc       (hard-core sandwich)
  n + D_n^wide <= M_J <= n + 2 + D_(n+1)^wide                   (wide sandwich)
and the two identities the derivation rests on:
  direct : S_n(s) = run_c(e_0..e_(n-1)) on seeds with pins k < n, cut_0 = c, leading 11 if c = 3
  shifted: S_(n+2)(s) = run_c(e_1..e_(n+1)) on seeds with pins k <= n+1, and the shifted
           configuration's cut'_0 (scale n+1) equals c, computed two ways.
The shifted identity is also sampled at widths 19..26 (document: exhaustive to 18 only)."""
import itertools
import random
import sys

import numpy as np

from mine import S, backward_row, chart, endpoint_word, evolve, halfplane, pair, triangle
from psi_kernel import Endpoint
from seam_history_inheritance import run as sh_run

fails = 0
run_cache = {}


def run_c(W, c):
    key = (W, c)
    if key not in run_cache:
        st = Endpoint()
        for s in W:
            st.append(s)
        run_cache[key] = sh_run(st, W, len(W), c, "wide", 3 * len(W) + 8)
    return run_cache[key]


def D(n, c, hc):
    best = 0
    for W in itertools.product((1, 2), repeat=n):
        if hc and any(a == b == 1 for a, b in zip(W, W[1:])):
            continue
        best = max(best, run_c(W, c)[0])
    return best


def vstep(row, t):
    N, L = row.shape
    ext = np.zeros((N, L + 2), dtype=np.uint8)
    ext[:, 1:L + 1] = row
    ext[:, L + 1] = t & 1
    left = np.zeros((N, L + 1), dtype=np.uint8)
    left[:, 1:] = ext[:, :L]
    return left ^ (ext[:, :L + 1] | ext[:, 1:])


def leading(ok):
    return np.cumprod(ok.astype(np.int64), axis=0).sum(axis=0)


bad = None
print(" w  n c |  M_HC M_HC11 M_J | n+D^hc n+2+D^hc' | n+D^w n+2+D^w' | direct shifted")
for w in range(5, 19):
    n = (w - 3) // 2
    c = 2 if w % 2 else 3
    N = 1 << (w - 1)
    idx = np.arange(N)
    row = np.zeros((N, w), dtype=np.uint8)
    row[:, 0] = 1
    for b in range(w - 1):
        row[:, w - 1 - b] = (idx >> b) & 1
    row0 = row.copy()
    K = w + 14
    col = []
    for t in range(2 * K + 2):
        col.append(row[:, -1].copy())
        row = vstep(row, t)
    Lm = np.array(col, dtype=np.int64)
    E = 2 * Lm[0::2] + (Lm[0::2] ^ Lm[1::2])
    pin = Lm[1::2] == 1
    j11 = np.zeros_like(pin)
    j11[1:] = (E[:-1] == 1) & (E[1:] == 1)
    ok = pin & ~j11
    S0 = leading(ok)
    Sn = leading(ok[n:])
    Sn2 = leading(ok[n + 2:])
    assert S0.max() < K - 3
    M_HC = int(S0.max())
    lead11 = (row0[:, 1] == 1) if c == 3 else np.ones(N, dtype=bool)
    M_HC11 = int(S0[lead11].max())
    pins_n = pin[:n].all(axis=0)
    M_J = int((n + Sn[pins_n]).max())
    Dn, Dn1 = D(n, c, True), D(n + 1, c, True)
    Wn, Wn1 = D(n, c, False), D(n + 1, c, False)
    hc_ok = n + Dn <= M_HC11 <= M_HC <= n + 2 + Dn1
    wide_ok = n + Wn <= M_J <= n + 2 + Wn1
    # direct identity
    xm = {0: np.ones(N, np.int64), -1: np.ones(N, np.int64)}
    for i in range(-2, -(2 * n + 4), -1):
        prev = row0[:, w + i + 1].astype(np.int64) if -w <= i + 1 <= -1 else np.zeros(N, np.int64)
        xm[i] = prev ^ (xm[i + 1] | xm[i + 2])
    cut0 = 2 * xm[-(2 * n + 2)] + xm[-(2 * n + 3)]
    direct = pins_n & (cut0 == c) & lead11
    nd = ns = 0
    for s in np.nonzero(direct)[0]:
        W = tuple(int(v) for v in E[:n, s])
        r, f = run_c(W, c)
        nd += 1
        if r != int(Sn[s]) or f != tuple(int(v) for v in E[n:n + r, s]):
            bad = bad or ("direct", w, s, W, r, int(Sn[s]))
    if nd != 2 ** n:
        bad = bad or ("direct count", w, nd)
    # shifted identity, and cut'_0 = c two ways: (i) the seed's own e_(n+2) is the unique symbol
    # with T[n+1][n+1](e_1..e_(n+2)) = c, (ii) pair (x(1,-(2n+4)), x(1,-(2n+5))) = c from row 1
    shifted = pin[:n + 2].all(axis=0)
    row1 = vstep(row0, 0)
    for s in np.nonzero(shifted)[0]:
        W2 = tuple(int(v) for v in E[1:n + 2, s])
        r, f = run_c(W2, c)
        ns += 1
        if r != int(Sn2[s]) or f != tuple(int(v) for v in E[n + 2:n + 2 + r, s]):
            bad = bad or ("shifted", w, s, W2, r, int(Sn2[s]))
        e2 = tuple(int(v) for v in E[1:n + 3, s])
        if triangle(e2)[(n + 1, n + 1)] != c:
            bad = bad or ("shifted cut0 via triangle", w, s, e2)
    x1 = lambda i: row1[:, (w + 1) + i].astype(np.int64) if -(w + 1) <= i <= -1 else np.zeros(N, np.int64)  # noqa: E731
    cut0p = 2 * x1(-(2 * n + 4)) + x1(-(2 * n + 5))
    if not (cut0p == c).all():
        bad = bad or ("shifted cut0 via row 1", w)
    print(f"{w:2d} {n:2d} {c} |  {M_HC:4d} {M_HC11:6d} {M_J:3d} | {n + Dn:6d} {n + 2 + Dn1:9d} | "
          f"{n + Wn:5d} {n + 2 + Wn1:8d} | {nd:6d} {ns:7d}  {'ok' if hc_ok and wide_ok else 'VIOLATED'}")
    if not (hc_ok and wide_ok):
        bad = bad or ("sandwich", w)
print("PASS" if bad is None else f"FAIL {bad}", "sandwiches, direct and shifted identities, cut'_0 = c, w = 5..18")
fails += bad is not None

# sampled shifted identity at w = 19..26 with the scalar evolution
rng = random.Random(26)
bad = None
n_s = 0
for _ in range(300):
    w = rng.randint(19, 26)
    n = (w - 3) // 2
    c = 2 if w % 2 else 3
    row0 = [1] + [rng.randint(0, 1) for _ in range(w - 1)]
    rows, col = evolve(row0, 2 * (n + 3 * n + 12) + 2)
    e = endpoint_word(col)
    if not all(s in (1, 2) for s in e[:n + 2]):
        continue
    n_s += 1
    W2 = tuple(e[1:n + 2])
    r, f = run_c(W2, c)
    if r != S(e, n + 2) or f != tuple(e[n + 2:n + 2 + r]):
        bad = bad or (row0, W2, r, S(e, n + 2))
    if triangle(tuple(e[1:n + 3]))[(n + 1, n + 1)] != c:
        bad = bad or ("cut0'", row0)
    # and S_0 = n + 2 + S_(n+2) whenever the first n+2 pass with no 11
    if not any(a == b == 1 for a, b in zip(e[:n + 2], e[1:n + 2])) and S(e, 0) != n + 2 + S(e, n + 2):
        bad = bad or ("S0 split", row0)
print(f"sampled shifted identity at w = 19..26: {n_s} seeds with pins k <= n+1")
print("PASS" if bad is None else f"FAIL {bad}", "shifted identity and cut'_0 = c beyond the document's range")
fails += bad is not None

print("I10 RESULT:", "ALL PASS" if fails == 0 else f"{fails} FAILURES")
sys.exit(1 if fails else 0)
