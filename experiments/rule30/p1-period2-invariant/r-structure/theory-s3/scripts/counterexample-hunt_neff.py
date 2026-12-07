"""Effective number of independent deep trials per width, from the hunt_s3 logs.

For every exhaustive width the log carries the survivor profile n_j = #{K >= ceil(w/2) + j} and,
at the deep levels, the number D_j of distinct forced rho tails rho_ceil(w/2)..rho_(ceil(w/2)+j-1)
among the n_j survivors.  Seeds sharing a tail keep or lose the next (L1) condition together, so
the independent trials at level j are the D_j tails, not the n_j seeds.  N_eff(w) = max_j D_j 2^j
is the number of seeds that would give D_j tails under fair coins; the coin prediction for the
maximal free phase with N_eff trials is compared with the observed free(w).

usage: counterexample-hunt_neff.py log1 [log2 ...]
"""
import math
import re
import sys

import numpy as np


def coin_tail(N, f):
    return 1.0 if f <= 0 else -math.expm1(N * math.log1p(-(2.0 ** -f)))


def coin_emax(N):
    return sum(coin_tail(N, f) for f in range(1, 400))


def parse(paths):
    rows = {}
    for p in paths:
        lines = open(p).read().splitlines()
        exhaustive = True          # census rows precede the "(ii)" header; extension logs are all census
        for i, ln in enumerate(lines):
            if ln.startswith("(ii)") or ln.startswith("(iii"):
                exhaustive = False
            m = re.match(r"w=\s*(\d+) \| seeds=\s*(\d+) N_w=\s*(\d+) \| M\(w\)=\s*(-?\d+) free=\s*(-?\d+) K-w=\s*(-?\d+)", ln)
            if not m:
                continue
            w, seeds, Nw, M, free, kmw = map(int, m.groups())
            prof = deep = None
            for ln2 in lines[i + 1:i + 3]:
                if "profile [" in ln2:
                    prof = [int(x) for x in re.findall(r"\d+", ln2.split("profile")[1])]
                if "deep levels" in ln2:
                    deep = [tuple(map(int, t)) for t in re.findall(r"(\d+):(\d+)/(\d+)", ln2)]
            key = (w, "exh" if exhaustive else "sam")
            rows[key] = dict(w=w, seeds=seeds, Nw=Nw, M=M, free=free, kmw=kmw, prof=prof, deep=deep)
    return rows


def main():
    rows = parse(sys.argv[1:])
    print("exhaustive widths: w | N_w | free(w) | coin E[max|N_w] | first unsaturated deep level j: n_j / D_j (2^j >= 4 D_j) | "
          "multiplicity n_j/D_j | N_eff = D_j 2^j | log2 N_eff | log2(N_w/N_eff) | coin E[max|N_eff] | halving ratios at the deep levels")
    fit_w, fit_neff, fit_free, fit_nw = [], [], [], []
    for (w, kind), r in sorted(rows.items()):
        if kind != "exh" or not r["deep"]:
            continue
        deep = r["deep"]
        unsat = [(j, n, d) for j, n, d in deep if (1 << j) >= 4 * d and n >= 4 * d]
        if not unsat:
            continue
        jn, nn, dn = unsat[0]
        neff = dn * (1 << jn)
        prof = r["prof"]
        ratios = " ".join(f"{prof[k + 1] / prof[k]:.2f}" for k in range(max(0, len(prof) - 9), len(prof) - 1))
        print(f"  w={w:3d} | N_w={r['Nw']:10d} | free={r['free']:3d} | {coin_emax(r['Nw']):5.2f} | j={jn:2d}: {nn:6d}/{dn:4d} | "
              f"mult={nn / dn:5.1f} | N_eff={neff:9d} | {math.log2(neff):5.2f} | {math.log2(r['Nw'] / neff):4.2f} | {coin_emax(neff):5.2f} | {ratios}")
        if w >= 40:
            fit_w.append(w)
            fit_neff.append(math.log2(neff))
            fit_free.append(r["free"])
            fit_nw.append(math.log2(r["Nw"]))
    if len(fit_w) >= 3:
        a = np.polyfit(fit_w, fit_neff, 1)
        b = np.polyfit(fit_w, fit_free, 1)
        c = np.polyfit(fit_w, fit_nw, 1)
        d = np.polyfit(fit_w, [f - w for f, w in zip(fit_free, [0] * len(fit_w))], 1)
        kmw = [r["kmw"] for (w, kind), r in sorted(rows.items()) if kind == "exh" and w >= 40 and r["deep"]]
        print(f"fits on w = {fit_w[0]}..{fit_w[-1]}: log2 N_eff = {a[0]:.3f} w {a[1]:+.2f}; free(w) = {b[0]:.3f} w {b[1]:+.2f}; "
              f"log2 N_w = {c[0]:.3f} w {c[1]:+.2f}")
        resid = [f - coin_emax(2 ** n) for f, n in zip(fit_free, fit_neff)]
        print(f"observed free minus coin E[max | N_eff]: mean {np.mean(resid):+.2f}, sd {np.std(resid):.2f}, values {[round(x, 1) for x in resid]}")
        resid2 = [f - coin_emax(2 ** n) for f, n in zip(fit_free, fit_nw)]
        print(f"observed free minus coin E[max | N_w]:   mean {np.mean(resid2):+.2f}, sd {np.std(resid2):.2f}")
        slope_se = 1.9 / math.sqrt(sum((x - np.mean(fit_w)) ** 2 for x in fit_w))
        print(f"slope standard error for a coin max with sd 1.9 per width: {slope_se:.3f}")


if __name__ == "__main__":
    main()
