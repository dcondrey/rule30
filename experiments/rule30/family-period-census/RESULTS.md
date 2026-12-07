# No speed-one left-permutive radius-one rule has a period-two-or-more centre from any finite seed through width 13

Date 2026-09-30. Scope `SCOPE.md`, script `census.py`, records `census_w10.json` (all eight
quiescent rules, widths 1 to 10, 420 steps, periods 2 to 12, preperiod 150) and `census_w13.json`
(the four speed-one rules, widths 11 to 13, 500 steps, periods 2 to 16, preperiod 200);
independent check `verify.py`, receipt `verification.json`. Nothing here changes a prize status.

**Family period census.** Among the eight radius-one rules `x' = p XOR g(q,r)` with `g(0,0) = 0`,
no finite seed of width at most 13 has a centre column eventually periodic with period 2 to 16
under any of the four rules whose left edge advances one cell per step (Rules 30, 90, 150 and
210: 512 seeds each through width 10 and 3,584 each at widths 11 to 13). Rule 60, whose edge
does not advance, has such seeds from width 2 (`11`, `101` with period 2; 60 seeds of period 4
and 448 of period 8 through width 10). The other three non-advancing rules (120, 180, 240) show
none through width 10.

**Reading.** The control filter (`experiments/rule30/rule90-filter/RESULTS.md`) located the OR in
the period-one exclusion, which is proved for Rule 30 and false for the controls. This census
says the period-at-least-two exclusion is, as far as measured, true for every speed-one rule of
the family and false once the advancing edge is removed. The statement "no finite seed has an
eventually periodic centre of period at least two" is therefore not Rule 30-specific, and a
proof of it from left-permutivity and the advancing edge alone, in the style of Jen's
adjacent-columns theorem, is not excluded by the filter. Together with the constant-trace
theorem that would give P1. Every current period-two route specialises to Rule 30's endpoint
coordinates before its obligation begins and so spends the OR where it may not be needed.

**Falsifier.** One seed of any width with a period-two-or-more centre under Rule 90, 150 or 210
closes this line; the census is finite evidence only, and for the linear rules the question is
an exact statement about sums of shifted Pascal columns modulo 2 that may be decidable.

## Reproduction

```sh
uv run --no-project python experiments/rule30/family-period-census/census.py 10 420 12 150 census_w10.json
uv run --no-project python experiments/rule30/family-period-census/verify.py
```
