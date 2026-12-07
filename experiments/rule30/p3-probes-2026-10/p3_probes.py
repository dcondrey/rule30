"""Two P3 probes from the 2026-10-04 literature sweep.

usage: uv run --offline --no-project --with numpy python p3_probes.py [--nmax 12] [--qmax 12]
           [--svdmax 12] [--terms 65536] [--direct 2048] [--out p3_probes.json]

Probe 1: rank (GF(2) and Q) and distinct-row count of the Goles-Meunier-Rapaport-Theyssier
prediction matrix of PRED_n for Rules 30, 86 (its mirror), 90, 150, 110, 54.  Alice holds the left n cells,
Bob the right n+1 cells of a configuration of length 2n+1; the entry is the centre cell
(position n) after n steps.  Row index = Alice's n bits, column index = Bob's n+1 bits.

Probe 2: Hankel continued fraction (Han, arXiv:1406.1593) of G(t) = sum c_n t^n over GF(2),
c = Rule 30 centre column from a single 1.  Two implementations: the definition applied
literally (reciprocal, strip the degree-(k+1) polynomial part, recurse) at small precision,
and the Euclidean algorithm on GF(2)[x] with bit-packed integers at 2^16 terms.  Partial
quotient j of the Euclidean form has degree d_j = k_{j-1} + 1, and the leading Hankel
determinant H_N(c) is nonzero over GF(2) iff N = d_1 + ... + d_j for some j.
"""
import argparse
import json
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
P1, P2 = 2**31 - 1, 10**9 + 7


# ----------------------------------------------------------------------------- Probe 1

def eca_step_packed(s, rule, width):
    """One step of an ECA on every packed configuration in s (bit i = cell i), zero outside."""
    mask = (np.uint64(1) << np.uint64(width)) - np.uint64(1)
    L = (s << np.uint64(1)) & mask      # bit i = old cell i-1
    R = s >> np.uint64(1)               # bit i = old cell i+1
    out = np.zeros_like(s)
    for k in range(8):
        if (rule >> k) & 1:
            a, b, c = (k >> 2) & 1, (k >> 1) & 1, k & 1
            t = (L if a else ~L) & (s if b else ~s) & (R if c else ~R)
            out |= t
    return out & mask


def prediction_matrix(rule, n, chunk=1 << 22):
    """2^n x 2^(n+1) 0/1 matrix M[a, b] = centre cell after n steps of (Alice a | Bob b)."""
    width = 2 * n + 1
    total = 1 << width
    out = np.zeros(total, dtype=np.uint8)
    for start in range(0, total, chunk):
        s = np.arange(start, min(start + chunk, total), dtype=np.uint64)
        for _ in range(n):
            s = eca_step_packed(s, rule, width)
        out[start:start + len(s)] = ((s >> np.uint64(n)) & np.uint64(1)).astype(np.uint8)
    # index = b * 2^n + a  (Alice = low n bits = cells 0..n-1, Bob = high n+1 bits = cells n..2n)
    return out.reshape(1 << (n + 1), 1 << n).T.copy()


def rows_as_ints(M):
    packed = np.packbits(M, axis=1, bitorder="little")
    return [int.from_bytes(r.tobytes(), "little") for r in packed]


def rank_gf2(ints):
    basis = {}
    r = 0
    for v in ints:
        while v:
            h = v.bit_length() - 1
            if h in basis:
                v ^= basis[h]
            else:
                basis[h] = v
                r += 1
                break
    return r


def rank_mod_p(M, p):
    A = M.astype(np.int64) % p
    rows, cols = A.shape
    r = 0
    for c in range(cols):
        if r == rows:
            break
        piv = np.nonzero(A[r:, c])[0]
        if len(piv) == 0:
            continue
        i = piv[0] + r
        if i != r:
            A[[r, i]] = A[[i, r]]
        inv = pow(int(A[r, c]), p - 2, p)
        A[r] = (A[r] * inv) % p
        others = np.nonzero(A[:, c])[0]
        others = others[others != r]
        if len(others):
            A[others] = (A[others] - np.outer(A[others, c], A[r])) % p
        r += 1
    return r


def dedupe(M):
    """Distinct rows and distinct columns (rank is unchanged by removing duplicates)."""
    rows = np.unique(M, axis=0)
    cols = np.unique(rows, axis=1)
    return cols


