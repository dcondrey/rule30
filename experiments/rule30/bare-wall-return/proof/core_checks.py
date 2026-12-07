"""Exact checks on the window cores (refine.py outputs).
1. B (44-state SCC of K_20) is a time-periodic 9-cell core: its 9-prefixes cycle with period 3
   blocks under every exterior that stays in B.
2. No state of Core_32 projects into B, so no row (any tail) stays in B forever.
3. The 20-prefix 825650 (every C_m, m >= 3) lies in A.
4. Diagnostic on seeds of width <= W: bad samples whose row is outside A u B (at most 42 blocks of
   any trajectory are spent outside A u B u S20, by the height bound) versus inside Core_32.
Writes core_checks.json."""
import json
import sys
from pathlib import Path

import numpy as np

from lib import G, certified, bits

HERE = Path(__file__).resolve().parent
S = np.load(HERE.parents[1] / "safe-invariant" / "safe_L20.npy").astype(bool)
lab = np.load(HERE / "K20_scc_labels.npy")
info = json.loads((HERE / "K20_height.json").read_text())
A, B = info["label_A"], info["label_B"]
M20 = (1 << 20) - 1
out = {}
Bm = np.flatnonzero((lab == B) & ~S)
cyc = {}
for s in Bm:
    for e in range(16):
        t = G(int(s) | (e << 20)) & M20
        if not S[t] and lab[t] == B:
            cyc.setdefault(int(s) & 511, set()).add(t & 511)
out["B_9prefix_successors"] = {bits(k, 9): sorted(bits(v, 9) for v in vs) for k, vs in cyc.items()}
c32 = np.load(HERE / "core_L32.npy")
p20 = np.unique(c32 & M20)
out["core32_states"] = int(len(c32))
out["core32_20prefixes"] = int(len(p20))
out["core32_20prefixes_in_B"] = int((lab[p20] == B).sum())
out["core32_20prefixes_in_A"] = int((lab[p20] == A).sum())
out["825650_in_A"] = bool(lab[825650] == A and not S[825650])
W = int(sys.argv[1]) if len(sys.argv) > 1 else 14
core32 = set(int(x) for x in c32)
tot = outside = in32 = 0
maxout = 0
for y0 in range(1 << W):
    y, nout = y0, 0
    for k in range(4000):
        if certified(y):
            break
        p = y & M20
        o = not (lab[p] in (A, B))
        nout += o
        if y & 1:
            tot += 1; outside += o; in32 += (y & ((1 << 32) - 1)) in core32
        y = G(y)
    maxout = max(maxout, nout)
out["diag"] = dict(W=W, bad_samples=tot, bad_outside_AB=outside, bad_in_core32=in32,
                   max_blocks_outside_AB_before_entry=maxout)
print(json.dumps(out, indent=1))
(HERE / "core_checks.json").write_text(json.dumps(out) + "\n")
