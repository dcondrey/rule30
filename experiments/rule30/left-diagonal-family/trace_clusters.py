"""Do left rows separate under the one-time trace? For Rule 30, word w, width W: after n one-times, the
number of distinct traces, the largest cluster, whether clusters are permanent (same partition at 2n and
4n), the rows of the largest cluster, and the pinned target's fibre. Writes trace_clusters.json."""
import json, sys
from collections import Counter, defaultdict
import numpy as np

def traces(rule, word, phase, W, nmax):
    p = len(word); c = [int(word[(t + phase) % p]) for t in range(nmax * p + 8 * W)]
    T = len(c); rows = np.arange(1 << W, dtype=np.int64); width = W + T + 4
    x = np.zeros((1 << W, width), dtype=np.uint8)
    for i in range(W): x[:, width - 1 - W + i] = (rows >> i) & 1
    keys = {}; cur = np.zeros(1 << W, dtype=object); cur[:] = 0; n = 0; snaps = {}
    pinned = np.ones(1 << W, dtype=bool); pin_fibre = {}
    for t in range(T):
        x[:, width - 1] = c[t]
        if c[t] == 1:
            bit = x[:, width - 2].astype(np.int64)
            cur = cur * 2 + bit; n += 1
            pinned &= (bit == (1 ^ c[t + 1]))
            if n in (W, 2 * W, 4 * W, 8 * W) or n == nmax:
                cnt = Counter(cur.tolist()); snaps[n] = dict(distinct=len(cnt), largest=max(cnt.values()),
                    clusters_ge2=sum(1 for v in cnt.values() if v >= 2), rows_in_clusters=sum(v for v in cnt.values() if v >= 2))
                big = max(cnt, key=cnt.get); snaps[n]["largest_rows"] = sorted(int(r) for r in rows[np.array([k == big for k in cur.tolist()])])[:20]
                snaps[n]["pin_fibre"] = int(pinned.sum())
            if n >= nmax: break
        a = np.zeros_like(x); a[:, 1:] = x[:, :-1]; b = np.zeros_like(x); b[:, :-1] = x[:, 1:]
        x = a ^ (x | b) if rule == 30 else a ^ ((1 - x) & b)
        x[:, width - 1] = 0
    return snaps

out = {}
for word in ("01", "011", "0111", "0001"):
    s = traces(30, word, 0, 14, 112)
    out[word] = s
    for n in sorted(s):
        d = s[n]; print(f"rule30 {word} W=14 n={n}: distinct {d['distinct']}, largest {d['largest']}, clusters>=2: {d['clusters_ge2']} holding {d['rows_in_clusters']} rows, pin fibre {d['pin_fibre']}, largest rows {d['largest_rows'][:8]}")
json.dump(out, open("trace_clusters.json", "w"))
