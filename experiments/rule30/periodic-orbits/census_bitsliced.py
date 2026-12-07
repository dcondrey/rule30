"""Exhaustive settling census of the driven right half-line at a period-four drive, bit-sliced.

Every right seed R of width <= W (R in [0, 2^W)), drive c = word at phase 0, horizon T.
Seeds are packed 64 to a uint64 lane: bit b of lane L is seed 64 L + b. Cells are rows of
an array over lanes; Rule 30 is applied lane-parallel, keeping only the cells inside the
backward cone of column 1 at time T (cell i is needed at time t only if i <= T + 1 - t).

Per seed it records:
  * onset_q: the last t < T - q with x_1(t) != x_1(t + q), for q = 8 (column 1 settles with
    a period dividing 8 at every seed tested so far, r30-dhs-period-four-adjacent-column-
    periodicity); a seed with onset_q >= T - q - MARGIN is UNSETTLED at this horizon;
  * onset_empty: the last zero time t of c with x_1(t) != x_1 of the empty seed (the onset
    of sections 10 and 14 of driven-halfline-settling); meaningful at single-attractor words;
  * the eventual column-1 period (least q in 1, 2, 4, 8 with x_1(t) = x_1(t+q) on the tail).

Pre-registered (2026-10-02, before any width above 14 ran): the open lemma at this word is
that every finite seed settles. A seed UNSETTLED at T = 3000 is re-run exactly to T = 60000
on Python integers; one that still has no period <= 64 is reported as a candidate
counterexample, never as a proof of non-settling. The growth of max onset_empty with W at
0111 is reported as measured, with no extrapolation.
Gate: at W = 14 the eventual-period counts must equal the catalogued census (0111: period
2 on 414 seeds, 8 on 15,970) and max onset_empty at W = 15 must be 520 (seed 30442).
"""
from __future__ import annotations
import argparse, json, os, sys, time
import numpy as np

U = np.uint64
ALL = U(0xFFFFFFFFFFFFFFFF)
MARGIN = 200


