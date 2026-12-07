"""NIST SP 800-22 battery and balance statistics on the first 10^9 bits of the
lone-seed Rule 30 centre column (Wolfram Data Repository deposit, 2019).

usage:
  uv run --offline --no-project --with numpy --with scipy python column_test_battery.py \
      [--data PATH] [--out DIR] [--control-dir DIR] [--workers N] [--force] STAGE...

  STAGE in: selftest provenance validate whole blocks balance autocorr autocorr_replication report all

Every stage writes stage_<name>.json in --out and is skipped on rerun when that
file exists (--force reruns). `report` assembles column_test_battery.json.
Memory is bounded: the column is held as packed bytes (125 MB) and unpacked in
chunks of at most 1.5x10^7 bits; per-block tests work on 10^6-bit blocks.

Test definitions follow NIST SP 800-22 Rev. 1a (April 2010), sections 2.1-2.15,
with the p-value formulas of those sections (erfc / igamc). Deviations from the
reference parameters are stated in the docstring of each test function.
"""

from __future__ import annotations

import argparse
import hashlib
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")      # one thread per worker; the kernels are not BLAS-bound

import json
import math
import pathlib
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.special import erfc, gammaincc
from scipy.stats import norm

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
DEFAULT_DATA = (REPO / "experiments/attack-series/frontier_attack/a20_deep_simulation"
                / "ref/wdr_billion.bin")
EXPECTED_SHA256 = "15858d84f4902cc61d9d99bff1ce32047ba17fea0422dc421df34cfad4229612"
PAYLOAD_OFFSET = 239          # Wolfram .mx header length; payload is MSB-first bytes
PAYLOAD_BITS = 1_000_000_848  # bits in the deposit; statistics use the first 10^9
N_TOTAL = 10**9
BLOCK = 10**6
CHUNK = 15_000_000            # streaming chunk (multiple of 128, 10^4, 15)
ALPHA = 0.01
LOG2 = math.log(2.0)

# ---------------------------------------------------------------------------
# data access
# ---------------------------------------------------------------------------


class Column:
    """Packed-bit view of a bit stream; `bits(lo, hi)` unpacks a slice."""

    def __init__(self, packed: np.ndarray, n: int):
        self.packed = packed
        self.n = n

    @classmethod
    def from_wdr(cls, path: pathlib.Path, n: int = N_TOTAL) -> "Column":
        nbytes = (n + 7) // 8
        raw = np.fromfile(path, dtype=np.uint8, count=nbytes, offset=PAYLOAD_OFFSET)
        return cls(raw, n)

    @classmethod
    def from_bits(cls, bits: np.ndarray) -> "Column":
        return cls(np.packbits(bits.astype(np.uint8), bitorder="big"), bits.size)

    def bits(self, lo: int, hi: int) -> np.ndarray:
        hi = min(hi, self.n)
        b0, b1 = lo // 8, (hi + 7) // 8
        u = np.unpackbits(self.packed[b0:b1], bitorder="big")
        return u[lo - 8 * b0: lo - 8 * b0 + (hi - lo)]

    def chunks(self, size: int = CHUNK, overlap: int = 0):
        """Yield (start, bits) with `overlap` extra leading bits from the previous chunk."""
        lo = 0
        while lo < self.n:
            hi = min(lo + size, self.n)
            yield lo, self.bits(max(0, lo - overlap), hi)
            lo = hi


def popcount_bytes(packed: np.ndarray) -> int:
    table = np.array([bin(i).count("1") for i in range(256)], dtype=np.int64)
    return int(table[packed].sum())


# ---------------------------------------------------------------------------
# p-value helpers
# ---------------------------------------------------------------------------


def igamc(a: float, x: float) -> float:
    return float(gammaincc(a, x))


def chi2_p(chi2: float, df: int) -> float:
    return igamc(df / 2.0, chi2 / 2.0)


def gram_codes(bits: np.ndarray, m: int) -> np.ndarray:
    """Overlapping m-gram codes (MSB = first bit) at positions 0..len-m."""
    n = bits.size - m + 1
    code = np.zeros(n, dtype=np.int32)
    for k in range(m):
        code = (code << 1) | bits[k:k + n].astype(np.int32)
    return code


# ---------------------------------------------------------------------------
# NIST tests; each returns a dict with at least "p"
# ---------------------------------------------------------------------------


def t_monobit(ones: int, n: int) -> dict:
    """SP 800-22 2.1. s_obs = |2*ones - n| / sqrt(n), p = erfc(s_obs/sqrt2)."""
    s = abs(2 * ones - n) / math.sqrt(n)
    return {"ones": int(ones), "s_obs": s, "p": float(erfc(s / math.sqrt(2)))}


def block_frequency_sum(bits: np.ndarray, M: int) -> tuple[float, int]:
    """Returns (sum over blocks of (2*ones_i - M)^2 / M, number of blocks)."""
    N = bits.size // M
    ones = bits[:N * M].reshape(N, M).sum(axis=1, dtype=np.int64)
    d = 2 * ones - M
    return float(np.dot(d, d)) / M, N


def t_block_frequency(chi2: float, N: int) -> dict:
    """SP 800-22 2.2. chi2 = 4M sum (pi_i - 1/2)^2 = sum (2 ones_i - M)^2 / M; p = igamc(N/2, chi2/2)."""
    z = (chi2 - N) / math.sqrt(2.0 * N)
    return {"chi2": chi2, "N": int(N), "p": chi2_p(chi2, N), "z_normal_approx": z}


def runs_count(bits: np.ndarray) -> int:
    """Number of positions k with bit[k] != bit[k+1]."""
    return int(np.count_nonzero(bits[1:] != bits[:-1]))


def t_runs(ones: int, n: int, transitions: int) -> dict:
    """SP 800-22 2.3. V = transitions + 1; p = erfc(|V - 2 n pi (1-pi)| / (2 sqrt(2n) pi (1-pi)))."""
    pi = ones / n
    if abs(pi - 0.5) >= 2 / math.sqrt(n):
        return {"V": transitions + 1, "p": 0.0, "note": "frequency prerequisite failed"}
    V = transitions + 1
    p = erfc(abs(V - 2 * n * pi * (1 - pi)) / (2 * math.sqrt(2 * n) * pi * (1 - pi)))
    return {"V": V, "pi": pi, "p": float(p)}


LONGEST_RUN_M = 10_000
LONGEST_RUN_PI = [0.0882, 0.2092, 0.2483, 0.1933, 0.1208, 0.0675, 0.0727]  # 2.4, M=10^4, K=6


def longest_run_categories(bits: np.ndarray, M: int = LONGEST_RUN_M) -> np.ndarray:
    """Per sub-block of M bits, longest run of ones, binned <=10,11,...,15,>=16."""
    N = bits.size // M
    a = bits[:N * M].reshape(N, M)
    pad = np.zeros((N, M + 2), dtype=np.int8)
    pad[:, 1:-1] = a
    d = np.diff(pad, axis=1)
    rows_s, starts = np.nonzero(d == 1)
    rows_e, ends = np.nonzero(d == -1)
    lengths = ends - starts
    longest = np.zeros(N, dtype=np.int64)
    np.maximum.at(longest, rows_s, lengths)
    cat = np.clip(longest - 10, 0, 6)
    return np.bincount(cat, minlength=7).astype(np.int64)


