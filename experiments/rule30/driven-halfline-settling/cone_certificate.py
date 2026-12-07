"""Exact-cone certificates for the zero-phase trace, over ALL infinite right rows.

A row on x >= 1 determines x_1(t) through its first t+2 cells, so the set of values
x_1(T) takes over every infinite right row is computed exactly by a cone: start from
every width-(K) prefix, apply the boundary-driven update K-1 times, and read the set
of reachable prefixes at each time (the width shrinks by one per step, nothing beyond
the cone is ever consulted).  If at a zero-phase time T every reachable prefix has
x_1 = v, then x_1(T) = v for every infinite right row, and by the shift lemma
(RESULTS.md section 14) x_1(T + kp) = v for every k >= 0 as well.

Three computations, each written to one JSON artifact:

  capture        sharp constant for the constant-one capture lemma: the first t at
                 which every row has pair (x_1, x_2) = 01 under the all-ones drive,
                 and a witness row still at 10 one step earlier;
  single_depth   for the words 1^L 0 (L = 3..9, zero last) and for every phase of the
                 necklace 01111111, the per-time x_1 value sets at the zero phases and
                 the first certified depth, if any, within the horizon;
  lower_bound    for 0111: the exhaustive maximum over widths 12..15 of the last
                 zero-phase disagreement with the empty seed, with the maximising seed
                 and its disagreement times recomputed, and a lone far cell's effect.

Controls recorded alongside: the same certificate search under Rule 90 and Rule 210,
and the wrong-target claim x_1 = 1.
"""
from __future__ import annotations
import argparse, json, sys, time
import numpy as np
from halfline import step

CH = 1 << 22


def step_set(S: np.ndarray, c: int, rule: int) -> np.ndarray:
    """Exact image of a set of width-k prefixes under one update with boundary c.
    Bit j of a prefix is x_{j+1}.  The image has width k-1."""
    k = int(round(np.log2(S.size)))
    m = (1 << (k - 1)) - 1
    out = np.zeros(1 << (k - 1), dtype=bool)
    idx_all = np.nonzero(S)[0]
    for a in range(0, idx_all.size, CH):
        idx = idx_all[a:a + CH].astype(np.int64)
        left = (idx << 1) | c
        if rule == 30:
            new = left ^ (idx | (idx >> 1))
        elif rule == 90:
            new = left ^ (idx >> 1)
        elif rule == 210:
            new = left ^ (~idx & (idx >> 1))
        else:
            raise ValueError(rule)
        out[new & m] = True
    return out


def reach(word, K, rule=30, ncols=2):
    """Per-time reachable sets of the first ncols cells, over all rows, horizon K-1."""
    p = len(word)
    S = np.ones(1 << K, dtype=bool)
    rows = []
    for t in range(K - 1):
        idx = np.nonzero(S)[0]
        vals = sorted(int(v) for v in np.unique(idx & ((1 << ncols) - 1)))
        rows.append({"t": t, "c": word[t % p], "x1": sorted({v & 1 for v in vals}),
                     "low_windows": vals, "reachable": int(idx.size)})
        S = step_set(S, word[t % p], rule)
    return rows


def first_uniform_zero_phase(rows, word):
    """First zero-phase t at which x_1 is a single value v; returns (t, v) or None."""
    for r in rows:
        if r["c"] == 0 and len(r["x1"]) == 1:
            return r["t"], r["x1"][0]
    return None


def pair_str(v):
    return f"{v & 1}{(v >> 1) & 1}"


def capture(K, rule=30):
    rows = reach([1], K, rule)
    out = {"K": K, "rule": rule,
           "pairs_by_time": [[r["t"], [pair_str(v) for v in r["low_windows"]]] for r in rows]}
    sharp = next((r["t"] for r in rows if [pair_str(v) for v in r["low_windows"]] == ["01"]), None)
    out["sharp_L"] = sharp
    if sharp is not None:
        # explicit witness still away from 01 at time sharp-1, found by brute force
        T = sharp - 1
        mask = (1 << (T + 4)) - 1
        for R in range(1 << (T + 2)):
            A = R
            for _ in range(T):
                A = step(A, 1, rule, mask)
            if (A & 3) != 2:
                out["witness"] = {"t": T, "row_bits_x1_first":
                                  "".join(str((R >> i) & 1) for i in range(T + 2)),
                                  "pair_at_t": pair_str(A & 3)}
                break
    return out


def single_depth(word, K, rule=30):
    rows = reach(word, K, rule)
    fu = first_uniform_zero_phase(rows, word)
    return {"word": "".join(map(str, word)), "rule": rule, "K": K, "horizon": K - 2,
            "zero_phase_x1": [[r["t"], r["x1"]] for r in rows if r["c"] == 0],
            "zero_phase_pairs": [[r["t"], [pair_str(v) for v in r["low_windows"]]]
                                 for r in rows if r["c"] == 0],
            "certificate": None if fu is None else {"depth": fu[0], "value": fu[1]}}


