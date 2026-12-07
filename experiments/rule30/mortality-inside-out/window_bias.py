"""Are the rightmost k cells of the surviving rows uniformly distributed in the free phase (t >= W)?
For each drive phase and width, at every time t >= W while >= 64 classes survive, the empirical distribution of
the window (x_(-1)(t), ..., x_(-k)(t)) over distinct surviving rows (classes), k = 1..4, pooled over t and W,
split by the drive phase of t. Reports total-variation distance from uniform and the chi-square per degree of
freedom, with the pooled count. A bias here is a conditional structure the pin could use; none is expected."""
import json, sys
from collections import defaultdict
import numpy as np
from lhp import drive, step, pin_value
from class_census import levels, pack

def main():
    specs = [("01", 0, 36), ("01", 1, 36), ("011", 0, 40), ("011", 2, 40), ("001", 0, 28), ("0111", 0, 44)]
    out = {}
    for word, f, Wmax in specs:
        lev = levels(word, f, Wmax); p = len(word)
        counts = {k: defaultdict(lambda k=k: np.zeros(1 << k, dtype=np.int64)) for k in range(1, 5)}
        for W in range(12, Wmax + 1):
            seeds = lev[W][lev[W][:, W - 1] == 1]
            if len(seeds) == 0: continue
            w = drive(word, f, 4 * W + 60); rows = seeds; alive = np.ones(len(seeds), bool)
            for t in range(4 * W + 40):
                if t >= W:
                    live = rows[alive]
                    if len(live) < 64: break
                    u = np.unique(pack(live), return_index=True)[1]; cls = live[u]
                    if len(cls) < 64: break
                    for k in range(1, 5):
                        idx = np.zeros(len(cls), dtype=np.int64)
                        for i in range(k): idx |= cls[:, i].astype(np.int64) << i
                        counts[k][t % p] += np.bincount(idx, minlength=1 << k)
                if w[t] == 1:
                    alive &= rows[:, 0] == pin_value(w, t)
                    if not alive.any(): break
                rows = step(rows, int(w[t]))
        key = f"{word}@{f}"; out[key] = {}
        for k in range(1, 5):
            for ph in sorted(counts[k]):
                c = counts[k][ph]; n = c.sum()
                if n == 0: continue
                pr = c / n; m = 1 << k
                if w[ph] == 1:   # at one-times x_(-1) is pinned among survivors: compare the other k-1 cells to uniform
                    pass
                tv = 0.5 * np.abs(pr - 1 / m).sum(); chi = ((c - n / m) ** 2 / (n / m)).sum() / (m - 1)
                out[key][f"k{k}_phase{ph}"] = dict(n=int(n), tv=float(tv), chi2_per_dof=float(chi), probs=[float(x) for x in pr])
                print(f"{key} k={k} t%p={ph} (w={int(w[ph])}) n={n:7d} TV from uniform {tv:.4f} chi2/dof {chi:.1f} probs {np.round(pr, 3).tolist()}", flush=True)
    json.dump(out, open("window_bias.json", "w"))

if __name__ == "__main__":
    main()
