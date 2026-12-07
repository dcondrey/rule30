"""Measure R_t = c_t XOR theta(t), the residual the proved Thue-Morse identity isolates.

Pre-registered in PREREGISTRATION-p1-thue-morse-residual.md (03b5dd8f).

Record 0081391386ad06b3 proves c_t = theta(t) XOR R_t for t >= 1, and its scope says R_t's
asymptotic behaviour is unproved. R_t is one XOR away from the stored trace and the catalog holds
no measurement of it: 0 records on mutual information, 0 on row weight, 0 on column entropy.

Thin companion. zscores, direct_z, rule30_centre and rule90_centre are imported unchanged from
p1_full_lag_period_exclusion.py, which r30-full-lag-autocorrelation-null-2e23 cites, so no second
implementation of the sweep exists and that record's source_sha256 does not move.

    uv run python p1_thue_morse_residual.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from statistics import NormalDist

import numpy as np

from p1_full_lag_period_exclusion import (TRACE, direct_z, rule30_centre, rule90_centre, zscores)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
T = 1 << 23
NULL_SEEDS = 20
ALPHA = 0.05


def theta(n):
    """Thue-Morse bit: parity of popcount, by XOR folding."""
    x = np.arange(n, dtype=np.uint32)
    for s in (16, 8, 4, 2, 1):
        x ^= x >> np.uint32(s)
    return (x & np.uint32(1)).astype(np.uint8)


def sweep(bits, lmax, label):
    z = zscores(bits, lmax)
    probe = np.unique(np.linspace(1, lmax, 24).astype(int))
    err = max(abs(float(z[l - 1]) - direct_z(bits, int(l))) for l in probe)
    assert err < 1e-6, f"{label}: FFT disagrees with direct count by {err}"
    return {"max_z": float(z.max()), "min_z": float(z.min()),
            "max_abs_z": float(np.abs(z).max()),
            "argmax_abs_lag": int(np.abs(z).argmax()) + 1,
            "fft_gate_max_error": err}


def main():
    raw = np.unpackbits(np.fromfile(TRACE, dtype=np.uint8))
    ref = rule30_centre(4096)
    order = "big" if np.array_equal(raw[:4096], ref) else None
    if order is None:
        alt = np.unpackbits(np.fromfile(TRACE, dtype=np.uint8), bitorder="little")
        if np.array_equal(alt[:4096], ref):
            raw, order = alt, "little"
    assert order, "stored trace matches the recomputed centre column under neither bit order"

    tm = theta(T)
    # Q4, the exact control, run BEFORE anything else: for Rule 90 the centre column is 1 then
    # identically 0, so R_t = theta(t) for t >= 1 exactly. No threshold, an array comparison.
    n90 = 1 << 20
    c90 = rule90_centre(1 << 18)
    r90_full = np.zeros(n90, dtype=np.uint8)
    r90_full[0] = 1
    assert np.array_equal(c90, r90_full[: 1 << 18]), "Rule 90 closed form disagrees with simulation"
    R90 = (r90_full ^ tm[:n90])[1:]
    control_exact = bool(np.array_equal(R90, tm[1:n90]))

    c = raw[:T].copy()
    R = (c ^ tm)[1:]          # t >= 1; t = 0 is the identity's stated exception
    c1 = c[1:]
    n = R.size
    lmax = n // 2
    thr = abs(NormalDist().inv_cdf(ALPHA / (2 * lmax)))
    expected_null_max = math.sqrt(2 * math.log(2 * lmax))

    dens_R, dens_c = float(R.mean()), float(c1.mean())
    sd = 1 / (2 * math.sqrt(n))

    sR = sweep(R, lmax, "residual")
    sC = sweep(c1, lmax, "column")

    nulls = []
    for s in range(NULL_SEEDS):
        b = np.random.default_rng(2000 + s).integers(0, 2, n).astype(np.uint8)
        zz = zscores(b, lmax)
        nulls.append(float(np.abs(zz).max()))
        del zz
    null_max_abs = max(nulls)

    gap = abs(sR["max_abs_z"] - sC["max_abs_z"])
    kills = {
        "Q1_density_outside_3sd": abs(dens_R - 0.5) > 3 * sd,
        "Q2_residual_exceeds_empirical_null": sR["max_abs_z"] > null_max_abs,
        "Q3_residual_column_gap_at_least_1": gap >= 1.0,
    }
    inconclusive = not control_exact

    out = {
        "schema": "rule30.p1-thue-morse-residual.v1",
        "preregistration": "PREREGISTRATION-p1-thue-morse-residual.md",
        "identity": "c_t = theta(t) XOR R_t for t >= 1 (record 0081391386ad06b3, proved)",
        "trace": str(TRACE.relative_to(ROOT)), "bit_order": order,
        "T": T, "samples": n, "lags_tested": lmax,
        "bonferroni_threshold": thr, "expected_null_max_abs_z": expected_null_max,
        "density": {"residual": dens_R, "column": dens_c, "null_sd": sd,
                    "residual_deviation_in_sd": (dens_R - 0.5) / sd,
                    "column_deviation_in_sd": (dens_c - 0.5) / sd},
        "residual_sweep": sR, "column_sweep": sC,
        "max_abs_z_gap": gap,
        "empirical_null_max_abs_z_over_20_seeds": null_max_abs,
        "control_rule90_residual_equals_thue_morse_exactly": control_exact,
        "control_note": "Exact array comparison over t in [1, 2^20), no threshold: for Rule 90 the "
                        "centre column is 1 then identically 0, so R_t = theta(t) identically. This "
                        "replaces the previous registration's unreachable numeric bar.",
        "kills_fired": kills,
        "verdict": "INCONCLUSIVE (exact control failed)" if inconclusive
                   else ("KILLED: " + ", ".join(k for k, v in kills.items() if v)
                         if any(kills.values())
                         else "NO KILL: residual is not distinguishable from the column by these statistics"),
        "scope": "Finite T. Cannot establish R_t's asymptotics, which is what the identity's scope "
                 "says is open, and cannot prove or refute P1 or P2. A null says the residual is "
                 "not distinguishable from the column by these two statistics at this length, "
                 "which is weaker than saying it has no structure. The identity is taken as given "
                 "from 0081391386ad06b3 and is not re-derived; only its definition is rearranged.",
    }
    (HERE / "p1-thue-morse-residual.json").write_text(json.dumps(out, indent=2) + "\n")
    print("bit order:", order, "| samples", n, "| lags", lmax)
    print("control: Rule 90 residual == Thue-Morse exactly:", control_exact)
    print("density  residual %.7f (%+.2f sd)   column %.7f (%+.2f sd)   sd %.2e"
          % (dens_R, (dens_R - 0.5) / sd, dens_c, (dens_c - 0.5) / sd, sd))
    print("residual max|z| %.4f at lag %d ; column max|z| %.4f at lag %d ; gap %.4f"
          % (sR["max_abs_z"], sR["argmax_abs_lag"], sC["max_abs_z"], sC["argmax_abs_lag"], gap))
    print("thr %.3f ; expected null max %.3f ; empirical null max over %d seeds %.4f"
          % (thr, expected_null_max, NULL_SEEDS, null_max_abs))
    print("kills:", json.dumps(kills))
    print("VERDICT:", out["verdict"])


if __name__ == "__main__":
    main()