def probe1(rules, nmax, qmax, svdmax):
    table = []
    for rule in rules:
        for n in range(1, nmax + 1):
            t0 = time.time()
            M = prediction_matrix(rule, n)
            ints = rows_as_ints(M)
            distinct_rows = len(set(ints))
            cols_ints = rows_as_ints(np.ascontiguousarray(M.T))
            distinct_cols = len(set(cols_ints))
            r2 = rank_gf2(ints)
            rec = {"rule": rule, "n": n, "rows": 1 << n, "cols": 1 << (n + 1),
                   "rank_gf2": r2, "distinct_rows": distinct_rows, "distinct_cols": distinct_cols,
                   "log2_distinct_rows": float(np.log2(distinct_rows)),
                   "one_round_cc_bits": int(np.ceil(np.log2(distinct_rows)))}
            D = dedupe(M)                      # rank is invariant under removing duplicates
            if n <= qmax:
                rq1 = rank_mod_p(D, P1)
                rq2 = rank_mod_p(D, P2)
                rec["rank_mod_p1"] = rq1
                rec["rank_mod_p2"] = rq2
                rec["rank_q"] = rq1
                rec["log2_rank_q"] = float(np.log2(rq1))
            if n <= svdmax:
                rec["rank_svd"] = int(np.linalg.matrix_rank(D.astype(np.float64)))
            rec["seconds"] = round(time.time() - t0, 2)
            table.append(rec)
            print("P1", rec, flush=True)
    return table


# ----------------------------------------------------------------------------- Probe 2

def centre_column(rule, T):
    """c_0..c_{T-1}: centre cell of the ECA started from a single 1 (c_0 = 1)."""
    W = 2 * T + 3
    row = np.zeros(W, dtype=np.uint8)
    mid = T + 1
    row[mid] = 1
    lut = np.array([(rule >> k) & 1 for k in range(8)], dtype=np.uint8)
    c = np.zeros(T, dtype=np.uint8)
    c[0] = 1
    for t in range(1, T):
        lo, hi = mid - t - 1, mid + t + 2
        seg = row[lo:hi]
        idx = (seg[:-2].astype(np.uint8) << 2) | (seg[1:-1] << 1) | seg[2:]
        row[lo + 1:hi - 1] = lut[idx]
        c[t] = row[mid]
    return c


def centre_column_dict(rule, T):
    """Independent sparse simulation (the form used in hankel-lift/divisor_profile.py)."""
    f = lambda a, b, c: (rule >> ((a << 2) | (b << 1) | c)) & 1
    x, cen = {0: 1}, []
    for _ in range(T):
        cen.append(x.get(0, 0))
        lo, hi = min(x) - 1, max(x) + 1
        x = {j: 1 for j in range(lo, hi + 1) if f(x.get(j - 1, 0), x.get(j, 0), x.get(j + 1, 0))}
    return cen


def euclid_hfraction(c):
    """Partial quotient degrees d_1, d_2, ... of sum c_n x^{-n-1} over GF(2) from M = len(c)
    terms, with the polynomials a_j as ints, and the number of certified quotients: a_j is
    certified for the infinite series whenever D_j + D_{j+1} <= M, D_j = d_1 + ... + d_j."""
    M = len(c)
    bits = np.packbits(c[::-1].astype(np.uint8), bitorder="little")
    P1_ = int.from_bytes(bits.tobytes(), "little")   # C(x) = sum c_n x^{M-1-n}
    P0_ = 1 << M
    degs, polys = [], []
    while P1_:
        d0, d1 = P0_.bit_length() - 1, P1_.bit_length() - 1
        q, r = 0, P0_
        while r and r.bit_length() - 1 >= d1:
            sh = r.bit_length() - 1 - d1
            r ^= P1_ << sh
            q |= 1 << sh
        degs.append(d0 - d1)
        polys.append(q)
        P0_, P1_ = P1_, r
    D = np.cumsum(degs)
    certified = 0
    for j in range(len(degs) - 1):
        if D[j] + D[j + 1] <= M:
            certified = j + 1
    return degs, polys, certified


def series_inverse_gf2(a, m):
    """Inverse of the series a (a[0] = 1) modulo x^m over GF(2), Newton: B <- A B^2."""
    a = np.asarray(a[:m], dtype=np.int64)
    b = np.array([1], dtype=np.int64)
    k = 1
    while k < m:
        k2 = min(2 * k, m)
        b2 = np.convolve(b, b)[:k2] & 1
        b = np.convolve(a[:k2], b2)[:k2] & 1
        k = k2
    return b


