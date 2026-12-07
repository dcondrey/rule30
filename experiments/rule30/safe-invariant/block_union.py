"""One closed set per window for all 38 width-22 misses, and per-seed identity with C_k.

For L = 34..48: closure of the union of every miss's late states (t = 0 mod 4 in [2400, 2800)).
At L = a+12 each seed's own closure is compared with C_k = orbit_a + Sigma (block_structure.json).
Output block_union.json.
"""
import json
from cycle_closure import late_prefixes, closure, block
from block_synth import orbit_row
shapes = json.load(open("block_shapes_W22.json"))
Sigma = json.load(open("block_structure.json"))["Sigma"]
def full(starts, L):
    seen = set(starts); st = list(starts)
    while st:
        u = st.pop()
        for z in range(16):
            v = block(u, z, L)
            if v not in seen: seen.add(v); st.append(v)
    return seen
ident = []
for s in shapes:
    a = s["a"]; L = a + 12
    C = full(late_prefixes(s["R"], L, burn=2400, T=2800), L)
    ident.append([s["R"], a, C == {orbit_row(0, a) | (w << a) for w in Sigma}])
print("seed closure == C_k at a+12:", all(x[2] for x in ident), sum(x[2] for x in ident), "of", len(ident), flush=True)
rows = []
for L in range(34, 49):
    starts = set()
    for s in shapes: starts |= late_prefixes(s["R"], L, burn=2400, T=2800)
    st, n = closure(starts, L)
    rows.append([L, len(starts), st, n]); print(rows[-1], flush=True)
json.dump(dict(identity=ident, union=rows), open("block_union.json", "w"), indent=1)
