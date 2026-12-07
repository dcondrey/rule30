"""Per-lag drift of dyadic-lag correlations, and dyadic lags above 2^20.

Pre-registered in PREREGISTRATION-dyadic-lag-perlag-drift.md. The committed run
`dyadic_lag_drift.py` reported the drift of the MAXIMUM over the dyadic family,
which is blind to a single lag climbing beneath it, and stopped at h <= 2^20.

Tier A asks whether the per-lag slope distribution over the dyadic family
differs from the matched non-dyadic control family, on the same eight rungs and
the same 422 lags. Tier B asks the specialness and persistence questions at the
66 dyadic lags in (2^20, 2^23], which no prior run has looked at, on the five
rungs that leave those lags a span of at least 3N/4.

The loader, lag enumeration, control draw and exact-integer correlation are
imported from dyadic_lag_drift so the two runs cannot drift apart in their
definitions. Reads the existing wdr_billion.bin cache; computes nothing it does
not report.
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib

import numpy as np

from dyadic_lag_drift import (
    LAG_LIMIT,
    SEED,
    WITNESS,
    CACHE,
    PAYLOAD_OFFSET,
    control_lags,
    correlations,
    dyadic_lags,
    load_centre,
    spread,
)

TIER_A_RUNGS = tuple(1 << e for e in range(22, 30))
TIER_B_RUNGS = tuple(1 << e for e in range(25, 30))
TIER_B_LIMIT = 1 << 23
TIER_B_SEED = 1
PERMUTATION_SEED = 2
PERMUTATIONS = 100_000
LOG_FLOOR = 2.0**-30
EXCEEDANCE_KILL = 7
PERMUTATION_ALPHA = 0.01


def tier_b_lags() -> list[int]:
    return [h for h in dyadic_lags(TIER_B_LIMIT) if h > LAG_LIMIT]


def tier_b_controls(count: int, excluded: set[int]) -> list[int]:
    """Non-dyadic lags drawn from the tier-B interval only, seeded separately."""
    rng = np.random.default_rng(TIER_B_SEED)
    picked: set[int] = set()
    while len(picked) < count:
        for value in rng.integers(LAG_LIMIT + 1, TIER_B_LIMIT + 1, size=count * 2):
            candidate = int(value)
            if candidate not in excluded:
                picked.add(candidate)
            if len(picked) == count:
                break
    return sorted(picked)


def theil_sen(xs: list[float], ys: list[float]) -> float:
    """Median of the pairwise slopes.

    Least squares on log2 |R| is dominated by any rung where the correlation
    lands near zero, which is a real possibility at an exact integer count.
    """
    pairwise = [
        (ys[j] - ys[i]) / (xs[j] - xs[i])
        for i in range(len(xs))
        for j in range(i + 1, len(xs))
    ]
    return float(np.median(pairwise))


def per_lag_slopes(
    series: dict[int, list[float]], rungs: tuple[int, ...]
) -> tuple[dict[int, float], dict[int, float], int]:
    """Theil-Sen and OLS slope of log2 |R_N(h)| against log2 N, per lag."""
    xs = [math.log2(n) for n in rungs]
    roots = [math.sqrt(n) for n in rungs]
    sen: dict[int, float] = {}
    ols: dict[int, float] = {}
    floored = 0
    for lag, values in series.items():
        magnitudes = []
        for root, value in zip(roots, values):
            magnitude = root * abs(value)
            if magnitude < LOG_FLOOR:
                magnitude = LOG_FLOOR
                floored += 1
            magnitudes.append(magnitude)
        ys = [math.log2(m) for m in magnitudes]
        sen[lag] = theil_sen(xs, ys)
        ols[lag] = float(np.polyfit(xs, ys, 1)[0])
    return sen, ols, floored


def permutation_median_shift(
    dyadic: list[float], control: list[float]
) -> dict:
    """Two-sided label-permutation p-value for the difference of medians."""
    pooled = np.concatenate([np.asarray(dyadic), np.asarray(control)])
    cut = len(dyadic)
    observed = float(np.median(dyadic) - np.median(control))
    rng = np.random.default_rng(PERMUTATION_SEED)
    extreme = 0
    block = 1000
    for start in range(0, PERMUTATIONS, block):
        size = min(block, PERMUTATIONS - start)
        matrix = rng.permuted(np.tile(pooled, (size, 1)), axis=1)
        shifts = np.median(matrix[:, :cut], axis=1) - np.median(matrix[:, cut:], axis=1)
        extreme += int(np.count_nonzero(np.abs(shifts) >= abs(observed)))
    p_value = (extreme + 1) / (PERMUTATIONS + 1)
    return {
        "observed_median_shift": observed,
        "permutations": PERMUTATIONS,
        "seed": PERMUTATION_SEED,
        "two_sided_p": p_value,
        "fired": p_value <= PERMUTATION_ALPHA,
    }


def measure(
    bits: np.ndarray, rungs: tuple[int, ...], lags: list[int], controls: list[int]
) -> tuple[list[dict], dict[int, list[float]], dict[int, list[float]]]:
    """Walk the ladder once, keeping every per-lag series for both families."""
    dyadic_series = {h: [] for h in lags}
    control_series = {h: [] for h in controls}
    rows = []
    for n in rungs:
        prefix = bits[:n]
        root = math.sqrt(n)
        scratch = np.empty(n, dtype=bool)
        dyadic = correlations(prefix, lags, scratch)
        control = correlations(prefix, controls, scratch)
        del scratch
        for h, value in dyadic.items():
            dyadic_series[h].append(value)
        for h, value in control.items():
            control_series[h].append(value)
        worst = max(dyadic, key=lambda h: abs(dyadic[h]))
        rows.append({
            "N": n,
            "dyadic_normalized": spread([abs(root * v) for v in dyadic.values()]),
            "control_normalized": spread([abs(root * v) for v in control.values()]),
            "dyadic_raw_max_abs": float(max(abs(v) for v in dyadic.values())),
            "control_raw_max_abs": float(max(abs(v) for v in control.values())),
            "argmax_lag": int(worst),
            "argmax_normalized": float(root * dyadic[worst]),
        })
    return rows, dyadic_series, control_series


def largest(sen: dict[int, float], series: dict[int, list[float]], count: int) -> list[dict]:
    ranked = sorted(sen, key=lambda h: -sen[h])[:count]
    return [
        {"lag": int(h), "theil_sen_slope": sen[h],
         "series": [float(v) for v in series[h]]}
        for h in ranked
    ]


def build_report() -> dict:
    lags_a = dyadic_lags(LAG_LIMIT)
    controls_a = control_lags(len(lags_a), LAG_LIMIT, set(lags_a))
    lags_b = tier_b_lags()
    controls_b = tier_b_controls(len(lags_b), set(lags_b))
    bits, digest = load_centre(TIER_A_RUNGS[-1])

    rows_a, dyadic_a, control_a = measure(bits, TIER_A_RUNGS, lags_a, controls_a)
    sen_a, ols_a, floored_dyadic = per_lag_slopes(dyadic_a, TIER_A_RUNGS)
    sen_ca, ols_ca, floored_control = per_lag_slopes(control_a, TIER_A_RUNGS)

    control_ceiling = max(sen_ca.values())
    exceeding = sorted((h for h in lags_a if sen_a[h] > control_ceiling),
                       key=lambda h: -sen_a[h])
    permutation = permutation_median_shift(
        [sen_a[h] for h in lags_a], [sen_ca[h] for h in controls_a])

    rows_b, dyadic_b, control_b = measure(bits, TIER_B_RUNGS, lags_b, controls_b)
    sen_b, ols_b, floored_b = per_lag_slopes(dyadic_b, TIER_B_RUNGS)
    sen_cb, _, floored_cb = per_lag_slopes(control_b, TIER_B_RUNGS)

    top_b = rows_b[-1]
    ratio_b = top_b["dyadic_normalized"]["max"] / top_b["control_normalized"]["max"]
    persistent_b = sorted(
        (h for h in lags_b if all(abs(dyadic_b[h][-i]) > 1e-3 for i in (1, 2, 3))),
        key=lambda h: -abs(dyadic_b[h][-1]))

    return {
        "schema_version": 1,
        "preregistration": "PREREGISTRATION-dyadic-lag-perlag-drift.md",
        "question": (
            "per-lag drift of sqrt(N)*C_N(h)/(N-h) over D against matched controls, "
            "and specialness/persistence at dyadic lags in (2^20, 2^23]"
        ),
        "supersedes_nothing": (
            "dyadic-lag-drift.json stands unchanged; this run adds the per-lag view "
            "that a maximum cannot show, and a lag range that run did not reach"
        ),
        "source": {"cache": CACHE.name, "payload_offset": PAYLOAD_OFFSET,
                   "used_payload_sha256": digest, "witness_prefix_checked": WITNESS},
        "seeds": {"control_draw_tier_a": SEED, "control_draw_tier_b": TIER_B_SEED,
                  "permutation": PERMUTATION_SEED},
        "tier_a": {
            "lag_limit": LAG_LIMIT,
            "rungs": list(TIER_A_RUNGS),
            "dyadic_lag_count": len(lags_a),
            "control_lag_count": len(controls_a),
            "ladder": rows_a,
            "slope_statistic": "Theil-Sen on log2|R_N(h)| vs log2 N; OLS reported alongside",
            "log_floor": LOG_FLOOR,
            "floored_cells": {"dyadic": floored_dyadic, "control": floored_control},
            "dyadic_theil_sen": spread(list(sen_a.values())),
            "control_theil_sen": spread(list(sen_ca.values())),
            "dyadic_ols": spread(list(ols_a.values())),
            "control_ols": spread(list(ols_ca.values())),
            "largest_ten_dyadic": largest(sen_a, dyadic_a, 10),
            "largest_ten_control": largest(sen_ca, control_a, 10),
        },
        "tier_b": {
            "lag_range": [LAG_LIMIT + 1, TIER_B_LIMIT],
            "rungs": list(TIER_B_RUNGS),
            "dyadic_lag_count": len(lags_b),
            "control_lag_count": len(controls_b),
            "smallest_lag": int(min(lags_b)),
            "largest_lag": int(max(lags_b)),
            "ladder": rows_b,
            "floored_cells": {"dyadic": floored_b, "control": floored_cb},
            "dyadic_theil_sen_descriptive": spread(list(sen_b.values())),
            "control_theil_sen_descriptive": spread(list(sen_cb.values())),
            "slope_caveat": (
                "five rungs give regressor sum of squares 10 against tier A's 42, so these "
                "slopes carry roughly twice the sampling spread; descriptive only, no kill "
                "is registered on them"
            ),
        },
        "kills": {
            "K4_exceedance_count": len(exceeding),
            "K4_control_slope_ceiling": float(control_ceiling),
            "K4_exceeding_lags": [int(h) for h in exceeding[:20]],
            "K4_threshold": EXCEEDANCE_KILL,
            "K4_fired": len(exceeding) >= EXCEEDANCE_KILL,
            "K5_permutation": permutation,
            "K5_fired": permutation["fired"],
            "K6_extended_dyadic_over_control_ratio": float(ratio_b),
            "K6_fired": ratio_b > 2.0,
            "K7_persistent_extended_lags": [int(h) for h in persistent_b],
            "K7_fired": bool(persistent_b),
        },
        "interpretation": (
            "A null outcome is consistent with the pre-registered hypothesis and is NOT "
            "evidence that it is true: the hypothesis is asymptotic and this measurement is "
            "finite. Nested prefixes are not independent of one another, and all 422 tier-A "
            "lags are evaluated on one sequence, so K4 and K5 are screens for a gross "
            "difference between the two lag families, calibrated under exchangeability of "
            "those families, and their p-value is not a test of the asymptotic claim. The "
            "level of the correlations is validation of a settled empirical fact, not a "
            "finding."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=pathlib.Path, help="also write the JSON report here")
    arguments = parser.parse_args()
    report = json.dumps(build_report(), indent=2, sort_keys=True) + "\n"
    if arguments.output is not None:
        arguments.output.write_text(report, encoding="utf-8")
    print(report, end="")


if __name__ == "__main__":
    main()
