"""Witness against ranks that are functions of the developer's K20 SCC label (read-only use of
../proof/K20_scc_labels.npy): a consecutive first return h -> h' on seed 577201 with both 20-prefixes
in one SCC, and a pair of returns 28 blocks apart with identical 20-prefix. Writes cex_scc_constant.json."""
import json
import numpy as np
from adv_returns import chain, first_return

lab = np.load("../proof/K20_scc_labels.npy")
M = (1 << 20) - 1
s = 577201
vis, st = chain(s)
pair = next((a, b) for a, b in zip(vis, vis[1:]) if lab[a[1] & M] == lab[b[1] & M])
rep = next((vis[i], vis[i + 5]) for i in range(len(vis) - 5) if (vis[i][1] ^ vis[i + 5][1]) & M == 0)
(k1, h1), (k2, h2) = pair
assert first_return(h1) == (h2, k2 - k1)
out = dict(seed=s, status=st, label=int(lab[h1 & M]), block_h=k1, h=h1, h_next=h2, gap=k2 - k1,
           note="SCC label equal on h and h' so any rank factoring through the K20 SCC label (e.g. an SCC-condensation height) "
                "is not strictly decreasing here",
           same_20_prefix_returns=dict(block_i=rep[0][0], block_j=rep[1][0], prefix20=rep[0][1] & M),
           replay="from adv_returns import first_return; first_return(%d) == (%d, %d)" % (h1, h2, k2 - k1))
open("cex_scc_constant.json", "w").write(json.dumps(out) + "\n")
print({k: v for k, v in out.items() if k not in ("h", "h_next")})
