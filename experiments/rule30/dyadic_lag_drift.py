"""Drift of dyadic-lag correlations on the Rule 30 centre column.

Pre-registered in PREREGISTRATION-dyadic-lag-drift.md. The question is not the
LEVEL of the correlations, which is a settled empirical fact, but whether the
normalized deviation

    R_N(h) = sqrt(N) * C_N(h) / (N - h)

drifts with N on the dyadic lag family D = {2^a - 2^b}, which is the family the
sufficient condition of RESULTS-p2-sparse-difference-correlations.md names.

The correlation itself is exact integer arithmetic: C_N(h) = (N-h) - 2*M_N(h)
where M_N(h) counts positions with c_t != c_(t+h). Only the normalization is
floating point.

Reads the existing wdr_billion.bin cache; computes nothing it does not report.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import pathlib

import numpy as np

CACHE = pathlib.Path(__file__).resolve().parents[1] / (
    "attack-series/frontier_attack/a20_deep_simulation/ref/wdr_billion.bin"
)
PAYLOAD_OFFSET = 239
WITNESS = "11011100110001011001001110101"
LAG_LIMIT = 1 << 20
RUNGS = tuple(1 << e for e in range(22, 30))
SEED = 0


def load_centre(nbits: int) -> tuple[np.ndarray, str]:
    """Unpack the first `nbits` centre bits, and hash exactly the bytes used."""
    raw = np.fromfile(CACHE, dtype=np.uint8, count=PAYLOAD_OFFSET + nbits // 8)
    payload = raw[PAYLOAD_OFFSET:]
    bits = np.unpackbits(payload)[:nbits].astype(np.uint8)
    if bits.size != nbits:
        raise SystemExit(f"cache supplied {bits.size} bits, needed {nbits}")
    if "".join(map(str, bits[:29])) != WITNESS:
        raise SystemExit("centre prefix does not match the known witness; wrong offset")
    return bits, hashlib.sha256(payload.tobytes()).hexdigest()


def dyadic_lags(limit: int) -> list[int]:
    top = limit.bit_length() + 1
    return sorted({(1 << a) - (1 << b) for a in range(1, top + 1)
                   for b in range(a) if 0 < (1 << a) - (1 << b) <= limit})


def control_lags(count: int, limit: int, excluded: set[int]) -> list[int]:
    """Non-dyadic lags of the same magnitude, drawn once and reused at every rung."""
    rng = np.random.default_rng(SEED)
    picked: set[int] = set()
    while len(picked) < count:
        for value in rng.integers(1, limit + 1, size=count * 2):
            candidate = int(value)
            if candidate not in excluded:
                picked.add(candidate)
            if len(picked) == count:
                break
    return sorted(picked)


def correlations(bits: np.ndarray, lags: list[int], buffer: np.ndarray) -> dict[int, float]:
    """C_N(h)/(N-h) by exact integer mismatch counts.

    The caller supplies one scratch buffer: without it each lag allocates and
    frees an array the size of the prefix, which at the top rung is half a
    gigabyte per lag across 422 lags.
    """
    out = {}
    for h in lags:
        span = bits.size - h
        if span <= 0:
            raise SystemExit(f"lag {h} leaves no span at N={bits.size}")
        view = buffer[:span]
        np.not_equal(bits[:-h], bits[h:], out=view)
        mismatches = int(np.count_nonzero(view))
        out[h] = (span - 2 * mismatches) / span
    return out


def spread(values: list[float]) -> dict:
    array = np.asarray(values, dtype=float)
    q1, med, q3 = (float(x) for x in np.quantile(array, [0.25, 0.5, 0.75]))
    return {"n": int(array.size), "min": float(array.min()), "q1": q1, "median": med,
            "q3": q3, "max": float(array.max()), "mean": float(array.mean())}


def build_report() -> dict:
    lags = dyadic_lags(LAG_LIMIT)
    controls = control_lags(len(lags), LAG_LIMIT, set(lags))
    bits, digest = load_centre(RUNGS[-1])

    rungs, per_lag = [], {h: [] for h in lags}
    for n in RUNGS:
        prefix = bits[:n]
        root = math.sqrt(n)
        scratch = np.empty(n, dtype=bool)
        dy = correlations(prefix, lags, scratch)
        ct = correlations(prefix, controls, scratch)
        del scratch
        dy_norm = {h: root * c for h, c in dy.items()}
        worst = max(dy_norm, key=lambda h: abs(dy_norm[h]))
        for h, c in dy.items():
            per_lag[h].append(c)
        rungs.append({
            "N": n,
            "ones_fraction": float(prefix.mean()),
            "dyadic_normalized": spread([abs(v) for v in dy_norm.values()]),
            "control_normalized": spread([abs(root * v) for v in ct.values()]),
            "dyadic_raw_max_abs": float(max(abs(v) for v in dy.values())),
            "control_raw_max_abs": float(max(abs(v) for v in ct.values())),
            "argmax_lag": int(worst),
            "argmax_normalized": float(dy_norm[worst]),
        })

    maxima = [r["dyadic_normalized"]["max"] for r in rungs]
    slope = float(np.polyfit(np.log2(RUNGS), np.log2(maxima), 1)[0])

    top = rungs[-1]
    ratio = top["dyadic_normalized"]["max"] / top["control_normalized"]["max"]
    persistent = sorted(
        (h for h in lags if all(abs(per_lag[h][-i]) > 1e-3 for i in (1, 2, 3))),
        key=lambda h: -abs(per_lag[h][-1]))
    ranked = sorted(lags, key=lambda h: -abs(per_lag[h][-1]))[:3]

    return {
        "schema_version": 1,
        "preregistration": "PREREGISTRATION-dyadic-lag-drift.md",
        "question": "drift of sqrt(N)*C_N(h)/(N-h) on D = {2^a - 2^b}, not its level",
        "source": {"cache": CACHE.name, "payload_offset": PAYLOAD_OFFSET,
                   "used_payload_sha256": digest, "witness_prefix_checked": WITNESS},
        "seed": SEED,
        "lag_limit": LAG_LIMIT,
        "dyadic_lag_count": len(lags),
        "control_lag_count": len(controls),
        "rungs": rungs,
        "drift_slope_log2": slope,
        "kills": {
            "K1_drift_slope_over_0.25": slope > 0.25,
            "K2_persistent_lags_over_1e-3_at_top_three_rungs": [int(h) for h in persistent],
            "K2_fired": bool(persistent),
            "K3_dyadic_over_control_ratio": ratio,
            "K3_fired": ratio > 2.0,
        },
        "largest_three_lags_at_top_rung": [
            {"lag": int(h), "series": [float(v) for v in per_lag[h]]} for h in ranked
        ],
        "interpretation": (
            "A null outcome is consistent with the pre-registered hypothesis and is NOT "
            "evidence that it is true: the hypothesis is asymptotic and this measurement is "
            "finite. Nested prefixes are not independent of one another. The level of the "
            "correlations is validation of a settled empirical fact, not a finding."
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
