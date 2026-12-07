"""Independent checks that avoid the integer-shift code paths.

(1) S_v^24: closure and pattern recomputed on a cells-as-columns boolean array (members x 28),
    one Rule 30 cell update per column, for every member and every exterior.
(2) Selected seeds (all S_v^24 misses at W <= 14 plus the window-36 seed 64049 at 0001):
    trajectory on a growing Python list of cells; confirm the first certification time recorded
    by combined_<word>_W16.json membership, and that x_1 at the zero phases equals v on [t_cert, 4000).
"""
import json
import numpy as np
from common import WORDS, ZERO

out = {}
for word in ("0011", "0001"):
    drive, zero = WORDS[word], ZERO[word]
    lab = np.load(f"labels_{word}_L24.npy"); mem = np.nonzero(lab >= 0)[0]; v = lab[mem]
    base = ((mem[:, None] >> np.arange(24)) & 1).astype(bool)
    bad = 0
    for z in range(16):
        cells = np.concatenate([base, np.broadcast_to(((z >> np.arange(4)) & 1).astype(bool), (len(mem), 4))], axis=1)
        x1 = []
        for c in drive:
            x1.append(cells[:, 0].copy())
            left = np.concatenate([np.full((len(mem), 1), bool(c)), cells[:, :-1]], axis=1)
            right = np.concatenate([cells[:, 1:], np.zeros((len(mem), 1), bool)], axis=1)
            cells = (left ^ (cells | right))[:, :-1]
        pat = sum(x1[ph].astype(np.int8) << i for i, ph in enumerate(zero))
        nxt = (cells[:, :24].astype(np.int64) << np.arange(24)).sum(axis=1)
        bad += int(((pat != v) | (lab[nxt] != v)).sum())
    out[f"{word}_S24"] = dict(members=len(mem), transitions=16 * len(mem), failures=bad)
    print(word, out[f"{word}_S24"], flush=True)

    comb = json.load(open(f"combined_{word}_W16.json"))
    T = {(int(k.split("_")[0][1:]), int(k.split("_")[1][1:])): set(s) for k, s in comb["T_sets"].items()}
    seeds = [m[0] for m in json.load(open(f"entry_{word}_W14.json"))["L24"]["misses"]] + ([64049] if word == "0001" else [])
    res = []
    for R in seeds:
        cells = [(R >> i) & 1 for i in range(max(R.bit_length(), 1))]
        x1 = []; hit = None
        for t in range(4000):
            if t % 4 == 0 and hit is None:
                pre = lambda L: sum(cells[i] << i for i in range(min(L, len(cells))))
                if lab[pre(24)] >= 0: hit = (t, int(lab[pre(24)]))
                else:
                    for (L, vv), S in T.items():
                        if pre(L) in S: hit = (t, vv); break
            x1.append(cells[0])
            cells = cells + [0, 0]
            cells = [(drive[t % 4] if i == 0 else cells[i - 1]) ^ (cells[i] | cells[i + 1]) for i in range(len(cells) - 1)]
        ok = hit is not None and all(x1[t] == (hit[1] >> zero.index(t % 4)) & 1 for t in range(hit[0], 4000) if t % 4 in zero)
        res.append(dict(R=R, cert=hit, pattern_holds=ok))
    out[f"{word}_seeds"] = res
    print(word, "seeds", len(res), "all certified and holding:", all(r["pattern_holds"] for r in res), flush=True)
json.dump(out, open("verify_independent.json", "w"), indent=1)