def t_longest_run(counts: np.ndarray) -> dict:
    """SP 800-22 2.4 with M = 10^4 (K = 6); chi2 over the seven categories, p = igamc(3, chi2/2)."""
    N = int(counts.sum())
    exp = N * np.asarray(LONGEST_RUN_PI)
    chi2 = float(((counts - exp) ** 2 / exp).sum())
    return {"N": N, "counts": counts.tolist(), "chi2": chi2, "p": chi2_p(chi2, 6)}


RANK_PI = [0.2888, 0.5776, 0.1336]   # P(rank 32), P(31), P(<=30), SP 800-22 2.5


def gf2_rank_32(mats: np.ndarray) -> np.ndarray:
    """GF(2) rank of many 32x32 matrices given as (N, 32) uint32 row bitmasks."""
    rows = mats.copy()
    N = rows.shape[0]
    rank = np.zeros(N, dtype=np.int64)
    for col in range(32):
        bit = np.uint32(1) << np.uint32(31 - col)
        has = (rows & bit) != 0                       # (N,32)
        # pivot: first row index >= rank with the bit set
        idx = np.arange(32)[None, :]
        cand = np.where(has & (idx >= rank[:, None]), idx, 32)
        piv = cand.min(axis=1)
        ok = piv < 32
        r = np.nonzero(ok)[0]
        if r.size == 0:
            continue
        pr = piv[r]
        rk = rank[r]
        # swap pivot row into position rank
        a = rows[r, rk].copy()
        b = rows[r, pr].copy()
        rows[r, rk] = b
        rows[r, pr] = a
        # eliminate the bit from every other row
        pivrow = rows[r, rk]                           # (len r,)
        hasbit = (rows[r] & bit) != 0
        hasbit[np.arange(r.size), rk] = False
        rows[r] ^= np.where(hasbit, pivrow[:, None], np.uint32(0))
        rank[r] += 1
    return rank


def rank_categories(bits: np.ndarray) -> np.ndarray:
    N = bits.size // 1024
    a = bits[:N * 1024].reshape(N * 32, 32)
    weights = (np.uint32(1) << np.arange(31, -1, -1, dtype=np.uint32))
    rows = (a.astype(np.uint32) * weights).sum(axis=1, dtype=np.uint32).reshape(N, 32)
    rk = gf2_rank_32(rows)
    return np.array([(rk == 32).sum(), (rk == 31).sum(), (rk <= 30).sum()], dtype=np.int64)


def t_rank(counts: np.ndarray) -> dict:
    """SP 800-22 2.5 (32x32, matrices from consecutive 1024-bit segments); p = igamc(1, chi2/2)."""
    N = int(counts.sum())
    exp = N * np.asarray(RANK_PI)
    chi2 = float(((counts - exp) ** 2 / exp).sum())
    return {"N": N, "counts": counts.tolist(), "chi2": chi2, "p": chi2_p(chi2, 2)}


