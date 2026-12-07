"""Control and null bitstreams for the billion-scale battery, written packed LSB-first.

Every stream is written in the same on-disk format as
experiments/rule30-subword-extended/rule30_center_8388608.bin, so the object and
every control run through byte-identical analysis code paths.

The two power controls are placed AT their decision boundary, which is the
defect this battery exists to repair. `RESULTS-p1-autocorrelation-period-exclusion.md`
records that the a18 controls (`rule90` at lag 1, `period_1048573`) are
arithmetic constants independent of the data, sitting 475x and 508x past the
`z ~ 5.7` threshold, so their kill clause is dead code. A control that cannot
fail measures nothing. Both controls below are one factor of ~1.2 from their
threshold and fail if the analysis path loses power.

Streams
-------
bm_iid_NN     i.i.d. Bernoulli(1/2); null band for the Berlekamp-Massey profile.
lfsr32        maximal-length degree-32 LFSR keystream; BM saturation control,
              L must plateau at exactly 32.
bm_boundary   purely periodic with period k = N/2 - 5 and a random odd-weight
              first period. A period-k binary sequence has linear complexity
              k - deg(gcd(S(x), x^k + 1)); odd weight forces gcd(S, x+1) = 1, so
              L <= k = N/2 - 5, with equality generically. The gcd correction is
              not always 0 -- measured L = k at n = 2048 and 8192 but k - 2 at
              n = 65536 -- so the registered requirement is comparative, not an
              equality: L(n) must fall at least 3 below the MINIMUM L(n) over the
              i.i.d. null seeds at the same n. The null's own spread in
              L(n) - n/2 is O(1), so a deficit of 5 is the boundary, and this
              control fails if BM loses power at depth.
ac_iid_NN     i.i.d. Bernoulli(1/2); null band for the autocorrelation sweep.
ac_boundary   period p planted then corrupted i.i.d. at rate delta. For
              s_t = base_(t mod p) XOR e_t, s_t XOR s_(t+p) = e_t XOR e_(t+p) is
              1 with probability 2*delta*(1-delta), so A(p) = (1-2*delta)^2 and
              z(p) = (1-2*delta)^2 * sqrt(N-p). delta is solved from a target z
              of 1.2x the Bonferroni threshold rather than guessed.

    uv run python billion_make_controls.py <outdir>
"""

from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np

# Registered before any statistic was read; see PREREGISTRATION-billion-scale-battery.md.
N_BM = 1 << 26              # Berlekamp-Massey depth
N_LFSR32 = 1 << 22          # saturation control depth; L plateaus at 32 within ~64 bits
N_AC = 1_000_000_000        # autocorrelation depth
BM_NULL_SEEDS = 5
AC_NULL_SEEDS = 3
LFSR32_TAPS = (32, 22, 2, 1)        # x^32 + x^22 + x^2 + x + 1, primitive
AC_PLANTED_PERIOD = 499_999_993     # prime, just under N_AC/2, so the overlap is ~N/2
AC_TARGET_Z = 7.8                   # ~1.2x the two-sided Bonferroni threshold at 5e8 lags


def pack(bits: np.ndarray) -> np.ndarray:
    return np.packbits(bits.astype(np.uint8), bitorder="little")


def lfsr_stream(taps: tuple[int, ...], n: int, seed_state: int) -> np.ndarray:
    """Fibonacci LFSR over GF(2); the output bit is the one shifted out."""
    deg = taps[0]
    state = seed_state & ((1 << deg) - 1) or 1
    mask = 0
    for t in taps:
        mask |= 1 << (deg - t)
    out = np.empty(n, dtype=np.uint8)
    for i in range(n):
        out[i] = state & 1
        fb = (state & mask).bit_count() & 1
        state = (state >> 1) | (fb << (deg - 1))
    return out


def periodic_odd_weight(period: int, n: int, rng: np.random.Generator) -> np.ndarray:
    """Period-`period` sequence whose first period has odd weight, tiled to `n`."""
    base = rng.integers(0, 2, period, dtype=np.uint8)
    if int(base.sum()) % 2 == 0:
        base[0] ^= 1
    return np.resize(base, n)


def main() -> None:
    outdir = pathlib.Path(sys.argv[1])
    outdir.mkdir(parents=True, exist_ok=True)
    manifest: dict = {"n_bm": N_BM, "n_ac": N_AC, "bm_null_seeds": BM_NULL_SEEDS,
                      "ac_null_seeds": AC_NULL_SEEDS, "streams": {}}

    def emit(name: str, bits: np.ndarray, note: str) -> None:
        p = outdir / f"{name}.bin"
        pack(bits).tofile(p)
        manifest["streams"][name] = {"bits": int(bits.size), "file": p.name,
                                     "ones": int(bits.sum()), "note": note}
        print(f"{name:14s} {bits.size:>12d} bits  ones={int(bits.sum()):>12d}  {note}", flush=True)

    for s in range(BM_NULL_SEEDS):
        rng = np.random.default_rng(20260923 + s)
        emit(f"bm_iid_{s:02d}", rng.integers(0, 2, N_BM, dtype=np.uint8),
             "i.i.d. Bernoulli(1/2), BM null band")

    emit("lfsr32", lfsr_stream(LFSR32_TAPS, N_LFSR32, 0xACE1BEEF),
         f"degree-32 m-sequence, BM saturation control: L must equal 32 at n = {N_LFSR32}")

    k = N_BM // 2 - 5
    emit("bm_boundary", periodic_odd_weight(k, N_BM, np.random.default_rng(777)),
         f"period {k} = N/2 - 5, odd-weight first period; BM boundary control: "
         f"L(n) must fall >= 3 below the minimum L(n) over the i.i.d. null seeds")

    for s in range(AC_NULL_SEEDS):
        rng = np.random.default_rng(31415926 + s)
        emit(f"ac_iid_{s:02d}", rng.integers(0, 2, N_AC, dtype=np.uint8),
             "i.i.d. Bernoulli(1/2), autocorrelation null band")

    p = AC_PLANTED_PERIOD
    overlap = N_AC - p
    # z(p) = (1-2d)^2 sqrt(overlap); solve for d at the registered target z.
    corr = math.sqrt(AC_TARGET_Z / math.sqrt(overlap))
    delta = (1.0 - corr) / 2.0
    rng = np.random.default_rng(2718281)
    seq = periodic_odd_weight(p, N_AC, rng)
    seq ^= (rng.random(N_AC) < delta).astype(np.uint8)
    manifest["ac_boundary_delta"] = delta
    manifest["ac_boundary_expected_z"] = AC_TARGET_Z
    emit("ac_boundary", seq,
         f"period {p} corrupted at delta={delta:.7f}; expected z(p) = {AC_TARGET_Z}")

    (outdir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print("manifest ->", outdir / "manifest.json")


if __name__ == "__main__":
    main()
