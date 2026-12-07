"""Adversarial referee for the two [U] lemmas of RESULTS-RIGHT-SEED-MARGIN.md
(section 1 prefix lemma, section 7 eventually-periodic lemma).

Written from the definitions alone. Imports nothing from P1.

Conventions (from the results document):
  Rule 30      s(t+1,i) = s(t,i-1) XOR (s(t,i) OR s(t,i+1))
  pin          s(t,0) = t mod 2
  right seed   y on cells 1..w_R, bit j of a seed code is s(0,j+1)
  trace        rho_k(y) = s(2k,1) of the right half-line driven by the pin
  column -1    l_t = 1 (t odd), l_(2k) = 1 - rho_k
  reconstruct  col_0[t] = t mod 2, col_1 = l,
               col_(m+1)[t] = col_m[t+1] XOR (col_m[t] OR col_(m-1)[t]), xhat_m = col_m[0]
  left row     W_m = s(0,-m), zeros beyond the width

Usage: uv run --no-project --with numpy python referee.py > referee.log 2>&1
Exit 0 iff every check passed.
"""
import sys
import time

import numpy as np

RNG = np.random.default_rng(20260916)
FAILURES = []


def report(ok, msg):
    tag = "PASS" if ok else "FAIL"
    print(f"[{tag}] {msg}", flush=True)
    if not ok:
        FAILURES.append(msg)


def rule30_step(row):
    left = np.zeros_like(row)
    left[1:] = row[:-1]
    right = np.zeros_like(row)
    right[:-1] = row[1:]
    return left ^ (row | right)