def t_dft(bits: np.ndarray) -> dict:
    """SP 800-22 2.6 (Rev. 1a): X = 2b-1, T = sqrt(n ln(1/0.05)), N0 = 0.95 n/2,
    N1 = #{|S_j| < T, j < n/2}, d = (N1-N0)/sqrt(n (0.95)(0.05)/4), p = erfc(|d|/sqrt2)."""
    n = bits.size
    x = bits.astype(np.float64) * 2.0 - 1.0
    mod = np.abs(np.fft.rfft(x))[: n // 2]
    T = math.sqrt(n * math.log(1 / 0.05))
    N0 = 0.95 * n / 2
    N1 = int((mod < T).sum())
    d = (N1 - N0) / math.sqrt(n * 0.95 * 0.05 / 4)
    return {"N1": N1, "N0": N0, "d": d, "p": float(erfc(abs(d) / math.sqrt(2)))}


# aperiodic length-9 templates (no non-trivial self-overlap), from the NIST template9 list
NONOVERLAP_TEMPLATES = ["000000001", "000000011", "000000111", "000001111",
                        "000010011", "000110111", "001010111", "011111111"]
NONOVERLAP_M = 9
NONOVERLAP_NBLOCKS = 8


def nonoverlap_counts(bits: np.ndarray) -> np.ndarray:
    """Occurrence counts W_j of each template in N=8 sub-blocks of M = n/8 bits.
    For an aperiodic template matches cannot overlap, so the count of raw matches
    is exactly the non-overlapping count of SP 800-22 2.7."""
    n = bits.size
    M = n // NONOVERLAP_NBLOCKS
    out = np.zeros((len(NONOVERLAP_TEMPLATES), NONOVERLAP_NBLOCKS), dtype=np.int64)
    sub = bits[:M * NONOVERLAP_NBLOCKS].reshape(NONOVERLAP_NBLOCKS, M)
    for j in range(NONOVERLAP_NBLOCKS):
        codes = gram_codes(sub[j], NONOVERLAP_M)
        for i, t in enumerate(NONOVERLAP_TEMPLATES):
            out[i, j] = int(np.count_nonzero(codes == int(t, 2)))
    return out


def t_nonoverlap(W: np.ndarray, M: int) -> dict:
    """SP 800-22 2.7: mu = (M-m+1)/2^m, sigma^2 = M(2^-m - (2m-1) 2^-2m),
    chi2 = sum_j (W_j - mu)^2/sigma^2 over N blocks, p = igamc(N/2, chi2/2)."""
    m = NONOVERLAP_M
    mu = (M - m + 1) / 2 ** m
    var = M * (2.0 ** -m - (2 * m - 1) * 2.0 ** (-2 * m))
    chi2 = float(((W - mu) ** 2).sum() / var)
    N = W.size
    return {"N": int(N), "chi2": chi2, "p": chi2_p(chi2, N)}


OVERLAP_M, OVERLAP_BLOCK, OVERLAP_K = 9, 1032, 5
OVERLAP_PI = [0.364091, 0.185659, 0.139381, 0.100571, 0.070432, 0.139865]  # Rev. 1a, Hamano-Kaneko


def overlap_counts(bits: np.ndarray) -> np.ndarray:
    """Per 1032-bit sub-block, number of (overlapping) occurrences of 1^9, binned 0..4, >=5."""
    N = bits.size // OVERLAP_BLOCK
    sub = bits[:N * OVERLAP_BLOCK].reshape(N, OVERLAP_BLOCK)
    # overlapping 9-gram codes within rows
    n = OVERLAP_BLOCK - OVERLAP_M + 1
    code = np.zeros((N, n), dtype=np.int16)
    for k in range(OVERLAP_M):
        code = (code << 1) | sub[:, k:k + n].astype(np.int16)
    hits = (code == (1 << OVERLAP_M) - 1).sum(axis=1)
    cat = np.clip(hits, 0, OVERLAP_K)
    return np.bincount(cat, minlength=OVERLAP_K + 1).astype(np.int64)


def t_overlap(counts: np.ndarray) -> dict:
    """SP 800-22 2.8, m = 9, M = 1032, K = 5; p = igamc(5/2, chi2/2)."""
    N = int(counts.sum())
    exp = N * np.asarray(OVERLAP_PI)
    chi2 = float(((counts - exp) ** 2 / exp).sum())
    return {"N": N, "counts": counts.tolist(), "chi2": chi2, "p": chi2_p(chi2, OVERLAP_K)}


MAURER_TABLE = {  # L: (Q, expectedValue, variance), SP 800-22 2.9 table
    6: (640, 5.2177052, 2.954), 7: (1280, 6.1962507, 3.125), 8: (2560, 7.1836656, 3.238),
    9: (5120, 8.1764248, 3.311), 10: (10240, 9.1723243, 3.356), 11: (20480, 10.170032, 3.384),
    12: (40960, 11.168765, 3.401), 13: (81920, 12.168070, 3.410), 14: (163840, 13.167693, 3.416),
    15: (327680, 14.167488, 3.419), 16: (655360, 15.167379, 3.421)}


def maurer_from_codes(codes: np.ndarray, L: int) -> dict:
    """SP 800-22 2.9 on non-overlapping L-bit block codes (1-indexed positions).
    Table initialised with the first Q blocks (unseen symbols keep T = 0, as in the
    reference implementation); fn = (1/K) sum_{i=Q+1}^{Q+K} log2(i - T[code_i])."""
    Q, ev, var = MAURER_TABLE[L]
    K = codes.size - Q
    order = np.argsort(codes, kind="stable")
    sc = codes[order]
    pos = order + 1
    prev = np.zeros(codes.size, dtype=np.int64)
    same = np.empty(codes.size, dtype=bool)
    same[0] = False
    same[1:] = sc[1:] == sc[:-1]
    prev[1:] = np.where(same[1:], pos[:-1], 0)
    use = pos > Q
    gaps = (pos - prev)[use].astype(np.float64)
    fn = float(np.log2(gaps).sum() / K)
    c = 0.7 - 0.8 / L + (4 + 32 / L) * K ** (-3 / L) / 15
    sigma = c * math.sqrt(var / K)
    p = float(erfc(abs((fn - ev) / sigma) / math.sqrt(2)))
    return {"L": L, "Q": Q, "K": int(K), "fn": fn, "expected": ev, "sigma": sigma, "p": p}


def nonoverlap_block_codes(bits: np.ndarray, L: int) -> np.ndarray:
    nb = bits.size // L
    a = bits[:nb * L].reshape(nb, L).astype(np.int32)
    w = (1 << np.arange(L - 1, -1, -1)).astype(np.int32)
    return a @ w


def t_maurer(bits: np.ndarray, L: int) -> dict:
    return maurer_from_codes(nonoverlap_block_codes(bits, L), L)


LC_PI = [0.010417, 0.03125, 0.125, 0.5, 0.25, 0.0625, 0.020833]  # SP 800-22 2.10


def berlekamp_massey_batch(S: np.ndarray) -> np.ndarray:
    """Linear complexity of each row of S (R, M) uint8 by Berlekamp-Massey, vectorised
    across rows. C holds the connection polynomial, Bx = x^m B(x) kept pre-shifted."""
    R, M = S.shape
    C = np.zeros((R, M + 1), dtype=np.int16)
    C[:, 0] = 1
    Bx = np.zeros((R, M + 1), dtype=np.int16)
    Bx[:, 1] = 1                                  # B = 1, m = 1
    L = np.zeros(R, dtype=np.int64)
    Srev = S[:, ::-1].astype(np.int16)
    for n in range(M):
        # d_n = s_n + sum_{i=1..L} c_i s_{n-i}  (mod 2); c_i = 0 for i > L
        win = Srev[:, M - 1 - n:M]                # s_n, s_{n-1}, ..., s_0
        d = np.einsum("ij,ij->i", C[:, :n + 1], win) & 1
        upd = d == 1
        if upd.any():
            grow = upd & (2 * L <= n)
            T = C[grow].copy()
            C[upd] ^= Bx[upd]
            L[grow] = n + 1 - L[grow]
            Bx[grow] = T
        # m += 1  <=>  Bx *= x
        Bx[:, 1:] = Bx[:, :-1]
        Bx[:, 0] = 0
    return L


def lc_categories(bits: np.ndarray, M: int) -> np.ndarray:
    N = bits.size // M
    L = berlekamp_massey_batch(bits[:N * M].reshape(N, M))
    mu = M / 2 + (9 + (-1) ** (M + 1)) / 36 - (M / 3 + 2 / 9) * 2.0 ** (-M)
    T = (-1) ** M * (L - mu) + 2 / 9
    edges = np.array([-2.5, -1.5, -0.5, 0.5, 1.5, 2.5])
    cat = np.searchsorted(edges, T, side="left")    # 0: T<=-2.5, ..., 6: T>2.5
    return np.bincount(cat, minlength=7).astype(np.int64)


def t_linear_complexity(counts: np.ndarray, M: int) -> dict:
    """SP 800-22 2.10 with block size M, K = 6 categories of T_i; p = igamc(3, chi2/2)."""
    N = int(counts.sum())
    exp = N * np.asarray(LC_PI)
    chi2 = float(((counts - exp) ** 2 / exp).sum())
    return {"M": M, "N": N, "counts": counts.tolist(), "chi2": chi2, "p": chi2_p(chi2, 6)}


SERIAL_MMAX = 8
APEN_MMAX = 10
GRAM_MAX = APEN_MMAX + 1      # 11-gram counts fold down to every shorter m


def gram_counts_cyclic(col: Column, mmax: int = GRAM_MAX) -> np.ndarray:
    """Counts of every mmax-gram of the cyclically extended sequence (n in total)."""
    counts = np.zeros(1 << mmax, dtype=np.int64)
    head = col.bits(0, mmax - 1)
    carry = None
    for lo, bits in col.chunks(CHUNK):
        seg = bits if carry is None else np.concatenate([carry, bits])
        if lo + bits.size >= col.n:
            seg = np.concatenate([seg, head])
        counts += np.bincount(gram_codes(seg, mmax), minlength=1 << mmax)
        carry = bits[-(mmax - 1):]
    assert counts.sum() == col.n
    return counts


def fold_counts(counts: np.ndarray, m: int) -> np.ndarray:
    """m-gram counts from mmax-gram counts (prefix folding)."""
    mmax = int(math.log2(counts.size))
    return counts.reshape(1 << m, 1 << (mmax - m)).sum(axis=1)


def t_serial(counts11: np.ndarray, n: int, m: int) -> dict:
    """SP 800-22 2.11. psi_m = (2^m/n) sum nu^2 - n computed in exact rationals;
    del1 = psi_m - psi_{m-1}, del2 = psi_m - 2 psi_{m-1} + psi_{m-2};
    p1 = igamc(2^(m-2), del1/2), p2 = igamc(2^(m-3), del2/2)."""
    from fractions import Fraction

    def psi(k: int) -> Fraction:
        if k == 0:
            return Fraction(0)
        c = fold_counts(counts11, k).astype(object)
        s = sum(int(v) * int(v) for v in c)
        return Fraction((1 << k) * s, n) - n

    d1 = psi(m) - psi(m - 1)
    d2 = psi(m) - 2 * psi(m - 1) + psi(m - 2)
    return {"m": m, "del1": float(d1), "del2": float(d2),
            "p": igamc(2 ** (m - 2), float(d1) / 2), "p2": igamc(2 ** (m - 3), float(d2) / 2)}


def t_apen(counts11: np.ndarray, n: int, m: int) -> dict:
    """SP 800-22 2.12. phi_m = sum C_i ln C_i over cyclic m-gram frequencies,
    ApEn = phi_m - phi_{m+1}, chi2 = 2n (ln 2 - ApEn), p = igamc(2^(m-1), chi2/2)."""
    def phi(k: int) -> float:
        c = fold_counts(counts11, k).astype(np.float64)
        c = c[c > 0] / n
        return float((c * np.log(c)).sum())

    apen = phi(m) - phi(m + 1)
    chi2 = 2 * n * (LOG2 - apen)
    return {"m": m, "apen": apen, "chi2": chi2, "p": igamc(2 ** (m - 1), chi2 / 2)}


def cusum_p(z: float, n: int) -> float:
    """SP 800-22 2.13 p-value for max partial-sum magnitude z."""
    sq = math.sqrt(n)
    k1 = np.arange(int(math.floor((-n / z + 1) / 4)), int(math.floor((n / z - 1) / 4)) + 1)
    s1 = (norm.cdf((4 * k1 + 1) * z / sq) - norm.cdf((4 * k1 - 1) * z / sq)).sum()
    k2 = np.arange(int(math.floor((-n / z - 3) / 4)), int(math.floor((n / z - 1) / 4)) + 1)
    s2 = (norm.cdf((4 * k2 + 3) * z / sq) - norm.cdf((4 * k2 + 1) * z / sq)).sum()
    return float(min(max(1 - s1 + s2, 0.0), 1.0))


class WalkStats:
    """Streaming statistics of the +-1 walk S_k = sum_{i<=k} (2 b_i - 1):
    cumulative sums (both modes), random excursions, random excursions variant,
    running-density deviation."""

    def __init__(self, n: int):
        self.n = n
        self.offset = 0
        self.pos = 0
        self.max_s = 0
        self.min_s = 0
        self.cycle = 0                     # number of zeros seen so far (cycle index)
        self._keys = []
        self.total_visits = np.zeros(19, dtype=np.int64)       # states -9..9
        self.max_ratio = 0.0
        self.max_ratio_at = 0
        self.max_abs_dev = 0
        self.max_abs_dev_at = 0

    def feed(self, bits: np.ndarray) -> np.ndarray:
        x = bits.astype(np.int64) * 2 - 1
        S = np.cumsum(x) + self.offset
        k = np.arange(self.pos + 1, self.pos + bits.size + 1, dtype=np.float64)
        ratio = np.abs(S) / (2.0 * np.sqrt(k))
        j = int(np.argmax(ratio))
        if ratio[j] > self.max_ratio:
            self.max_ratio = float(ratio[j])
            self.max_ratio_at = self.pos + j + 1
        ja = int(np.argmax(np.abs(S)))
        if abs(int(S[ja])) > self.max_abs_dev:
            self.max_abs_dev = abs(int(S[ja]))
            self.max_abs_dev_at = self.pos + ja + 1
        self.max_s = max(self.max_s, int(S.max()))
        self.min_s = min(self.min_s, int(S.min()))
        # cycles: a zero of S closes the current cycle
        zero = S == 0
        cyc = self.cycle + np.cumsum(zero) - zero       # cycle index of each position
        small = (np.abs(S) >= 1) & (np.abs(S) <= 4)
        keys = cyc[small] * 8 + (S[small] + 4) - (S[small] > 0)   # state -4..-1 -> 0..3, 1..4 -> 4..7
        self._keys.append(np.bincount(keys, minlength=8 * (int(cyc[-1]) + 1)))
        big = (np.abs(S) >= 1) & (np.abs(S) <= 9)
        self.total_visits += np.bincount(S[big] + 9, minlength=19)
        self.cycle = int(self.cycle + zero.sum())
        self.offset = int(S[-1])
        self.pos += bits.size
        return S

    def finish(self) -> dict:
        n = self.pos
        total = self.offset
        # cusum forward: max |S_k|, k = 1..n ; backward: max |S_n - S_k|, k = 0..n-1
        z_f = max(self.max_s, -self.min_s)
        z_b = max(total - self.min_s, self.max_s - total)
        # random excursions: cycles closed by the final (appended) zero
        J = self.cycle + (1 if total != 0 else 0)
        width = 8 * (J + 1)
        vc = np.zeros(width, dtype=np.int64)
        for b in self._keys:
            vc[:b.size] += b
        vc = vc[:8 * J].reshape(J, 8)                  # per cycle, per state
        states = [-4, -3, -2, -1, 1, 2, 3, 4]
        re = {}
        for si, x in enumerate(states):
            k = np.clip(vc[:, si], 0, 5)
            obs = np.bincount(k, minlength=6)
            pi = re_pi(abs(x))
            exp = J * pi
            chi2 = float(((obs - exp) ** 2 / exp).sum())
            re[str(x)] = {"counts": obs.tolist(), "chi2": chi2, "p": chi2_p(chi2, 5)}
        rev = {}
        for x in range(-9, 10):
            if x == 0:
                continue
            xi = int(self.total_visits[x + 9])
            p = float(erfc(abs(xi - J) / math.sqrt(2 * J * (4 * abs(x) - 2))))
            rev[str(x)] = {"xi": xi, "p": p}
        return {
            "n": n, "final_sum": total, "max_s": self.max_s, "min_s": self.min_s,
            "cusum_forward": {"z": z_f, "p": cusum_p(z_f, n)},
            "cusum_backward": {"z": z_b, "p": cusum_p(z_b, n)},
            "random_excursions": {"J": J, "applicable": J >= 500, "states": re},
            "random_excursions_variant": {"J": J, "applicable": J >= 500, "states": rev},
            "density": {
                "max_ratio_abs_dev_over_sqrt_n": self.max_ratio,
                "argmax_n": self.max_ratio_at,
                "max_abs_dev": self.max_abs_dev / 2.0,
                "argmax_abs_dev_n": self.max_abs_dev_at,
            },
        }


def re_pi(x: int) -> np.ndarray:
    """SP 800-22 2.14 pi_k(x): probability of exactly k visits to x in one cycle (k=5: >=5)."""
    pi = [1 - 1 / (2 * x)]
    for k in range(1, 5):
        pi.append((1 / (4 * x * x)) * (1 - 1 / (2 * x)) ** (k - 1))
    pi.append((1 / (2 * x)) * (1 - 1 / (2 * x)) ** 4)
    return np.asarray(pi)


# ---------------------------------------------------------------------------
# per-block battery (10^6 bits)
# ---------------------------------------------------------------------------

def block_battery(bits: np.ndarray, lc: bool = True) -> dict:
    """All per-block p-values plus the category counts needed for aggregation."""
    n = bits.size
    ones = int(bits.sum())
    p = {}
    agg = {}
    p["monobit"] = t_monobit(ones, n)["p"]
    for M in (128, 10_000):
        chi2, N = block_frequency_sum(bits, M)
        p[f"block_frequency_M{M}"] = t_block_frequency(chi2, N)["p"]
    p["runs"] = t_runs(ones, n, runs_count(bits))["p"]
    lr = longest_run_categories(bits)
    agg["longest_run"] = lr.tolist()
    p["longest_run_M10000"] = t_longest_run(lr)["p"]
    rk = rank_categories(bits)
    agg["rank"] = rk.tolist()
    p["binary_matrix_rank"] = t_rank(rk)["p"]
    p["dft_spectral"] = t_dft(bits)["p"]
    W = nonoverlap_counts(bits)
    agg["nonoverlap"] = W.tolist()
    M = n // NONOVERLAP_NBLOCKS
    for i, t in enumerate(NONOVERLAP_TEMPLATES):
        p[f"nonoverlapping_template_{t}"] = t_nonoverlap(W[i], M)["p"]
    oc = overlap_counts(bits)
    agg["overlap"] = oc.tolist()
    p["overlapping_template_1x9"] = t_overlap(oc)["p"]
    p["maurer_universal_L7"] = t_maurer(bits, 7)["p"]
    if lc:
        for M in (500, 5000):
            c = lc_categories(bits, M)
            agg[f"lc_M{M}"] = c.tolist()
            p[f"linear_complexity_M{M}"] = t_linear_complexity(c, M)["p"]
    col = Column.from_bits(bits)
    c11 = gram_counts_cyclic(col)
    for m in range(2, SERIAL_MMAX + 1):
        r = t_serial(c11, n, m)
        p[f"serial_m{m}_p1"] = r["p"]
        p[f"serial_m{m}_p2"] = r["p2"]
    for m in range(2, APEN_MMAX + 1):
        p[f"approximate_entropy_m{m}"] = t_apen(c11, n, m)["p"]
    ws = WalkStats(n)
    ws.feed(bits)
    w = ws.finish()
    p["cusum_forward"] = w["cusum_forward"]["p"]
    p["cusum_backward"] = w["cusum_backward"]["p"]
    appl = w["random_excursions"]["applicable"]
    for x, r in w["random_excursions"]["states"].items():
        p[f"random_excursions_x{x}"] = r["p"] if appl else None
    for x, r in w["random_excursions_variant"]["states"].items():
        p[f"random_excursions_variant_x{x}"] = r["p"] if appl else None
    agg["J"] = w["random_excursions"]["J"]
    return {"p": p, "agg": agg, "ones": ones}


_COL: Column | None = None


def _init_worker(packed_path: str, n: int, offset: int):
    global _COL
    raw = np.fromfile(packed_path, dtype=np.uint8, count=(n + 7) // 8, offset=offset)
    _COL = Column(raw, n)


def _block_job(args):
    b, lc = args
    t0 = time.time()
    r = block_battery(_COL.bits(b * BLOCK, (b + 1) * BLOCK), lc=lc)
    r["block"] = b
    r["seconds"] = time.time() - t0
    return r


def run_blocks(packed_path: str, n: int, offset: int, K: int, workers: int,
               lc: bool, progress_path: pathlib.Path | None = None,
               label: str = "") -> list[dict]:
    """Per-block battery over K blocks, resumable through progress_path (JSONL)."""
    done = {}
    if progress_path and progress_path.exists():
        for line in progress_path.open():
            try:
                r = json.loads(line)
            except json.JSONDecodeError:   # partial final line from an interrupted run
                continue
            done[r["block"]] = r
    todo = [(b, lc) for b in range(K) if b not in done]
    t0 = time.time()
    if todo:
        with ProcessPoolExecutor(max_workers=workers, initializer=_init_worker,
                                 initargs=(packed_path, n, offset)) as ex, \
                (progress_path.open("a") if progress_path else open(os.devnull, "w")) as fh:
            for i, r in enumerate(ex.map(_block_job, todo, chunksize=1)):
                done[r["block"]] = r
                fh.write(json.dumps(r) + "\n")
                fh.flush()
                if (i + 1) % 50 == 0 or i + 1 == len(todo):
                    print(f"[{label}] {len(done)}/{K} blocks, {time.time() - t0:.0f}s", flush=True)
    return [done[b] for b in range(K)]


def meta_scores(results: list[dict]) -> dict:
    """NIST 4.2: proportion of blocks with p >= 0.01 against 0.99 +- 3 sqrt(0.0099/K),
    and uniformity chi-square on ten bins, P_T = igamc(9/2, chi2/2) >= 1e-4."""
    names = list(results[0]["p"].keys())
    out = {}
    for name in names:
        vals = [r["p"][name] for r in results]
        p = np.asarray([v for v in vals if v is not None], dtype=np.float64)
        K = p.size
        if K == 0:
            out[name] = {"K": 0}
            continue
        prop = float((p >= ALPHA).mean())
        half = 3 * math.sqrt(ALPHA * (1 - ALPHA) / K)
        lo, hi = 1 - ALPHA - half, 1 - ALPHA + half
        hist = np.histogram(np.clip(p, 0, 1 - 1e-12), bins=10, range=(0, 1))[0]
        chi2 = float(((hist - K / 10) ** 2 / (K / 10)).sum())
        P_T = chi2_p(chi2, 9)
        out[name] = {"K": int(K), "n_not_applicable": len(vals) - K,
                     "proportion": prop, "interval": [lo, hi],
                     "proportion_ok": lo <= prop <= hi,
                     "histogram": hist.tolist(), "uniformity_chi2": chi2,
                     "P_T": P_T, "P_T_ok": P_T >= 1e-4,
                     "min_p": float(p.min()), "n_p_below_1e-3": int((p < 1e-3).sum())}
    return out


def aggregate_blocks(results: list[dict], n_per_block: int) -> dict:
    """Whole-sequence statistics assembled from per-block category counts."""
    def tot(key):
        return np.sum([np.asarray(r["agg"][key]) for r in results], axis=0)
    out = {}
    out["longest_run_M10000"] = t_longest_run(tot("longest_run"))
    out["binary_matrix_rank"] = t_rank(tot("rank"))
    out["overlapping_template_1x9"] = t_overlap(tot("overlap"))
    W = np.concatenate([np.asarray(r["agg"]["nonoverlap"]) for r in results], axis=1)
    M = n_per_block // NONOVERLAP_NBLOCKS
    for i, t in enumerate(NONOVERLAP_TEMPLATES):
        out[f"nonoverlapping_template_{t}"] = t_nonoverlap(W[i], M)
    if "lc_M500" in results[0]["agg"]:
        for M in (500, 5000):
            out[f"linear_complexity_M{M}"] = t_linear_complexity(tot(f"lc_M{M}"), M)
    return out


# ---------------------------------------------------------------------------
# whole-sequence streaming pass
# ---------------------------------------------------------------------------


def whole_sequence(col: Column, label: str = "") -> dict:
    n = col.n
    t0 = time.time()
    ones = 0
    bf = {128: [0.0, 0], 10_000: [0.0, 0]}
    transitions = 0
    last = None
    lr = np.zeros(7, dtype=np.int64)
    ws = WalkStats(n)
    checkpoints = sorted(set([2 ** k for k in range(30)] + [10 ** k for k in range(6, 10)]))
    ones_at = {}
    pos = 0
    pow2_blocks = {k: [] for k in range(10, 21)}   # per-block ones at 2^k, from 2^20 blocks
    for lo, bits in col.chunks(CHUNK):
        S = ws.feed(bits)
        c = int(bits.sum())
        for cp in checkpoints:
            if pos < cp <= pos + bits.size:
                ones_at[cp] = ones + int(bits[:cp - pos].sum())
        ones += c
        for M in bf:
            s, N = block_frequency_sum(bits, M)
            bf[M][0] += s
            bf[M][1] += N
        transitions += runs_count(bits) + (1 if last is not None and last != bits[0] else 0)
        last = int(bits[-1])
        lr += longest_run_categories(bits)
        pos += bits.size
        print(f"[{label}] whole pass {pos / n:.0%}, {time.time() - t0:.0f}s", flush=True)
    w = ws.finish()
    out = {"n": n, "seconds_pass1": time.time() - t0}
    out["ones_at"] = {str(k): v for k, v in sorted(ones_at.items())}
    out["monobit"] = t_monobit(ones, n)
    for M in bf:
        out[f"block_frequency_M{M}"] = t_block_frequency(bf[M][0], bf[M][1])
    out["runs"] = t_runs(ones, n, transitions)
    out["longest_run_M10000"] = t_longest_run(lr)
    out["cusum_forward"] = w["cusum_forward"]
    out["cusum_backward"] = w["cusum_backward"]
    out["random_excursions"] = w["random_excursions"]
    out["random_excursions_variant"] = w["random_excursions_variant"]
    out["density"] = w["density"]
    # m-gram based tests
    t1 = time.time()
    c11 = gram_counts_cyclic(col)
    out["gram_counts_11"] = c11.tolist()
    out["serial"] = {str(m): t_serial(c11, n, m) for m in range(2, SERIAL_MMAX + 1)}
    out["approximate_entropy"] = {str(m): t_apen(c11, n, m) for m in range(2, APEN_MMAX + 1)}
    out["seconds_grams"] = time.time() - t1
    print(f"[{label}] grams done, {time.time() - t1:.0f}s", flush=True)
    # Maurer L = 15 (n >= 496,435,200)
    t1 = time.time()
    if n >= 496_435_200:
        codes = np.concatenate([nonoverlap_block_codes(bits, 15) for _, bits in col.chunks(CHUNK)])
        out["maurer_universal_L15"] = maurer_from_codes(codes, 15)
        del codes
    out["seconds_maurer"] = time.time() - t1
    print(f"[{label}] whole-sequence pass done, {time.time() - t0:.0f}s", flush=True)
    return out


def block_density_chi2(col: Column) -> dict:
    """Block-density chi-square at block sizes 2^10..2^20 over floor(n/2^20) 2^20-blocks."""
    out = {}
    big = 1 << 20
    nb = col.n // big
    sums = {k: [] for k in range(10, 21)}
    for lo in range(0, nb * big, big * 8):
        hi = min(lo + big * 8, nb * big)
        bits = col.bits(lo, hi)
        for k in range(10, 21):
            M = 1 << k
            o = bits.reshape(-1, M).sum(axis=1, dtype=np.int64)
            sums[k].append(o)
    for k in range(10, 21):
        o = np.concatenate(sums[k])
        M = 1 << k
        d = 2 * o - M
        chi2 = float(np.dot(d, d)) / M
        N = o.size
        out[str(M)] = {"N": int(N), "chi2": chi2, "df": int(N - 1),
                       "p": chi2_p(chi2, N - 1), "z_normal_approx": (chi2 - N) / math.sqrt(2 * N),
                       "min_ones": int(o.min()), "max_ones": int(o.max())}
    return out


def autocorrelation_fft(col: Column, n: int, H: int) -> dict:
    """C(h) = sum_{t<n-h} x_t x_{t+h}, x = 1-2b, for h = 1..H, by overlap-add FFT over
    2^20-bit segments; values rounded to the exact integer and parity-checked
    (C(h) = n-h mod 2)."""
    L = 1 << 20
    assert n % L == 0
    acc = np.zeros(H + 1, dtype=np.float64)
    size = 1 << 21
    for s in range(0, n, L):
        x = 1.0 - 2.0 * col.bits(s, s + L).astype(np.float64)
        y = 1.0 - 2.0 * col.bits(s, min(s + L + H, n)).astype(np.float64)
        X = np.fft.rfft(x, size)
        Y = np.fft.rfft(y, size)
        r = np.fft.irfft(np.conj(X) * Y, size)[:H + 1]      # r[h] = sum_t x_t y_{t+h}
        acc += r
    C = np.rint(acc).astype(np.int64)
    h = np.arange(H + 1)
    parity_ok = bool(np.all((C[1:] - (n - h[1:])) % 2 == 0))
    z = C[1:] / np.sqrt(n - h[1:])
    j = int(np.argmax(np.abs(z)))
    rounding = float(np.abs(acc - C).max())
    # direct check at a few lags
    direct = {}
    b = col.bits(0, n)
    for hh in (1, 2, 3, 7, 100, 1000, 9999, 10000):
        direct[str(hh)] = (n - hh) - 2 * int(np.count_nonzero(b[:n - hh] != b[hh:]))
    del b
    return {"n": n, "lags": H, "C0": int(C[0]), "parity_ok": parity_ok,
            "max_rounding_residual": rounding,
            "max_abs_z": float(abs(z[j])), "argmax_lag": j + 1, "z_at_argmax": float(z[j]),
            "frac_abs_z_gt_1_96": float((np.abs(z) > 1.96).mean()),
            "frac_abs_z_gt_2_58": float((np.abs(z) > 2.58).mean()),
            "n_abs_z_gt_4": int((np.abs(z) > 4).sum()),
            "expected_null_max_gumbel": math.sqrt(2 * math.log(2 * H)),
            "bonferroni_two_sided_0_05": float(norm.isf(0.05 / (2 * H))),
            "direct_check": {k: {"fft": int(C[int(k)]), "direct": v, "agree": int(C[int(k)]) == v}
                             for k, v in direct.items()},
            "top_10": [{"lag": int(i + 1), "z": float(z[i])}
                       for i in np.argsort(-np.abs(z))[:10]],
            "z_lags_1_to_20": z[:20].tolist()}


# ---------------------------------------------------------------------------
# stages
# ---------------------------------------------------------------------------


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 24), b""):
            h.update(chunk)
    return h.hexdigest()


