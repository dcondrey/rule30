"""Fixed-window relative loss restricted by block count: seed, fair-coin null, controls.

rho_l(k,j) = (E_j - 2^(-l) E_(j+l)) / E_j on j + l <= k, fine block count b = 2^(k-j)
(the object of verify_fixed_window.py / extended_domain_minima.py, unchanged).
Restriction: b >= B (primary) or coarse count b / 2^l >= B (secondary).

Null: i.i.d. fair signs. Disjoint block sums of i.i.d. fair signs are independent,
each 2 Binomial(2^j0, 1/2) - 2^j0, so drawing the 2^(k-j0) block sums at level
j0 = max(0, k - LOGBMAX) and merging upward reproduces the exact joint law of
E_(k,j) for every j >= j0, i.e. every b <= 2^LOGBMAX. Four full-bit fair seeds are
an exact check of that shortcut. Pairs with b > 2^LOGBMAX are compared separately.
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.special import betainc

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "fixed-window-recurrence"))

KMAX = 28
LOGBMAX = 14
LS = (1, 2, 3, 4)
BS = (4, 8, 16, 32, 64, 128)
NNULL = 2000
RNG_SEED = 20261012


def rho_table(E_by_k, kmin=1):
    """{(l, k, logb): Fraction rho} over j + l <= k with E_j > 0; degenerate pairs listed."""
    out, degenerate = {}, []
    for k, E in E_by_k.items():
        for l in LS:
            for j in range(0, k - l + 1):
                if E[j] is None or E[j + l] is None:
                    continue
                if E[j] == 0:
                    degenerate.append((l, k, j))
                    continue
                out[(l, k, k - j)] = Fraction(E[j] * (1 << l) - E[j + l], E[j] << l)
    return out, degenerate


def restricted_min(rho, l, B, coarse=False, bmax_log=None):
    best = None
    for (ll, k, lb), r in rho.items():
        if ll != l:
            continue
        cnt = lb - l if coarse else lb
        if (1 << cnt) < B or (bmax_log is not None and lb > bmax_log):
            continue
        if best is None or r < best[0]:
            best = (r, k, k - lb)
    return best


def energies_np(z):
    """Exact E_0..E_k for a +-1 int64 vector of length 2^k."""
    out = []
    s = z.astype(np.int64)
    while True:
        out.append(int(np.dot(s, s)))
        if s.size == 1:
            return out
        s = s[0::2] + s[1::2]


# ---------- null ----------
def null_rho(nseeds, rng):
    """rho arrays: dict (l, k, logb) -> float array over seeds, for logb <= LOGBMAX."""
    out = {}
    for k in range(1, KMAX + 1):
        j0 = max(0, k - LOGBMAX)
        nb = 1 << (k - j0)
        S = 2 * rng.binomial(1 << j0, 0.5, size=(nseeds, nb)).astype(np.int64) - (1 << j0)
        E = {}
        lvl = j0
        while True:
            E[lvl] = np.einsum("ij,ij->i", S, S).astype(np.float64)
            if S.shape[1] == 1:
                break
            S = S[:, 0::2] + S[:, 1::2]
            lvl += 1
        for l in LS:
            for j in range(j0, k - l + 1):
                with np.errstate(divide="ignore", invalid="ignore"):
                    r = 1.0 - E[j + l] / (E[j] * (1 << l))
                r[E[j] == 0] = np.nan
                out[(l, k, k - j)] = r
    return out


def null_restricted_min(nr, l, B, coarse=False, kmax=KMAX):
    arrs = [v for (ll, k, lb), v in nr.items()
            if ll == l and k <= kmax and (1 << (lb - l if coarse else lb)) >= B]
    return np.nanmin(np.vstack(arrs), axis=0)


# ---------- controls ----------
RULE_STEP = {
    30: lambda L, C, R: L ^ (C | R),
    90: lambda L, C, R: L ^ R,
    150: lambda L, C, R: L ^ C ^ R,
    210: lambda L, C, R: L ^ (R & ~C),
}


def ca_centre(rule, steps):
    """Centre column of an elementary CA from a singleton; bit p is cell p - off,
    row << 1 brings the left neighbour. Formulas checked against ca_centre_naive."""
    off = steps + 2
    row = 1 << off
    out = bytearray(steps)
    f = RULE_STEP[rule]
    for t in range(steps):
        out[t] = (row >> off) & 1
        row = f(row << 1, row, row >> 1)
    return bytes(out)


def ca_centre_naive(rule, steps):
    w = 2 * steps + 3
    row = [0] * w
    row[steps + 1] = 1
    out = []
    for _ in range(steps):
        out.append(row[steps + 1])
        row = [0] + [(rule >> (4 * row[i - 1] + 2 * row[i] + row[i + 1])) & 1
                     for i in range(1, w - 1)] + [0]
    return bytes(out)


def shells_from_column(col, kmax):
    col = np.frombuffer(col, dtype=np.uint8)
    return {k: energies_np(1 - 2 * col[1 << k:1 << (k + 1)].astype(np.int64))
            for k in range(1, kmax + 1)}


def shells_from_generator(gen, kmax):
    return {k: energies_np(gen(k)) for k in range(1, kmax + 1)}


def main():
    rng = np.random.default_rng(RNG_SEED)
    seed_E = {s["k"]: s["E"] for s in json.loads((HERE / "seed-energies.json").read_text())["shells"]}
    rho, degen = rho_table(seed_E)
    report = {"scope": "k <= 28 seed shells; finite data; no uniform claim", "rng_seed": RNG_SEED,
              "null_seeds": NNULL, "null_logb_max": LOGBMAX}

    # 1. reproduction with the existing code path and with this implementation
    import extended_domain_minima as edm
    stored = json.loads(edm.DATA.read_text())["shells"]
    ext = edm.minima(stored, lambda k, ell: k - ell)
    res = edm.minima(stored, lambda k, ell: k // 2 - ell)
    assert Fraction(res[2]["min"]) == Fraction(5, 8) and tuple(res[2]["at"]) == (6, 0)
    assert Fraction(ext[2]["min"]) == Fraction(19, 188) and tuple(ext[2]["at"]) == (9, 7)
    mine_res = min((r, k, k - lb) for (l, k, lb), r in rho.items() if l == 2 and k - lb + 2 <= k // 2)
    mine_ext = min((r, k, k - lb) for (l, k, lb), r in rho.items() if l == 2)
    assert mine_res == (Fraction(5, 8), 6, 0) and mine_ext == (Fraction(19, 188), 9, 7)
    for l in (3, 4):
        assert min(r for (ll, k, lb), r in rho.items() if ll == l) == Fraction(ext[l]["min"])
    from center_column import center_column
    cc = center_column(1024)
    z = [1 - 2 * b for b in cc[512:1024]]
    blk = lambda j: [sum(z[i:i + (1 << j)]) for i in range(0, 512, 1 << j)]
    E7 = sum(v * v for v in blk(7))
    E9 = sum(v * v for v in blk(9))
    assert Fraction(4 * E7 - E9, 4 * E7) == Fraction(19, 188)
    report["reproduction"] = {
        "existing_code": {"l2_restricted": "5/8 at (6,0)", "l2_extended": "19/188 at (9,7)"},
        "this_implementation": "same values from wdr-derived E arrays",
        "brute_force_9_7": {"block_sums_j7": blk(7), "E7": E7, "E9": E9, "rho": "19/188"},
    }
    print("reproduction ok: 5/8 at (6,0); 19/188 at (9,7); block sums at (9,7):", blk(7), flush=True)

    # 2. seed tables
    per_b = {}
    for l in LS:
        for lb in range(l, KMAX + 1):
            vals = {k: r for (ll, k, b), r in rho.items() if ll == l and b == lb}
            if vals:
                kmin = min(vals, key=lambda k: vals[k])
                per_b[(l, lb)] = (vals[kmin], kmin, len(vals))
    restricted = {}
    for coarse in (False, True):
        for l in LS:
            for B in BS:
                m = restricted_min(rho, l, B, coarse)
                restricted[(coarse, l, B)] = m

    # per-k minima, l = 2, by B (where dips stop)
    perk = {}
    for l in LS:
        for B in BS:
            row = {}
            for k in range(1, KMAX + 1):
                sub = [r for (ll, kk, lb), r in rho.items() if ll == l and kk == k and (1 << lb) >= B]
                if sub:
                    row[k] = float(min(sub))
            perk[(l, B)] = row

    # 3. null
    nr = null_rho(NNULL, rng)
    null_cmp = {}
    for coarse in (False, True):
        for l in LS:
            for B in BS:
                nm = null_restricted_min(nr, l, B, coarse)
                sm = restricted_min(rho, l, B, coarse, bmax_log=LOGBMAX)
                big = None
                for (ll, k, lb), r in rho.items():
                    if ll == l and lb > LOGBMAX and (big is None or r < big):
                        big = r
                null_cmp[(coarse, l, B)] = {
                    "seed_min_b_le_2^14": str(sm[0]), "seed_min_float": round(float(sm[0]), 6),
                    "at": [sm[1], sm[2]],
                    "seed_min_b_gt_2^14": round(float(big), 6) if big is not None else None,
                    "null_q05": round(float(np.quantile(nm, 0.05)), 6),
                    "null_median": round(float(np.median(nm)), 6),
                    "null_q95": round(float(np.quantile(nm, 0.95)), 6),
                    "seed_percentile": round(float(np.mean(nm <= float(sm[0]))), 4),
                }
    per_b_cmp = {}
    for l in LS:
        for lb in range(l, LOGBMAX + 1):
            arrs = [v for (ll, k, b), v in nr.items() if ll == l and b == lb]
            nm = np.nanmin(np.vstack(arrs), axis=0)
            sm = per_b[(l, lb)]
            a, bb = (1 << lb) * (1 - 2.0 ** -l) / 2, (1 << lb) * 2.0 ** -l / 2
            per_b_cmp[(l, lb)] = {
                "b": 1 << lb, "pairs": sm[2], "seed_min": round(float(sm[0]), 6), "at_k": sm[1],
                "null_median_min": round(float(np.median(nm)), 6),
                "null_q05": round(float(np.quantile(nm, 0.05)), 6),
                "null_q95": round(float(np.quantile(nm, 0.95)), 6),
                "seed_percentile": round(float(np.mean(nm <= float(sm[0]))), 4),
                "gaussian_beta_cdf_at_seed_min": float(betainc(a, bb, float(sm[0]))),
            }
    # PIT: seed rho rank among null rho at the same (l, k, b)
    pit = {}
    for l in LS:
        ps = []
        for (ll, k, lb), v in nr.items():
            if ll != l or (l, k, lb) not in rho or lb > LOGBMAX or k - lb < 4:
                continue
            ps.append(float(np.nanmean(v <= float(rho[(l, k, lb)]))))
        ps = np.sort(np.array(ps))
        n = ps.size
        ks = float(np.max(np.maximum(np.arange(1, n + 1) / n - ps, ps - np.arange(n) / n)))
        pit[l] = {"pairs": n, "mean_p": round(float(ps.mean()), 4), "frac_p_lt_0.05": round(float(np.mean(ps < 0.05)), 4),
                  "frac_p_gt_0.95": round(float(np.mean(ps > 0.95)), 4), "ks_distance": round(ks, 4)}

    # 4. controls
    for rule in (30, 90, 150, 210):
        assert ca_centre(rule, 80) == ca_centre_naive(rule, 80), rule
    assert ca_centre(30, 1 << 13) == bytes(center_column(1 << 13))
    CK = 18
    controls = {}
    ctl_E = {}
    for rule in (90, 150, 210):
        ctl_E[f"rule{rule}_singleton"] = shells_from_column(ca_centre(rule, 1 << (CK + 1)), CK)
    SK = 24
    full = np.random.default_rng(RNG_SEED + 1)
    ctl_E["biased_p0.6"] = shells_from_generator(
        lambda k: np.where(full.random(1 << k) < 0.6, -1, 1), SK)
    ctl_E["periodic_110"] = shells_from_generator(
        lambda k: 1 - 2 * np.array([1, 1, 0], dtype=np.int64)[np.arange(1 << k, 1 << (k + 1)) % 3], SK)

    def balanced(k):
        h = 1 << (3 * k // 4)
        return np.tile(np.r_[np.ones(h, np.int64), -np.ones(h, np.int64)], (1 << k) // (2 * h)) if 2 * h <= (1 << k) \
            else np.r_[np.ones(1 << (k - 1), np.int64), -np.ones(1 << (k - 1), np.int64)]
    ctl_E["balanced_runs_H_2^floor(3k/4)"] = shells_from_generator(balanced, SK)
    for s in range(4):
        g = np.random.default_rng(RNG_SEED + 100 + s)
        ctl_E[f"fair_fullbit_seed{s}"] = shells_from_generator(
            lambda k: 1 - 2 * g.integers(0, 2, size=1 << k, dtype=np.int64), SK)
    for name, Eb in ctl_E.items():
        r, dg = rho_table(Eb)
        kk = max(Eb)
        entry = {"kmax": kk, "degenerate_pairs": len(dg), "restricted_min": {}, "min_at_kmax": {}}
        for l in LS:
            for B in BS:
                m = restricted_min(r, l, B)
                lastk = [v for (ll, k, lb), v in r.items() if ll == l and k == kk and (1 << lb) >= B]
                entry["restricted_min"][f"l{l}_B{B}"] = None if m is None else round(float(m[0]), 6)
                entry["min_at_kmax"][f"l{l}_B{B}"] = round(float(min(lastk)), 6) if lastk else None
                if name.startswith("fair_fullbit"):
                    nm = null_restricted_min(nr, l, B, kmax=kk)
                    sm = restricted_min(r, l, B, bmax_log=LOGBMAX)
                    entry.setdefault("percentile_in_null", {})[f"l{l}_B{B}"] = round(float(np.mean(nm <= float(sm[0]))), 4)
        controls[name] = entry

    def key(t):
        return "_".join(str(x) for x in t)
    report["seed_degenerate_pairs"] = degen
    report["seed_per_b_min_vs_null"] = {key(k): v for k, v in per_b_cmp.items()}
    report["seed_restricted_min_vs_null"] = {("coarse_" if k[0] else "fine_") + f"l{k[1]}_B{k[2]}": v
                                             for k, v in null_cmp.items()}
    report["seed_per_k_restricted_min"] = {f"l{l}_B{B}": v for (l, B), v in perk.items()}
    report["pit_vs_null_k_minus_logb_ge_4"] = pit
    report["controls"] = controls
    (HERE / "blockcount-minima.json").write_text(json.dumps(report, indent=1) + "\n")

    print("\nseed restricted minima (fine count b >= B), b <= 2^14 part vs null of 2000 fair seeds")
    print("l  B    seed_min   at(k,j)   b>2^14min  null_q05  null_med  null_q95  pct")
    for (coarse, l, B), v in null_cmp.items():
        if coarse:
            continue
        print(f"{l}  {B:<4} {v['seed_min_float']:<10} {str(tuple(v['at'])):<9} {v['seed_min_b_gt_2^14']!s:<10} "
              f"{v['null_q05']:<9} {v['null_median']:<9} {v['null_q95']:<9} {v['seed_percentile']}")
    print("\ncoarse count b/2^l >= B")
    for (coarse, l, B), v in null_cmp.items():
        if coarse:
            print(f"{l}  {B:<4} {v['seed_min_float']:<10} {str(tuple(v['at'])):<9} "
                  f"{v['null_q05']:<9} {v['null_median']:<9} {v['null_q95']:<9} {v['seed_percentile']}")
    print("\nper exact block count b: seed min over k vs null min")
    print("l  b      pairs seed_min  at_k null_q05  null_med  null_q95  pct    betaCDF")
    for (l, lb), v in per_b_cmp.items():
        print(f"{l}  {v['b']:<6} {v['pairs']:<5} {v['seed_min']:<9} {v['at_k']:<4} {v['null_q05']:<9} "
              f"{v['null_median_min']:<9} {v['null_q95']:<9} {v['seed_percentile']:<6} {v['gaussian_beta_cdf_at_seed_min']:.4f}")
    print("\nPIT of seed rho among null rho, pairs with j >= 4:", json.dumps(pit))
    print("\nper-k restricted minimum, l=2:")
    for B in BS:
        row = perk[(2, B)]
        print(f"B={B:<4}", " ".join(f"{row[k]:.3f}" if k in row else "  -  " for k in range(3, KMAX + 1)))
    print("\ncontrols:")
    for name, e in controls.items():
        print(name, json.dumps(e))


if __name__ == "__main__":
    main()