def driven_right_rho(y, K):
    """rho_0..rho_K from the right half-line with the pin as left neighbour of cell 1.

    Array index i is cell i; index 0 holds the pin. Cells beyond len(y)+2K+2 are
    truly zero through time 2K (right edge moves at speed 1), so the array is exact.
    """
    T = 2 * K
    row = np.zeros(len(y) + T + 3, dtype=np.uint8)
    row[1:1 + len(y)] = y
    rho = np.zeros(K + 1, dtype=np.uint8)
    for t in range(T + 1):
        row[0] = t & 1
        if t % 2 == 0:
            rho[t // 2] = row[1]
        row = rule30_step(row)
    return rho


def l_from_rho(rho, M):
    l = np.ones(M + 1, dtype=np.uint8)
    for t in range(0, M + 1, 2):
        l[t] = 1 - rho[t // 2]
    return l


def reconstruct(l, M):
    """Return (xhat, cols): xhat[m-1] = xhat_m for m = 1..M, cols[m] = col_m."""
    cols = [[t & 1 for t in range(M + 1)], [int(v) for v in l[:M + 1]]]
    for m in range(1, M):
        prev, cur = cols[m - 1], cols[m]
        cols.append([cur[t + 1] ^ (cur[t] | prev[t]) for t in range(len(cur) - 1)])
    return [cols[m][0] for m in range(1, M + 1)], cols


def first_pin_failure(W, y, T):
    """Plain Rule 30 on (W, 0, y), no boundary. First t <= T with s(t,0) != t mod 2, else None.

    Array covers cells -(w_L+T+2) .. w_R+T+2; the true configuration is zero outside
    that range through time T, so the array is exact.
    """
    wL, wR = len(W), len(y)
    off = wL + T + 2
    row = np.zeros(off + wR + T + 3, dtype=np.uint8)
    for m in range(1, wL + 1):
        row[off - m] = W[m - 1]
    row[off + 1:off + 1 + wR] = y
    for t in range(T + 1):
        if int(row[off]) != (t & 1):
            return t
        row = rule30_step(row)
    return None


def first_disagreement(W, xhat):
    for m in range(1, len(xhat) + 1):
        wm = W[m - 1] if m <= len(W) else 0
        if wm != xhat[m - 1]:
            return m
    return None


def driven_left_from_seed(x, T):
    """s(t,-m) for t = 0..T, m = 1..len(x), left half-line driven by the pin.

    Exact on the light cone m + t <= len(x) (cells beyond len(x) are set to 0)."""
    n = len(x) + 2
    row = np.zeros(n, dtype=np.uint8)
    row[1:len(x) + 1] = x
    out = np.zeros((T + 1, n), dtype=np.uint8)
    for t in range(T + 1):
        row[0] = t & 1
        out[t] = row
        nxt = np.zeros_like(row)
        nxt[1:n - 1] = row[2:n] ^ (row[1:n - 1] | row[0:n - 2])
        row = nxt
    return out


# ---------------------------------------------------------------- lemma 1: prefix lemma

def check_prefix_lemma(n_pairs=300, M=200):
    print(f"== Prefix lemma: {n_pairs} random (W, y) pairs, xhat to M = {M}", flush=True)
    counts = {"random": 0, "truncated": 0, "flipped": 0}
    bad = 0
    max_mstar = 0
    max_zero_run_seen = 0
    for i in range(n_pairs):
        wR = int(RNG.integers(1, 17))
        y = RNG.integers(0, 2, size=wR).astype(np.uint8)
        y[-1] = 1
        rho = driven_right_rho(y, M // 2 + 1)
        l = l_from_rho(rho, M)
        xhat, cols = reconstruct(l, M)

        kind = ("random", "truncated", "flipped")[i % 3]
        if kind == "random":
            wL = int(RNG.integers(5, 61))
            W = [int(b) for b in RNG.integers(0, 2, size=wL)]
            W[-1] = 1
        elif kind == "truncated":
            a = int(RNG.integers(1, 61))
            W = list(xhat[:a])
        else:
            a = int(RNG.integers(5, 61))
            W = list(xhat[:a])
            W[int(RNG.integers(0, a))] ^= 1
        counts[kind] += 1

        mstar = first_disagreement(W, xhat)
        if mstar is None:
            report(False, f"pair {i}: no disagreement with xhat within M={M}")
            bad += 1
            continue
        t_fail = first_pin_failure(W, y, mstar + 8)
        ok = t_fail == mstar
        if not ok:
            bad += 1
            report(False, f"pair {i} ({kind}): w_R={wR} w_L={len(W)} m*={mstar} first pin failure={t_fail}")
        max_mstar = max(max_mstar, mstar)
        if kind == "truncated":
            max_zero_run_seen = max(max_zero_run_seen, mstar - 1 - len(W))
    report(bad == 0, f"prefix lemma: first pin failure == min{{m : W_m != xhat_m}} on {n_pairs - bad}/{n_pairs} pairs "
                     f"({counts}); max m* = {max_mstar}; longest zero run of xhat entered via truncation = {max_zero_run_seen}")


def check_by_construction(n_seeds=60, M=200):
    """The step 'the reconstructed row obeys the same identity by construction':
    the driven left half-line from seed xhat_1..xhat_M must reproduce col_m[t] on the
    whole reconstruction triangle, in particular s(t,-1) = l_t for t <= M-1."""
    print(f"== By-construction step: driven left half-line from xhat reproduces the reconstruction ({n_seeds} seeds)", flush=True)
    bad = 0
    for i in range(n_seeds):
        wR = int(RNG.integers(1, 17))
        y = RNG.integers(0, 2, size=wR).astype(np.uint8)
        y[-1] = 1
        rho = driven_right_rho(y, M // 2 + 1)
        l = l_from_rho(rho, M)
        xhat, cols = reconstruct(l, M)
        st = driven_left_from_seed(xhat, M - 1)
        ok_l = all(int(st[t, 1]) == int(l[t]) for t in range(M))
        ok_tri = True
        for m in range(1, M + 1):
            for t in range(len(cols[m])):
                if m + t <= M and int(st[t, m]) != cols[m][t]:
                    ok_tri = False
        if not (ok_l and ok_tri):
            bad += 1
            report(False, f"seed {i}: column -1 match={ok_l}, triangle match={ok_tri}")
    report(bad == 0, f"by construction: s(t,-1) = l_t for t <= {M-1} and col_m[t] = s(t,-m) on m+t <= {M}, {n_seeds - bad}/{n_seeds} seeds")


# ------------------------------------------------- lemma 2: eventually periodic traces

def seed_bits(code, width=16):
    return np.array([(code >> j) & 1 for j in range(width)], dtype=np.uint8)


def check_periodic_trace(code, K=4000):
    y = seed_bits(code)
    t0 = time.time()
    rho = driven_right_rho(y, K)
    k = np.arange(K + 1)
    is01 = bool(np.all(rho == (k & 1)))
    is10 = bool(np.all(rho == 1 - (k & 1)))
    word = "(01)^omega" if is01 else "(10)^omega" if is10 else "NOT period 2 from k=0"
    report(is01 or is10, f"seed 0x{code:04x}: rho_0..rho_{K} = {word}, first 12 symbols {''.join(map(str, rho[:12]))} ({time.time()-t0:.1f}s)")
    return rho


def xhat_period(xhat, M):
    for p in range(1, M // 2):
        if all(xhat[m] == xhat[m + p] for m in range(M - p)):
            return p
    return None


def longest_zero_run(xhat):
    best = cur = 0
    for v in xhat:
        cur = cur + 1 if v == 0 else 0
        best = max(best, cur)
    return best


def exhaustive_loss_times(y, wmax=20, T=44, L=64):
    """First pin-failure time of (W, 0, y) for every W on cells -wmax..-1, by direct
    plain Rule 30, 64 configurations packed per uint64 word (config c = chunk*64 + bit).

    Array covers cells -L..L. Column 0 through time T depends on initial cells within
    +-T only, and the true configuration is zero outside the array through time T, so
    the values are exact for T <= L - wmax."""
    assert sys.byteorder == "little"
    assert T <= L - wmax
    N = 1 << wmax
    C = N // 64
    ones = np.uint64(0xFFFFFFFFFFFFFFFF)
    A = np.zeros((2 * L + 1, C), dtype=np.uint64)
    cfg = np.arange(N, dtype=np.uint64).reshape(C, 64)
    shifts = np.arange(64, dtype=np.uint64)
    for m in range(1, wmax + 1):
        bits = (cfg >> np.uint64(m - 1)) & np.uint64(1)
        A[L - m, :] = np.bitwise_or.reduce(bits << shifts, axis=1)
    for j, b in enumerate(y):
        if b:
            A[L + 1 + j, :] = ones
    alive = np.full(C, ones, dtype=np.uint64)
    fail_time = np.full(N, -1, dtype=np.int64)
    for t in range(T + 1):
        expected = ones if (t & 1) else np.uint64(0)
        mismatch = A[L, :] ^ expected
        newfail = alive & mismatch
        if newfail.any():
            bits = np.unpackbits(newfail.view(np.uint8), bitorder="little")
            fail_time[bits.astype(bool)] = t
            alive &= ~mismatch
        if t == T:
            break
        A = rule30_step(A)
    return fail_time, int(np.count_nonzero(alive))


def mstar_all(xhat, wmax=20):
    """min{m : W_m != xhat_m} for every W on cells -wmax..-1, from the reconstructed row."""
    N = 1 << wmax
    mask = 0
    for m in range(1, wmax + 1):
        mask |= int(xhat[m - 1]) << (m - 1)
    beyond = next(m for m in range(wmax + 1, len(xhat) + 1) if xhat[m - 1] == 1)
    cfg = np.arange(N, dtype=np.uint64)
    diff = cfg ^ np.uint64(mask)
    mstar = np.full(N, beyond, dtype=np.int64)
    for m in range(wmax, 0, -1):
        mstar[((diff >> np.uint64(m - 1)) & np.uint64(1)) == 1] = m
    return mstar


def check_eventually_periodic(code=0x0020, wmax=20, T=44, M=120):
    print(f"== Eventually periodic lemma: seed 0x{code:04x}, every left row of width <= {wmax}, direct evolution to t = {T}", flush=True)
    y = seed_bits(code)
    rho = driven_right_rho(y, M // 2 + 1)
    l = l_from_rho(rho, M)
    xhat, _ = reconstruct(l, M)
    p = xhat_period(xhat, M)
    z = longest_zero_run(xhat)
    print(f"  xhat_1..xhat_{M} of 0x{code:04x}: period {p} from m = 1, longest zero run {z}, "
          f"first 28 symbols {''.join(map(str, xhat[:28]))}", flush=True)
    t0 = time.time()
    fail_time, alive_words = exhaustive_loss_times(y, wmax, T)
    dt = time.time() - t0
    n_lost = int(np.count_nonzero(fail_time >= 0))
    report(alive_words == 0 and n_lost == 1 << wmax,
           f"seed 0x{code:04x}: {n_lost}/{1 << wmax} left rows of width <= {wmax} lose the pin by t = {T} ({dt:.1f}s)")
    tmax = int(fail_time.max())
    hist = np.bincount(fail_time[fail_time >= 0])
    print(f"  max loss time = {tmax}; loss-time histogram t:count = "
          + " ".join(f"{t}:{c}" for t, c in enumerate(hist) if c), flush=True)
    argmax = int(np.argmax(fail_time))
    print(f"  a row attaining the max: W = 0x{argmax:05x} (bit m-1 = W_m), width {argmax.bit_length()}", flush=True)
    mstar = mstar_all(xhat, wmax)
    mism = int(np.count_nonzero(mstar != fail_time))
    report(mism == 0, f"seed 0x{code:04x}: direct loss time == min{{m : W_m != xhat_m}} for all {1 << wmax} rows (mismatches {mism})")
    bound = wmax + (p if p else 0)
    report(p is not None and tmax <= bound, f"seed 0x{code:04x}: max loss time {tmax} <= width + period = {bound}")


def main():
    t0 = time.time()
    check_prefix_lemma(300, 200)
    check_by_construction(60, 200)
    for code in (0x0020, 0x00A0):
        check_periodic_trace(code, 4000)
    check_eventually_periodic(0x0020, 20, 44, 120)
    print(f"== {len(FAILURES)} failures, {time.time()-t0:.1f}s total", flush=True)
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