def local_column(T: int) -> np.ndarray:
    """First T bits of the centre column from the lone seed, s_{t+1}(j) = s_t(j-1) XOR (s_t(j) OR s_t(j+1))."""
    w = 2 * T + 3
    s = np.zeros(w, np.uint8)
    s[T + 1] = 1
    col = np.zeros(T, np.uint8)
    for t in range(T):
        col[t] = s[T + 1]
        s = np.roll(s, 1) ^ (s | np.roll(s, -1))
    return col


def _bm_scalar(s: np.ndarray) -> int:
    n = len(s)
    c = [0] * n; b = [0] * n; c[0] = b[0] = 1
    L, m = 0, -1
    for i in range(n):
        d = s[i]
        for j in range(1, L + 1):
            d ^= c[j] & s[i - j]
        if d:
            t = c[:]
            for j in range(i - m, n):
                c[j] ^= b[j - (i - m)]
            if 2 * L <= i:
                L, m, b = i + 1 - L, i, t
    return L


def _rank_scalar(rows: list[int]) -> int:
    rows = list(rows); r = 0
    for col in range(31, -1, -1):
        piv = next((i for i in range(r, 32) if rows[i] >> col & 1), None)
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        for i in range(32):
            if i != r and rows[i] >> col & 1:
                rows[i] ^= rows[r]
        r += 1
    return r


