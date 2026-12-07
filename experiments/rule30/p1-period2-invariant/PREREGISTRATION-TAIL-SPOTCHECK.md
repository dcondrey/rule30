# Pre-registration: are the period-5 and period-18 tails settled states?

Date: 2026-09-17. Written before the run.

## Why

`docs/rule30/paper-pt2/main.tex`, Section "Does every trace settle?", says:

> In spot checks that were not logged, none of twelve sampled period-5 tails
> and none of six period-18 tails has a periodic near-wall column, and the six
> period-18 tails are not periodic when the trace is extended to `k = 8200`.

Twelve and six sampled seeds with no script and no log is the weakest evidence
in that section, and it carries the section's conclusion: that the period-5 and
period-18 tails are stretches of the margin regime rather than settled states.
This replaces the sample with the whole population and writes a log.

## Population

Every strict settler of period 5 and of period 18, as
`forward-boundary/strengthen/strengthen_4.py` defines them and as
Table `tab:settle` reports them: width-16 right seeds whose trace
`rho[k] = s(2k, 1)` to `k = 2048` (from `M = 4096` rows) satisfies
`column_period(rho, 60, 10)`, i.e. is periodic with period at most 60 and at
least ten periods in the tail. Table `tab:settle` gives 4,175 seeds of period 5
and 140 of period 18; the run recomputes the population rather than reading
those numbers, and a disagreement with 4,175 or 140 is itself a finding.

## The two tests

**A, extension.** Recompute `rho` to `k = 8200` (`M = 16400` rows) and re-apply
`column_period(rho, 60, 10)`. A seed **passes** (is not settled) when the test
returns `None` at `k = 8200` although it returned a period at `k = 2048`.

**B, near-wall column.** `near_wall_pattern` of `forward-boundary/shield_certificate.py`
takes the largest `j*` such that columns `1..j*` are periodic with preperiod at
most `max_pre`, using `column_period(col, 64, 10)` on the full-time column.
Column 1 is `s(t, 1)` at every `t`, so `j* = 0` exactly when the full-time
column 1 is not periodic within `max_pre`, and only a seed with `j* >= 1`
needs column 2 computed. Following `strengthen_4.py`, `max_pre = 2 * pre + 2`
with `pre` the trace preperiod from the `k = 2048` fit, in `t` units. A seed
**passes** (has no periodic near-wall column) when `j* = 0`.

Both tests are applied to every seed in the population, not a sample.

## Outcome and kill

**Confirms the paper** if every period-5 and every period-18 settler passes both
tests. The paper's sentence then loses "in spot checks that were not logged" and
"twelve sampled" / "six", and states the exhaustive result with this log.

**Kill.** If any period-5 or period-18 settler is still periodic at `k = 8200`,
or has `j* >= 1`, the claim is false as written and the paper is corrected, not
the script. A single such seed is enough: the paper's sentence is universally
quantified. The correction would be to report the count and the seeds, and to
weaken the conclusion that follows it, namely that genuine settling into a
shield happens within the first 80 symbols or not at all.

**Not decided by this run.** Whether a seed settles beyond `k = 8200`. The
horizon is the one the paper already quotes and the test inherits its limit;
a negative here is "not periodic as far as `k = 8200` shows", never "never
periodic". Periods 2 and 7, whose preperiods are at most 80, are outside the
population and untouched by either outcome.
