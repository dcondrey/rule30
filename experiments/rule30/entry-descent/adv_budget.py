"""Exhaustive bad-event budget N(y) for every seed of width <= W (default 22).

N(y) = #{k >= 0 : b_k(y) = 1}, run until certified entry (adv_lib.certified), which makes the
count final. Per exact width: max N with argmax seeds, N histogram, max last-bad block, max entry
block, N against popcount / width / number of 1-runs, and the gap structure between consecutive
bad events (blocks), including the tail gap last-bad -> entry.
Usage: python adv_budget.py [W] [workers]. Writes adv_budget_W<W>.json; for W <= 22 also
adv_budget_W<W>.npz with per-seed uint16 arrays N, last (last bad block + 1, 0 if none), entry.
"""
import json
import sys
import time
from collections import Counter
from multiprocessing import Pool

import numpy as np

from adv_lib import run, HERE

CHUNK = 1 << 16


def work(lo):
    n = np.zeros(CHUNK, np.uint16)
    last = np.zeros(CHUNK, np.uint16)
    ent = np.zeros(CHUNK, np.uint16)
    stats = {}
    for i in range(CHUNK):
        y = lo + i
        bad, e, why = run(y)
        if e is None:
            raise RuntimeError("uncertified seed %d" % y)
        n[i], ent[i] = len(bad), e
        last[i] = bad[-1] + 1 if bad else 0
        w = y.bit_length()
        s = stats.setdefault(w, dict(gaps=Counter(), maxgap=(0, 0), tail=Counter(), maxtail=(0, 0),
                                     cert=Counter(), first=Counter()))
        s["cert"][why if why == "S20" else "Cm"] += 1
        if bad:
            s["first"][bad[0]] += 1
            for a, b in zip(bad, bad[1:]):
                g = b - a
                s["gaps"][g] += 1
                if g > s["maxgap"][0]:
                    s["maxgap"] = (g, y)
            t = e - bad[-1]
            s["tail"][t] += 1
            if t > s["maxtail"][0]:
                s["maxtail"] = (t, y)
    return lo, n, last, ent, stats


def popcount(a):
    a = a.astype(np.uint64)
    c = np.zeros(a.shape, np.uint8)
    while a.any():
        c += (a & 1).astype(np.uint8)
        a >>= np.uint64(1)
    return c


def main():
    W = int(sys.argv[1]) if len(sys.argv) > 1 else 22
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    t0 = time.time()
    size = 1 << W
    N = np.zeros(size, np.uint16)
    LAST = np.zeros(size, np.uint16)
    ENT = np.zeros(size, np.uint16)
    stats = {}
    with Pool(workers) as pool:
        for lo, n, last, ent, st in pool.imap_unordered(work, range(0, size, CHUNK)):
            N[lo:lo + CHUNK], LAST[lo:lo + CHUNK], ENT[lo:lo + CHUNK] = n, last, ent
            for w, s in st.items():
                d = stats.setdefault(w, dict(gaps=Counter(), maxgap=(0, 0), tail=Counter(),
                                             maxtail=(0, 0), cert=Counter(), first=Counter()))
                for key in ("gaps", "tail", "cert", "first"):
                    d[key].update(s[key])
                d["maxgap"] = max(d["maxgap"], s["maxgap"], key=lambda p: (p[0], -p[1]))
                d["maxtail"] = max(d["maxtail"], s["maxtail"], key=lambda p: (p[0], -p[1]))
    sim = time.time() - t0

    ys = np.arange(size, dtype=np.uint64)
    pc = popcount(ys)
    runs = popcount(ys & ~(ys >> np.uint64(1)))
    wid = np.zeros(size, np.uint8)
    for w in range(1, W + 1):
        wid[1 << (w - 1):1 << w] = w

    out = dict(W=W, sim_seconds=round(sim, 1), seeds=size, per_width={}, cumulative={})
    for w in range(W + 1):
        sl = slice(0, 1) if w == 0 else slice(1 << (w - 1), 1 << w)
        n = N[sl].astype(np.int64)
        mx = int(n.max())
        arg = (np.nonzero(n == mx)[0] + sl.start).tolist()
        s = stats[w]
        out["per_width"][w] = dict(
            seeds=int(n.size), maxN=mx, argmax=arg[:12], argmax_count=len(arg),
            argmax_bits=[format(a, "b")[::-1] for a in arg[:6]],
            meanN=round(float(n.mean()), 4), N_hist=dict(sorted(Counter(n.tolist()).items())),
            max_last_bad_block=int(LAST[sl].max()) - 1, max_entry_block=int(ENT[sl].max()),
            argmax_entry=int(np.argmax(ENT[sl]) + sl.start),
            N_gt_width=int((n > w).sum()), N_gt_popcount=int((n > pc[sl]).sum()),
            max_N_minus_popcount=int((n - pc[sl]).max()),
            argmax_N_minus_popcount=int(np.argmax(n - pc[sl].astype(np.int64)) + sl.start),
            certificate=dict(s["cert"]),
            gap_hist=dict(sorted(s["gaps"].items())),
            max_gap_then_bad=dict(gap=s["maxgap"][0], seed=s["maxgap"][1]),
            tail_hist=dict(sorted(s["tail"].items())),
            max_tail_last_bad_to_entry=dict(gap=s["maxtail"][0], seed=s["maxtail"][1]),
            first_bad_hist=dict(sorted(s["first"].items())))
        upto = slice(0, 1 << w) if w else slice(0, 1)
        out["cumulative"][w] = dict(maxN=int(N[upto].max()), max_entry=int(ENT[upto].max()))
    allN = N.astype(np.int64)
    out["maxN_by_popcount"] = {int(p): int(allN[pc == p].max()) for p in np.unique(pc)}
    out["maxN_by_runs"] = {int(r): int(allN[runs == r].max()) for r in np.unique(runs)}
    out["meanN_by_popcount"] = {int(p): round(float(allN[pc == p].mean()), 3) for p in np.unique(pc)}
    out["corr_N_popcount"] = float(np.corrcoef(allN, pc)[0, 1])
    out["corr_N_runs"] = float(np.corrcoef(allN, runs)[0, 1])
    out["corr_N_width"] = float(np.corrcoef(allN, wid)[0, 1])
    out["N_gt_width_total"] = int((allN > wid).sum())
    out["N_gt_popcount_total"] = int((allN > pc).sum())
    out["total_seconds"] = round(time.time() - t0, 1)
    (HERE / ("adv_budget_W%d.json" % W)).write_text(json.dumps(out, indent=1) + "\n")
    if W <= 22:
        np.savez_compressed(HERE / ("adv_budget_W%d.npz" % W), N=N, last=LAST, entry=ENT)
    for w in range(W + 1):
        p = out["per_width"][w]
        print(w, "maxN", p["maxN"], "argmax", p["argmax"][:3], "mean", p["meanN"], "maxEntry",
              p["max_entry_block"], "maxgap", p["max_gap_then_bad"], "tail", p["max_tail_last_bad_to_entry"])
    print("N>width", out["N_gt_width_total"], "N>popcount", out["N_gt_popcount_total"], "secs", out["total_seconds"])


if __name__ == "__main__":
    main()
