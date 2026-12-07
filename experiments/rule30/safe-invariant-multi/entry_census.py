"""Entry census: every right seed R < 2^W simulated exactly on Python ints to T, both drives.

Per seed: observed eventual pattern (x_1 at each zero phase constant over t in [T-1000, T), else
None), and for L = 20 and 24 the first block time 4k whose L-prefix lies in some S_v and that v.
Cross-check for every entering seed: x_1 at the zero phases equals v at every block from entry
to T (the trajectory, not the label table). Writes entry_<word>_W<W>.json.
"""
import sys, json, time
import numpy as np
from multiprocessing import Pool
from common import WORDS, ZERO, step, eventual_pattern

word, W, T = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
drive, zero = WORDS[word], ZERO[word]
LS = (20, 24)
LAB = {L: np.load(f"labels_{word}_L{L}.npy") for L in LS}

def one(R):
    row = R; x1 = []; entry = {L: None for L in LS}
    for t in range(T):
        if t % 4 == 0:
            for L in LS:
                if entry[L] is None:
                    v = int(LAB[L][row & ((1 << L) - 1)])
                    if v >= 0: entry[L] = (t, v)
        x1.append(row & 1)
        row = step(row, drive[t % 4], R.bit_length() + t + 3)
    obs = eventual_pattern(x1, zero, T - 1000, T)
    xcheck = True
    for L in LS:
        if entry[L] is not None:
            t0, v = entry[L]
            for t in range(t0, T):
                if t % 4 in zero and x1[t] != (v >> zero.index(t % 4)) & 1: xcheck = False
    return R, obs, entry[20], entry[24], xcheck

if __name__ == "__main__":
    t0 = time.time()
    with Pool(4) as p: rows = p.map(one, range(1 << W), chunksize=64)
    out = dict(word=word, W=W, T=T, seeds=1 << W)
    out["unsettled_observed"] = [r[0] for r in rows if r[1] is None]
    out["xcheck_failures"] = [r[0] for r in rows if not r[4]]
    out["observed_pattern_counts"] = {str(v): sum(1 for r in rows if r[1] == v) for v in range(1 << len(zero))}
    for k, L in ((2, 20), (3, 24)):
        ent = [r for r in rows if r[k] is not None]
        miss = [r for r in rows if r[k] is None]
        out[f"L{L}"] = dict(entered=len(ent), missed=len(miss),
                            latest_entry=max((r[k][0] for r in ent), default=None),
                            argmax=max(ent, key=lambda r: r[k][0])[0] if ent else None,
                            mismatched_v=[r[0] for r in ent if r[k][1] != r[1]],
                            miss_pattern_counts={str(v): sum(1 for r in miss if r[1] == v) for v in range(1 << len(zero))},
                            misses=[[r[0], r[1]] for r in miss])
    out["seconds"] = round(time.time() - t0, 1)
    json.dump(out, open(f"entry_{word}_W{W}.json", "w"))
    s = {k: v for k, v in out.items()}
    for L in LS: s[f"L{L}"] = {k: v for k, v in out[f"L{L}"].items() if k != "misses"}
    print(json.dumps(s), flush=True)
