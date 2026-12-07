"""Exact law of the longest zero run in M fair-coin flips, by dynamic programming over the
trailing run length, and the tail probabilities of its maximum over N independent samples."""
import math

import numpy as np


def longest_run_cdf(M, zmax):
    """F[z] = P(longest zero run of M fair flips <= z), z = 0..zmax."""
    F = np.zeros(zmax + 1)
    for z in range(zmax + 1):
        dp = np.zeros(z + 1)
        dp[0] = 1.0
        for _ in range(M):
            new = np.empty(z + 1)
            new[0] = dp.sum() * 0.5
            new[1:] = dp[:-1] * 0.5
            dp = new
        F[z] = dp.sum()
    return F


def max_law(F, N):
    """CDF of the maximum over N independent samples, its mean, and the modal value."""
    G = F ** N
    pmf = np.diff(np.concatenate([[0.0], G]))
    mean = float((np.arange(len(G)) * pmf).sum())
    return G, mean, int(pmf.argmax())


def ks_and_chi2(hist, F):
    """hist[z] = observed count of Z = z.  Returns (n, D, chi2, dof, p_chi2) against the law F,
    chi-square bins merged from both tails until every expected count is >= 5."""
    hist = np.asarray(hist, dtype=float)
    n = hist.sum()
    zmax = len(F) - 1
    obs = np.zeros(zmax + 1)
    obs[:min(len(hist), zmax + 1)] = hist[:zmax + 1]
    pmf = np.diff(np.concatenate([[0.0], F]))
    pmf[-1] += 1.0 - F[-1]
    exp = n * pmf
    F_emp = np.cumsum(obs) / n
    D = float(np.abs(F_emp - F).max())
    lo = 0
    while exp[:lo + 1].sum() < 5:
        lo += 1
    hi = zmax
    while exp[hi:].sum() < 5:
        hi -= 1
    o = [obs[:lo + 1].sum()] + obs[lo + 1:hi].tolist() + [obs[hi:].sum()]
    e = [exp[:lo + 1].sum()] + exp[lo + 1:hi].tolist() + [exp[hi:].sum()]
    o, e = np.array(o), np.array(e)
    chi2 = float(((o - e) ** 2 / e).sum())
    dof = len(o) - 1
    return int(n), D, chi2, dof, gammaincc(dof / 2.0, chi2 / 2.0), (lo, hi)


def gammaincc(a, x):
    """Regularized upper incomplete gamma Q(a, x) (Numerical Recipes series / continued fraction)."""
    if x <= 0:
        return 1.0
    gln = math.lgamma(a)
    if x < a + 1:
        ap, s, d = a, 1.0 / a, 1.0 / a
        for _ in range(10000):
            ap += 1
            d *= x / ap
            s += d
            if abs(d) < abs(s) * 1e-15:
                break
        return 1.0 - s * math.exp(-x + a * math.log(x) - gln)
    b = x + 1 - a
    c = 1e300
    d = 1.0 / b
    h = d
    for i in range(1, 10000):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = 1e-300 if abs(d) < 1e-300 else d
        c = b + an / c
        c = 1e-300 if abs(c) < 1e-300 else c
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1) < 1e-15:
            break
    return math.exp(-x + a * math.log(x) - gln) * h


def ks_pvalue(n, D):
    lam = (math.sqrt(n) + 0.12 + 0.11 / math.sqrt(n)) * D
    return 2 * sum((-1) ** (k - 1) * math.exp(-2 * k * k * lam * lam) for k in range(1, 200))
