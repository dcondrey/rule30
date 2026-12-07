"""Witness that no rank depending only on the L-cell wall prefix (L <= Lmax) can decrease along chains:
two H visits h_i, h_j (i < j) on one orbit with h_i = h_j mod 2^L force rank(h_j) = rank(h_i).
Seeds from adv_census_W24.json (max LCP by width). Writes cex_window_prefix.json."""
import json
from adv_returns import chain

d = json.load(open("adv_census_W24.json"))
L, s = max(d["max_lcp_two_H_rows_one_orbit_by_width"].values())
vis, st = chain(s)
best = None
for i in range(len(vis)):
    for j in range(i + 1, len(vis)):
        x = vis[i][1] ^ vis[j][1]
        l = (x & -x).bit_length() - 1
        if best is None or l > best[0]:
            best = (l, i, j)
l, i, j = best
out = dict(claim="any rank that is a function of h mod 2^L, L <= %d, fails on this orbit" % l, seed=s, status=st,
           visit_i=i, visit_j=j, block_i=vis[i][0], block_j=vis[j][0], common_prefix_cells=l,
           h_i=vis[i][1], h_j=vis[j][1], prefix_bits="".join(str((vis[i][1] >> b) & 1) for b in range(l)),
           replay="from adv_returns import chain; v=chain(%d)[0]; (v[%d][1]^v[%d][1]) %% 2**%d == 0" % (s, i, j, l))
assert (out["h_i"] ^ out["h_j"]) % (1 << l) == 0
print({k: v for k, v in out.items() if k not in ("h_i", "h_j")})
open("cex_window_prefix.json", "w").write(json.dumps(out) + "\n")
