"""(B) Jalonen-Kari extension property for Rule 30 at finite height.

Usage: uv run --offline --no-project --with numpy python b_extension.py [TMAX]
Writes extension-property.json. TMAX defaults to 13.

Sigma_{i,n} (Jalonen-Kari, LNCS 10875, 2018) is the set of width-2 bi-infinite columns
that extend to a locally valid strip with i columns on the left and n-2-i on the right.
At height T its language is the set of height-T width-2 blocks (x, y) with a locally valid
T x (n) rectangle (rule satisfied at every interior column at times 0..T-2); extension in
time is always possible (forward: boundary columns free; backward: left-permutivity gives
a preimage of any finite row), so the block languages decide the subshift equalities.

P_j^T  = blocks with j further locally valid columns to the right (left extension 0).
Q_i^T  = blocks with i further locally valid columns to the left (right extension 0).
L2(T)  = blocks that actually occur (a_enumerate recursion) = intersection over all j.
"""
import json
import sys

import numpy as np

import trace_lang as tl

tmax = int(sys.argv[1]) if len(sys.argv) > 1 else 13


def right_step(keys, T):
    """P_j from P_{j-1}: (x, y) with some z such that (y, z) in P_{j-1} and rule at y."""
    y, z = tl.unpack(keys)
    m = tl.mask(T - 1)
    x_low = ((y >> np.uint64(1)) ^ (y | z)) & m
    out = [tl.pack(x_low | np.uint64(xl << (T - 1)), y) for xl in (0, 1)]
    return np.unique(np.concatenate(out))


def left_step(keys, T, universe):
    """Q_i from Q_{i-1}: (y, z) in the universe whose (determined) left column x has
    (x, y) in Q_{i-1}; x(t) = y(t+1) XOR (y(t) OR z(t)) for t < T-1, x(T-1) free."""
    y, z = tl.unpack(universe)
    m = tl.mask(T - 1)
    x_low = ((y >> np.uint64(1)) ^ (y | z)) & m
    ok = np.zeros(len(universe), dtype=bool)
    for xl in (0, 1):
        cand = tl.pack(x_low | np.uint64(xl << (T - 1)), y)
        pos = np.searchsorted(keys, cand)
        pos[pos >= len(keys)] = 0
        ok |= keys[pos] == cand
    return universe[ok]


L = tl.l2_all(tmax)
out = {"date": "2026-10-04", "tmax": tmax, "per_T": {}}
for T in range(2, tmax + 1):
    allk = np.arange(1 << (2 * T), dtype=np.uint64)
    allk = tl.pack(allk & tl.mask(T), allk >> np.uint64(T))
    allk = np.sort(allk)
    target = L[T]
    sizes = [int(len(allk))]
    cur = allk
    jstar = None
    stab = None
    j = 0
    while True:
        j += 1
        nxt = right_step(cur, T)
        sizes.append(int(len(nxt)))
        if jstar is None and np.array_equal(nxt, target):
            jstar = j
        if stab is None and len(nxt) == len(cur) and np.array_equal(nxt, cur):
            stab = j - 1
        cur = nxt
        if jstar is not None and j >= T:
            break
        if j > 2 * T:
            break
    assert jstar is not None and jstar <= T - 1, (T, jstar)
    # left extension: must never cut
    q = allk
    left_sizes = [int(len(q))]
    for i in range(1, min(4, T) + 1):
        q = left_step(q, T, allk)
        left_sizes.append(int(len(q)))
    out["per_T"][T] = {"P_sizes_j0..": sizes, "L2_size": int(len(target)), "jstar": jstar,
                       "chain_stabilises_at": stab, "Q_sizes_i0..": left_sizes,
                       "left_extension_free": all(s == left_sizes[0] for s in left_sizes)}
    print(T, out["per_T"][T], flush=True)

jst = {T: out["per_T"][T]["jstar"] for T in out["per_T"]}
out["jstar_by_T"] = jst
Ts = sorted(jst)
out["jstar_equals_T_minus_1_all_T"] = all(jst[T] == T - 1 for T in Ts)
out["jstar_ge_T_minus_2_all_T"] = all(jst[T] >= T - 2 for T in Ts)
out["left_extension_free_all_T"] = all(out["per_T"][T]["left_extension_free"] for T in Ts)
json.dump(out, open("extension-property.json", "w"), indent=1)
print(json.dumps({k: out[k] for k in ("jstar_by_T", "jstar_equals_T_minus_1_all_T", "jstar_ge_T_minus_2_all_T", "left_extension_free_all_T")}))
