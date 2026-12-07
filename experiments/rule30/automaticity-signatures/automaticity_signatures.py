"""Automaticity signatures of the Rule 30 centre column: linear-complexity profile and expansion complexity.

Usage:
    uv run --offline --no-project --with numpy python automaticity_signatures.py [--log2n 16] [--log2n-exp-max 13] [--seeds 20] [--exp-seeds 3] [--out automaticity_signatures.json]

Part A  centre column c of the lone-seed Rule 30 evolution, 2^log2n terms (numpy, cone-restricted),
        checked against the published prefix and an independent dict-of-live-cells implementation.
Part B  Nth linear complexity L_N by Berlekamp-Massey over GF(2) (big-int bit vectors), jump multiset,
        maximum jump, nonzero-jump histogram against the geometric null P(k) = 2^-k, |L_N - N/2|.
        Controls: Thue-Morse (checked against L_N = 2 floor((N+2)/4)), Rudin-Shapiro, regular paperfolding,
        characteristic sequence of the powers of two, and i.i.d. fair-coin sequences.
Part C  Diem's Nth expansion complexity E_N = least total degree of nonzero h in F_2[s,t] with
        h(G(t), t) = 0 mod t^N, for N = 2^k, k = 4..log2n_exp_max, by incremental GF(2) elimination over the
        monomials s^i t^j ordered by total degree; the first dependency gives E_N and an explicit h, which is
        then re-evaluated independently mod t^(2^log2n).
All numbers go to the JSON artifact; nothing here is an all-n statement.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time

import numpy as np

# OEIS A051023 first 64 terms; the first 29 also appear in docs/rule30/RESULTS-other/RESULTS-billion-distinguisher-battery.md
KNOWN_PREFIX = "1101110011000101100100111010111001110101011000011001010110101011"


# ----------------------------------------------------------------------------- sequences
def rule30_centre_numpy(T: int) -> np.ndarray:
    """Centre column c_0..c_{T-1} of the lone-seed Rule 30 evolution; cone-restricted uint8 array."""
    W = 2 * T + 3
    x = np.zeros(W, dtype=np.uint8)
    mid = T + 1
    x[mid] = 1
    out = np.empty(T, dtype=np.uint8)
    for t in range(T):
        out[t] = x[mid]
        lo, hi = mid - t - 1, mid + t + 1  # cells that can be live at step t+1
        left = x[lo - 1:hi]
        cen = x[lo:hi + 1]
        right = x[lo + 1:hi + 2]
        x[lo:hi + 1] = left ^ (cen | right)
    return out


def rule30_centre_dict(T: int) -> list[int]:
    """Independent implementation (same method as experiments/rule30/hankel-lift/lift_check.py: dict of live cells)."""
    x = {0: 1}
    out = []
    for _ in range(T):
        out.append(x.get(0, 0))
        lo, hi = min(x, default=0) - 1, max(x, default=0) + 1
        x = {j: 1 for j in range(lo, hi + 1) if x.get(j - 1, 0) ^ (x.get(j, 0) | x.get(j + 1, 0))}
    return out


def thue_morse(T: int) -> np.ndarray:
    n = np.arange(T, dtype=np.int64)
    return np.array([bin(int(v)).count("1") & 1 for v in n], dtype=np.uint8)


def rudin_shapiro(T: int) -> np.ndarray:
    # r_n = parity of the number of (possibly overlapping) "11" in the binary expansion of n
    return np.array([bin(v & (v >> 1)).count("1") & 1 for v in range(T)], dtype=np.uint8)


def paperfolding(T: int) -> np.ndarray:
    # regular paperfolding sequence f_1 f_2 ... with f_n = 1 iff odd part of n is 1 mod 4; u_i = f_{i+1}
    out = np.empty(T, dtype=np.uint8)
    for i in range(T):
        n = i + 1
        while n % 2 == 0:
            n //= 2
        out[i] = 1 if n % 4 == 1 else 0
    return out


def powers_of_two(T: int) -> np.ndarray:
    # u_n = 1 iff n is a power of two: G(t) = sum t^(2^k), G^2 + G + t = 0 (2-automatic, unbounded partial quotients)
    out = np.zeros(T, dtype=np.uint8)
    k = 1
    while k < T:
        out[k] = 1
        k *= 2
    return out


def random_bits(T: int, seed: int) -> np.ndarray:
    return np.random.default_rng(seed).integers(0, 2, size=T, dtype=np.uint8)


def bits_to_int(a) -> int:
    """Integer whose bit i is a[i]; i.e. the generating series G(t) = sum a_i t^i as a bit-polynomial."""
    b = np.packbits(np.asarray(a, dtype=np.uint8), bitorder="little")
    return int.from_bytes(b.tobytes(), "little")


# ----------------------------------------------------------------------------- Berlekamp-Massey
def bm_profile(seq) -> np.ndarray:
    """L[N] = Nth linear complexity of seq[0:N] over GF(2), N = 0..len(seq). Big-int bit-vector BM.

    C is the connection polynomial with bit j = c_j (c_0 = 1); W has bit j = s_{N-j} so the discrepancy
    at step N is parity(popcount(C & W)).
    """
    seq = [int(v) for v in seq]
    n = len(seq)
    L = np.zeros(n + 1, dtype=np.int64)
    C, B = 1, 1
    l, m = 0, 1  # m = steps since the last length change
    W = 0
    for N in range(n):
        W = (W << 1) | seq[N]
        d = (C & W).bit_count() & 1
        if d == 0:
            m += 1
        elif 2 * l <= N:
            T = C
            C ^= B << m
            l = N + 1 - l
            B = T
            m = 1
        else:
            C ^= B << m
            m += 1
        L[N + 1] = l
    return L


def jump_stats(L: np.ndarray) -> dict:
    N = len(L) - 1
    jumps = np.diff(L)
    nz = jumps[jumps > 0]
    hist = {}
    for k in np.unique(nz):
        hist[int(k)] = int((nz == k).sum())
    max_jump = int(nz.max()) if len(nz) else 0
    arg = int(np.argmax(jumps)) + 1 if len(nz) else 0  # N at which the maximal jump occurs (first occurrence)
    Ns = np.arange(N + 1)
    dev = L - Ns / 2.0
    # chi-square of the nonzero-jump histogram against P(k) = 2^-k, bins 1..7 and >=8 pooled
    J = len(nz)
    chi2 = 0.0
    for k in range(1, 9):
        obs = sum(v for kk, v in hist.items() if (kk == k if k < 8 else kk >= 8))
        p = 2.0 ** (-k) if k < 8 else 2.0 ** (-7)
        exp = J * p
        if exp > 0:
            chi2 += (obs - exp) ** 2 / exp
    return {
        "N": int(N),
        "L_N": int(L[N]),
        "jump_count": int(J),
        "mean_jump": float(nz.mean()) if J else 0.0,
        "max_jump": max_jump,
        "max_jump_first_at_N": arg,
        "jump_histogram": hist,
        "chi2_vs_geometric_8bins": chi2,
        "max_abs_dev_from_half_N": float(np.abs(dev).max()),
        "argmax_abs_dev_N": int(np.argmax(np.abs(dev))),
        "mean_abs_dev_from_half_N": float(np.abs(dev).mean()),
        "max_jump_by_prefix_power": {str(1 << k): int(jumps[: (1 << k)].max()) for k in range(4, int(math.log2(N)) + 1) if (1 << k) <= N},
    }


# ----------------------------------------------------------------------------- expansion complexity
def mul_mod(a: int, b: int, N: int) -> int:
    """Carry-less product of bit-polynomials a, b truncated mod t^N."""
    mask = (1 << N) - 1
    a &= mask
    b &= mask
    r = 0
    while b:
        low = b & -b
        sh = low.bit_length() - 1
        r ^= a << sh
        b ^= low
    return r & mask


def expansion_complexity(G: int, N: int, d_max: int):
    """Least total degree d <= d_max of a nonzero h(s,t) with h(G,t) = 0 mod t^N, with h as {(i,j): 1}.

    Monomials s^i t^j are inserted in order of total degree (then i); each column vector is G^i t^j mod t^N.
    A reduced basis keyed by pivot bit is kept together with the combination mask over monomials; the first
    vector that reduces to zero yields the dependency and its degree is E_N. Returns (E_N, h, monomial_count,
    rank_at_stop) or (None, None, count, rank) if no dependency up to d_max.
    """
    mask = (1 << N) - 1
    G &= mask
    if G == 0:
        return 0, {}, 0, 0
    powers = [1]  # G^0
    piv: dict[int, tuple[int, int]] = {}
    monos: list[tuple[int, int]] = []
    for d in range(0, d_max + 1):
        for i in range(0, d + 1):
            j = d - i
            while len(powers) <= i:
                powers.append(mul_mod(powers[-1], G, N))
            v = (powers[i] << j) & mask
            idx = len(monos)
            monos.append((i, j))
            comb = 1 << idx
            while v:
                p = v.bit_length() - 1
                if p in piv:
                    pv, pc = piv[p]
                    v ^= pv
                    comb ^= pc
                else:
                    piv[p] = (v, comb)
                    break
            if v == 0:
                h = {monos[k]: 1 for k in range(idx + 1) if (comb >> k) & 1}
                return d, h, len(monos), len(piv)
    return None, None, len(monos), len(piv)


def eval_h(h: dict, G: int, N: int) -> int:
    """Independent evaluation of h(G, t) mod t^N (fresh powers, no reuse of the elimination state)."""
    mask = (1 << N) - 1
    G &= mask
    imax = max((i for i, _ in h), default=0)
    pw = [1]
    for _ in range(imax):
        pw.append(mul_mod(pw[-1], G, N))
    r = 0
    for (i, j) in h:
        r ^= (pw[i] << j) & mask
    return r


def h_to_str(h: dict) -> str:
    terms = []
    for (i, j) in sorted(h, key=lambda ij: (ij[0] + ij[1], ij[0])):
        s = ("s^%d" % i if i > 1 else "s" if i == 1 else "")
        t = ("t^%d" % j if j > 1 else "t" if j == 1 else "")
        terms.append((s + ("*" if s and t else "") + t) or "1")
    return " + ".join(terms)


# ----------------------------------------------------------------------------- main
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--log2n", type=int, default=16)
    ap.add_argument("--log2n-exp-min", type=int, default=4)
    ap.add_argument("--log2n-exp-max", type=int, default=13)
    ap.add_argument("--seeds", type=int, default=20, help="random seeds for the BM null")
    ap.add_argument("--exp-seeds", type=int, default=3, help="random seeds for the E_N control")
    ap.add_argument("--out", default="automaticity_signatures.json")
    args = ap.parse_args()
    t_start = time.time()
    T = 1 << args.log2n
    out: dict = {"date": "2026-10-04", "log2n": args.log2n, "T": T, "timing_s": {}}

    # ---- A
    t0 = time.time()
    c = rule30_centre_numpy(T)
    out["timing_s"]["rule30_column"] = time.time() - t0
    prefix = "".join(map(str, c[:64]))
    c_dict = rule30_centre_dict(4096)
    checks = {
        "first_64_match_known_prefix": prefix == KNOWN_PREFIX,
        "first_4096_match_dict_implementation": bool(np.array_equal(c[:4096], np.array(c_dict, dtype=np.uint8))),
        "first_64": prefix,
        "ones_density_T": float(c.mean()),
    }
    out["rule30_checks"] = checks
    print("A: rule30 column", T, "terms;", checks, file=sys.stderr)
    if not (checks["first_64_match_known_prefix"] and checks["first_4096_match_dict_implementation"]):
        print("column check FAILED", file=sys.stderr)
        return 1

    # ---- sequences
    seqs = {
        "rule30": c,
        "thue_morse": thue_morse(T),
        "rudin_shapiro": rudin_shapiro(T),
        "paperfolding": paperfolding(T),
        "powers_of_two": powers_of_two(T),
    }
    rand = {f"random_seed{s}": random_bits(T, 1000 + s) for s in range(args.seeds)}

    # ---- B
    t0 = time.time()
    profiles = {}
    for name, s in list(seqs.items()) + list(rand.items()):
        profiles[name] = bm_profile(s)
    out["timing_s"]["bm_all"] = time.time() - t0
    Ltm = profiles["thue_morse"]
    tm_formula = np.array([2 * ((n + 2) // 4) for n in range(T + 1)])
    tm_formula[0] = 0
    bm_checks = {"thue_morse_matches_2floor((N+2)/4)_N1..T": bool(np.array_equal(Ltm[1:], tm_formula[1:]))}
    # LFSR check: x^5 + x^2 + 1 period 31, L must be 5 for N >= 10
    st = [1, 0, 0, 0, 0]
    lf = []
    for _ in range(200):
        lf.append(st[0])
        st = st[1:] + [st[0] ^ st[2]]
    Llf = bm_profile(lf)
    bm_checks["lfsr_x5+x2+1_L_equals_5_from_N10"] = bool(all(int(v) == 5 for v in Llf[10:]))
    out["bm_checks"] = bm_checks
    print("B: BM checks", bm_checks, file=sys.stderr)
    if not all(bm_checks.values()):
        print("BM check FAILED", file=sys.stderr)
        return 1

    stats = {name: jump_stats(L) for name, L in profiles.items()}
    rs = [stats[k] for k in rand]
    null = {
        "seeds": args.seeds,
        "max_jump_min": min(r["max_jump"] for r in rs),
        "max_jump_max": max(r["max_jump"] for r in rs),
        "chi2_min": min(r["chi2_vs_geometric_8bins"] for r in rs),
        "chi2_max": max(r["chi2_vs_geometric_8bins"] for r in rs),
        "chi2_sorted": sorted(r["chi2_vs_geometric_8bins"] for r in rs),
        "jump_count_min": min(r["jump_count"] for r in rs),
        "jump_count_max": max(r["jump_count"] for r in rs),
        "mean_jump_min": min(r["mean_jump"] for r in rs),
        "mean_jump_max": max(r["mean_jump"] for r in rs),
        "max_abs_dev_min": min(r["max_abs_dev_from_half_N"] for r in rs),
        "max_abs_dev_max": max(r["max_abs_dev_from_half_N"] for r in rs),
    }
    r30 = stats["rule30"]
    nseeds = args.seeds
    null["rule30_rank_p_chi2"] = (sum(1 for r in rs if r["chi2_vs_geometric_8bins"] >= r30["chi2_vs_geometric_8bins"]) + 1) / (nseeds + 1)
    null["rule30_rank_p_max_jump_low"] = (sum(1 for r in rs if r["max_jump"] <= r30["max_jump"]) + 1) / (nseeds + 1)
    null["rule30_rank_p_max_abs_dev_low"] = (sum(1 for r in rs if r["max_abs_dev_from_half_N"] <= r30["max_abs_dev_from_half_N"]) + 1) / (nseeds + 1)
    # expected fraction of nonzero jumps of height k under the geometric null, for the table
    J30 = r30["jump_count"]
    r30["jump_histogram_expected_geometric"] = {str(k): J30 * 2.0 ** (-k) for k in range(1, 13)}
    out["linear_complexity"] = {
        "sequences": {k: stats[k] for k in seqs},
        "random_null": null,
        "random_seeds": {k: {kk: vv for kk, vv in stats[k].items() if kk != "max_jump_by_prefix_power"} for k in rand},
        "L_at_powers_of_two": {name: {str(1 << k): int(profiles[name][1 << k]) for k in range(4, args.log2n + 1)} for name in list(seqs) + list(rand)[:3]},
    }
    print("B: rule30", {k: r30[k] for k in ("L_N", "jump_count", "mean_jump", "max_jump", "max_jump_first_at_N", "chi2_vs_geometric_8bins", "max_abs_dev_from_half_N")}, file=sys.stderr)
    print("B: null", null, file=sys.stderr)

    # ---- C
    t0 = time.time()
    exp_seqs = dict(seqs)
    for s in range(args.exp_seeds):
        exp_seqs[f"random_seed{s}"] = rand[f"random_seed{s}"]
    Gfull = {name: bits_to_int(s) for name, s in exp_seqs.items()}
    EN: dict = {}
    for name in exp_seqs:
        EN[name] = {}
        for k in range(args.log2n_exp_min, args.log2n_exp_max + 1):
            N = 1 << k
            d_max = int(math.sqrt(2 * N)) + 8
            t1 = time.time()
            d, h, nmono, rank = expansion_complexity(Gfull[name], N, d_max)
            rec = {"N": N, "E_N": d, "d_max_searched": d_max, "monomials_inserted": nmono, "rank_at_stop": rank, "seconds": time.time() - t1}
            if h is not None:
                rec["h"] = h_to_str(h)
                rec["h_terms"] = len(h)
                rec["h_eval_zero_mod_tN_independent"] = eval_h(h, Gfull[name], N) == 0
                rec["h_eval_zero_mod_t_2N"] = eval_h(h, Gfull[name], min(2 * N, T)) == 0
                rec["h_eval_zero_mod_t_T"] = eval_h(h, Gfull[name], T) == 0
            EN[name][str(N)] = rec
            print(f"C: {name} N={N} E_N={d} h_terms={rec.get('h_terms')} verifies@T={rec.get('h_eval_zero_mod_t_T')} ({rec['seconds']:.1f}s)", file=sys.stderr)
    out["timing_s"]["expansion_all"] = time.time() - t0
    out["expansion_complexity"] = EN
    out["expansion_complexity_count_bound"] = {str(1 << k): next(d for d in range(0, 10000) if (d + 1) * (d + 2) // 2 > (1 << k)) for k in range(args.log2n_exp_min, args.log2n_exp_max + 1)}
    out["timing_s"]["total"] = time.time() - t_start
    with open(args.out, "w") as f:
        json.dump(out, f, indent=1)
    print("wrote", args.out, "total %.1fs" % out["timing_s"]["total"], file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
