"""Machine states along the singleton query path (step 1 and 3 of SCOPE.md).

The query for c_n, n = 2h+e, runs K_B for l = 1..L = h+1+e passes over digit
positions j = 0..h-1.  The state at (l, j >= 1) is psi(digit_(j-1)(B^l(0))),
which in the left light-cone frame a(t, u) = s(t, u - t) is read off the cells
a(t, u), a(t, u+1) with u = 2l - 3, t = l + j - 1:  C iff a(t,u) = 1, else B
iff a(t,u+1) = 1, else A.  (The verifier checks this against the literal
Mealy machine for small n.)

The left frame is updated by a'(u) = a(u-2) XOR g(a(u-1), a(u)), which reads
cells to the left only, so the row is truncated at u <= 2h + 1 without loss.

Pass 1 finds, for every column, the onset time of its eventual period among
{1, 2, ..., 64}.  Pass 2 recomputes the diagram and accumulates the state
statistics, split between the ordered part of the path (t at or beyond the
onset of both columns u, u+1) and the disordered remainder.

Run: uv run --no-project python nonaffine_reads.py --rule 30 --n 65536 --tag r30
"""
from __future__ import annotations

import argparse
import json
import random
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

RULES = {
    30: lambda q, r: q | r,
    90: lambda q, r: r,
    150: lambda q, r: q ^ r,
    210: lambda q, r: (1 - q) & r,
}
PERIODS = [1, 2, 4, 8, 16, 32, 64]
RUN_CAP = 64
DISP_BLOCKS = (32, 256)
MAX_LAG = 8


def step(rule: int, a: np.ndarray, out: np.ndarray) -> None:
    """out = next left-frame row.  a[u] for u >= 0, zeros beyond the row."""
    q, r = a[1:-1], a[2:]
    if rule == 30:
        g = q | r
    elif rule == 90:
        g = r
    elif rule == 150:
        g = q ^ r
    elif rule == 210:
        g = (1 - q) & r
    else:
        raise ValueError(rule)
    out[2:] = a[:-2] ^ g
    out[0] = a[0]  # a(-2) = a(-1) = 0, g(0, a0) = a0 for the whole family
    g1 = RULES[rule](int(a[0]), int(a[1]))
    out[1] = g1


def seed_row(width: int, seed_width: int, rng_seed: int | None) -> np.ndarray:
    a = np.zeros(width, dtype=np.uint8)
    if rng_seed is None:
        a[0] = 1
    else:
        rng = random.Random(rng_seed)
        bits = [1] + [rng.randrange(2) for _ in range(seed_width - 1)]
        a[: seed_width] = bits
    return a


def pass1_onsets(rule: int, h: int, T: int, seed_width: int, rng_seed):
    """Onset time of eventual periodicity (period in PERIODS) per column u <= 2h+1."""
    W = 2 * h + 2
    a = seed_row(W, seed_width, rng_seed)
    nxt = np.empty_like(a)
    ring = np.zeros((PERIODS[-1] + 1, W), dtype=np.uint8)
    ring[0] = a
    lastfail = {p: np.zeros(W, dtype=np.int64) for p in PERIODS}
    for t in range(1, T + 1):
        step(rule, a, nxt)
        a, nxt = nxt, a
        ring[t % (PERIODS[-1] + 1)] = a
        for p in PERIODS:
            if t - p < 0:
                continue
            mism = a != ring[(t - p) % (PERIODS[-1] + 1)]
            lf = lastfail[p]
            lf[mism] = t
    # a column has period p if it matched over the final max(4p, 512) rows
    period = np.zeros(W, dtype=np.int64)
    onset = np.full(W, -1, dtype=np.int64)
    for p in PERIODS:
        margin = max(4 * p, 512)
        ok = (lastfail[p] <= T - margin) & (period == 0)
        period[ok] = p
        onset[ok] = lastfail[p][ok] + 1
    return onset, period, a