def z_disagreement(word, R, T):
    p = len(word)
    mask = (1 << (T + R.bit_length() + 4)) - 1
    A, B = R, 0
    times = []
    for t in range(T):
        c = word[t % p]
        if c == 0 and ((A ^ B) & 1):
            times.append(t)
        A = step(A, c, 30, mask)
        B = step(B, c, 30, mask)
    return times


def last_dis(word, R, W, T):
    p = len(word)
    mask = (1 << (T + W + 2)) - 1
    A, B = R, 0
    last = None
    for t in range(T):
        c = word[t % p]
        d = A ^ B
        if c == 0 and (d & 1):
            last = t
        if d == 0 or (d & -d).bit_length() > (T - t) + 1:
            break
        A = step(A, c, 30, mask)
        B = step(B, c, 30, mask)
    return last


def lower_bound(word, widths, T):
    out = []
    for W in widths:
        t0 = time.time()
        best, arg = -1, None
        for R in range(1 << W):
            v = last_dis(word, R, W, T)
            if v is not None and v > best:
                best, arg = v, R
        out.append({"W": W, "seeds": 1 << W, "kind": "exhaustive", "T": T,
                    "max_last_dis_Z": best, "seed": arg,
                    "seed_bits_x1_first": "".join(str((arg >> i) & 1) for i in range(W)),
                    "disagreement_times": z_disagreement(word, arg, T)[-8:],
                    "seconds": round(time.time() - t0, 1)})
        print(f"  {''.join(map(str, word))} W={W}: max {best} at seed {arg} "
              f"({out[-1]['seconds']}s)", flush=True)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("-K", type=int, default=24, help="cone width; horizon K-2")
    ap.add_argument("--widths", default="12,13,14,15")
    ap.add_argument("-T", type=int, default=4096)
    ap.add_argument("--json", default="cone-certificate.json")
    a = ap.parse_args()
    widths = [int(w) for w in a.widths.split(",")]
    t0 = time.time()

    print("capture constant", flush=True)
    cap = capture(16)
    print(f"  sharp L = {cap['sharp_L']}, witness {cap.get('witness')}", flush=True)

    print("single-depth certificates, words 1^L 0", flush=True)
    runs = []
    for L in range(3, 10):
        r = single_depth([1] * L + [0], a.K)
        runs.append(r)
        print(f"  {r['word']}: certificate {r['certificate']}  "
              f"zero-phase x1 sets {r['zero_phase_x1']}", flush=True)
    print("single-depth certificates, every phase of 01111111", flush=True)
    base = [0, 1, 1, 1, 1, 1, 1, 1]
    phases = []
    for ph in range(8):
        w = base[ph:] + base[:ph]
        r = single_depth(w, a.K)
        r["phase"] = ph
        phases.append(r)
        print(f"  phase {ph} {r['word']}: certificate {r['certificate']}", flush=True)
    best = min((r for r in phases if r["certificate"]), key=lambda r: r["certificate"]["depth"])

    print("controls", flush=True)
    ctrl = {}
    for rule in (90, 210):
        r = single_depth([int(c) for c in best["word"]], a.K, rule)
        ctrl[f"rule{rule}_{best['word']}"] = r
        print(f"  rule {rule} at {best['word']}: certificate {r['certificate']}", flush=True)
    ctrl["wrong_target"] = {"word": best["word"], "claim": "x_1 = 1 at depth",
                            "depth": best["certificate"]["depth"],
                            "holds": best["certificate"]["value"] == 1}
    ctrl["rule30_0111_within_horizon"] = single_depth([0, 1, 1, 1], a.K)

    print("lower bound for 0111", flush=True)
    lb = lower_bound([0, 1, 1, 1], widths, a.T)
    lone = []
    for d in (12, 20, 40, 80, 160, 320, 640, 1280):
        times = z_disagreement([0, 1, 1, 1], 1 << (d - 1), 4 * d + 1200)
        lone.append({"column": d, "T": 4 * d + 1200, "n_disagreements": len(times),
                     "first": times[0] if times else None, "last": times[-1] if times else None})
        print(f"  lone cell at column {d}: {len(times)} zero-phase disagreements "
              f"{times[:4]}", flush=True)

    out = {"date": "2026-10-01", "rule": 30, "K": a.K,
           "capture": cap, "single_depth": runs, "phases_01111111": phases,
           "best_01111111": {"word": best["word"], "phase": best["phase"],
                             "certificate": best["certificate"]},
           "controls": ctrl,
           "lower_bound_0111": {"rows": lb, "lone_cell": lone,
                                "min_certificate_depth": max(r["max_last_dis_Z"] for r in lb) + 4},
           "seconds": round(time.time() - t0, 1)}
    json.dump(out, open(a.json, "w"), indent=1)
    print("wrote", a.json, f"[{out['seconds']}s]")


if __name__ == "__main__":
    main()
