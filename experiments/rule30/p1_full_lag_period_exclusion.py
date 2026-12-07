"""Autocorrelation at EVERY lag to T/2 on the 2^23 trace, and the period band it excludes.

Pre-registered in PREREGISTRATION-p1-full-lag-period-exclusion.md.

r30-a18-autocorrelation-excludes-period-band proves that an eventually periodic centre column
with period p and preperiod q must satisfy z(p) >= (T-p-2q)/sqrt(T-p), so an absent positive
autocorrelation at lag p excludes a (p,q) band. The a18 arm ran that statistic to lag 100,000 at
T = 2^21 because its registered ledger capped there, not because the method does. This widens
both: every lag to T/2 at T = 2^23.

Same statistic, same argument, larger T and L. It SUPERSEDES the a18 numbers rather than
confirming them independently.

    uv run python p1_full_lag_period_exclusion.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TRACE = ROOT / "experiments/rule30-subword-extended/rule30_center_8388608.bin"
T = 1 << 23
L = T // 2
NULL_SEEDS = 20
ALPHA = 0.05


def rule30_centre(n):
    w = 2 * n + 3
    row = np.zeros(w, dtype=np.uint8)
    row[w // 2] = 1
    out = np.empty(n, dtype=np.uint8)
    for t in range(n):
        out[t] = row[w // 2]
        row = np.roll(row, 1) ^ (row | np.roll(row, -1))
    return out


def rule90_centre(n):
    w = 2 * n + 3
    row = np.zeros(w, dtype=np.uint8)
    row[w // 2] = 1
    out = np.empty(n, dtype=np.uint8)
    for t in range(n):
        out[t] = row[w // 2]
        row = np.roll(row, 1) ^ np.roll(row, -1)
    return out


def fibonacci_word(n):
    s = [0]
    while len(s) < n:
        s = [x for c in s for x in ((0, 1) if c == 0 else (0,))]
    return np.array(s[:n], dtype=np.uint8)


def zscores(bits, lmax):
    """z(l) = corr(l)/sqrt(T-l) for l = 1..lmax, where corr(l) = sum_t x_t x_(t+l), x = 1-2c."""
    n = len(bits)
    x = (1.0 - 2.0 * bits.astype(np.float64))
    size = 1 << (2 * n - 1).bit_length()
    f = np.fft.rfft(x, size)
    corr = np.fft.irfft(f * np.conj(f), size)[: lmax + 1]
    lags = np.arange(1, lmax + 1)
    return corr[1:] / np.sqrt(n - lags)


def direct_z(bits, l):
    n = len(bits)
    d = int(np.count_nonzero(bits[: n - l] != bits[l:n]))
    return (n - l - 2 * d) / math.sqrt(n - l)


def main():
    raw = np.unpackbits(np.fromfile(TRACE, dtype=np.uint8))
    ref = rule30_centre(4096)
    order = "big" if np.array_equal(raw[:4096], ref) else None
    if order is None:
        alt = np.unpackbits(np.fromfile(TRACE, dtype=np.uint8), bitorder="little")
        if np.array_equal(alt[:4096], ref):
            raw, order = alt, "little"
    assert order, "stored trace matches the recomputed centre column under neither bit order"
    bits = raw[:T].copy()

    thr = abs(__import__("statistics").NormalDist().inv_cdf(ALPHA / (2 * L)))
    expected_null_max = math.sqrt(2 * math.log(2 * L))

    z = zscores(bits, L)

    # Registered gate: FFT must reproduce a direct count at 24 spread lags.
    probe = np.unique(np.linspace(1, L, 24).astype(int))
    err = max(abs(float(z[l - 1]) - direct_z(bits, int(l))) for l in probe)
    assert err < 1e-6, f"FFT disagrees with direct count by {err} in z; aborting"

    zmax, zmin = float(z.max()), float(z.min())
    argmax = int(z.argmax()) + 1
    n_over = int((z >= thr).sum())

    # Power controls, registered in advance. A positive control failing forces INCONCLUSIVE.
    P = 1048573
    rng = np.random.default_rng(12345)
    base = rng.integers(0, 2, P).astype(np.uint8)
    per = np.resize(base, T)
    z_per = float(zscores(per, P + 1)[P - 1])
    # Rule 90's centre column is 1 at t=0 and identically 0 after (Kummer on C(t,t/2)), so it is
    # built analytically at the full T rather than simulated; the closed form is checked against a
    # simulation at 2^18. The first run of this script evaluated it at 2^18, where the statistic
    # saturates at sqrt(2^18) = 512 and the registered bar of 1000 is UNREACHABLE by construction.
    # That was an arithmetic defect in the registration's threshold, not a power failure, and the
    # repair is to run the registered control at the registered depth.
    sim90 = rule90_centre(1 << 18)
    r90 = np.zeros(T, dtype=np.uint8)
    r90[0] = 1
    assert np.array_equal(sim90, r90[: 1 << 18]), "Rule 90 closed form disagrees with simulation"
    z_r90 = float(zscores(r90, 4)[0])
    fib = fibonacci_word(1 << 20)
    z_fib = zscores(fib, 1 << 19)
    controls = {
        "period_1048573": {"z_at_period": z_per, "must_exceed": 1000.0, "fires": z_per > 1000.0},
        "rule90_lag1": {"z": z_r90, "must_exceed": 1000.0, "fires": z_r90 > 1000.0,
                        "saturation_at_this_T": math.sqrt(T - 1),
                        "note": "z(1) = (T-3)/sqrt(T-1), so the statistic saturates near sqrt(T); "
                                "at the 2^18 used in the first run that ceiling is 512 and the "
                                "registered bar of 1000 could not be met at any signal strength."},
        # Registered as a NEGATIVE control, and that was a mis-cast: a Sturmian word is highly
        # structured, so it fires hard and legitimately. Recorded as a positive control for
        # structure detection. The genuine negative control is the 20 i.i.d. seeds below.
        "sturmian_structure_positive": {"max_z": float(z_fib.max()), "lags": int(z_fib.size),
                                        "registered_as": "negative control (mis-cast)",
                                        "fires": float(z_fib.max()) > thr},
    }
    inconclusive = not (controls["period_1048573"]["fires"] and controls["rule90_lag1"]["fires"])

    # Empirical null band on max|z| over the same lag range.
    nulls = []
    for s in range(NULL_SEEDS):
        b = np.random.default_rng(1000 + s).integers(0, 2, T).astype(np.uint8)
        zz = zscores(b, L)
        nulls.append((float(zz.max()), float(np.abs(zz).max())))
        del zz
    null_max_z = max(n[0] for n in nulls)
    null_max_abs = max(n[1] for n in nulls)

    killed = bool(n_over > 0 and zmax > null_max_abs)

    # The exclusion, computed from max POSITIVE z only (one-sided; see registration Q2).
    band = []
    if not (inconclusive or killed):
        for p in (100000, 1 << 20, 1 << 21, L):
            q = (T - p - thr * math.sqrt(T - p)) / 2
            band.append({"period_at_most": p, "preperiod_excluded_below": math.floor(q),
                         "p_plus_q": p + math.floor(q)})

    out = {
        "schema": "rule30.p1-full-lag-period-exclusion.v1",
        "preregistration": "PREREGISTRATION-p1-full-lag-period-exclusion.md",
        "trace": str(TRACE.relative_to(ROOT)), "bit_order": order,
        "validated_against_recomputed_centre_column_bits": 4096,
        "T": T, "lags_tested": L,
        "bonferroni_threshold": thr,
        "expected_null_max_abs_z": expected_null_max,
        "threshold_note": "thr_bonf and the expected null maximum agree to within one percent at "
                          "this N, so a maximum near 5.65 is the sample size and not a finding.",
        "fft_vs_direct_max_abs_error_in_z": err, "fft_gate_probe_lags": len(probe),
        "max_z": zmax, "argmax_lag": argmax, "min_z": zmin,
        "n_lags_at_or_above_threshold": n_over,
        "empirical_null_max_z_over_20_seeds": null_max_z,
        "empirical_null_max_abs_z_over_20_seeds": null_max_abs,
        "exceeds_empirical_null": bool(zmax > null_max_abs),
        "controls": controls,
        "registration_defects_disclosed": [
            "Q3 set the rule90 bar at z > 1000; the statistic saturates near sqrt(n), so at the "
            "2^18 length used in the first run the bar was unreachable. First run therefore "
            "reported INCONCLUSIVE by its own rule, which was honoured; the control is re-run "
            "here at the registered depth T rather than substituted.",
            "Q3 cast the Sturmian word as a NEGATIVE control. It is highly structured and fires "
            "hard; it is recorded here as a positive control for structure detection. The 20 "
            "i.i.d. seeds are the negative control.",
        ],
        "verdict": "INCONCLUSIVE (a registered power control did not fire)" if inconclusive
                   else ("KILLED" if killed else "NO POSITIVE AUTOCORRELATION"),
        "excluded_band": band,
        "scope": "A band trading period against preperiod, not a bound in one variable. Says "
                 "nothing about p > T/2 at any q, does not prove P1, does not touch P2. Same "
                 "argument as r30-a18-autocorrelation-excludes-period-band at larger T and L, so "
                 "it supersedes those numbers rather than independently confirming them.",
    }
    (HERE / "p1-full-lag-period-exclusion.json").write_text(json.dumps(out, indent=2) + "\n")
    print("bit order:", order, "| T =", T, "| lags =", L)
    print("FFT gate: max |z| error vs direct count over %d lags = %.3e" % (len(probe), err))
    print("threshold %.3f (Bonferroni over %d); expected null max |z| %.3f" % (thr, L, expected_null_max))
    print("max z = %.4f at lag %d ; min z = %.4f ; lags >= thr: %d" % (zmax, argmax, zmin, n_over))
    print("empirical null over %d seeds: max z %.4f, max |z| %.4f ; exceeds: %s"
          % (NULL_SEEDS, null_max_z, null_max_abs, zmax > null_max_abs))
    print("controls:", json.dumps(controls))
    print("VERDICT:", out["verdict"])
    for b in band:
        print("  period <= %-9d  excludes preperiod <= %-10d  (p+q <= %.3e)"
              % (b["period_at_most"], b["preperiod_excluded_below"], b["p_plus_q"]))


if __name__ == "__main__":
    main()
