"""Combined window-28 certificate: lift(S20) union the safe closure of the period-two block states.

T28 = forward closure, under every exterior, of the late 28-cell window states of every seed of
width <= 18 that never entered S20 (entry_W18.json lists up to 20; all are recomputed here). A
28-prefix is certified if its 20-prefix is in S20 or it is in T28; both sets are closed under a
block for every exterior, so the union is a safe invariant. Then every seed of width <= W is
simulated exactly and the first time its 28-prefix is certified is recorded.
"""
import json, sys
import numpy as np
from cycle_closure import block, late_prefixes, closure
S20 = np.load("safe_L20.npy")
L = 28
W = int(sys.argv[1]) if len(sys.argv) > 1 else 18
def first_entry(R, T, T28):
    row = R
    for t in range(T):
        if t % 4 == 0:
            p = row & ((1 << L) - 1)
            if S20[p & ((1 << 20) - 1)] or p in T28: return t
        row = (((row << 1) | (0, 1, 1, 1)[t % 4]) ^ (row | (row >> 1))) & ((1 << (R.bit_length() + t + 3)) - 1)
    return None
misses = [R for R in range(1 << W) if first_entry(R, 3000, set()) is None]
starts = set()
for R in misses: starts |= late_prefixes(R, L)
status, n = closure(starts, L)
seen = set(starts); stack = list(starts)
while stack:
    u = stack.pop()
    for z in range(16):
        v = block(u, z, L)
        if v not in seen: seen.add(v); stack.append(v)
T28 = seen
assert status == "SAFE" and all(not (u & 1) for u in T28)
for u in T28:
    for z in range(16):
        assert block(u, z, L) in T28
uncert = [R for R in misses if first_entry(R, 3000, T28) is None]
out = dict(W=W, seeds=1 << W, S20_misses=len(misses), T28_size=len(T28), T28_status=status,
           uncertified=len(uncert), uncertified_list=uncert[:20])
print(out)
json.dump(dict(out, T28=sorted(T28)), open(f"combined_W{W}.json", "w"))
