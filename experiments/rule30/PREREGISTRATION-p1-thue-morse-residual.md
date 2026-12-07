# Pre-registration: measuring the Thue-Morse residual R_t directly

Date: 2026-09-21. Written and committed before the analysis script exists.

## 0. Why this quantity

Record `0081391386ad06b3` (proved) states the exact identity

```text
c_t = theta(t) XOR R_t   for t >= 1,
```

`theta(t)` the Thue-Morse bit (popcount of `t` mod 2), `R_t` the Rule-150
projection of every nonlinear defect except the mandatory left-edge one. Its
scope says `R_t`'s asymptotic behaviour is unproved, and my own Uniform-tab
note calls this the identity that isolates the whole difficulty into `R_t`.

**`R_t = c_t XOR theta(t)` is computable in one pass from the stored trace and
the catalog contains no measurement of it.** Verified before writing this:
grep over all 2047 records returns 0 for mutual information, 0 for row weight,
0 for column entropy. The five `s_2(t)` hits are Thue-Morse and Walsh results,
none of which measures the residual.

This matters because `theta` is a known, fully understood, density-`1/2`
sequence. Whatever is hard about the centre column lives in `R_t`, by an
identity that is already proved. Nobody has looked at it.

## 1. Object and statistics

`c` is the lone-seed centre column from
`experiments/rule30-subword-extended/rule30_center_8388608.bin`, bit order
validated against a recomputed centre column (aborts if neither order matches).
`T = 2^23`. `theta(t)` is computed by popcount parity. `R_t` is formed for
`1 <= t < T` and `t = 0` is excluded, the identity's stated exception.

Statistics, each with the thing it is read against fixed here:

1. **Density.** `mean(R_t)`. Null sd `1/(2 sqrt(T-1)) = 1.73e-4`.
2. **Autocorrelation.** `z(l) = A(l) sqrt(n-l)` for `1 <= l <= (T-1)/2`, by
   zero-padded FFT, with the same direct-count gate used in
   `p1_full_lag_period_exclusion.py`: agreement at 24 spread lags to `1e-6`.
3. **Comparison.** The same two statistics on `c` itself, so the question "is
   the residual simpler or harder than the column" is answered by a difference
   rather than by an impression.

## 2. Thresholds, with floors stated before the run

Two-sided Bonferroni over `N = (T-1)/2` lags gives `thr ~ 5.70`. The expected
maximum for that many i.i.d. normals is `sqrt(2 ln 2N) ~ 5.65`, within one
percent, so **a maximum near 5.65 is the sample size and not a finding.**
Twenty i.i.d. Bernoulli(1/2) seeds at the same length and lag range give the
operative empirical band.

Both floor and ceiling are checked this time. The ceiling matters for the
control below: the autocorrelation `z` saturates near `sqrt(n)`, so any
"must exceed" bar must sit below that or it is unreachable by construction.
This is written because the previous registration in this series set a control
bar at `1000` against a ceiling of `512`.

## 3. Predictions and kill conditions

**Q1 (residual density).** `mean(R_t)` lies within `1/2 +- 3 * 1.73e-4`.
*Kill:* outside that. A biased residual would be a structural finding, since
`theta` is exactly balanced in the limit and `c`'s density is measured at
`0.5006` over `2^20`.

**Q2 (residual autocorrelation).** `max |z(l)|` over all lags does not exceed
the 20-seed empirical maximum.
*Kill:* it exceeds. That would say the residual carries lag structure the raw
column does not, which is the outcome that would make this worth pursuing.

**Q3 (is the residual simpler than the column).** Registered as a number before
it is read: `max |z|` for `R` and for `c` differ by less than `1.0`.
*Kill:* a difference of `1.0` or more in either direction. XOR-ing a
deterministic, fully understood sequence into `c` should not move a
sample-size-dominated maximum; if it does, the residual and the column are
statistically distinguishable and the identity has empirical content beyond
bookkeeping.

**Q4 (power control, with its ceiling checked).** For Rule 90 the centre column
is `1` then identically `0`, so `R_t = theta(t)` for `t >= 1` **exactly**: the
control must recover Thue-Morse itself. Required: the reconstructed `R_t`
equals `theta(t)` at every `t` in `[1, 2^20)`, an exact array comparison, not a
threshold. Its autocorrelation must then exceed `thr`, Thue-Morse being highly
structured.
*Kill:* the array comparison fails, which would mean the residual is being
formed wrongly. **If it fails this run is INCONCLUSIVE and nothing is recorded**,
whatever Rule 30 did.

This control is exact and has no arbitrary bar, which is the repair for the
defect in the previous registration.

## 4. What this cannot do

A measurement of `R_t` at finite `T` cannot establish its asymptotics, which is
what the identity's scope says is open. It cannot prove or refute P1 or P2. A
null on Q1-Q3 says the residual is not distinguishable from the column by these
two statistics at this length, which is weaker than saying it has no structure.
The identity itself is taken as given from `0081391386ad06b3` and is not
re-derived here; only `R_t = c_t XOR theta(t)` is formed, which is the
identity's definition rearranged.

No claim in section 3 may be reported unless its computation ran.
