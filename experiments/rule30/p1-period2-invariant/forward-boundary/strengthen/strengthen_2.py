"""Item 2: the fair-coin law as a test.  Exact distribution of the longest zero run of 4,096
fair flips against the empirical Z over the 31,779 distinct width-16 traces
(right_seed_margin.json per_seed.Z at distinct_first) and against the three nulls' histograms."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from faircoin import longest_run_cdf, ks_and_chi2, ks_pvalue, max_law  # noqa: E402

rec = json.load(open(os.path.join(HERE, "..", "right_seed_margin.json")))
M = rec["M"]
Z = np.array(rec["per_seed"]["Z"])
first = np.array(rec["per_seed"]["distinct_first"])
Zd = Z[first]
hist_d = np.bincount(Zd, minlength=64)[:64]
assert hist_d.tolist() == rec["hist"]["distinct"], "per_seed.Z at distinct_first != hist.distinct"
F = longest_run_cdf(M, 63)
pmf = np.diff(np.concatenate([[0.0], F]))
print(f"fair-coin law, M={M}: mean {float((np.arange(64) * pmf).sum()):.3f}, median {int(np.searchsorted(F, 0.5))}, "
      f"p90 {int(np.searchsorted(F, 0.9))}, p99 {int(np.searchsorted(F, 0.99))}; log2 M - 0.67 = {np.log2(M) - 0.67:.2f}")
print("z   :  " + " ".join(f"{z:6d}" for z in range(6, 30)))
print("pmf :  " + " ".join(f"{pmf[z]:6.4f}" for z in range(6, 30)))
print(f"{'sample':10s} {'n':>6s} {'KS D':>8s} {'KS p(asym)':>11s} {'chi2':>8s} {'dof':>4s} {'p':>9s}  bins  obs max  P(max>=obs | fair, n)")
out = {}
for name, hist in [("distinct", hist_d.tolist()), ("N1", rec["hist"]["N1"]), ("N2", rec["hist"]["N2"]), ("N3", rec["hist"]["N3"])]:
    n, D, chi2, dof, p, (lo, hi) = ks_and_chi2(hist, F)
    obsmax = max(z for z, c in enumerate(hist) if c)
    G, mean, mode = max_law(F, n)
    tail = 1.0 - G[obsmax - 1]
    print(f"{name:10s} {n:6d} {D:8.5f} {ks_pvalue(n, D):11.4f} {chi2:8.2f} {dof:4d} {p:9.4f}  [{lo},{hi}]  {obsmax:3d}      {tail:.3f} (mean max {mean:.2f}, mode {mode})")
    out[name] = dict(n=n, KS=D, KS_p_asymptotic=ks_pvalue(n, D), chi2=chi2, dof=dof, p=p, bins=(lo, hi), obs_max=obsmax,
                     p_max_at_least_obs=tail, fair_mean_max=mean, fair_mode_max=mode)
print("z    obs(distinct)  expected   (obs-exp)/sqrt(exp)")
n = len(Zd)
for z in range(6, 30):
    e = n * pmf[z]
    print(f"{z:3d}  {hist_d[z]:8d}  {e:10.1f}  {(hist_d[z] - e) / np.sqrt(e) if e > 0 else 0:+7.2f}")
json.dump(dict(M=M, law_cdf=F.tolist(), tests=out), open(os.path.join(HERE, "strengthen_2.json"), "w"), indent=1)
