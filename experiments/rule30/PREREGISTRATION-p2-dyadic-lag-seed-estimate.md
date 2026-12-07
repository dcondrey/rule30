# Pre-registration: the dyadic-lag disagreement ratio on the actual Rule 30 centre trace

Date: 2026-09-21. Written and committed before the measurement runs.

## 0. What is being tested and why it is not yet done

`r30-sdc-dyadic-hypothesis-suffices` (conditional) states: with `c_t` the
singleton Rule 30 centre trace, `D = {2^a - 2^b : a > b >= 0}`, and

```text
D_N(h) = #{ 0 <= t < N-h : c_t != c_(t+h) },
```

if `liminf_(N->inf) D_N(h)/(N-h) >= 1/2` for every `h` in `D`, then the centre
density is 1/2, P2 follows, and every eventual period is excluded, so P1 follows
too. Two of the catalog's eight conditional bridges rest on it.

`p2-sparse-difference-correlations-audit.json` already exists and its own
`status` field reads "universal inequalities and explicit controls; no Rule 30
seed estimate". It checks the reduction's algebra, 178 Rule 90 finite formulas
and an artificial periodic control (`110100010000`, one-density 1/3). The
statistic above has never been evaluated on the actual trace.

The stored trace is `experiments/rule30-subword-extended/rule30_center_8388608.bin`,
2^23 bits.

## 1. What this can and cannot do

It can only KILL. No finite `N` establishes a `liminf`, so a run in which every
ratio sits at or above 1/2 confirms nothing and will be reported as confirming
nothing. The asymmetry is the whole reason to run it.

## 2. The measurement, fixed now

For every `h = 2^a - 2^b` with `22 >= a > b >= 0` that is at most `N/2`, compute
`D_N(h)/(N-h)` at the nested prefixes `N = 2^20, 2^21, 2^22, 2^23`. Report every
lag; none is dropped.

## 3. Kill condition

The hypothesis is killed for a lag `h` when its ratio is below 1/2 at the two
largest prefixes AND does not increase from `N = 2^22` to `N = 2^23`, i.e. the
shortfall persists or deepens as `N` grows. A single sub-1/2 value at one
prefix is NOT a kill and will not be reported as one: the quantity is a
`liminf` and finite dips are permitted by it.

Registered expectation, stated so it can be wrong: no lag fires the kill, and
every ratio lies within `0.49` to `0.51` at `N = 2^23`. If ratios are instead
spread widely while never persistently below 1/2, that is neither a kill nor a
confirmation and will be reported as the third outcome it is.

## 4. Controls that must pass before any Rule 30 number is read

1. The artificial periodic control of the existing audit, `110100010000`, must
   reproduce its recorded `positive_dyadic_difference_correlations` of
   `{6: 1/3, 12: 1}` under the new code path. A periodic word must show the
   hypothesis FAILING, since an eventually periodic trace has `C_N(h)/N -> 1`
   at a dyadic `h` divisible by its period, which is `D_N(h)/(N-h) -> 0`.
2. The Rule 90 lone-seed centre column, which is eventually constant, must also
   fail: `D_N(h)/(N-h) -> 0` for every `h`.

If either control does not fail the hypothesis, the code does not implement the
statistic and no Rule 30 value from it is usable.

## 5. Scope

One trace, one statistic, four prefixes. It bears on `r30-sdc-dyadic-hypothesis-suffices`
and nothing else, decides no node, and its non-kill outcome is worth exactly
nothing beyond removing one cheap way the bridge could have already been dead.
