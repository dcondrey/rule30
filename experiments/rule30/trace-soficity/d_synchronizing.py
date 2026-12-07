"""(D) Synchronizing words (Kopra 2021 Def 1.6) in the width-2 trace language, bounded test.

Usage: uv run --offline --no-project --with numpy python d_synchronizing.py NPZ_CACHE [NMAX] [LMAX]
Writes synchronizing-words.json.

w of length l is synchronizing if uw, wv in L imply uwv in L for all u, v. At bound
(p, q): u ranges over L2(p), v over L2(q). w survives (p, q) iff
#{(u, v) : uwv in L2(p+l+q)} == #{u : uw in L2(p+l)} * #{v : wv in L2(l+q)}.
A failure at (p, q) is a certificate that w is not synchronizing; survivors can only
shrink as p, q grow.

Width 1 is the full shift, where every word is synchronizing; that case is recorded, not
computed.
"""
import json
import sys

import numpy as np

import trace_lang as tl

cache = sys.argv[1]
nmax = int(sys.argv[2]) if len(sys.argv) > 2 else 20
lmax = int(sys.argv[3]) if len(sys.argv) > 3 else 8

Z = np.load(cache)
L = {n: Z[f"L{n}"] for n in range(1, nmax + 1)}


def compact(a, b, n):
    return (a & tl.mask(n)) | ((b & tl.mask(n)) << np.uint64(n))


def counts_by_window(n, start, l):
    """Histogram over compact length-l keys of the sub-block at times start..start+l-1 of L2(n)."""
    a, b = tl.unpack(L[n])
    k = compact(a >> np.uint64(start), b >> np.uint64(start), l)
    h = np.bincount(k.astype(np.int64), minlength=1 << (2 * l))
    return h


def letters(key, l):
    return "".join(str(int((key >> t) & 1) + 2 * int((key >> (l + t)) & 1)) for t in range(l))


out = {"date": "2026-10-04", "nmax": nmax, "lmax": lmax, "width1": "full shift: every word synchronizing (left-permutivity)",
       "survivors_by_l_and_bound": {}, "survivors_at_max_bound": {}, "certified_non_synchronizing": {}}
for l in range(1, lmax + 1):
    words = compact(*tl.unpack(L[l]), l)
    nwords = len(words)
    row = {}
    last = None
    b = 0
    while True:
        b += 1
        p = q = b
        if p + l + q > nmax:
            break
        C = counts_by_window(p + l + q, p, l)
        A = counts_by_window(p + l, p, l)
        B = counts_by_window(l + q, 0, l)
        surv = words[C[words] == A[words] * B[words]]
        row[f"p=q={b}"] = int(len(surv))
        last = (b, surv)
        print(f"l={l} p=q={b}: {len(surv)} / {nwords} survive", flush=True)
    # asymmetric bounds at the window edge: use all remaining budget on one side
    extra = {}
    for p, q in ((nmax - l - 1, 1), (1, nmax - l - 1)):
        if p >= 1 and q >= 1:
            C = counts_by_window(p + l + q, p, l)
            A = counts_by_window(p + l, p, l)
            B = counts_by_window(l + q, 0, l)
            surv = words[C[words] == A[words] * B[words]]
            extra[f"p={p},q={q}"] = int(len(surv))
    out["survivors_by_l_and_bound"][l] = {"n_words": int(nwords), **row, **extra}
    bmax, surv = last
    out["survivors_at_max_bound"][l] = {"bound": bmax, "count": int(len(surv)),
                                        "words": [letters(int(w), l) for w in surv[:64].tolist()]}
    out["certified_non_synchronizing"][l] = int(nwords - len(surv))

json.dump(out, open("synchronizing-words.json", "w"), indent=1)
print(json.dumps(out["survivors_at_max_bound"], indent=1))
