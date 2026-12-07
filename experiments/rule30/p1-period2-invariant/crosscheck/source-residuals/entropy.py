"""Reduced-state count restricted to low-weight prefixes (test of 'growth carried by generic prefixes')."""
from __future__ import annotations

import sys

import numpy as np

SCR = "experiments/rule30/p1-period2-invariant/crosscheck/source-residuals"
sys.path.insert(0, SCR)
import kernel_np as K  # noqa: E402

for p in (12, 16):
    col, diag = K.all_words_state(p)
    rc, rd = K.reduce_key(col, diag, "both")
    M = np.ascontiguousarray(np.vstack([rc, rd]).T)
    w = np.arange(1 << p)
    ones = p - np.array([bin(x).count("1") for x in w])  # symbol 1 is bit 0
    out = []
    for k in range(p + 1):
        sel = ones <= k
        out.append((k, int(sel.sum()), len(np.unique(M[sel], axis=0))))
    print(f"p={p}: (max #1s, #words, #reduced states) = {out}")
    # words with weight exactly k
    outk = [(k, len(np.unique(M[ones == k], axis=0))) for k in range(p + 1)]
    print(f"p={p}: by exact #1s: {outk}")