def han_hfraction_direct(c, prec):
    """Han's H-fraction of F = sum c_n x^n over GF(2), applied literally:
    F = x^{k_0} / (1 + u_1(x) x - x^{k_0+k_1+2} / (1 + u_2(x) x - ...)), deg u_j <= k_{j-1}.
    Returns [(k_j, u_{j+1} as bit tuple)], a flag for termination (rational), and the
    number of quotients fully determined by the given precision."""
    G = np.asarray(c[:prec], dtype=np.int64)
    quotients = []
    terminated = False
    while True:
        nz = np.nonzero(G)[0]
        if len(nz) == 0:
            terminated = prec >= 64        # remainder identically zero to a margin: rational
            break
        k = int(nz[0])
        if prec < 2 * k + 2:
            break                                    # u_j needs D to degree k+1
        D = series_inverse_gf2(G[k:], prec - k)      # x^k / G, constant term 1
        u = tuple(int(x) for x in D[1:k + 2])        # u(x) x = D_1 x + ... + D_{k+1} x^{k+1}
        quotients.append((k, u))
        G = D[k + 2:]
        prec = prec - 2 * k - 2
    return quotients, terminated


def han_evaluate(quotients, prec):
    """Rebuild the series mod x^prec from an H-fraction (GF(2)), for the round-trip check."""
    G = np.zeros(prec, dtype=np.int64)
    for k, u in reversed(quotients):
        D = np.zeros(prec, dtype=np.int64)
        D[0] = 1
        for i, b in enumerate(u):
            if 1 + i < prec:
                D[1 + i] ^= b
        # D = 1 + u x - x^{k+2} G  (signs vanish mod 2)
        D[k + 2:] ^= G[:prec - k - 2]
        inv = series_inverse_gf2(D, prec)
        G = np.zeros(prec, dtype=np.int64)
        G[k:] = inv[:prec - k]
    return G


def hankel_rank_gf2(c, N):
    rows = [int("".join(str(int(c[i + j])) for j in range(N))[::-1], 2) if N else 0 for i in range(N)]
    return rank_gf2(rows)


def ultimate_period(ids, min_reps=3):
    """Smallest (preperiod, period) with ids[j] == ids[j+p] for all j >= preperiod, requiring
    at least min_reps periods inside the data; None if no period is found."""
    ids = np.asarray(ids)
    L = len(ids)
    for p in range(1, L // min_reps + 1):
        mism = np.nonzero(ids[:-p] != ids[p:])[0]
        q = int(mism[-1]) + 1 if len(mism) else 0
        if L - q >= min_reps * p:
            return q, p
    return None


def degree_stats(degs):
    degs = np.asarray(degs)
    m = len(degs)
    if m == 0:
        return {}
    maxd = int(degs.max())
    counts = {int(d): int((degs == d).sum()) for d in range(1, maxd + 1)}
    expected = {d: m * 2.0 ** (-d) for d in range(1, maxd + 1)}
    # chi-square with the tail pooled where expected < 5
    chi, dof, pooled_obs, pooled_exp = 0.0, 0, 0, 0.0
    for d in range(1, maxd + 1):
        if expected[d] >= 5 and pooled_exp == 0:
            chi += (counts[d] - expected[d]) ** 2 / expected[d]
            dof += 1
        else:
            pooled_obs += counts[d]
            pooled_exp += expected[d]
    tail_exp = m * 2.0 ** (-maxd)          # mass beyond maxd under the null
    pooled_exp += tail_exp
    if pooled_exp > 0:
        chi += (pooled_obs - pooled_exp) ** 2 / pooled_exp
        dof += 1
    dof -= 1
    z_mean = float((degs.mean() - 2.0) / np.sqrt(2.0 / m))   # geometric(1/2): variance 2
    p_max = float(1.0 - (1.0 - 2.0 ** (-(maxd - 1))) ** m)    # P(max of m null degrees >= maxd)
    return {"count": m, "mean_degree": float(degs.mean()), "null_mean": 2.0, "z_mean": round(z_mean, 3),
            "max_degree": maxd, "null_expected_max": float(np.log2(m)), "p_max_ge_observed": round(p_max, 4),
            "chi_square_p": round(chi2_sf(chi, dof), 4) if dof > 0 else None,
            "counts": counts, "expected_geometric": {d: round(v, 2) for d, v in expected.items()},
            "chi_square": round(chi, 3), "dof": dof}


def chi2_sf(x, k):
    """Upper tail of chi-square with k degrees of freedom: Q(k/2, x/2), Numerical Recipes gammq."""
    import math
    a, xx = k / 2.0, x / 2.0
    if xx <= 0:
        return 1.0
    gln = math.lgamma(a)
    if xx < a + 1:
        ap, s, d = a, 1.0 / a, 1.0 / a
        for _ in range(500):
            ap += 1
            d *= xx / ap
            s += d
            if abs(d) < abs(s) * 1e-14:
                break
        return 1.0 - s * math.exp(-xx + a * math.log(xx) - gln)
    b, c, d, h = xx + 1 - a, 1e300, 1.0 / (xx + 1 - a), 1.0 / (xx + 1 - a)
    for i in range(1, 500):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = 1e-300 if abs(d) < 1e-300 else d
        c = b + an / c
        c = 1e-300 if abs(c) < 1e-300 else c
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1) < 1e-14:
            break
    return math.exp(-xx + a * math.log(xx) - gln) * h


