"""Seed-level view (lens D, the seed's own side): among width-W seeds that survive the fresh phase, does any simple
feature of the seed predict how many further checks it passes? Features of the time-0 row: density of ones,
number of adjacent 11 pairs, of 00 pairs, longest run of ones, of zeros, number of alternations (01 or 10),
ones in the rightmost 8 cells, ones in the leftmost 8 cells, parity of the row weight, the rightmost cell, and
the position of the first zero from the left edge. Reports the Pearson correlation with the excess lifetime
(checks past t = W-1) pooled over widths, with the number of seeds, for drives 01@0, 01@1, 011@0.
Also the mean excess lifetime by rightmost-4-cell pattern (16 classes)."""
import json, sys
from collections import defaultdict
import numpy as np
from lhp import drive, step, pin_value
from class_census import levels

def features(rows):
    R, W = rows.shape; x = rows.astype(np.int64)
    pairs11 = (x[:, :-1] & x[:, 1:]).sum(1); pairs00 = ((1 - x[:, :-1]) & (1 - x[:, 1:])).sum(1)
    alt = (x[:, :-1] ^ x[:, 1:]).sum(1)
    def longest(v):
        out = np.zeros(R, dtype=np.int64); cur = np.zeros(R, dtype=np.int64)
        for i in range(W):
            cur = np.where(v[:, i] == 1, cur + 1, 0); out = np.maximum(out, cur)
        return out
    first0 = np.argmax(x[:, ::-1] == 0, axis=1)        # distance from the left edge (col W-1) to the first zero
    return dict(density=x.sum(1) / W, pairs11=pairs11, pairs00=pairs00, run1=longest(x), run0=longest(1 - x), alternations=alt,
                right8=x[:, :8].sum(1), left8=x[:, -8:].sum(1), parity=x.sum(1) % 2, rightmost=x[:, 0], first_zero_from_edge=first0)

def main():
    for word, f, Wlo, Whi in (("01", 0, 24, 40), ("01", 1, 24, 40), ("011", 0, 24, 40)):
        lev = levels(word, f, Whi); feats = defaultdict(list); life = []; pat = defaultdict(list)
        for W in range(Wlo, Whi + 1):
            seeds = lev[W][lev[W][:, W - 1] == 1]
            if len(seeds) == 0: continue
            w = drive(word, f, 4 * W + 60); rows = seeds; alive = np.ones(len(seeds), bool); extra = np.zeros(len(seeds), np.int64)
            for t in range(4 * W + 40):
                if w[t] == 1 and t >= W:
                    ok = rows[:, 0] == pin_value(w, t)
                    extra[alive & ok] += 1; alive &= ok
                    if not alive.any(): break
                rows = step(rows, int(w[t]))
            F = features(seeds)
            for k, v in F.items(): feats[k].extend(v.tolist())
            life.extend(extra.tolist())
            key4 = seeds[:, 0] + 2 * seeds[:, 1] + 4 * seeds[:, 2] + 8 * seeds[:, 3]
            for kk, e in zip(key4.tolist(), extra.tolist()): pat[kk].append(e)
        life = np.array(life, float)
        print(f"# {word}@{f}: {len(life)} seeds of widths {Wlo}..{Whi} past the fresh phase; excess checks mean {life.mean():.2f} sd {life.std():.2f} max {int(life.max())}")
        for k, v in feats.items():
            v = np.array(v, float)
            r = np.corrcoef(v, life)[0, 1] if v.std() > 0 else float('nan')
            print(f"   corr(excess, {k:22s}) = {r:+.4f}   (feature mean {v.mean():.3f})")
        means = {kk: (np.mean(e), len(e)) for kk, e in pat.items()}
        print("   mean excess by rightmost-4 pattern (x-1 x-2 x-3 x-4): " + " ".join(f"{kk:04b}:{m:.2f}({n})" for kk, (m, n) in sorted(means.items())))

if __name__ == "__main__":
    main()
