# Pre-registration: widening the autocorrelation period exclusion to every lag at T = 2^23

Date: 2026-09-21. Written and committed before the analysis script exists.

## 0. What is already established, and what this adds

`r30-a18-autocorrelation-excludes-period-band` (committed `3c083d91`) proves:
if the lone-seed centre column is eventually periodic with period `p` and
preperiod `q`, then at most `q` positions in `[0, T-p)` can mismatch the
`p`-shift, so

```text
A(p) = (T - p - 2D)/(T - p) >= (T - p - 2q)/(T - p),
z(p) = A(p) sqrt(T - p)     >= (T - p - 2q)/sqrt(T - p).
```

The a18 arm reports 0 of 100,000 lags exceeding `5.032` at `T = 2^21`, which
forces `q > 995,020` for every `p <= 100,000`.

**The lag cap of 100,000 is a registered choice in that arm, not a property of
the method, and `T = 2^21` is not the deepest stored trace.** This run
recomputes the same statistic over EVERY lag on the `2^23`-bit stored trace.
Nothing about the argument changes; only `T` and the lag range do.

## 1. Object, statistic, and exact arithmetic

Trace: `experiments/rule30-subword-extended/rule30_center_8388608.bin`,
`T = 2^23 = 8,388,608` bits. Bit order is **little**-endian and is VALIDATED
against a centre column recomputed in the script, not assumed; the script
aborts if neither order matches.

For `1 <= l <= L = 2^22`:

```text
D(l) = #{0 <= t < T-l : c_t != c_(t+l)},   A(l) = (T - l - 2 D(l))/(T - l),
z(l) = A(l) sqrt(T - l).
```

`L = 2^22 = T/2` so every lag retains at least `T/2` samples.

`z` is computed by FFT for speed. **Gate:** the FFT values must agree with a
direct `numpy` mismatch count at 24 lags spread over the range, to within
`1e-6` absolute in `z`. If any disagrees the run aborts and reports nothing.

## 2. Thresholds, with the magnitude floor stated before the run

Test count `N = L = 4,194,304`. Two-sided Bonferroni at family-wise
`alpha = 0.05` gives per-hypothesis `1.192e-08`, i.e.

```text
thr_bonf = 5.701.
```

The floor this must be read against: for `N` i.i.d. standard normals the
expected maximum absolute value is about `sqrt(2 ln 2N) = 5.646`. **These two
numbers are within one percent of each other.** A sweep of this many lags is
therefore expected to produce a maximum near `5.65` under the null, and
reporting `max |z| ~ 5.6` as a finding would be reading the sample size.

## 3. Predictions, and the kill conditions

**Q1 (the exclusion, the point of the run).** No lag has
`z(l) >= thr_bonf`. Then for every `p <= L`,
`q > (T - p - thr_bonf sqrt(T - p))/2`, giving at `p = L` the band
`p <= 4,194,304` with `q <= 2,091,314`, i.e. `p + q` excluded to about
`6.29e6` against the currently recorded `1.095e6`.

*Kill:* some lag has `z(l) >= thr_bonf` **AND** `z(l)` exceeds the empirical
maximum `|z|` over 20 i.i.d. Bernoulli(1/2) seeds at the same `T` and the same
lag range. **Both conjuncts are required.** A Bonferroni crossing alone is not
a kill at this `N`, for the reason in section 2. If the kill fires the correct
reading is not "Rule 30 is periodic" but "this lag needs an artifact audit",
and the run reports the lag and stops.

**Q2 (one-sidedness, which makes the exclusion robust).** The exclusion uses
only the ABSENCE of a large POSITIVE `z`. A large negative `z` is
anticorrelation and cannot indicate periodicity. So the run reports
`max z` and `max |z|` separately, and the exclusion is computed from
`max z` alone.
*Kill:* none. This is a definitional point, recorded so a later reader does not
tighten the exclusion using `|z|`.

**Q3 (power controls, each named with the test it must break).** Registered in
advance, and a failure here forces INCONCLUSIVE rather than a passing null:

* `period_1048573`: i.i.d. bits repeated with prime period `1,048,573`. MUST
  produce `z(1048573) > 1000`.
* `rule90`: the Rule 90 centre column, which is 1 then identically 0, i.e.
  eventually periodic with period 1 and preperiod 1. MUST fire at lag 1 with
  `z(1) > 1000`.
* `sturmian`: the Fibonacci word, aperiodic with exact frequencies. Registered
  as a NEGATIVE control: it must NOT produce a `z` above `thr_bonf` at any lag
  outside its own self-similar structure. Its purpose is to show the sweep does
  not fire on mere aperiodic structure.

*Kill:* either positive control failing to fire. **If that happens this run is
INCONCLUSIVE and the exclusion is NOT recorded**, whatever Rule 30 did. This
clause is written because the a18 arm's own registered control `lag1000` was
provably null and its headline was reported anyway; that is the error being
avoided here, deliberately and by name.

## 4. What this cannot do

The exclusion is a BAND, not a bound in one variable: it trades period against
preperiod and says nothing about `p > 2^22` at any `q`. It does not prove P1
and cannot: an eventual period larger than the trace is untouched, and no
finite `T` reaches the quantifier. It does not touch P2. It is not independent
of the a18 result, it is the same argument at larger `T` and wider `L`, so it
SUPERSEDES rather than confirms that record's numbers. It re-uses a stored
trace and does not re-derive Rule 30 beyond the validation prefix.

No claim in section 3 may be reported unless its computation ran.