def is_aperiodic(t: str) -> bool:
    return all(t[:k] != t[-k:] for k in range(1, len(t)))


def stage_selftest(a) -> dict:
    """Vectorised kernels against scalar references on random inputs."""
    rng = np.random.default_rng(7)
    out = {}
    S = rng.integers(0, 2, (60, 300), dtype=np.uint8)
    S[0, :] = 0; S[1, 5:] = S[1, :-5]              # degenerate rows
    out["bm_batch_vs_scalar"] = bool(np.array_equal(
        berlekamp_massey_batch(S), [_bm_scalar(list(map(int, r))) for r in S]))
    bits = rng.integers(0, 2, 1024 * 300, dtype=np.uint8)
    mats = bits.reshape(300, 32, 32)
    for i in range(50):                             # plant rank-deficient matrices
        mats[i, rng.integers(32)] = mats[i, rng.integers(32)]
    w = (np.uint32(1) << np.arange(31, -1, -1, dtype=np.uint32))
    rows = (mats.astype(np.uint32) * w).sum(axis=2, dtype=np.uint32)
    out["rank_batch_vs_scalar"] = bool(np.array_equal(
        gf2_rank_32(rows), [_rank_scalar(list(map(int, r))) for r in rows]))
    seq = rng.integers(0, 2, 20000, dtype=np.uint8)
    text = "".join(map(str, seq))
    W = nonoverlap_counts(seq)
    M = seq.size // NONOVERLAP_NBLOCKS
    ok = True
    for i, t in enumerate(NONOVERLAP_TEMPLATES):
        for j in range(NONOVERLAP_NBLOCKS):
            sub = text[j * M:(j + 1) * M]
            cnt = 0; pos = 0
            while (k := sub.find(t, pos)) >= 0:
                cnt += 1; pos = k + len(t)
            ok &= cnt == W[i, j]
    out["nonoverlap_vs_scan"] = bool(ok)
    out["templates_aperiodic"] = all(is_aperiodic(t) for t in NONOVERLAP_TEMPLATES)
    oc = overlap_counts(seq)
    N = seq.size // OVERLAP_BLOCK
    cats = []
    for j in range(N):
        sub = text[j * OVERLAP_BLOCK:(j + 1) * OVERLAP_BLOCK]
        cats.append(min(sum(sub.startswith("1" * 9, k) for k in range(OVERLAP_BLOCK - 8)), 5))
    out["overlap_vs_scan"] = bool(np.array_equal(oc, np.bincount(cats, minlength=6)))
    c11 = gram_counts_cyclic(Column.from_bits(seq))
    ext = text + text[:10]
    direct = np.zeros(2048, dtype=np.int64)
    for k in range(seq.size):
        direct[int(ext[k:k + 11], 2)] += 1
    out["gram_counts_vs_scan"] = bool(np.array_equal(c11, direct))
    lr = longest_run_categories(seq[:20000], M=10_000)
    runs = [max((len(r) for r in text[j * 10000:(j + 1) * 10000].split("0")), default=0) for j in range(2)]
    out["longest_run_vs_split"] = bool(np.array_equal(
        lr, np.bincount(np.clip(np.array(runs) - 10, 0, 6), minlength=7)))
    ws = WalkStats(seq.size); ws.feed(seq[:7000]); ws.feed(seq[7000:]); w1 = ws.finish()
    ws2 = WalkStats(seq.size); ws2.feed(seq); w2 = ws2.finish()
    out["walk_chunked_equals_single"] = w1 == w2
    walk = np.cumsum(2 * seq.astype(int) - 1)
    out["walk_cusum_z"] = int(np.abs(walk).max()) == w2["cusum_forward"]["z"]
    out["all_ok"] = all(v is True for k, v in out.items() if k != "walk_cusum_z") and out["walk_cusum_z"]
    return out


