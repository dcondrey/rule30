"""Uniform bound on bad samples outside A (exact, every row, any tail).
Along any trajectory the K_20 condensation height never increases (scc_height.py). Let w(s) be the
largest number of bad states (x_1 = 1) among trivial-SCC states on any K_20 path from s, counting
A and B as weight-0 nodes that are passed through. Then the bad samples at trivial states are at
most max w, and those in B at most 9 (b_stay.py, window 32). Writes outside_A.json."""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
L = 20; N = 1 << L
S = np.load(HERE.parents[1] / "safe-invariant" / "safe_L20.npy").astype(bool)
lab = np.load(HERE / "K20_scc_labels.npy").astype(np.int64)
info = json.loads((HERE / "K20_height.json").read_text())
A, B = info["label_A"], info["label_B"]


def Gv(y):
    for c in (0, 1, 1, 1):
        y = ((y << 1) | c) ^ (y | (y >> 1))
    return y


s = np.arange(N, dtype=np.int64)
succ = np.stack([Gv(s | (e << L)) & (N - 1) for e in range(16)])
core = (lab == A) | (lab == B)
wt = np.where(core | S, 0, s & 1)
w = np.zeros(N, np.int64)
for it in range(200):
    ok = ~S[succ] & (lab[succ] != lab[None, :])            # cross-SCC edges inside K
    cand = np.where(ok, w[succ], 0).max(axis=0)
    m = np.zeros(lab.max() + 1, np.int64)                  # within A or B: max over the SCC
    np.maximum.at(m, lab[~S], cand[~S])
    new = np.where(S, 0, np.where(core, m[lab], cand + wt))
    if (new == w).all():
        break
    w = new
out = dict(max_bad_at_trivial_states=int(w.max()), rounds=it, worst_state=int(np.argmax(w)),
           B_stay_bad_max=json.loads((HERE / "b_stay.json").read_text())["32"]["most_bad_in_stay"])
out["bad_outside_A_bound"] = out["max_bad_at_trivial_states"] + out["B_stay_bad_max"]
print(out)
(HERE / "outside_A.json").write_text(json.dumps(out) + "\n")
