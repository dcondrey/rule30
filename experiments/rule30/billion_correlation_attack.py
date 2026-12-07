"""Correlation-attack statistic eps(k, Delta) at 10^9 bits.

Registered as Test D in PREREGISTRATION-billion-scale-battery.md DEVIATIONS D5.

    eps(k, Delta) = (1/2) sum_w | Pr[w, y=1] - Pr[w, y=0] |

the maximum over all Boolean g of Pr[g(w) = y] - 1/2, evaluated along the orbit.

a18's framing guard is inherited unchanged: c_(t+Delta) is determined by the
row-t cells in [-Delta, Delta], so the output window overlaps the target whenever
Delta < k and only Delta >= k is admissible. A Delta < k would return eps = 1/2
by construction and measure the dynamics, not a bias.

a18's `eps_for` materialises `w` as int64 and forms `ww*2 + y` before one
bincount, which is 8 GB and then 8 GB again at 10^9 bits. Here `w` is uint8
(valid because k <= 8) and the histogram is accumulated over chunks, so the
whole statistic runs in ~2 GB. The two are NOT assumed equal: `--gate` runs both
on a 2^20 prefix over the full registered grid and refuses to continue unless
every value matches to 1e-15.

    uv run python billion_correlation_attack.py --gate
    uv run python billion_correlation_attack.py <bits.bin> <N> <label> <outdir>
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time

import numpy as np

A18 = (pathlib.Path(__file__).resolve().parents[1]
       / "attack-series/frontier_attack/a18_cryptanalysis")
sys.path.insert(0, str(A18))

KS = (1, 2, 3, 4, 6, 8)
FAR = (64, 128, 256, 512, 1000, 1024, 2048, 4096, 65536, 1 << 20, 1 << 24)
CHUNK = 1 << 24


def lags_for(k: int) -> list[int]:
    return [d for d in range(k, 33)] + list(FAR)


def windows_u8(bits: np.ndarray, k: int) -> np.ndarray:
    """w_t = sum_{j<k} c_(t+j) 2^j for t = 0..T-k, as uint8 (needs k <= 8)."""
    if k > 8:
        raise ValueError("uint8 window packing needs k <= 8")
    t = bits.size - k + 1
    w = np.zeros(t, dtype=np.uint8)
    for j in range(k):
        w |= bits[j:t + j] << j
    return w


def eps_batch(bits: np.ndarray, w: np.ndarray, k: int, deltas: list[int]) -> dict[int, float]:
    """eps(k, Delta) for every Delta at once.

    The per-Delta work is one add and one bincount. Widening w to int32 and
    shifting it is per-CHUNK, not per-Delta, because `base` is reused across the
    whole lag list; done per-Delta it dominates and costs a factor of ~4.
    """
    for d in deltas:
        if d < k:
            raise AssertionError("Delta < k overlaps the target: framing artifact, refused")
    bins = 1 << (k + 1)
    ns = {d: bits.size - d for d in deltas}
    h = {d: np.zeros(bins, dtype=np.int64) for d in deltas}
    top = max(ns.values())
    idx = np.empty(CHUNK, dtype=np.int32)
    for lo in range(0, top, CHUNK):
        hi = min(lo + CHUNK, top)
        base = idx[: hi - lo]
        # Widen BEFORE doubling: np.multiply(uint8, 2) stays uint8 under NEP 50 and
        # wraps for w >= 128, which is every high window at k = 8.
        np.copyto(base, w[lo:hi], casting="safe")
        base *= 2
        for d in deltas:
            n = ns[d]
            if lo >= n:
                continue
            e = min(hi, n)
            seg = base[: e - lo]
            h[d] += np.bincount(seg + bits[d + lo:d + e], minlength=bins)
    out = {}
    for d in deltas:
        p = h[d] / float(ns[d])
        out[d] = float(0.5 * np.abs(p[1::2] - p[0::2]).sum())
    return out


def eps_at(bits: np.ndarray, w: np.ndarray, k: int, delta: int) -> float:
    return eps_batch(bits, w, k, [delta])[delta]


def gate() -> None:
    """Both implementations, full registered grid, 2^20 prefix. Must agree exactly."""
    from test2_correlation_attack import eps_for, windows

    cache = (pathlib.Path(__file__).resolve().parents[1]
             / "rule30-subword-extended/rule30_center_8388608.bin")
    bits = np.unpackbits(np.fromfile(cache, dtype=np.uint8), bitorder="little")[:1 << 20]
    worst, n = 0.0, 0
    for k in KS:
        mine, theirs = windows_u8(bits, k), windows(bits, k)
        for d in lags_for(k):
            if d >= (1 << 20) // 2:
                continue
            a, b = eps_at(bits, mine, k, d), eps_for(bits, theirs, k, d)
            worst = max(worst, abs(a - b))
            n += 1
    print(f"gate: {n} (k,Delta) pairs, max |eps_mine - eps_a18| = {worst:.3e}")
    if worst > 1e-15:
        raise SystemExit("implementations disagree; refusing to run at depth")
    print("gate PASSED")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gate", action="store_true")
    ap.add_argument("bits", nargs="?")
    ap.add_argument("n", nargs="?", type=int)
    ap.add_argument("label", nargs="?")
    ap.add_argument("outdir", nargs="?")
    a = ap.parse_args()
    if a.gate:
        gate()
        return

    raw = np.fromfile(a.bits, dtype=np.uint8, count=(a.n + 7) // 8)
    bits = np.unpackbits(raw, bitorder="little")[:a.n]
    del raw
    outdir = pathlib.Path(a.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    rows = []
    for k in KS:
        w = windows_u8(bits, k)
        for d, e in eps_batch(bits, w, k, lags_for(k)).items():
            rows.append({"k": k, "delta": d, "eps": e})
        del w
        print(f"[{a.label}] k={k} done ({time.time() - t0:.0f}s)", flush=True)

    top = sorted(rows, key=lambda r: -r["eps"])[:15]
    out = {
        "schema": "rule30.billion-correlation-attack.v1",
        "preregistration": "PREREGISTRATION-billion-scale-battery.md (DEVIATIONS D5, Test D)",
        "label": a.label, "source": a.bits, "N": a.n,
        "ks": list(KS), "far_lags": list(FAR), "dense_lags_to": 32,
        "hypotheses": len(rows),
        "gated_against": "a18_cryptanalysis/test2_correlation_attack.py::eps_for",
        "rows": rows, "top_15_eps": top,
        "max_eps_by_k": {str(k): max(r["eps"] for r in rows if r["k"] == k) for k in KS},
        "seconds": time.time() - t0,
    }
    (outdir / f"{a.label}_corr.json").write_text(json.dumps(out, indent=2) + "\n")
    print(f"[{a.label}] {len(rows)} hypotheses; top eps {top[0]['eps']:.3e} "
          f"at k={top[0]['k']} Delta={top[0]['delta']} ({time.time() - t0:.0f}s)", flush=True)


if __name__ == "__main__":
    main()
