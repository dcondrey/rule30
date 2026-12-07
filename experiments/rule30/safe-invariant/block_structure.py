"""Structure of the minimal certifying closures: alternating orbit prefix x a fixed 12-column set.

For each k with a seed file (real or block_synth_k<k>.json) take the closure C_k at window
L = a+12 (a = 7k+1) of the seed's late states (t = 0 mod 4 in [2400, 2800)), split every member
into prefix (columns 1..a) and suffix (columns a+1..a+12), and check that every prefix is the
orbit row and that the suffix set Sigma_k is the same for all k. Then, with Sigma fixed, build
C'_k = {orbit_a + (w << a) : w in Sigma} for k = 0..40 and test closure and x_1 = 0 directly
(every member, every exterior). Output block_structure.json.
"""
import json
from cycle_closure import block, late_prefixes
from block_synth import orbit_row
def full_closure(starts, L):
    seen = set(starts); st = list(starts)
    while st:
        u = st.pop()
        for z in range(16):
            v = block(u, z, L)
            if v not in seen: seen.add(v); st.append(v)
            if len(seen) > 100000: raise RuntimeError("closure too big")
    return seen
seeds = {2: 2354, 3: 301362, 4: 1305537}
for k in (5, 6): seeds[k] = json.load(open(f"block_synth_k{k}.json"))[0]
sig = {}
for k, R in seeds.items():
    a = 7 * k + 1; L = a + 12
    C = full_closure(late_prefixes(R, L, burn=2400, T=2800), L)
    pre = {u & ((1 << a) - 1) for u in C}
    assert pre == {orbit_row(0, a)}, (k, len(pre))
    sig[k] = sorted(u >> a for u in C)
    print("k", k, "a", a, "L", L, "|C|", len(C), "prefix = orbit:", True)
assert all(sig[k] == sig[2] for k in sig), "suffix sets differ"
Sigma = sig[2]
print("Sigma identical for k = 2..6; |Sigma| =", len(Sigma))
rows = []
for k in range(0, 41):
    a = 7 * k + 1; L = a + 12
    C = {orbit_row(0, a) | (w << a) for w in Sigma}
    closed = all(block(u, z, L) in C for u in C for z in range(16))
    safe = all(not (u & 1) for u in C)
    rows.append([k, a, L, closed, safe])
print("C'_k closed and safe for k:", [r[0] for r in rows if r[3] and r[4]], "failing:", [r[:3] for r in rows if not (r[3] and r[4])])
json.dump(dict(Sigma=Sigma, Sigma_bits=["".join(str((w >> j) & 1) for j in range(12)) for w in Sigma],
               per_k=rows), open("block_structure.json", "w"), indent=1)
for w in Sigma: print("".join(str((w >> j) & 1) for j in range(12)))