def stage_provenance(a) -> dict:
    path = pathlib.Path(a.data)
    sha = sha256_file(path)
    size = path.stat().st_size
    col = Column.from_wdr(path)
    first = col.bits(0, 256)
    loc = local_column(256)
    return {
        "file": str(path), "bytes": size, "sha256": sha, "sha256_expected": EXPECTED_SHA256,
        "sha256_ok": sha == EXPECTED_SHA256,
        "payload_offset": PAYLOAD_OFFSET, "payload_bits": (size - PAYLOAD_OFFSET) * 8,
        "bit_order": "MSB of each byte first (per the WDR page text)",
        "first_64_bits": "".join(map(str, first[:64])),
        "first_256_bits_match_local_rule": bool(np.array_equal(first, loc)),
        "n_used": N_TOTAL,
    }


CONTROL_SEED = 20261004
CONTROL_BAD_BLOCKS = 200


def write_control(name: str, K: int, path: pathlib.Path) -> None:
    """Write K*10^6 bits of a control stream as MSB-first packed bytes, in chunks."""
    rng = np.random.default_rng(CONTROL_SEED)
    period = rng.integers(0, 2, 1000, dtype=np.uint8)
    with path.open("wb") as fh:
        for _ in range(K):
            if name == "iid":
                bits = rng.integers(0, 2, BLOCK, dtype=np.uint8)
            elif name == "period1000":
                bits = np.tile(period, BLOCK // 1000)
            elif name == "bern51":
                bits = (rng.random(BLOCK) < 0.51).astype(np.uint8)
            else:
                raise ValueError(name)
            fh.write(np.packbits(bits, bitorder="big").tobytes())


def stage_validate(a) -> dict:
    out = {"K_iid": a.val_blocks, "K_bad": min(a.val_blocks, CONTROL_BAD_BLOCKS),
           "seed": CONTROL_SEED, "streams": {}}
    scratch = pathlib.Path(a.control_dir or (pathlib.Path(a.out) / "controls"))
    scratch.mkdir(parents=True, exist_ok=True)
    for name in ("iid", "period1000", "bern51"):
        K = a.val_blocks if name == "iid" else min(a.val_blocks, CONTROL_BAD_BLOCKS)
        n = K * BLOCK
        pk = scratch / f"{name}.packed"
        if not pk.exists() or pk.stat().st_size != n // 8:
            write_control(name, K, pk)
        col = Column(np.fromfile(pk, dtype=np.uint8), n)
        res = run_blocks(str(pk), n, 0, K, a.workers, lc=True,
                         progress_path=scratch / f"{name}.blocks.jsonl", label=name)
        meta = meta_scores(res)
        whole = whole_sequence(col, label=name)
        whole.pop("gram_counts_11")
        agg = aggregate_blocks(res, BLOCK)
        whole_p = flatten_whole_p(whole, agg)
        out["streams"][name] = {
            "n": n, "meta": meta, "whole_p": whole_p,
            "meta_summary": {
                "proportion_fail": [k for k, v in meta.items() if v.get("K") and not v["proportion_ok"]],
                "uniformity_fail": [k for k, v in meta.items() if v.get("K") and not v["P_T_ok"]],
            },
            "whole_reject_1e-3": [k for k, v in whole_p.items() if v is not None and v < 1e-3],
            "whole_min_p": min(v for v in whole_p.values() if v is not None),
        }
        print(f"[{name}] proportion_fail={out['streams'][name]['meta_summary']['proportion_fail']} "
              f"unif_fail={out['streams'][name]['meta_summary']['uniformity_fail']} "
              f"whole_reject={out['streams'][name]['whole_reject_1e-3']}", flush=True)
    return out


def flatten_whole_p(whole: dict, agg: dict) -> dict:
    p = {}
    for k in ("monobit", "block_frequency_M128", "block_frequency_M10000", "runs",
              "longest_run_M10000", "cusum_forward", "cusum_backward", "maurer_universal_L15"):
        if k in whole:
            p[k] = whole[k]["p"]
    for m, r in whole["serial"].items():
        p[f"serial_m{m}_p1"] = r["p"]
        p[f"serial_m{m}_p2"] = r["p2"]
    for m, r in whole["approximate_entropy"].items():
        p[f"approximate_entropy_m{m}"] = r["p"]
    appl = whole["random_excursions"]["applicable"]
    for x, r in whole["random_excursions"]["states"].items():
        p[f"random_excursions_x{x}"] = r["p"] if appl else None
    for x, r in whole["random_excursions_variant"]["states"].items():
        p[f"random_excursions_variant_x{x}"] = r["p"] if appl else None
    for k, r in agg.items():
        p[k] = r["p"]
    return p


def stage_whole(a) -> dict:
    col = Column.from_wdr(pathlib.Path(a.data))
    return whole_sequence(col, label="rule30")


def stage_blocks(a) -> dict:
    K = a.blocks
    res = run_blocks(a.data, N_TOTAL, PAYLOAD_OFFSET, K, a.workers, lc=True,
                     progress_path=pathlib.Path(a.out) / "rule30.blocks.jsonl", label="rule30")
    meta = meta_scores(res)
    agg = aggregate_blocks(res, BLOCK)
    return {"K": K, "block_bits": BLOCK, "meta": meta, "aggregated_whole": agg,
            "per_block_p": [r["p"] for r in res],
            "per_block_ones": [r["ones"] for r in res],
            "seconds_total_cpu": sum(r["seconds"] for r in res),
            "summary": {
                "proportion_fail": [k for k, v in meta.items() if v.get("K") and not v["proportion_ok"]],
                "uniformity_fail": [k for k, v in meta.items() if v.get("K") and not v["P_T_ok"]],
                "aggregated_reject_1e-3": [k for k, v in agg.items() if v["p"] < 1e-3],
            }}


def stage_balance(a) -> dict:
    col = Column.from_wdr(pathlib.Path(a.data))
    t0 = time.time()
    out = {"block_density_chi2": block_density_chi2(col), "seconds": time.time() - t0}
    return out


def stage_autocorr(a) -> dict:
    col = Column.from_wdr(pathlib.Path(a.data))
    t0 = time.time()
    r = autocorrelation_fft(col, 1 << 28, 10_000)
    r["seconds"] = time.time() - t0
    return r


def stage_autocorr_replication(a) -> dict:
    """Replication of the stage_autocorr maximum on bits 2^28..10^9, disjoint from the
    2^28 prefix: z at the prefix's argmax lag, and the maximum over lags 1..10^4 there."""
    first = json.loads((pathlib.Path(a.out) / "stage_autocorr.json").read_text())
    h0 = first["argmax_lag"]
    col = Column.from_wdr(pathlib.Path(a.data))
    b = col.bits(0, N_TOTAL)
    out = {"argmax_lag_of_prefix": h0, "z_prefix": first["z_at_argmax"], "segments": {}}
    for name, (lo, hi) in {"prefix_2^28": (0, 1 << 28), "remainder": (1 << 28, N_TOTAL),
                           "full_1e9": (0, N_TOTAL)}.items():
        n = hi - lo - h0
        m = int(np.count_nonzero(b[lo:hi - h0] != b[lo + h0:hi]))
        out["segments"][name] = {"n_pairs": n, "z_at_lag": (n - 2 * m) / math.sqrt(n)}
    x = 1.0 - 2.0 * b[1 << 28:].astype(np.float64)
    n = x.size
    L, size, H = 1 << 22, 1 << 23, 10_000
    acc = np.zeros(H + 1)
    for s in range(0, n - L + 1, L):
        X = np.fft.rfft(x[s:s + L], size)
        Y = np.fft.rfft(x[s:min(s + L + H, n)], size)
        acc += np.fft.irfft(np.conj(X) * Y, size)[:H + 1]
    cov = (n // L) * L
    z = np.rint(acc)[1:] / np.sqrt(cov - np.arange(1, H + 1))
    j = int(np.argmax(np.abs(z)))
    out["remainder_max_abs_z"] = float(abs(z[j]))
    out["remainder_argmax_lag"] = j + 1
    out["remainder_bits_covered"] = cov
    out["remainder_z_at_prefix_argmax"] = float(z[h0 - 1])
    out["bonferroni_two_sided_0_05"] = float(norm.isf(0.05 / (2 * H)))
    return out


def stage_report(a) -> dict:
    out = pathlib.Path(a.out)
    rep = {"schema": "rule30.column-test-battery.v1", "date": "2026-10-04",
           "reference": "NIST SP 800-22 Rev. 1a (2010)"}
    for s in ("selftest", "provenance", "validate", "whole", "blocks", "balance", "autocorr", "autocorr_replication"):
        f = out / f"stage_{s}.json"
        if f.exists():
            rep[s] = json.loads(f.read_text())
    if "whole" in rep:
        w = rep["whole"]
        agg = rep.get("blocks", {}).get("aggregated_whole", {})
        rep["whole_p"] = flatten_whole_p(w, agg)
        rep["whole_reject_1e-3"] = [k for k, v in rep["whole_p"].items() if v is not None and v < 1e-3]
    (out / "column_test_battery.json").write_text(json.dumps(rep, indent=1) + "\n")
    return rep


STAGES = {"selftest": stage_selftest, "provenance": stage_provenance, "validate": stage_validate, "whole": stage_whole,
          "blocks": stage_blocks, "balance": stage_balance, "autocorr": stage_autocorr,
          "autocorr_replication": stage_autocorr_replication,
          "report": stage_report}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stages", nargs="+", choices=list(STAGES) + ["all"])
    ap.add_argument("--data", default=str(DEFAULT_DATA))
    ap.add_argument("--out", default=str(HERE))
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--blocks", type=int, default=N_TOTAL // BLOCK, help="10^6-bit blocks of the column")
    ap.add_argument("--val-blocks", type=int, default=1000, help="10^6-bit blocks per control stream")
    ap.add_argument("--control-dir", default=None,
                    help="where the generated control streams (~175 MB) and their progress files go")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    stages = list(STAGES) if "all" in a.stages else a.stages
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for s in stages:
        f = out / f"stage_{s}.json"
        if f.exists() and not a.force and s != "report":
            print(f"[{s}] exists, skipping", flush=True)
            continue
        t0 = time.time()
        r = STAGES[s](a)
        r["stage_seconds"] = time.time() - t0
        f.write_text(json.dumps(r, indent=1) + "\n")
        print(f"[{s}] done in {time.time() - t0:.0f}s -> {f}", flush=True)
        if s == "provenance" and not r["sha256_ok"]:
            raise SystemExit("sha256 mismatch; stopping")


if __name__ == "__main__":
    main()
