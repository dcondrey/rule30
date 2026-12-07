"""Source-boundary dynamics of Rule 30: 10-boundary and 11-pair densities by
distance from the centre, and the exact 11-block lifetime histogram, on the
singleton orbit and on a uniform random row (stationary reference).

Block convention (SCOPE.md, Q2): a 11-block at time t is a maximal run of at
least two ones.  A block at t+1 continues the block at t of largest spatial
overlap (ties to the left); an old block chosen by several new blocks keeps the
one of largest overlap (ties to the left) and the others are births; an old
block with no successor dies at t.  Lifetime = number of rows occupied.  Births
are typed by the old row on the new span: 'isolated' if the old row has a one
there (010 -> 111 and its variants), 'gap' if it has none (1001 -> x11x).

Output: source_boundary.json.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def rule30(x: np.ndarray, periodic: bool) -> np.ndarray:
    if periodic:
        left = np.roll(x, 1)
        right = np.roll(x, -1)
    else:
        left = np.empty_like(x)
        left[0] = 0
        left[1:] = x[:-1]
        right = np.empty_like(x)
        right[-1] = 0
        right[:-1] = x[1:]
    return left ^ (x | right)


def runs(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Starts and inclusive ends of maximal runs of ones (non-periodic scan)."""
    padded = np.concatenate(([0], x, [0])).astype(np.int8)
    d = np.diff(padded)
    starts = np.nonzero(d == 1)[0]
    ends = np.nonzero(d == -1)[0] - 1
    return starts, ends


class BlockTracker:
    def __init__(self, max_life: int, near_radius: int, centre: int):
        self.hist = np.zeros(max_life + 2, dtype=np.int64)
        self.hist_near = np.zeros(max_life + 2, dtype=np.int64)
        self.births = {"isolated": 0, "gap": 0}
        self.max_life = max_life
        self.near_radius = near_radius
        self.centre = centre
        self.starts = np.zeros(0, dtype=np.int64)
        self.ends = np.zeros(0, dtype=np.int64)
        self.birth = np.zeros(0, dtype=np.int64)
        self.birth_pos = np.zeros(0, dtype=np.int64)
        self.n_blocks_total = 0
        self.max_seen = 0

    def _record_death(self, idx: np.ndarray, t: int) -> None:
        if idx.size == 0:
            return
        life = t - self.birth[idx]
        self.max_seen = max(self.max_seen, int(life.max()))
        life = np.minimum(life, self.max_life + 1)
        np.add.at(self.hist, life, 1)
        near = np.abs(self.birth_pos[idx] - self.centre) <= self.near_radius
        if near.any():
            np.add.at(self.hist_near, life[near], 1)

    def update(self, x_old: np.ndarray, x_new: np.ndarray, t_new: int) -> None:
        s, e = runs(x_new)
        keep = (e - s) >= 1
        s, e = s[keep], e[keep]
        n_new = s.size
        os_, oe = self.starts, self.ends
        if os_.size and n_new:
            f = np.searchsorted(oe, s)                     # first old with end >= start
            last = np.searchsorted(os_, e, side="right") - 1  # last old with start <= end
            cnt = np.maximum(last - f + 1, 0)
            best = np.full(n_new, -1, dtype=np.int64)
            bestv = np.zeros(n_new, dtype=np.int64)
            kmax = int(cnt.max()) if cnt.size else 0
            for k in range(kmax):
                cand = f + k
                ok = (k < cnt)
                c = np.where(ok, cand, 0)
                ov = np.minimum(e, oe[c]) - np.maximum(s, os_[c]) + 1
                better = ok & (ov > bestv)
                best = np.where(better, cand, best)
                bestv = np.where(better, ov, bestv)
            matched = best >= 0
            # resolve old blocks chosen by several new blocks: keep largest overlap, ties left
            order = np.lexsort((np.arange(n_new), -bestv, best))
            ob = best[order]
            first = np.ones(n_new, dtype=bool)
            first[1:] = ob[1:] != ob[:-1]
            winner = np.zeros(n_new, dtype=bool)
            winner[order[first]] = True
            cont = matched & winner
            cont_old = best[cont]
            survived = np.zeros(os_.size, dtype=bool)
            survived[cont_old] = True
            self._record_death(np.nonzero(~survived)[0], t_new)
            new_birth = np.full(n_new, t_new, dtype=np.int64)
            new_birth[cont] = self.birth[cont_old]
            new_bpos = s.copy()
            new_bpos[cont] = self.birth_pos[cont_old]
            born = ~cont
        else:
            self._record_death(np.arange(os_.size), t_new)
            new_birth = np.full(n_new, t_new, dtype=np.int64)
            new_bpos = s.copy()
            born = np.ones(n_new, dtype=bool)
        if born.any():
            cs = np.concatenate(([0], np.cumsum(x_old, dtype=np.int64)))
            ones_in_span = cs[e[born] + 1] - cs[s[born]]
            iso = int((ones_in_span > 0).sum())
            self.births["isolated"] += iso
            self.births["gap"] += int(born.sum()) - iso
            self.n_blocks_total += int(born.sum())
        self.starts, self.ends, self.birth, self.birth_pos = s, e, new_birth, new_bpos

    def finish(self, t_end: int) -> None:
        # blocks alive at the end are right-censored; recorded separately
        self.censored = int(self.starts.size)
        self.censored_lives = (t_end - self.birth).tolist() if self.starts.size else []