def seed_cells(W, lane_lo=0, lane_hi=None):
    """Bit-sliced initial cells 1..W for lanes [lane_lo, lane_hi): list of uint64 arrays."""
    nseeds = 1 << W
    total = max(1, nseeds // 64)
    lane_hi = total if lane_hi is None else lane_hi
    lanes = lane_hi - lane_lo
    lane_idx = np.arange(lane_lo, lane_hi, dtype=U)
    cells = []
    for i in range(W):                     # cell i+1 = bit i of the seed
        if i < 6:
            m = 0
            for b in range(64):
                if (b >> i) & 1 and (W >= 6 or b < nseeds):
                    m |= 1 << b
            arr = np.full(lanes, U(m), dtype=U)
            if W < 6:
                arr &= U((1 << nseeds) - 1)
        else:
            arr = np.where((lane_idx >> U(i - 6)) & U(1), ALL, U(0)).astype(U)
        cells.append(arr)
    return cells, lanes


def run(word, W, T, lane_lo=0, lane_hi=None):
    p = len(word)
    c = [int(word[t % p]) for t in range(T + 2)]
    cells, lanes = seed_cells(W, lane_lo, lane_hi)
    n0 = max(W, 1)
    cur = np.zeros(((T + n0) // 2 + n0 + 4, lanes), dtype=U)   # rows = cells 1.. inside the cone
    for i, a in enumerate(cells):
        cur[i] = a
    x1 = np.zeros((T, lanes), dtype=U)
    for t in range(T):
        x1[t] = cur[0]
        hi = min(n0 + t + 1, T + 1 - t, cur.shape[0] - 2)   # cells needed at t+1: 1..T-t
        if hi <= 0:
            break
        left = np.empty((hi, lanes), dtype=U)
        left[0] = ALL if c[t] else U(0)
        left[1:hi] = cur[0:hi - 1]
        nxt = left ^ (cur[0:hi] | cur[1:hi + 1])
        cur[0:hi] = nxt
        cur[hi:hi + 2] = 0
    return x1


def last_true(mask_rows, nseeds):
    """mask_rows: (T', lanes) uint64; per seed the last row index with its bit set, else -1."""
    lanes = mask_rows.shape[1]
    out = np.full(lanes * 64, -1, dtype=np.int64)
    found = np.zeros(lanes, dtype=U)
    for t in range(mask_rows.shape[0] - 1, -1, -1):
        newly = mask_rows[t] & ~found
        nz = np.nonzero(newly)[0]
        if len(nz):
            bits = np.unpackbits(newly[nz].view(np.uint8).reshape(-1, 8), axis=1, bitorder="little")
            for k, L in enumerate(nz):
                out[L * 64 + np.nonzero(bits[k])[0]] = t
            found |= newly
    return out[:nseeds]


def analyse(word, W, T, x1, x1_empty):
    p = len(word)
    nseeds = x1.shape[1] * 64 if W >= 6 else 1 << W
    D8 = x1[:-8] ^ x1[8:]
    onset8 = last_true(D8, nseeds)
    zero_rows = np.array([word[t % p] == "0" for t in range(T)])
    diffE = (x1 ^ x1_empty[:, None]) * zero_rows[:, None].astype(U)
    onsetE = last_true(diffE, nseeds)
    unsettled = np.nonzero(onset8 >= T - 8 - MARGIN)[0]
    tail0 = T - 8 - MARGIN
    period = np.zeros(nseeds, dtype=np.int64)
    for q in (8, 4, 2, 1):
        Dq = x1[tail0:T - q] ^ x1[tail0 + q:T]
        bad = np.bitwise_or.reduce(Dq, axis=0)
        ok = ~np.unpackbits(bad.view(np.uint8).reshape(-1, 8), axis=1, bitorder="little").reshape(-1)[:nseeds].astype(bool)
        period[ok] = q
    counts = {int(q): int((period == q).sum()) for q in (1, 2, 4, 8)}
    argE = int(np.argmax(onsetE))
    arg8 = int(np.argmax(onset8))
    return dict(word=word, W=W, T=T, seeds=nseeds, period_counts=counts,
                n_unsettled=int(len(unsettled)), unsettled=[int(s) for s in unsettled[:50]],
                max_onset8=int(onset8.max()), argmax_onset8=arg8,
                max_onset_empty=int(onsetE.max()), argmax_onset_empty=argE,
                onset8_quantiles={str(q): int(np.quantile(onset8, q)) for q in (0.5, 0.9, 0.99, 0.999)})


def empty_trace(word, T):
    p = len(word); row = 0; out = []
    for t in range(T):
        out.append(row & 1)
        row = (((row << 1) | int(word[t % p])) ^ (row | (row >> 1))) & ((1 << (t + 3)) - 1)
    return np.array([ALL if b else U(0) for b in out], dtype=U)


def exact_recheck(word, R, T):
    p = len(word); row = R; tr = []
    for t in range(T):
        tr.append(row & 1)
        row = (((row << 1) | int(word[t % p])) ^ (row | (row >> 1))) & ((1 << (R.bit_length() + t + 2)) - 1)
    tail = tr[T // 2:]
    for q in range(1, 65):
        if all(tail[i] == tail[i + q] for i in range(len(tail) - q)):
            return q
    return None


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("word"); ap.add_argument("--Ws", default="14,15")
    ap.add_argument("--T", type=int, default=3000)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    out_path = a.out or os.path.join(os.path.dirname(os.path.abspath(__file__)), f"census_{a.word}.json")
    res = json.load(open(out_path)) if os.path.exists(out_path) else []
    E = empty_trace(a.word, a.T)
    for W in [int(x) for x in a.Ws.split(",")]:
        t0 = time.time()
        total = max(1, (1 << W) // 64)
        CH = 16384
        parts = []
        for lo in range(0, total, CH):
            x1 = run(a.word, W, a.T, lo, min(total, lo + CH))
            r = analyse(a.word, W, a.T, x1, E)
            del x1
            off = lo * 64
            r["argmax_onset8"] += off; r["argmax_onset_empty"] += off
            r["unsettled"] = [s + off for s in r["unsettled"]]
            parts.append(r)
        r = dict(parts[0])
        r["seeds"] = 1 << W
        r["period_counts"] = {q: sum(x["period_counts"][q] for x in parts) for q in parts[0]["period_counts"]}
        r["n_unsettled"] = sum(x["n_unsettled"] for x in parts)
        r["unsettled"] = [s for x in parts for s in x["unsettled"]][:50]
        b8 = max(parts, key=lambda x: x["max_onset8"]); bE = max(parts, key=lambda x: x["max_onset_empty"])
        r["max_onset8"], r["argmax_onset8"] = b8["max_onset8"], b8["argmax_onset8"]
        r["max_onset_empty"], r["argmax_onset_empty"] = bE["max_onset_empty"], bE["argmax_onset_empty"]
        r.pop("onset8_quantiles", None)
        r["onset8_quantiles_by_chunk_max"] = max(x["onset8_quantiles"]["0.999"] for x in parts)
        r["recheck"] = {str(s): exact_recheck(a.word, s, 60000) for s in r["unsettled"][:10]}
        r["seconds"] = round(time.time() - t0, 1)
        res = [x for x in res if not (x["W"] == W and x["T"] == a.T)] + [r]
        json.dump(res, open(out_path, "w"), indent=1)
        print({k: r[k] for k in ("word", "W", "period_counts", "n_unsettled", "max_onset8", "argmax_onset8",
                                 "max_onset_empty", "argmax_onset_empty", "seconds")}, r["recheck"], flush=True)
