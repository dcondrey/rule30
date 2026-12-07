"""Projection of each minimal certifying closure C_k (window a+12) one cell shorter (window a+11).

C_k = orbit columns 1..a + Sigma (block_structure.json). For k = 0..12: is the projection P
closed under every exterior at window a+11, and safe; if not, the first failing member/exterior.
Also: the closure of P at a+11 (cap 3M), whose status decides window a+11 for every seed whose
late states project into P. Output block_projection.json.
"""
import json
from cycle_closure import block, closure
from block_synth import orbit_row
Sigma = json.load(open("block_structure.json"))["Sigma"]
out = []
for k in range(13):
    a = 7 * k + 1; L = a + 11
    P = {(orbit_row(0, a) | (w << a)) & ((1 << L) - 1) for w in Sigma}
    escapes = [(u, z) for u in P for z in range(16) if block(u, z, L) not in P]
    st, n = closure(P, L)
    out.append(dict(k=k, L=L, size=len(P), safe=all(not (u & 1) for u in P), closed=not escapes,
                    escapes=len(escapes), closure_of_P=[st, n]))
    print(out[-1], flush=True)
json.dump(out, open("block_projection.json", "w"), indent=1)
