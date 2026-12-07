"""Exact integer autocorrelation at EVERY lag to N/2 on a 10^9-bit stream.

Pre-registered in PREREGISTRATION-billion-scale-battery.md.

The prior sweep (`p1_full_lag_period_exclusion.py`) ran 2^22 lags at T = 2^23 with
a single zero-padded float64 FFT, and gated it by reproducing a direct mismatch
count at 24 probe lags. Neither the length nor the float64 array fits at 10^9: a
real FFT at 2^31 needs 17 GB for its input alone.

Two changes.

1. BLOCKED, so it fits. Split the sequence into m blocks of B. With
   h = jB + r, 0 <= r < B,

       C(jB + r) = sum_k [ R(k, k+j)(r) + R(k+j+1, k)(B - r) ]

   where R(p,q)(r) = sum_i seg_p[i] seg_q[i+r] is the linear cross-correlation.
   One inverse FFT of length 2B on conj(F_k) * F_l yields BOTH orders at once:
   y[0:B] is R(k,l) and y[B:2B] is R(l,k) at the lags that the second term
   needs, in order and without a reversal. Only D+1 = floor(Hmax/B) + 2 spectra
   are ever live, so the cache is ~8N bytes regardless of B, and B is then
   chosen as large as the transient arrays allow to minimise the inverse-FFT
   count.

2. EXACT, not approximate. C(h) = (N - h) - 2 M(h) with M(h) the mismatch count,
   so C(h) and N - h have the same parity. The blocked float64 error is ~1e-6,
   six orders below the 0.5 that rounding needs, so rounding each accumulated
   value to the nearest integer recovers the EXACT integer correlation at every
   one of the 5x10^8 lags, and the parity identity then checks all of them for
   free rather than checking 24. float32 would give an error near 600 and
   destroy this; the memory is bought by blocking, never by precision.

    uv run python billion_autocorrelation.py <bits.bin> <N> <label> <outdir>
"""

from __future__ import annotations

import json
import math
import os
import pathlib
import statistics
import sys
import time

import numpy as np
from scipy import fft as sfft

BLOCK = int(os.environ.get("RULE30_AC_BLOCK", 1 << 25))
WORKERS = int(os.environ.get("RULE30_AC_WORKERS", 8))
ALPHA = 0.05
PROBE_LAGS = 48
HIST_BINS = 1 << 20
HIST_LIM = 12.0


