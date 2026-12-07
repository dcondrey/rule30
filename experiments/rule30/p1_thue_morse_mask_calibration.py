"""Calibrate max |z| against a real mask ensemble, at the residual run's own T = 2^23.

p1_thue_morse_residual.py registered a kill at a gap of 1.0 in max |z| and it did not fire. The
first account of why (r30-max-abs-z-blind-to-balanced-masks, as originally written) claimed the
statistic was blind BY CONSTRUCTION to balanced deterministic masks generally, and calibrated the
bar against seven random masks. Both claims are too strong. This measures the two things that
settle it.

1. The exact invariance. corr'(l) = (-1)^l corr(l) holds when m_t XOR m_(t+l) is constant in t,
   which at l = 1 forces m constant or alternating. So the check is not "is max |z| unchanged"
   but "is the whole |z| array unchanged", and separately whether theta satisfies the premise.
2. The empirical blindness. 48 i.i.d. balanced masks and 5 structured ones give the gap's actual
   distribution, against which theta's -0.2976 and the registered 1.0 can both be placed.

Thin companion: TRACE, zscores, rule30_centre and rule90_centre are imported unchanged from
p1_full_lag_period_exclusion.py, so no second implementation of the sweep exists.

    uv run python p1_thue_morse_mask_calibration.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from p1_full_lag_period_exclusion import (TRACE, rule30_centre, rule90_centre,  # noqa: E402
                                          zscores)

HERE = Path(__file__).resolve().parent
T = 1 << 23
RANDOM_MASKS = 48

raw = np.unpackbits(np.fromfile(TRACE, dtype=np.uint8), bitorder="little")
assert np.array_equal(raw[:4096], rule30_centre(4096)), "stored trace does not match the recomputed centre"

x = np.arange(T, dtype=np.uint32)
for s in (16, 8, 4, 2, 1):
    x ^= x >> np.uint32(s)
theta = (x & np.uint32(1)).astype(np.uint8)

c1 = raw[:T][1:]
R = (raw[:T] ^ theta)[1:]
n = c1.size
lmax = n // 2
out = {"schema": "rule30.p1-thue-morse-mask-calibration.v1", "n": int(n), "lmax": int(lmax),
       "random_masks": RANDOM_MASKS}

a_c = np.abs(zscores(c1, lmax))
m_c = float(a_c.max())
out["column_max_abs_z"] = m_c
out["column_argmax_lag"] = int(a_c.argmax()) + 1

a_R = np.abs(zscores(R, lmax))
out["residual_max_abs_z"] = float(a_R.max())
out["residual_argmax_lag"] = int(a_R.argmax()) + 1
out["theta_signed_gap"] = float(a_R.max()) - m_c
out["theta_max_pointwise_abs_diff"] = float(np.abs(a_R - a_c).max())
del a_R

# 1. The alternating mask, over the WHOLE |z| array rather than its maximum.
alt = (np.arange(1, T, dtype=np.uint64) & 1).astype(np.uint8)
a_alt = np.abs(zscores(c1 ^ alt, lmax))
out["alternating_signed_gap"] = float(a_alt.max()) - m_c
out["alternating_argmax_lag"] = int(a_alt.argmax()) + 1
out["alternating_max_pointwise_abs_diff"] = float(np.abs(a_alt - a_c).max())
del a_alt


def premise_holds(m, lags):
    """m_t XOR m_(t+l) constant in t, the premise the exact invariance needs."""
    return {int(l): bool(np.all((m[:-l] ^ m[l:]) == (m[0] ^ m[l]))) for l in lags}


LAGS = (1, 2, 3, 7)
out["alternating_premise_holds"] = premise_holds(alt[: 1 << 20], LAGS)
out["theta_premise_holds"] = premise_holds(theta[: 1 << 20], LAGS)
del alt

# 2. The gap's distribution over a real ensemble.
rng = np.random.default_rng(90210)
gaps, pointwise = [], []
for i in range(RANDOM_MASKS):
    a = np.abs(zscores(c1 ^ rng.integers(0, 2, n).astype(np.uint8), lmax))
    gaps.append(float(a.max()) - m_c)
    pointwise.append(float(np.abs(a - a_c).max()))
    del a
    print(f"random mask {i}: gap {gaps[-1]:+.4f}", flush=True)
out["random_mask_signed_gaps"] = gaps
out["random_mask_pointwise"] = pointwise

tt = np.arange(1, T, dtype=np.uint64)
pairs = tt & (tt >> np.uint64(1))
rs = np.zeros(n, dtype=np.uint64)
for b in range(32):
    rs ^= (pairs >> np.uint64(b)) & np.uint64(1)
structured = {
    "rudin_shapiro": rs.astype(np.uint8),
    "period3": (tt % 3 == 0).astype(np.uint8),
    "period4": ((tt >> np.uint64(1)) & np.uint64(1)).astype(np.uint8),
    "theta_half": theta[(tt // 2).astype(np.int64)],
    "theta_shift5": theta[np.minimum(tt + 5, T - 1).astype(np.int64)],
}
for name, m in structured.items():
    a = np.abs(zscores(c1 ^ m, lmax))
    out[f"structured_{name}"] = {"signed_gap": float(a.max()) - m_c,
                                 "max_pointwise_abs_diff": float(np.abs(a - a_c).max()),
                                 "argmax_lag": int(a.argmax()) + 1,
                                 "density": float(m.mean())}
    del a
    print(f"structured {name}: gap {out[f'structured_{name}']['signed_gap']:+.4f}", flush=True)

g = np.array(gaps)
masked_max = m_c + g
beta = math.sqrt(6) / math.pi * float(masked_max.std(ddof=1))
mu = float(masked_max.mean()) - 0.5772156649015329 * beta
out["gap_mean"] = float(g.mean())
out["gap_sd"] = float(g.std(ddof=1))
out["gap_min"] = float(g.min())
out["gap_max"] = float(g.max())
out["gap_abs_max"] = float(np.abs(g).max())
out["random_draws_at_or_beyond_registered_kill"] = int((np.abs(g) >= 1.0).sum())
out["theta_gap_percentile_among_random"] = float((g <= out["theta_signed_gap"]).mean())
out["theta_pointwise_percentile_among_random"] = float(
    (np.array(pointwise) <= out["theta_max_pointwise_abs_diff"]).mean())
out["gumbel_fit_scale"] = beta
out["gumbel_fit_location"] = mu
out["gumbel_asserted_scale"] = 1 / math.sqrt(2 * math.log(2 * lmax))
out["gumbel_P_gap_at_least_1"] = float(1 - math.exp(-math.exp(-((m_c + 1.0) - mu) / beta)))
out["registered_kill_in_sd_of_gap"] = 1.0 / out["gap_sd"]

# The bar IS reachable by a structured mask: Rule 90's residual is Thue-Morse itself.
c90 = np.zeros(1 << 20, dtype=np.uint8)
c90[0] = 1
assert np.array_equal(rule90_centre(1 << 18), c90[: 1 << 18]), "Rule 90 closed form"
R90 = (c90 ^ theta[: 1 << 20])[1:]
out["rule90_residual_max_abs_z"] = float(np.abs(zscores(R90, R90.size // 2)).max())
out["rule90_residual_equals_theta"] = bool(np.array_equal(R90, theta[1 : 1 << 20]))
# and the registered Q4 array control is vacuous: an all-zero stand-in for theta passes it too.
bogus = np.zeros(1 << 20, dtype=np.uint8)
out["rule90_control_passes_with_bogus_theta"] = bool(np.array_equal((c90 ^ bogus)[1:], bogus[1:]))

(HERE / "p1-thue-morse-mask-calibration.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps({k: v for k, v in out.items()
                  if not isinstance(v, list)}, indent=2), flush=True)