def log_bins(dmax: int) -> list[tuple[int, int]]:
    bins = [(0, 0)]
    lo = 1
    while lo <= dmax:
        hi = min(2 * lo - 1, dmax)
        bins.append((lo, hi))
        lo = 2 * lo
    return bins


def run_orbit(T: int, max_life: int, near_radius: int) -> dict:
    W = 2 * T + 3
    c = T + 1
    x = np.zeros(W, dtype=np.uint8)
    x[c] = 1
    cnt10 = np.zeros(W, dtype=np.int64)
    cnt11 = np.zeros(W, dtype=np.int64)
    cnt1 = np.zeros(W, dtype=np.int64)
    cnt10_late = np.zeros(W, dtype=np.int64)
    cnt11_late = np.zeros(W, dtype=np.int64)
    # time series near the centre: 10 and 11 counts within radius 16 per step
    r = 16
    ts10 = np.zeros(T + 1, dtype=np.int32)
    ts11 = np.zeros(T + 1, dtype=np.int32)
    tracker = BlockTracker(max_life, near_radius, c)
    tracker.update(np.zeros_like(x), x, 0)
    t0 = time.time()
    for t in range(T + 1):
        right = np.empty_like(x)
        right[-1] = 0
        right[:-1] = x[1:]
        b10 = x & (1 - right)
        b11 = x & right
        cnt10 += b10
        cnt11 += b11
        cnt1 += x
        if t >= 3 * T // 4:
            cnt10_late += b10
            cnt11_late += b11
        ts10[t] = int(b10[c - r:c + r + 1].sum())
        ts11[t] = int(b11[c - r:c + r + 1].sum())
        if t == T:
            break
        x_new = rule30(x, periodic=False)
        tracker.update(x, x_new, t + 1)
        x = x_new
        if t % 8192 == 0:
            print(f"  orbit t={t} blocks={tracker.starts.size} {time.time()-t0:.0f}s", flush=True)
    tracker.finish(T)
    pos = np.arange(W) - c
    dist = np.abs(pos)
    out_bins = []
    for lo, hi in log_bins(T - 1):
        sel = (dist >= lo) & (dist <= hi)
        # cell i is inside the cone for t >= |i|; the pair (i, i+1) needs t >= |i|+1 on the right
        # side; count exposure exactly: for cell at distance d, exposure = T + 1 - d rows
        exposure = (T + 1 - dist[sel]).sum()
        late_exposure = (T + 1 - np.maximum(dist[sel], 3 * T // 4)).sum()
        out_bins.append({
            "dist_lo": lo, "dist_hi": hi, "cells": int(sel.sum()),
            "density_10": float(cnt10[sel].sum() / exposure),
            "density_11": float(cnt11[sel].sum() / exposure),
            "density_1": float(cnt1[sel].sum() / exposure),
            "late_density_10": float(cnt10_late[sel].sum() / late_exposure),
            "late_density_11": float(cnt11_late[sel].sum() / late_exposure),
        })
    return {
        "T": T, "bins": out_bins,
        "centre_window_radius": r,
        "ts10_quarter_means": [float(ts10[k * T // 4:(k + 1) * T // 4].mean()) for k in range(4)],
        "ts11_quarter_means": [float(ts11[k * T // 4:(k + 1) * T // 4].mean()) for k in range(4)],
        "blocks": tracker_summary(tracker),
    }


def tracker_summary(tr: BlockTracker) -> dict:
    h = tr.hist
    hn = tr.hist_near
    total = int(h.sum())
    surv = total - np.cumsum(h)          # surv[k] = # with life > k
    ratios = []
    for k in range(1, tr.max_life):
        if surv[k] >= 100 and surv[k - 1] > 0:
            ratios.append([k, float(surv[k + 1] / surv[k]) if surv[k] > 0 else None])
    lives = np.arange(h.size)
    mean = float((lives * h).sum() / total) if total else None
    return {
        "completed_blocks": total,
        "censored_alive_at_end": tr.censored,
        "censored_lives": sorted(tr.censored_lives)[-20:],
        "births": tr.births,
        "max_lifetime_observed": tr.max_seen,
        "mean_lifetime": mean,
        "histogram": {str(k): int(h[k]) for k in range(h.size) if h[k]},
        "histogram_near_centre": {str(k): int(hn[k]) for k in range(hn.size) if hn[k]},
        "survival_ratio_by_k": ratios,
    }


def run_random(T: int, W: int, seed: int, max_life: int) -> dict:
    rng = np.random.default_rng(seed)
    x = rng.integers(0, 2, size=W, dtype=np.uint8)
    tracker = BlockTracker(max_life, 10 ** 9, W // 2)
    tracker.update(np.zeros_like(x), x, 0)
    d10 = 0
    d11 = 0
    t0 = time.time()
    for t in range(T + 1):
        right = np.roll(x, -1)
        d10 += int((x & (1 - right)).sum())
        d11 += int((x & right).sum())
        if t == T:
            break
        x_new = rule30(x, periodic=True)
        # periodic runs: a run wrapping the boundary is split by the scan; negligible at W=2^17
        tracker.update(x, x_new, t + 1)
        x = x_new
        if t % 8192 == 0:
            print(f"  random t={t} blocks={tracker.starts.size} {time.time()-t0:.0f}s", flush=True)
    tracker.finish(T)
    n = (T + 1) * W
    return {"T": T, "W": W, "seed": seed, "density_10": d10 / n, "density_11": d11 / n,
            "blocks": tracker_summary(tracker)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--T", type=int, default=1 << 16)
    ap.add_argument("--max-life", type=int, default=4096)
    ap.add_argument("--near", type=int, default=32)
    ap.add_argument("--seed", type=int, default=20260929)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    t0 = time.time()
    print("orbit", flush=True)
    orbit = run_orbit(args.T, args.max_life, args.near)
    print("random", flush=True)
    rnd = run_random(args.T, 2 * args.T + 1, args.seed, args.max_life)
    out = Path(args.out or HERE / "source_boundary.json")
    out.write_text(json.dumps({"date": "2026-09-29", "wall_seconds": time.time() - t0,
                               "orbit": orbit, "random": rnd}, indent=1))
    print("wrote", out, f"{time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