def thue_morse(T):
    n = np.arange(T)
    return np.array([bin(i).count("1") & 1 for i in n], dtype=np.uint8)


def paperfolding(T):
    out = np.zeros(T, dtype=np.uint8)
    for n in range(1, T + 1):
        m = n
        while m % 2 == 0:
            m //= 2
        out[n - 1] = 1 if m % 4 == 1 else 0
    return out


def period_doubling(T):
    out = np.zeros(T, dtype=np.uint8)
    for n in range(1, T + 1):
        m, v = n, 0
        while m % 2 == 0:
            m //= 2
            v += 1
        out[n - 1] = v & 1
    return out


def catalan_mod2(T):
    out = np.zeros(T, dtype=np.uint8)
    k = 1
    while k - 1 < T:
        out[k - 1] = 1
        k *= 2
    return out


def baum_sweet(T):
    out = np.zeros(T, dtype=np.uint8)
    out[0] = 1
    for n in range(1, T):
        s = bin(n)[2:]
        ok = all(len(run) % 2 == 0 for run in s.split("1") if run)
        out[n] = 1 if ok else 0
    return out


def lfsr(T, taps=(0, 3, 10, 15), L=16, seed=0xACE1):
    state = seed & ((1 << L) - 1)
    out = np.zeros(T, dtype=np.uint8)
    for i in range(T):
        out[i] = state & 1
        fb = 0
        for t in taps:
            fb ^= (state >> t) & 1
        state = (state >> 1) | (fb << (L - 1))
    return out


