"""Sceptic test of section 4: do the prefixes u_m of a periodic drive (and the single-defect family across
lengths) fall into boundedly many horizon-q Nerode classes of L_1(c), or does the class count grow with q?

For each drive and m <= M, signature(u_m) = ( [u_m v in L_1(c)] for 1 <= |v| <= q ), run at scale |u_m v|.
Count distinct signatures among m in [1, M] and among m in [M/2, M] for each q.
"""
from __future__ import annotations

import sys
import time

import numpy as np

SCR = "experiments/rule30/p1-period2-invariant/crosscheck/source-residuals"
sys.path.insert(0, SCR)
import kernel_np as K  # noqa: E402
from psi_kernel import Endpoint  # noqa: E402

M = int(sys.argv[1]) if len(sys.argv) > 1 else 400
Q = int(sys.argv[2]) if len(sys.argv) > 2 else 9
t0 = time.time()


def signatures_from_state(col, diag, depth0, q):
    """col (L+1, B), diag (L, B): B prefixes of equal length L=depth0. Returns dict c -> list over l of (B, 2^l) bool."""
    out = {2: [], 3: []}
    ccol, cdiag = col, diag
    B = col.shape[1]
    for l in range(1, q + 1):
        ccol, cdiag = K.extend_level(ccol, cdiag)
        cells, blocked, _ = K.forced_run(ccol, cdiag, depth0 + l, 1)
        for c in (2, 3):
            out[c].append(((cells[0] == c) & ~blocked[0]).reshape(B, 1 << l))
    return out


def count_classes(sig_by_m, q):
    """sig_by_m: list over m of dict c -> list over l of (1, 2^l) arrays. Returns {c: [count at horizon q' for q' in 1..q]}."""
    res = {}
    for c in (2, 3):
        counts = []
        counts_tail = []
        for qq in range(1, q + 1):
            keys = []
            for sig in sig_by_m:
                keys.append(np.packbits(np.hstack([sig[c][l - 1] for l in range(1, qq + 1)]).astype(np.uint8), axis=1).tobytes())
            counts.append(len(set(keys)))
            counts_tail.append(len(set(keys[len(keys) // 2:])))
        res[c] = (counts, counts_tail)
    return res


for drive in ("2", "12", "1", "122", "1222", "112", "12222", "21"):
    d = list(map(int, drive))
    e = Endpoint()
    sigs = []
    for m in range(1, M + 1):
        e.append(d[(m - 1) % len(d)])
        col = np.array(e.column, dtype=np.uint8).reshape(-1, 1)
        diag = np.array(e.diagonal, dtype=np.uint8).reshape(-1, 1)
        sigs.append(signatures_from_state(col, diag, m, Q))
    res = count_classes(sigs, Q)
    for c in (2, 3):
        print(f"drive ({drive})^inf prefixes u_m, m<=M={M}, c={c}: distinct horizon-q signatures for q=1..{Q}: {res[c][0]}; among m in [{M // 2 + 1},{M}]: {res[c][1]}", flush=True)
    print(f"  t={time.time() - t0:.1f}s", flush=True)

# single-defect family across lengths p = 8..PMAX at horizon QD
PMAX = 40
QD = 6
allkeys = {2: [], 3: []}
per_p = {2: [], 3: []}
for p in range(8, PMAX + 1):
    cols, diags = [], []
    for a in range(p):
        e = Endpoint()
        for k in range(p):
            e.append(1 if k == a else 2)
        cols.append(e.column)
        diags.append(e.diagonal)
    col = np.array(cols, dtype=np.uint8).T
    diag = np.array(diags, dtype=np.uint8).T
    sig = signatures_from_state(col, diag, p, QD)
    for c in (2, 3):
        mat = np.hstack(sig[c]).astype(np.uint8)
        keys = [np.packbits(mat[a]).tobytes() + bytes([0]) for a in range(p)]
        # horizon-3 separation within the length
        mat3 = np.hstack(sig[c][:3]).astype(np.uint8)
        keys3 = {np.packbits(mat3[a]).tobytes() for a in range(p)}
        per_p[c].append((p, len(set(keys)), len(keys3), p - (p + 5) // 4))
        allkeys[c].extend(keys)
for c in (2, 3):
    print(f"single-defect family, c={c}: per p (p, distinct horizon-{QD} signatures, distinct horizon-3 signatures, p - floor((p+5)/4)) = {per_p[c]}")
    print(f"single-defect family, c={c}: pooled over p=8..{PMAX}: distinct horizon-{QD} signatures = {len(set(allkeys[c]))} of {len(allkeys[c])} prefixes; sum of per-p distinct = {sum(x[1] for x in per_p[c])}")
print(f"elapsed {time.time() - t0:.1f}s")
