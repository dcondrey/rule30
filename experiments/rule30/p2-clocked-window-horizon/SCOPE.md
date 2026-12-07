# Scope of the 2026-09-29 period extension

Written 2026-09-29 before `extend.py` exists or runs. `PREREGISTRATION.md`
(2026-09-19) is unchanged and governs the protocol; this file registers only
the extension.

## Question

`RESULTS.md` (2026-09-19) is titled "for every period through 16", but
`clocked.json` covers only `p = 1..8, 12, 16`, the sweep `PREREGISTRATION.md`
section 3 registered. Two questions:

1. Do the periods `p = 9, 10, 11, 13, 14, 15`, never run, follow outcome A
   under exactly the registered protocol (same `orbit.bin`, `T = 2^20`,
   `RMAX = 31`, criteria E1/E2, budget law, null seed `20260919`, gates G1..G5)?
2. Does outcome A persist above `p = 16`, up to `p = 32` if runtime allows?
   `p > 16` is listed as "not covered" in `PREREGISTRATION.md` section 6; this
   extension is a post-hoc sweep of the same protocol, not part of the original
   registration, and is reported as such.

Also: `clocked.py`, unchanged, must reproduce `clocked.json` byte for byte.

## Method

`extend.py` imports `clocked.py` unmodified and calls its `scan`, `horizons`,
`birthday_radius`, `null_model`, `fixture_gate` and `witness_gate` with a
different period tuple. `p = 1` is included as the G2 fixture. The null
realisation does not depend on the period set (it is drawn once from the seed),
and a period's rows depend only on that period, so the rows for any period also
in `clocked.json` must equal it exactly; `extend.py` includes `p = 4, 8, 12, 16`
as that cross-check.

## Criteria (same as PREREGISTRATION.md section 5, per new period)

- **A (kill of the lever).** Every horizon `r_pair, r_one, r_half` within 2 of
  its budget prediction (`r_pair` against `r_b_pair`, `r_half` against
  `r_b_ret`, `r_one` against `r_b_ret - 1`; G5 in `clocked.py`, reused
  unchanged, checks the null's `r_one` against `r_b_ret` with the same
  tolerance 2), orbit minus null
  within 2 at every period, no radius with phase-matched repeats and no
  refutation, and no excess equal-`K` rate at repeated pairs.
- **B (finding).** Some period's orbit horizon exceeds its prediction by more
  than 2, or exceeds the null at the same period by more than 2, or the
  multiples of four (`12, 16, 20, 24, 28, 32`) sit systematically above the
  others. Equal-`K` excess: with about 30 periods tested, a single
  `(o-n)/sqrt(o+n)` at `r = 9` above 3 is flagged (Bonferroni-scale threshold,
  as in the sibling `p2-history-window-horizon`); values in `[2, 3)` are
  expected by chance at this multiplicity and are not a finding.
- **C (finding).** A `(p, r)` with phase-matched repeats and neither a killing
  pair nor disagreeing returns.

## What an outcome would and would not imply

A at every new period makes the title's "every period through 16" true, and
extends it to the highest period run. It still proves nothing about P2, is
finite (`T = 2^20`), and the null match is statistical. B or C would not imply
a correction exists; it would call for the explicit solve and `T = 2^21` test
registered in outcome C.

Wall: the run stops at the largest period set whose scan finishes within about
45 minutes of wall-clock at 1 process; the highest period run is reported.