def probe2(terms, direct_prec, divisor_profile_path):
    results = {"terms": terms, "direct_precision": direct_prec, "series": {}}
    rng = np.random.default_rng(20261004)
    series = {
        "rule30_centre": centre_column(30, terms),
        "random_seed20261004": rng.integers(0, 2, terms, dtype=np.uint8),
        "thue_morse": thue_morse(terms),
        "catalan_mod2": catalan_mod2(terms),
        "paperfolding": paperfolding(terms),
        "period_doubling": period_doubling(terms),
        "baum_sweet": baum_sweet(terms),
        "lfsr16_rational": lfsr(terms),
    }
    c30 = series["rule30_centre"]
    assert [int(v) for v in c30[:256]] == centre_column_dict(30, 256), "centre column mismatch"
    for name, c in series.items():
        t0 = time.time()
        degs, polys, cert = euclid_hfraction(c)
        D = np.cumsum(degs)
        rec = {"n_quotients_truncated": len(degs), "n_certified": cert,
               "degrees_certified_head": [int(d) for d in degs[:120]],
               "stats_certified": degree_stats(degs[:cert]),
               "degrees_certified_full": [int(d) for d in degs[:cert]] if name == "rule30_centre" else None,
               "rational_detected": bool(max(degs) > terms // 2),
               "nonvanishing_hankel_orders_head": [int(x) for x in D[:60]]}
        # ultimate periodicity of the certified (degree, polynomial) sequence
        pairs = [(int(d), int(p)) for d, p in zip(degs[:cert], polys[:cert])]
        ids = np.unique(np.array([hash(p) for p in pairs]), return_inverse=True)[1]
        per = ultimate_period(ids)
        rec["ultimate_period_quotients"] = None if per is None else {"preperiod": per[0], "period": per[1]}
        per_d = ultimate_period(np.array(degs[:cert]))
        rec["ultimate_period_degrees"] = None if per_d is None else {"preperiod": per_d[0], "period": per_d[1]}
        # direct Han recursion at small precision, cross-checked
        hq, terminated = han_hfraction_direct(c, direct_prec)
        ks = [k for k, _ in hq]
        rec["direct_n_quotients"] = len(hq)
        rec["direct_terminated"] = terminated
        rec["direct_k_head"] = ks[:60]
        m = min(len(ks), len(degs))
        rec["direct_k_plus_1_equals_euclid_degree"] = bool([k + 1 for k in ks[:m]] == [int(d) for d in degs[:m]])
        rec["direct_compared_quotients"] = m
        rebuilt = han_evaluate(hq, direct_prec)
        used = int(sum(2 * k + 2 for k in ks))
        rec["direct_roundtrip_terms_checked"] = min(used, direct_prec)
        rec["direct_roundtrip_ok"] = bool(np.array_equal(rebuilt[:min(used, direct_prec)] & 1, c[:min(used, direct_prec)].astype(np.int64)))
        # brute-force Hankel ranks over GF(2) for N <= 200
        Nmax = 200
        brute_nonzero = [N for N in range(1, Nmax + 1) if hankel_rank_gf2(c, N) == N]
        pred = [int(x) for x in D if x <= Nmax]
        rec["hankel_bruteforce_N_max"] = Nmax
        rec["hankel_nonvanishing_matches_quotient_sums"] = brute_nonzero == pred
        rec["seconds"] = round(time.time() - t0, 2)
        results["series"][name] = rec
        print("P2", name, {k: v for k, v in rec.items() if not isinstance(v, (list, dict))}, flush=True)
    # cross-check against the hankel-lift divisor profile (Rule 30, N <= 65 from the table)
    with open(divisor_profile_path) as f:
        prof = json.load(f)
    degs, _, cert = euclid_hfraction(c30)
    D = set(int(x) for x in np.cumsum(degs))
    rows = []
    mismatches, rank_mismatches = [], []
    for e in prof["table"]:
        N = e["N"]
        if N > 65:
            continue
        pred_nonzero = N in D
        prof_nonzero = e["nullity"] == 0
        brute_rank = hankel_rank_gf2(c30, N)
        rows.append({"N": N, "profile_rank": e["rank"], "profile_nullity": e["nullity"],
                     "bruteforce_rank_gf2": brute_rank,
                     "hfraction_predicts_nonzero_det": pred_nonzero})
        if pred_nonzero != prof_nonzero:
            mismatches.append(N)
        if brute_rank != e["rank"]:
            rank_mismatches.append(N)
    results["divisor_profile_crosscheck"] = {
        "path": os.path.relpath(divisor_profile_path, HERE), "orders_compared": len(rows),
        "determinant_vanishing_mismatches": mismatches, "rank_mismatches": rank_mismatches, "rows": rows,
        "vanishing_orders_profile": [r["N"] for r in rows if r["profile_nullity"] > 0],
        "nonvanishing_orders_hfraction_le_65": sorted(x for x in D if x <= 65)}
    return results


# ----------------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nmax", type=int, default=12)
    ap.add_argument("--qmax", type=int, default=12)
    ap.add_argument("--svdmax", type=int, default=12)
    ap.add_argument("--terms", type=int, default=1 << 16)
    ap.add_argument("--direct", type=int, default=2048)
    ap.add_argument("--rules", type=str, default="30,86,90,150,110,54")
    ap.add_argument("--out", type=str, default=os.path.join(HERE, "p3_probes.json"))
    ap.add_argument("--skip1", action="store_true")
    ap.add_argument("--skip2", action="store_true")
    args = ap.parse_args()
    t0 = time.time()
    out = {"date": "2026-10-04", "args": vars(args)}
    if not args.skip1:
        t1 = time.time()
        out["probe1_prediction_matrix"] = probe1([int(r) for r in args.rules.split(",")], args.nmax, args.qmax, args.svdmax)
        out["probe1_seconds"] = round(time.time() - t1, 1)
    if not args.skip2:
        t1 = time.time()
        prof = os.path.join(HERE, "..", "hankel-lift", "divisor_profile_30_T128.json")
        out["probe2_hankel_continued_fraction"] = probe2(args.terms, args.direct, prof)
        out["probe2_seconds"] = round(time.time() - t1, 1)
    out["total_seconds"] = round(time.time() - t0, 1)
    with open(args.out, "w") as f:
        json.dump(out, f, indent=1)
    print("wrote", args.out, "in", out["total_seconds"], "s")


if __name__ == "__main__":
    main()
