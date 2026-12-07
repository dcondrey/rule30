"""Beam search over infinite rows for sustained bad samples (evidence only, not a proof).

The row's initial cells are chosen four at a time. Cell j at time t depends only on initial cells
1..j+t, so after choosing cells 1..M the anti-diagonals j + t <= M are exact; x_1(4k) lies on
anti-diagonal 4k + 1. Each anti-diagonal s is computed from t = 0 (the new initial cell j = s) up
to t = s - 1 (cell 1), since x_j(t) reads x_(j+1)(t-1) on the same anti-diagonal. A member's
future is a function of its last two anti-diagonals, which is the dedup key. Score: number of
bad samples so far, ties broken by the most recent bad sample and then at random.

Usage: beam_rows.py NBLOCKS BEAM SEED [rule [WIN]]   rule = 30 (default) or 90; WIN > 0 scores
by bad samples in the last WIN blocks instead of the total (favours sustained activity).
Prints per 10 blocks the best count and the latest bad block in the beam.
"""
import json
import sys
from pathlib import Path

import numpy as np


def main():
    n, B, seed = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    rule = int(sys.argv[4]) if len(sys.argv) > 4 else 30
    win = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    rng = np.random.default_rng(seed)
    drive = lambda t: 0 if t % 4 == 0 else 1
    # anti-diagonal s stored as array A[s-index] over t = 0..s-1 (cell j = s - t)
    prev2 = np.zeros((1, 1), np.uint8)  # s = 0: empty (no cells); keep shape (B, s)
    prev2 = np.zeros((1, 0), np.uint8)
    prev1 = None
    # s = 1: cell j=1 at t=0 = initial cell 1
    pop = np.array([[0], [1]], np.uint8)   # anti-diagonal 1
    bits0 = pop.copy()
    prev1 = pop; prev2 = np.zeros((2, 0), np.uint8)
    count = pop[:, 0].astype(np.int64).copy()     # x_1(0) is a bad sample (k = 0)
    last = np.where(pop[:, 0] == 1, 0, -1).astype(np.int64)
    hist = pop[:, :1].astype(np.uint8)   # bad bit per block, per member
    s = 1
    log = []
    for k in range(n):
        # extend by 4 initial cells: replicate each member 16 times
        m = prev1.shape[0]
        ext = np.repeat(np.arange(m), 16)
        newcells = np.tile(np.arange(16), m)
        p1 = prev1[ext]; p2 = prev2[ext]; cnt = count[ext]; lst = last[ext]; hs = hist[ext]
        for i in range(4):
            s += 1
            cur = np.zeros((len(ext), s), np.uint8)
            cur[:, 0] = (newcells >> i) & 1          # t = 0, j = s: the new initial cell
            for t in range(1, s):
                j = s - t
                left = drive(t - 1) if j == 1 else p2[:, t - 1]        # x_(j-1)(t-1): anti-diag s-2
                centre = p1[:, t - 1]                                  # x_j(t-1): anti-diag s-1
                right = cur[:, t - 1]                                  # x_(j+1)(t-1): anti-diag s
                if rule == 30:
                    cur[:, t] = left ^ (centre | right)
                else:
                    cur[:, t] = left ^ right
            p2, p1 = p1, cur
        kb = k + 1   # anti-diagonal 4k+5 holds x_1(4(k+1)) at t = s-1
        bad = p1[:, s - 1] == 1
        cnt = cnt + bad; lst = np.where(bad, kb, lst)
        hs = np.concatenate([hs, bad[:, None].astype(np.uint8)], axis=1)
        score = hs[:, -win:].sum(axis=1).astype(np.int64) if win else cnt
        # dedup by frontier
        key = np.concatenate([p2, p1], axis=1)
        _, uniq = np.unique(np.packbits(key, axis=1), axis=0, return_index=True)
        order = uniq[np.lexsort((rng.random(len(uniq)), -lst[uniq], -score[uniq]))][:B]
        prev1, prev2, count, last, hist = p1[order], p2[order], cnt[order], lst[order], hs[order]
        if kb % 10 == 0:
            rec = dict(block=kb, best=int(count.max()), latest_bad=int(last.max()), beam=len(order),
                       best_recent=int(hist[:, -win:].sum(axis=1).max()) if win else None)
            log.append(rec); print(json.dumps(rec), flush=True)
    Path(__file__).with_name("beam_rows_r%d_n%d_B%d_s%d_w%d.json" % (rule, n, B, seed, win)).write_text(json.dumps(log) + "\n")


if __name__ == "__main__":
    main()
