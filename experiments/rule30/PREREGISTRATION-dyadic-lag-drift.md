# Pre-registration: drift of dyadic-lag correlations on the Rule 30 centre column

Date: 2026-09-16, written before the run and before the script exists.
Script (to be written): `dyadic_lag_drift.py`. Artifact: `dyadic-lag-drift.json`.

## 1. What is already settled, and is therefore not the question

Rule 30's centre column was the generator behind Mathematica's original
pseudorandom integers and has passed standard randomness batteries since
Wolfram 1985. That its ordinary autocorrelations sit at the incoherent-noise
scale at practical lags is **expected and not a finding**. A single-horizon
measurement at `N = 2^25` over 211 dyadic lags was run on 2026-09-16 before
this pre-registration and found exactly that: mean `|C_N(h)/(N-h)|` of
1.34e-04 against a `1/sqrt(N)` reference of 1.73e-04, with a matched
non-dyadic control at 1.35e-04. That measurement is the cheap disconfirming
test, it did not fire, and it is reported here as prior context rather than as
a result of this run.

Anything this run reports about the *level* of the correlations is validation
of a settled empirical fact. It is kept visually separate in the write-up.

## 2. The open question

`RESULTS-p2-sparse-difference-correlations.md` proves that

> if `limsup_(N->inf) C_N(h)/N <= 0` for every `h` in `D = {2^a - 2^b : a > b >= 0}`,
> then centre density is 1/2, so P2 follows, and every eventual period is
> excluded, so P1 follows.

catalogued as `r30-sdc-dyadic-hypothesis-suffices`. The hypothesis is an
**asymptotic** statement. No finite computation can confirm it. A finite
computation can only ask whether the finite data are consistent with it, and
the informative quantity is therefore not the level at one horizon but the
**drift across horizons**:

    R_N(h) := sqrt(N) * C_N(h) / (N - h).

Under square-root cancellation `R_N(h)` is `O(1)` in `N`. Under a persistent
correlation `C_N(h)/(N-h) -> c > 0` it grows like `sqrt(N)`. No prior
measurement in this repository or, as far as the archive records, elsewhere
targets the dyadic subfamily `D` specifically, because the sufficient
condition naming `D` was written this week.

Two questions, both open:

- **(Q1) Drift.** Does `max_(h in D) |R_N(h)|` grow with `N`?
- **(Q2) Specialness.** Is the dyadic family `D` distinguishable from generic
  lags of the same magnitude?

Q2 matters independently of Q1: if `D` behaved differently from generic lags,
that is structure in the centre column at exactly the lags the sufficient
condition needs, whichever direction it pointed.

## 3. Protocol

- **Source.** The existing `wdr_billion.bin` cache, payload offset 239. The
  first 29 centre bits must equal `11011100110001011001001110101` or the run
  aborts. The used payload's sha256 is recorded in the artifact.
- **Ladder.** `N = 2^22, 2^23, ..., 2^29`, eight rungs, nested prefixes. Nested
  prefixes are not independent of one another and the write-up must say so.

  **Amendment, 2026-09-16, made before any result was computed.** The ladder
  originally began at `N = 2^20`, which is the lag limit, so the largest lag
  left a span of `N - h = 0` and the first rung divided by zero. The run
  aborted on that and no correlation was reported. Starting at `2^22` gives
  every lag a span of at least `3N/4` at every rung and keeps the lag set
  fixed across rungs, which is what a drift comparison needs. The alternative,
  restricting the lag set per rung, was rejected because it would compare
  different lag families at different `N`. Nothing about the statistic, the
  kills or the control changed.
- **Lag set.** Every `h = 2^a - 2^b > 0` with `h <= 2^20`; 211 lags.
- **Control.** For each rung, a seeded sample of non-dyadic lags of the same
  count drawn from `[1, 2^20]`, `numpy.random.default_rng(0)`, fixed before
  the run and identical across rungs.
- **Reported.** Per rung: the full distribution of `|R_N(h)|` over `D` and
  over the control (min, quartiles, max, mean), not bare means. The per-lag
  series for the three largest `|R|` lags. The log-log regression slope of
  `max_(h in D) |R_N(h)|` against `N`.
- **Seeded and deterministic.** One integer seed, recorded. Exact integer
  popcounts, no floating point in the correlation itself.

## 4. Outcomes, fixed before the run

- **(K1) Drift kill.** If the log-log slope of `max_(h in D) |R_N(h)|` against
  `N` exceeds `0.25` over the ten rungs, the noise-scale reading is wrong and
  the dyadic-lag route is empirically damaged. Reported as a kill.
- **(K2) Persistence kill.** If any single `h in D` has
  `|C_N(h)/(N-h)| > 1e-3` at all three of the top rungs, that lag is a
  candidate counterexample to the hypothesis and is reported as a kill, with
  the lag named.
- **(K3) Specialness.** If `max_(h in D) |R_N(h)|` exceeds
  `max_(control) |R_N(h)|` by a factor greater than 2 at the top rung, `D` is
  distinguishable from generic lags and that is reported as a positive
  finding, not a kill.
- **Null outcome.** Slope near zero, no lag persisting, dyadic and control
  distributions overlapping. **This is the expected outcome.** It is
  consistent with the hypothesis and is *not* evidence that the hypothesis is
  true, because the hypothesis is asymptotic and the measurement is finite.
  The write-up must say this in those words.

A kill firing is the informative case here and K1 and K2 can both fire on
plausible data: a slope of 0.5 is exactly what a persistent correlation at one
dyadic lag would produce, and 1e-3 is roughly six times the `1/sqrt(N)` scale
at the top rung.

## 5. What this run cannot do

It cannot prove the hypothesis, it cannot bound `liminf`, and a null result
does not make the remaining estimate easier. `r30-sdc-dyadic-lag-set-sparsity`
already says the sparsity of `D` weakens what a sufficient theorem must
assume without making the estimate on those lags easier for the Rule 30 seed.
Nothing here changes that. P1, P2, P3 and PT2 remain open whatever this run
reports.
