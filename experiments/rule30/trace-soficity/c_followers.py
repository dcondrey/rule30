"""(C) Truncated follower sets, minimal forbidden factors and the pumped candidate
families of the width-2 trace language.

Usage: uv run --offline --no-project --with numpy python c_followers.py NPZ_CACHE [NMAX] [MMAX]
NPZ_CACHE is written by a_enumerate.py (arrays L1..L{nmax}). Writes follower-sets.json.

Letters follow experiments/attack-series/frontier_attack/a10_trace_soficness: a word over
{0,1,2,3} with letter = c_0 + 2 c_1 at each time step, c_0 = column 0, c_1 = column 1.
"""
import json
import sys

import numpy as np

import trace_lang as tl

cache = sys.argv[1]
nmax = int(sys.argv[2]) if len(sys.argv) > 2 else 20
mmax = int(sys.argv[3]) if len(sys.argv) > 3 else 8

Z = np.load(cache)
L = {n: Z[f"L{n}"] for n in range(1, nmax + 1)}
rng = np.random.default_rng(20261004)
H1 = rng.integers(0, 2 ** 63, size=1 << (2 * mmax), dtype=np.int64).astype(np.uint64)
H2 = rng.integers(0, 2 ** 63, size=1 << (2 * mmax), dtype=np.int64).astype(np.uint64)


def compact(a, b, n):
    """2n-bit key of a height-n block."""
    return (a & tl.mask(n)) | ((b & tl.mask(n)) << np.uint64(n))


def follower_signatures(n, m):
    """For every u in L2(n): signature (h1, h2, size) of F_m(u) = {v : uv in L2(n+m)}."""
    a, b = tl.unpack(L[n + m])
    pre = compact(a, b, n)
    suf = compact(a >> np.uint64(n), b >> np.uint64(n), m)
    comp = (pre << np.uint64(2 * m)) | suf
    comp.sort()
    pre_s = comp >> np.uint64(2 * m)
    suf_s = comp & tl.mask(2 * m)
    starts = np.flatnonzero(np.r_[True, pre_s[1:] != pre_s[:-1]])
    h1 = np.add.reduceat(H1[suf_s], starts)
    h2 = np.add.reduceat(H2[suf_s], starts)
    sizes = np.diff(np.r_[starts, len(comp)]).astype(np.uint64)
    sig = np.stack([h1, h2, sizes], axis=1)
    return pre_s[starts], sig


out = {"date": "2026-10-04", "nmax": nmax, "mmax": mmax, "f_table": {}, "pooled": {},
       "mf_counts": {}, "mf_words_short": {}, "pumped_families": {}}

# follower table f(n, m) and pooled counts
for m in range(1, mmax + 1):
    pooled = set()
    row = {}
    for n in range(1, nmax - m + 1):
        _, sig = follower_signatures(n, m)
        uniq = np.unique(sig, axis=0)
        row[n] = int(len(uniq))
        pooled |= {tuple(map(int, s)) for s in uniq}
        out["pooled"].setdefault(m, {})[n] = len(pooled)
        print(f"f({n},{m}) = {row[n]}  pooled {len(pooled)}", flush=True)
    out["f_table"][m] = row
out["max_pooled_lower_bound"] = max(v for m in out["pooled"] for v in out["pooled"][m].values())
out["max_pooled_lower_bound_at"] = max(((v, m, n) for m in out["pooled"] for n, v in out["pooled"][m].items()))[1:]


def member(keys, cand):
    pos = np.searchsorted(keys, cand)
    pos[pos >= len(keys)] = 0
    return keys[pos] == cand


# minimal forbidden factors
for n in range(2, nmax + 1):
    a, b = tl.unpack(L[n - 1])
    cands = []
    for al in (0, 1):
        for bl in (0, 1):
            cands.append(tl.pack(a | np.uint64(al << (n - 1)), b | np.uint64(bl << (n - 1))))
    cands = np.concatenate(cands)
    inL = member(L[n], cands)
    ca, cb = tl.unpack(cands[~inL])
    suf = tl.pack(ca >> np.uint64(1), cb >> np.uint64(1))
    mf = cands[~inL][member(L[n - 1], suf)]
    out["mf_counts"][n] = int(len(mf))
    if n <= 9:
        ma, mb = tl.unpack(mf)
        words = ["".join(str(int((x >> t) & 1) + 2 * int((y >> t) & 1)) for t in range(n)) for x, y in zip(ma.tolist(), mb.tolist())]
        out["mf_words_short"][n] = sorted(words)
    print(f"MF_2({n}) = {len(mf)}", flush=True)
out["mf_total_le_nmax"] = sum(out["mf_counts"].values())
out["mf_ratio_last5"] = [out["mf_counts"][n] / out["mf_counts"][n - 1] for n in range(nmax - 4, nmax + 1)]


def word_key(letters):
    a = sum(((c & 1) << t) for t, c in enumerate(letters))
    b = sum(((c >> 1) << t) for t, c in enumerate(letters))
    return np.uint64(a), np.uint64(b)


def follower_set(letters, m):
    n = len(letters)
    if n + m > nmax:
        return None
    a, b = word_key(letters)
    v = np.arange(1 << (2 * m), dtype=np.uint64)
    va, vb = v & tl.mask(m), v >> np.uint64(m)
    cand = tl.pack(a | (va << np.uint64(n)), b | (vb << np.uint64(n)))
    return frozenset(v[member(L[n + m], cand)].tolist())


# pumped families from a10 pass 2 (|y| = 3), extended to the window of this run
FAMILIES = [([0], [0, 1, 3]), ([], [0, 0, 3]), ([], [0, 1, 3]), ([], [0, 2, 3]), ([], [0, 3, 0]),
            ([], [1, 3, 0]), ([], [2, 3, 0]), ([], [2, 3, 1]), ([], [3, 0, 0]), ([], [3, 0, 1]), ([], [3, 1, 2])]
for x, y in FAMILIES:
    for m in (3, 4):
        rec = {"x": x, "y": y, "m": m, "members": []}
        sets = []
        j = 0
        while True:
            j += 1
            w = x + y * j
            if len(w) + m > nmax:
                rec["window_cap_j"] = j - 1
                break
            fs = follower_set(w, m)
            if len(fs) == 0:
                rec["leaves_language_at_j"] = j
                break
            sets.append(fs)
            rec["members"].append({"j": j, "follower_size": len(fs)})
        rec["pairwise_distinct"] = len(set(sets)) == len(sets)
        rec["n_members"] = len(sets)
        out["pumped_families"][f"x={x} y={y} m={m}"] = rec
        print(f"family x={x} y={y} m={m}: sizes {[r['follower_size'] for r in rec['members']]} distinct={rec['pairwise_distinct']} {('leaves at j=%d' % rec['leaves_language_at_j']) if 'leaves_language_at_j' in rec else 'window cap'}", flush=True)

json.dump(out, open("follower-sets.json", "w"), indent=1)
print(json.dumps({k: out[k] for k in ("max_pooled_lower_bound", "max_pooled_lower_bound_at", "mf_counts", "mf_ratio_last5")}))
