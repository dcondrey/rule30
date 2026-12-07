# Pre-registration: per-lag drift, and dyadic lags above 2^20

Date: 2026-09-16, written before the script exists and before any per-lag slope
was computed. Script (to be written): `dyadic_lag_perlag_drift.py`. Artifact:
`dyadic-lag-perlag-drift.json`.

This is the continuation named in the previous run's write-up, not a re-run.
`PREREGISTRATION-dyadic-lag-drift.md` and its artifact `dyadic-lag-drift.json`
stand unchanged; this run asks the two questions that one explicitly left open.

## 1. What the previous run settled, and what it could not see

The committed run reported the drift of the **maximum** over the dyadic family

    R_N(h) := sqrt(N) * C_N(h) / (N - h),    D = {2^a - 2^b : a > b >= 0},

on eight nested rungs `N = 2^22 .. 2^29` with `h <= 2^20`, and returned a null:
log-log slope of `max_(h in D) |R_N(h)|` against `N` of -0.0084 against a kill
of +0.25, no lag over 1e-3 at the top three rungs, dyadic/control max ratio
1.133 against a kill of 2.0.

Two blind spots, both structural rather than incidental:

- **A max hides a single drifting lag.** One `h` whose correlation grows while
  staying below the largest value in the family contributes nothing to
  `max_(h in D) |R_N(h)|` and nothing to a persistence test thresholded at
  1e-3. At `N = 2^29` the noise scale `1/sqrt(N)` is 4.3e-05, so a lag could
  climb by a factor of twenty from the noise floor and trip neither test.
- **The lag ceiling was 2^20.** `D` is unbounded and the sufficient condition
  quantifies over all of it. Nothing above 2^20 has been looked at.

## 2. The open questions

- **(Q3) Per-lag drift.** Does the log-log slope of `|R_N(h)|` against `N`,
  computed separately for each individual `h in D`, differ between the dyadic
  family and matched non-dyadic controls?
- **(Q4) Extended range.** At dyadic lags in `(2^20, 2^23]`, untouched by any
  prior measurement, is the dyadic family distinguishable from generic lags of
  the same magnitude, and does any single lag hold a correlation above 1e-3?

Under square-root cancellation each `s(h)` is 0 in expectation. Under a
persistent correlation `C_N(h)/(N-h) -> c > 0` at that lag, `|R_N(h)|` grows
like `sqrt(N)` and `s(h) = 0.5`. So 0.5 is the value the alternative predicts,
and it is the number to keep in view when reading the distribution.

## 3. Protocol

- **Source.** The same `wdr_billion.bin` cache, payload offset 239, the same
  29-bit witness prefix check, the same recorded sha256 of the bytes used. The
  cache holds 1,000,000,848 payload bits, so `2^29` is the largest power-of-two
  prefix available and the ladder cannot be extended upward with it.
- **Shared code.** The loader, the dyadic lag enumeration, the seeded control
  draw and the exact-integer correlation are imported from
  `dyadic_lag_drift.py` rather than restated, so the two runs cannot drift
  apart in their definitions.

### Tier A - per-lag drift (Q3)

- **Lags.** The identical 211 dyadic lags `h <= 2^20`, and the identical 211
  seeded non-dyadic controls, reproduced by calling the previous run's own
  `control_lags` with `SEED = 0`. Reusing the draw rather than redrawing is
  deliberate: it makes the two artifacts directly comparable.
- **Ladder.** `N = 2^22 .. 2^29`, eight rungs, nested prefixes. Nested prefixes
  are not independent of one another and the write-up must say so.
- **Per-lag statistic.** For each lag, `s(h)` = the Theil-Sen slope (median of
  the 28 pairwise slopes) of `log2 |R_N(h)|` against `log2 N`. Theil-Sen rather
  than least squares because `|R_N(h)|` can land arbitrarily close to zero at
  one rung and a single such cell would dominate an OLS fit of the log. Values
  below `2^-30` are floored at `2^-30` and the number of floored cells is
  reported. The OLS slope is reported alongside for comparability with the
  previous run's max-based figure, but the kills are read off Theil-Sen.
- **Reported.** Full distributions (min, quartiles, max, mean) of `s(h)` over
  the dyadic family and over the control family, not bare means; the ten
  largest dyadic slopes with their lags and full series; the same for controls.

### Tier B - extended lag range (Q4)

