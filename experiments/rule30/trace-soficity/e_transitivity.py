"""(E) Finite transitivity check of the width-2 trace language: for words u, v of length l,
the least gap g with some z of length g and uzv in L2(2l+g).

Usage: uv run --offline --no-project --with numpy python e_transitivity.py NPZ_CACHE [NMAX] [LMAX]
Writes transitivity.json. A pair (u, v) with no gap g <= NMAX-2l is reported as unlinked;
a pair linked at gap g is linked for every larger g only if the shift lemma applies, which
is not assumed here (the language is not known to be mixing).
"""
import json
import sys

import numpy as np

import trace_lang as tl

Z = np.load(sys.argv[1])
nmax = int(sys.argv[2]) if len(sys.argv) > 2 else 21
lmax = int(sys.argv[3]) if len(sys.argv) > 3 else 4
out = {"date": "2026-10-04", "nmax": nmax, "per_l": {}}


def compact(a, b, n):
    return (a & tl.mask(n)) | ((b & tl.mask(n)) << np.uint64(n))


for l in range(1, lmax + 1):
    nw = len(Z[f"L{l}"])
    seen = set()
    first_gap = {}
    gaps_complete = None
    for g in range(0, nmax - 2 * l + 1):
        a, b = tl.unpack(Z[f"L{2 * l + g}"])
        u = compact(a, b, l)
        v = compact(a >> np.uint64(l + g), b >> np.uint64(l + g), l)
        pairs = np.unique((u << np.uint64(2 * l)) | v)
        new = set(pairs.tolist()) - seen
        for p in new:
            first_gap[p] = g
        seen |= new
        print(f"l={l} g={g}: pairs linked {len(seen)} / {nw * nw}", flush=True)
        if len(seen) == nw * nw and gaps_complete is None:
            gaps_complete = g
    hist = {}
    for g in first_gap.values():
        hist[g] = hist.get(g, 0) + 1
    out["per_l"][l] = {"n_words": nw, "pairs": nw * nw, "linked": len(seen), "all_linked_by_gap": gaps_complete,
                       "first_gap_histogram": dict(sorted(hist.items()))}
json.dump(out, open("transitivity.json", "w"), indent=1)