def load_bits(path: pathlib.Path, n: int) -> np.ndarray:
    raw = np.fromfile(path, dtype=np.uint8, count=(n + 7) // 8)
    bits = np.unpackbits(raw, bitorder="little")[:n]
    if bits.size != n:
        raise SystemExit(f"{path} holds {bits.size} bits, needed {n}")
    return bits


def direct_corr(bits: np.ndarray, lag: int) -> int:
    """C(lag) by exact integer mismatch count; the independent check on the FFT."""
    n = bits.size
    d = int(np.count_nonzero(bits[: n - lag] != bits[lag:n]))
    return (n - lag) - 2 * d


def correlate(bits: np.ndarray, n: int, hmax: int, log) -> np.ndarray:
    """Exact integer C(h) for h = 0..hmax, blocked and rounded."""
    b = BLOCK
    m = (n + b - 1) // b
    dmax = hmax // b + 1
    log(f"N={n} block={b} blocks={m} offsets=0..{dmax} spectra_live={dmax + 1}")

    acc = np.zeros(hmax + b + 1, dtype=np.float64)
    spec: dict[int, np.ndarray] = {}

    def spectrum(k: int) -> np.ndarray:
        s = spec.get(k)
        if s is None:
            seg = np.zeros(2 * b, dtype=np.float64)
            lo, hi = k * b, min((k + 1) * b, n)
            if lo < hi:
                seg[: hi - lo] = 1.0 - 2.0 * bits[lo:hi]
            s = sfft.rfft(seg, workers=WORKERS)
            spec[k] = s
        return s

    t0 = time.time()
    pairs = 0
    for k in range(m):
        fk = spectrum(k)
        for d in range(dmax + 1):
            l = k + d
            if l >= m:
                break
            y = sfft.irfft(np.conj(fk) * spectrum(l), 2 * b, workers=WORKERS)
            lo = d * b
            if lo <= hmax:
                hi = min(lo + b, acc.size)
                acc[lo:hi] += y[: hi - lo]
            if d >= 1:
                lo = (d - 1) * b
                hi = min(lo + b, acc.size)
                acc[lo:hi] += y[b : b + hi - lo]
            pairs += 1
        spec.pop(k, None)
        log(f"  block {k + 1}/{m} pairs={pairs} ({time.time() - t0:.0f}s)")

    c = np.rint(acc[: hmax + 1]).astype(np.int64)
    del acc
    return c


def main() -> None:
    src, n, label, outdir = pathlib.Path(sys.argv[1]), int(sys.argv[2]), sys.argv[3], pathlib.Path(sys.argv[4])
    outdir.mkdir(parents=True, exist_ok=True)

    def log(msg: str) -> None:
        print(f"[{label}] {msg}", flush=True)

    bits = load_bits(src, n)
    hmax = n // 2
    t0 = time.time()
    c = correlate(bits, n, hmax, log)

    if int(c[0]) != n:
        raise SystemExit(f"C(0) = {c[0]}, must equal N = {n}; blocking is wrong")

    lags = np.arange(hmax + 1, dtype=np.int64)
    parity_bad = int(np.count_nonzero(((c - (n - lags)) & 1) != 0))
    log(f"C(0)=N ok; parity violations {parity_bad} of {hmax + 1}")

    rng = np.random.default_rng(11)
    probes = np.unique(np.concatenate([
        np.linspace(1, hmax, PROBE_LAGS - 8).astype(np.int64),
        rng.integers(1, hmax, 8)]))
    worst, worst_lag = 0, 0
    for lag in probes:
        diff = abs(int(c[lag]) - direct_corr(bits, int(lag)))
        if diff > worst:
            worst, worst_lag = diff, int(lag)
    log(f"direct-count gate over {probes.size} lags: max |diff| = {worst} at lag {worst_lag}")
    if worst != 0:
        raise SystemExit("blocked FFT disagrees with the exact direct count; aborting")

    # Chunked: a materialised z of 5x10^8 float64 is 4 GB, and np.abs/np.clip
    # each copy it again. Scanning in 2^24-lag chunks keeps the peak flat.
    nl = hmax
    thr = abs(statistics.NormalDist().inv_cdf(ALPHA / (2 * nl)))
    zmax, zmin, amax, amin = -math.inf, math.inf, 0, 0
    n_over = c196 = c258 = 0
    hist = np.zeros(HIST_BINS, dtype=np.int64)
    edges = np.linspace(-HIST_LIM, HIST_LIM, HIST_BINS + 1)
    keep: list[tuple[float, int]] = []
    step = 1 << 24
    for lo in range(1, hmax + 1, step):
        hi = min(lo + step, hmax + 1)
        zc = c[lo:hi].astype(np.float64) / np.sqrt((n - lags[lo:hi]).astype(np.float64))
        i = int(zc.argmax())
        if float(zc[i]) > zmax:
            zmax, amax = float(zc[i]), lo + i
        i = int(zc.argmin())
        if float(zc[i]) < zmin:
            zmin, amin = float(zc[i]), lo + i
        az = np.abs(zc)
        n_over += int(np.count_nonzero(az >= thr))
        c196 += int(np.count_nonzero(az > 1.96))
        c258 += int(np.count_nonzero(az > 2.58))
        hist += np.histogram(np.clip(zc, -HIST_LIM, HIST_LIM), bins=HIST_BINS,
                             range=(-HIST_LIM, HIST_LIM))[0]
        k = min(25, az.size)
        idx = np.argpartition(az, -k)[-k:]
        keep.extend((float(zc[j]), lo + int(j)) for j in idx)
        keep.sort(key=lambda t: -abs(t[0]))
        del keep[25:]
        del zc, az
    del c
    f196, f258 = c196 / nl, c258 / nl

    cum = np.cumsum(hist) / nl
    mid = (edges[:-1] + edges[1:]) / 2.0
    phi = 0.5 * (1.0 + np.vectorize(math.erf)(mid / math.sqrt(2.0)))
    ks = float(np.max(np.abs(cum - phi)))
    out = {
        "schema": "rule30.billion-autocorrelation.v1",
        "preregistration": "PREREGISTRATION-billion-scale-battery.md",
        "label": label, "source": str(src), "N": n, "lags_tested": nl,
        "block": BLOCK,
        "exactness": {
            "C_at_lag_0": n,
            "parity_violations": parity_bad,
            "direct_count_gate_lags": int(probes.size),
            "direct_count_max_abs_diff": worst,
            "note": "C(h) is recovered as an exact integer at every lag; the parity "
                    "identity C(h) = N-h mod 2 checks all of them, and the direct "
                    "mismatch count checks a spread sample against independent code.",
        },
        "bonferroni_threshold": thr,
        "expected_null_max_abs_z_gumbel": math.sqrt(2 * math.log(2 * nl)),
        "max_z": zmax, "argmax_lag": amax, "min_z": zmin, "argmin_lag": amin,
        "max_abs_z": max(abs(zmax), abs(zmin)),
        "n_lags_at_or_above_threshold": n_over,
        "frac_abs_z_gt_1_96": f196, "frac_abs_z_gt_2_58": f258,
        "ks_vs_normal": ks,
        "top_25_abs_z": [{"lag": lag, "z": zv} for zv, lag in keep],
        "seconds": time.time() - t0,
    }
    (outdir / f"{label}.json").write_text(json.dumps(out, indent=2) + "\n")
    np.save(outdir / f"{label}_hist.npy", hist)
    log(f"max z {zmax:.4f}@{amax}  min z {zmin:.4f}@{amin}  thr {thr:.3f}  "
        f"over {n_over}  KS {ks:.3e}  ({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