- **Lags.** The 66 dyadic lags with `2^20 < h <= 2^23`, smallest 1,572,864 and
  largest 8,388,608, and 66 non-dyadic controls drawn from the same interval
  with `numpy.random.default_rng(1)`, fixed before the run and identical across
  rungs.
- **Ladder.** `N = 2^25 .. 2^29`, five rungs. `2^25` is the smallest rung that
  leaves every tier-B lag a span of at least `3N/4`, which is the same span
  discipline the previous pre-registration adopted by amendment.
- **Reported.** Per rung, the full distribution of `|R_N(h)|` over both
  families, and the dyadic/control maximum ratio at the top rung.

## 4. Outcomes, fixed before the run

Tier A kills are **distributional against the control family**, not against an
absolute slope. An absolute per-lag threshold would be meaningless here: with
eight rungs the sampling spread of a single per-lag slope under the null is
large, and the maximum over 211 lags is several times that spread, so any fixed
cutoff near 0.25 would fire on pure noise. The 211 control lags are the null
calibration, and both kills below are calibrated to fire on roughly 1% of nulls
under exchangeability of the two families.

- **(K4) Per-lag exceedance.** Let `E` = the number of dyadic lags whose
  Theil-Sen slope exceeds the largest control slope. Under exchangeability
  `P(E >= 7) ~ 0.0075`. **Kill if `E >= 7`**, and the exceeding lags are named.
- **(K5) Per-lag median shift.** A label-permutation test on
  `median(s over D) - median(s over controls)`: pool the 422 slopes, permute
  the family labels 100,000 times with `numpy.random.default_rng(2)`, and take
  the two-sided p-value. **Kill if `p <= 0.01`**, in either direction, since a
  dyadic family that drifts *down* relative to controls is structure too.
- **(K6) Extended-range specialness.** If `max_(h in D_B) |R_N(h)|` exceeds
  `max_(control_B) |R_N(h)|` by a factor greater than 2 at `N = 2^29`, the
  extended dyadic family is distinguishable from generic lags of the same
  magnitude. Reported as a positive finding, not a kill.
- **(K7) Extended-range persistence.** If any `h in D_B` has
  `|C_N(h)/(N-h)| > 1e-3` at all three of the top rungs, that lag is a
  candidate counterexample to the hypothesis and is reported as a kill, with
  the lag named. Same threshold as the previous run's K2, applied to lags that
  run never saw.

**No drift kill is registered on tier B.** Five rungs give the regressor sum of
squares 10 against tier A's 42, so a tier-B per-lag slope carries roughly twice
the sampling spread of a tier-A one, and the maximum over 66 of them would be
uninterpretable. Tier-B slopes are computed and reported as descriptive only.
Registering a kill there would be registering one that cannot be read.

**Null outcome.** `E` at or below 6, permutation `p` above 0.01, the two slope
distributions overlapping and both centred near 0, ratio near 1, no tier-B lag
persisting. **This is the expected outcome.** It is consistent with the
sufficient condition's hypothesis and is *not* evidence that the hypothesis is
true, because the hypothesis is asymptotic and the measurement is finite. The
write-up must say this in those words.

## 5. What this run cannot do

Everything `PREREGISTRATION-dyadic-lag-drift.md` section 5 says still holds: no
finite computation confirms an asymptotic statement, nothing here bounds the
`liminf` that `r30-sdc-dyadic-hypothesis-suffices` actually needs, and P1, P2,
P3 and PT2 remain open whatever this reports.

Three further limits specific to this design:

- **Dependence.** K4 and K5 are calibrated under exchangeability of the two lag
  families. They do not account for dependence *within* a family: all 422 lags
  are evaluated on one sequence, and the eight rungs are nested prefixes, so
  `R_N(h)` is strongly autocorrelated along the ladder. Both are screens for a
  gross difference between the families, not significance tests of an
  asymptotic claim, and the write-up must not report their p-values as if they
  were.
- **The level is still validation.** Anything this run says about the size of
  the correlations restates a settled empirical fact about a generator that has
  passed standard batteries since Wolfram 1985. Only the drift and the
  family comparison are open, and the write-up keeps the two visually separate.
- **The ceiling moved, it did not go away.** Tier B reaches 2^23. `D` is
  infinite and the sufficient condition quantifies over all of it; the cache
  cannot support a ladder past `2^29`, so a further extension needs new
  trajectory computation, not new analysis of this cache.