def pass2_stats(rule: int, h: int, e: int, seed_width: int, rng_seed, onset_col, period_col):
    L = h + 1 + e
    T = L + h - 2
    W = 2 * h + 2
    a = seed_row(W, seed_width, rng_seed)
    nxt = np.empty_like(a)
    # per-pass (index l) onset in time for the state pair (u, u+1)
    ell_all = np.arange(0, L + 1)
    u_all = 2 * ell_all - 3
    onset_pair = np.full(L + 1, np.iinfo(np.int64).max, dtype=np.int64)
    period_pair = np.zeros(L + 1, dtype=np.int64)
    for l in range(2, L + 1):
        u = 2 * l - 3
        o0, o1 = onset_col[u], onset_col[u + 1]
        if o0 >= 0 and o1 >= 0:
            onset_pair[l] = max(o0, o1)
            period_pair[l] = max(period_col[u], period_col[u + 1])
    NB = 128  # profile bins
    lshift = max(1, (L + NB - 1) // NB)
    jshift = max(1, (h + NB - 1) // NB)
    prof_l_c = np.zeros(NB + 1)
    prof_l_n = np.zeros(NB + 1)
    prof_j_c = np.zeros(NB + 1)
    prof_j_n = np.zeros(NB + 1)
    FINE_J = 128
    fine_j_c = np.zeros(FINE_J + 1)
    fine_j_n = np.zeros(FINE_J + 1)
    BULK_J = 1024
    counts = {reg: {"A": 0, "B": 0, "C": 0} for reg in ("ordered", "disordered")}
    # runs: disordered-only and whole-path
    run = {}
    for key in ("dis", "all"):
        run[key] = {
            "prev": np.full(L + 1, -1, dtype=np.int8),
            "cur": np.zeros(L + 1, dtype=np.int64),
            "histC": np.zeros(RUN_CAP + 2, dtype=np.int64),
            "histN": np.zeros(RUN_CAP + 2, dtype=np.int64),
            "censC": np.zeros(RUN_CAP + 2, dtype=np.int64),
            "censN": np.zeros(RUN_CAP + 2, dtype=np.int64),
            "maxC": 0,
            "maxN": 0,
        }
    # autocorrelation along passes (disordered): ring of last MAX_LAG c-vectors
    cring = np.full((MAX_LAG + 1, L + 1), -1, dtype=np.int8)
    ac = {k: [0, 0, 0, 0] for k in range(1, MAX_LAG + 1)}  # sum xy, sum x, sum y, n
    # dispersion blocks (disordered, fully inside)
    disp = {b: {"cnt": np.zeros(L + 1, dtype=np.int64), "S1": 0, "S2": 0, "N": 0, "bS1": 0, "bS2": 0, "bN": 0} for b in DISP_BLOCKS}
    # dyadic samples of the state sequence for the record: passes l in {2,3,4,8,16,...}
    sample_l = sorted({2, 3, 4, 5} | {1 << k for k in range(1, 20) if (1 << k) <= L})
    samples = {l: [] for l in sample_l}
    SAMPLE_J = 96

    def flush_runs(key, idx):
        R = run[key]
        prev = R["prev"][idx]
        cur = R["cur"][idx]
        for typ, hist in ((1, "censC"), (0, "censN")):
            m = prev == typ
            if m.any():
                R[hist] += np.bincount(np.minimum(cur[m], RUN_CAP + 1), minlength=RUN_CAP + 2)
        R["prev"][idx] = -1
        R["cur"][idx] = 0

    def update_runs(key, idx, c):
        R = run[key]
        prev = R["prev"][idx]
        cur = R["cur"][idx]
        c8 = c.astype(np.int8)
        flip = (prev >= 0) & (prev != c8)
        for typ, hist, mx in ((1, "histC", "maxC"), (0, "histN", "maxN")):
            m = flip & (prev == typ)
            if m.any():
                lens = cur[m]
                R[hist] += np.bincount(np.minimum(lens, RUN_CAP + 1), minlength=RUN_CAP + 2)
                R[mx] = max(R[mx], int(lens.max()))
        cur = np.where(flip | (prev < 0), 1, cur + 1)
        R["cur"][idx] = cur
        R["prev"][idx] = c8

    t0 = time.time()
    for t in range(1, T + 1):
        step(rule, a, nxt)
        a, nxt = nxt, a
        la = max(2, t - h + 2)
        lb = min(t, L)
        if la > lb:
            continue
        ell = np.arange(la, lb + 1)
        j = t - ell + 1
        hi = a[2 * la - 3 : 2 * lb - 2 : 2]
        lo = a[2 * la - 2 : 2 * lb - 1 : 2]
        assert hi.shape == ell.shape and lo.shape == ell.shape
        c = hi.astype(bool)
        b = (~c) & lo.astype(bool)
        aa = (~c) & (~lo.astype(bool))
        ordered = t >= onset_pair[la : lb + 1]
        dis = ~ordered
        for reg, m in (("ordered", ordered), ("disordered", dis)):
            counts[reg]["A"] += int(np.count_nonzero(aa & m))
            counts[reg]["B"] += int(np.count_nonzero(b & m))
            counts[reg]["C"] += int(np.count_nonzero(c & m))
        # profiles (whole path)
        prof_l_c += np.bincount(ell // lshift, weights=c, minlength=NB + 1)[: NB + 1]
        prof_l_n += np.bincount(ell // lshift, minlength=NB + 1)[: NB + 1]
        prof_j_c += np.bincount(j // jshift, weights=c, minlength=NB + 1)[: NB + 1]
        prof_j_n += np.bincount(j // jshift, minlength=NB + 1)[: NB + 1]
        fm = j <= FINE_J
        if fm.any():
            fine_j_c += np.bincount(j[fm], weights=c[fm], minlength=FINE_J + 1)[: FINE_J + 1]
            fine_j_n += np.bincount(j[fm], minlength=FINE_J + 1)[: FINE_J + 1]
        # runs, whole path
        idx = ell
        update_runs("all", idx, c)
        # runs, disordered only: columns entering the ordered region are flushed once
        if dis.any():
            update_runs("dis", idx[dis], c[dis])
        newly_ordered = ordered & (run["dis"]["prev"][idx] >= 0)
        if newly_ordered.any():
            flush_runs("dis", idx[newly_ordered])
        # autocorrelation (disordered pairs only)
        cvec = np.full(L + 1, -1, dtype=np.int8)
        cvec[idx[dis]] = c[dis]
        for k in range(1, MAX_LAG + 1):
            if t - k < 1:
                continue
            prevv = cring[(t - k) % (MAX_LAG + 1)]
            m = (cvec >= 0) & (prevv >= 0)
            if m.any():
                x = cvec[m].astype(np.int64)
                y = prevv[m].astype(np.int64)
                s = ac[k]
                s[0] += int((x * y).sum()); s[1] += int(x.sum()); s[2] += int(y.sum()); s[3] += int(m.sum())
        cring[t % (MAX_LAG + 1)] = cvec
        # dispersion
        for bsz, D in disp.items():
            D["cnt"][idx] += c
            done = (j % bsz) == (bsz - 1)
            done_dis = done & (t < onset_pair[la : lb + 1])  # block end still disordered
            if done_dis.any():
                v = D["cnt"][idx[done_dis]]
                D["S1"] += int(v.sum()); D["S2"] += int((v * v).sum()); D["N"] += int(v.size)
                bulk = j[done_dis] >= BULK_J + bsz
                if bulk.any():
                    vb = v[bulk]
                    D["bS1"] += int(vb.sum()); D["bS2"] += int((vb * vb).sum()); D["bN"] += int(vb.size)
            if done.any():
                D["cnt"][idx[done]] = 0
        # samples
        for l in sample_l:
            if la <= l <= lb:
                jj = t - l + 1
                if jj <= SAMPLE_J:
                    k = l - la
                    samples[l].append("C" if c[k] else ("B" if b[k] else "A"))
        # exit of the pass whose last row was t-1 (window j <= h-1)
        lexit = t - h + 1
        if 2 <= lexit <= L:
            flush_runs("all", np.array([lexit]))
            if run["dis"]["prev"][lexit] >= 0:
                flush_runs("dis", np.array([lexit]))
        if t % 8192 == 0:
            print(f"  t={t}/{T} {time.time()-t0:.0f}s", flush=True)
    # final flush
    rem = np.arange(max(2, T - h + 2), L + 1)
    flush_runs("all", rem)
    live = rem[run["dis"]["prev"][rem] >= 0]
    if live.size:
        flush_runs("dis", live)
    # boundary contributions: j = 0 is state B on every pass, and pass l = 1 reads the
    # left-edge column, which is 1 at every time, so it is B at every j = 1..h-1
    counts["disordered"]["B"] += L + h - 1
    out = {
        "counts": counts,
        "profile_l": {"bin_width": lshift, "C": prof_l_c.tolist(), "n": prof_l_n.tolist()},
        "profile_j": {"bin_width": jshift, "C": prof_j_c.tolist(), "n": prof_j_n.tolist()},
        "profile_j_fine": {"C": fine_j_c.tolist(), "n": fine_j_n.tolist()},
        "runs": {
            key: {
                "histC": R["histC"].tolist(),
                "histN": R["histN"].tolist(),
                "censoredC": R["censC"].tolist(),
                "censoredN": R["censN"].tolist(),
                "maxC_completed": R["maxC"],
                "maxN_completed": R["maxN"],
            }
            for key, R in run.items()
        },
        "autocorr_disordered": {},
        "dispersion_disordered": {},
        "samples": {str(l): "".join(s) for l, s in samples.items()},
        "onset_pair_by_pass_dyadic": {},
        "ordered_fraction_of_path": None,
    }
    for k, (sxy, sx, sy, n) in ac.items():
        if n > 0:
            mx, my = sx / n, sy / n
            cov = sxy / n - mx * my
            vx = mx * (1 - mx)
            vy = my * (1 - my)
            out["autocorr_disordered"][str(k)] = {"n": n, "corr": cov / np.sqrt(vx * vy) if vx * vy > 0 else None}
    for bsz, D in disp.items():
        if D["N"] > 0:
            mean = D["S1"] / D["N"]
            var = D["S2"] / D["N"] - mean * mean
            p_hat = mean / bsz
            null_var = bsz * p_hat * (1 - p_hat)
            out["dispersion_disordered"][str(bsz)] = {"blocks": D["N"], "mean": mean, "var": var,
                                                     "normalised_index": var / null_var if null_var else None,
                                                     "null_index": 1.0, "null_sd": float(np.sqrt(2 / (D["N"] - 1)))}
            if D["bN"] > 1:
                bm = D["bS1"] / D["bN"]
                bv = D["bS2"] / D["bN"] - bm * bm
                bp = bm / bsz
                bnull = bsz * bp * (1 - bp)
                out["dispersion_disordered"][str(bsz)]["bulk_j_ge_%d" % BULK_J] = {
                    "blocks": D["bN"], "mean": bm, "var": bv, "normalised_index": bv / bnull if bnull else None,
                    "null_sd": float(np.sqrt(2 / (D["bN"] - 1)))}
    tot_ord = sum(counts["ordered"].values())
    tot = tot_ord + sum(counts["disordered"].values())
    out["ordered_fraction_of_path"] = tot_ord / tot
    for k in range(1, 20):
        l = 1 << k
        if l <= L:
            o = int(onset_pair[l])
            out["onset_pair_by_pass_dyadic"][str(l)] = {"onset_t": o if o < np.iinfo(np.int64).max else None,
                                                        "onset_j": (o - l + 1) if o < np.iinfo(np.int64).max else None,
                                                        "period": int(period_pair[l])}
    return out, onset_pair, period_pair


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rule", type=int, default=30)
    ap.add_argument("--n", type=int, default=65536)
    ap.add_argument("--tag", type=str, required=True)
    ap.add_argument("--random-seed-width", type=int, default=0, help="0 = singleton; else random seed of this width")
    args = ap.parse_args()
    n = args.n
    h, e = n // 2, n % 2
    L = h + 1 + e
    T = L + h - 2
    rng_seed = 20260929 if args.random_seed_width else None
    t0 = time.time()
    print(f"rule {args.rule} n={n} h={h} L={L} T={T}", flush=True)
    onset, period, last_row = pass1_onsets(args.rule, h, T, args.random_seed_width, rng_seed)
    t1 = time.time()
    print(f"pass 1 done {t1-t0:.0f}s", flush=True)
    stats, onset_pair, period_pair = pass2_stats(args.rule, h, e, args.random_seed_width, rng_seed, onset, period)
    t2 = time.time()
    print(f"pass 2 done {t2-t1:.0f}s", flush=True)
    # column summary: onset(u)/u ratio for odd u
    odd_u = np.arange(1, 2 * h, 2)
    ons = onset[odd_u]
    valid = ons >= 0
    ratio = (ons[valid] / odd_u[valid]) if valid.any() else np.array([])
    col_summary = {
        "columns_odd_total": int(odd_u.size),
        "columns_odd_periodic_by_T": int(valid.sum()),
        "largest_periodic_odd_u": int(odd_u[valid].max()) if valid.any() else None,
        "onset_over_u_min_median_max": [float(ratio.min()), float(np.median(ratio)), float(ratio.max())] if ratio.size else None,
        "period_histogram_odd_columns": {int(p): int(((period[odd_u] == p) & valid).sum()) for p in PERIODS},
        "onset_at_dyadic_u": {int(u): {"onset": int(onset[u]), "period": int(period[u])} for u in [1 << k for k in range(0, 17)] if u < 2 * h + 2},
        "final_row_ones_fraction": float(last_row.mean()),
    }
    report = {
        "rule": args.rule,
        "n": n, "h": h, "e": e, "L": L, "T": T,
        "seed": "singleton" if rng_seed is None else {"random_width": args.random_seed_width, "rng_seed": rng_seed},
        "periods_tested": PERIODS,
        "run_cap": RUN_CAP,
        "wall_seconds": {"pass1": t1 - t0, "pass2": t2 - t1},
        "columns": col_summary,
        "stats": stats,
    }
    (HERE / f"reads_{args.tag}.json").write_text(json.dumps(report, indent=1) + "\n")
    np.savez_compressed(HERE / f"columns_{args.tag}.npz", onset=onset, period=period, onset_pair=onset_pair, period_pair=period_pair)
    c = stats["counts"]
    for reg in c:
        tot = sum(c[reg].values())
        print(reg, c[reg], "C density", c[reg]["C"] / tot if tot else None)
    print("ordered fraction", stats["ordered_fraction_of_path"])
    print("wrote", HERE / f"reads_{args.tag}.json")


if __name__ == "__main__":
    main()
