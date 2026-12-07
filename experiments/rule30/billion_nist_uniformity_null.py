"""NIST's uniformity meta-test rejects a PERFECT COIN once K is large enough.

Supports the Test E reading in RESULTS-billion-distinguisher-battery.md.

SP 800-22's block protocol scores each subtest twice: a pass proportion at
alpha = 0.01, and the uniformity of the K p-values by chi-square on 10 equal
bins, referred to a fixed threshold (P_T >= 0.0001, i.e. chi2 <~ 31.4 on 9 df).

The pass proportion is sound at any K; `meta()` widens nothing and NIST's own
interval tightens as sqrt(K), which is the power this arm bought.

The uniformity chi-square is NOT sound at large K, and the reason is structural
rather than statistical. A subtest p-value computed on a 10^4-bit block is a
deterministic function of a LATTICE-valued statistic. Monobit is the clean case:
ones ~ Binomial(n, 1/2), so S = 2*ones - n is an even integer and
p = erfc(|S| / sqrt(2n)) takes finitely many values with unequal weights. Binned
into 10 equal bins those weights are not 0.1 each; call them q_i, fixed by n
alone and independent of K. The chi-square statistic then has expectation

    E[chi2] = K * sum_i (q_i - 0.1)^2 / 0.1  +  9

which GROWS LINEARLY IN K against a threshold that does not move. For any fixed
block size there is a K past which a perfect coin is rejected with certainty.

At n = 10^4 this file computes sum_i (q_i - 0.1)^2 / 0.1 exactly from the
binomial pmf, so the prediction is arithmetic, not simulation:

    K = 100     (a18)   E[chi2] ~   9.3   threshold 31.4   invisible
    K = 100,000 (here)  E[chi2] ~ 295.4   threshold 31.4   forced

which is why a18 saw nothing here and why a uniformity failure at K = 10^5 is a
statement about the meta-test, not about the sequence under it. The crossover K
is reported below.

    uv run python billion_nist_uniformity_null.py
"""

from __future__ import annotations

import json
import math
import pathlib

import numpy as np
from scipy.special import erfc
from scipy.stats import binom

BLOCK = 10_000
BINS = 10
P_T_FLOOR = 1e-4
KS = (100, 1_000, 10_000, 100_000, 1_000_000)


def monobit_bin_weights(n: int) -> np.ndarray:
    """Exact probability of each of the 10 p-value bins under a fair coin."""
    ones = np.arange(n + 1)
    w = binom.pmf(ones, n, 0.5)
    p = erfc(np.abs(2.0 * ones - n) / math.sqrt(2.0 * n))
    q = np.zeros(BINS)
    np.add.at(q, np.clip((p * BINS).astype(int), 0, BINS - 1), w)
    return q


def main() -> None:
    from scipy.special import gammaincc

    q = monobit_bin_weights(BLOCK)
    slope = float(((q - 0.1) ** 2 / 0.1).sum())          # per-block excess chi-square
    # chi2 threshold at P_T = 1e-4 on 9 df
    lo, hi = 0.0, 1e4
    for _ in range(200):
        mid = (lo + hi) / 2
        if gammaincc(4.5, mid / 2.0) > P_T_FLOOR:
            lo = mid
        else:
            hi = mid
    thr = (lo + hi) / 2
    k_cross = (thr - 9.0) / slope

    rows = [{"K": k, "expected_chi2_perfect_coin": k * slope + 9.0,
             "rejects_a_perfect_coin": bool(k * slope + 9.0 > thr)} for k in KS]

    out = {
        "schema": "rule30.nist-uniformity-null.v1",
        "block_bits": BLOCK, "bins": BINS,
        "exact_bin_weights_fair_coin": [float(x) for x in q],
        "max_abs_deviation_from_0.1": float(np.abs(q - 0.1).max()),
        "per_block_excess_chi2": slope,
        "chi2_threshold_at_P_T_1e-4_9df": thr,
        "crossover_K": k_cross,
        "rows": rows,
        "reading": (
            "The monobit p-value on a 10^4-bit block is a function of a lattice-valued "
            "statistic, so its 10-bin law is fixed and unequal. E[chi2] = K*slope + 9 "
            "against a threshold that does not move with K, so NIST's uniformity "
            "meta-test rejects a perfect coin for every K above the crossover. The pass "
            "proportion is unaffected and remains the sound half of the protocol."),
    }
    p = pathlib.Path(__file__).resolve().parent / "billion-nist"
    p.mkdir(parents=True, exist_ok=True)
    (p / "uniformity_null.json").write_text(json.dumps(out, indent=2) + "\n")
    print(f"per-block excess chi2 = {slope:.6e}; threshold {thr:.2f}; crossover K = {k_cross:.0f}")
    for r in rows:
        print(f"  K = {r['K']:>9d}   E[chi2] = {r['expected_chi2_perfect_coin']:>10.1f}   "
              f"rejects a perfect coin: {r['rejects_a_perfect_coin']}")


if __name__ == "__main__":
    main()
