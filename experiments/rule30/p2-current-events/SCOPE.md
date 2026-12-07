# Scope: the quarter-wave current as a count of local events (2026-09-29)

Target: `docs/rule30/REFERENCE/ATTACK-REFORMULATION.md` section 3, first attacks 1 and 2.
Sources: `aec10b5b09559ca1` (`x_0 = P(Fx) - P(x) + K(x)`,
`docs/rule30/RESULTS-other/RESULTS-quarter-wave-current-target.md` section 1),
`experiments/rule30/rule90-filter/ROUTE-p2-spatial.md` section 1 and `spatial_identity.py`
(family-wide identity, `q_j = 2 x_j g(x_(j+1), x_(j+2)) - c x_(j+1) x_(j+2)`),
`r30-black-path-flow-singleton-bias-control`, `r30-p2-orbit-closure-coboundary-scope`.

## Questions

Q1. Write `K(x) = sum_(m>=0) (q_(4m) - q_(4m+2))` for Rule 30 exactly as a signed integer count of
local events (`11` pairs, `101` triples; equivalently `1` cells, `100` triples and `11` pairs), and
state precisely which window the count lives on. Verify on 10^4 random finite rows.

Q2. On the singleton orbit through `T = 2^20`, measure the time averages of every event class
entering `K_t` and of `K_t`, `P_t` and `x_0^t`, and decide whether
`sum_(t<T) (K_t - 1/2) = o(T)` is algebraically equivalent, through the identity, to the
`11`-event density near the centre equalling a specific constant. Either state the constant and
the exact equivalence, or state the reason no such equivalence exists.

Q3. The same decomposition for Rules 90, 150 and 210 (quarter wave for `g10 = 1`, sixth wave for
`g10 = 0`), reporting the event densities that give current average 0, 1, 0.

Q4. Whether the `11`-density near the centre is the quantity the measure-rigidity route needs
(positive lower density of `11` in every empirical limit of the singleton orbit): the profile of
the time density of `11` at sites `-128 <= j < 127` over dyadic time blocks `[2^k, 2^(k+1))`,
`k <= 19`.

## Pre-registered criteria

Q1. Success: an exact identity `K = (signed event count)` holding on all 10^4 rows and on every
orbit row. A cutoff form `x_0 - x_L = P_L(Fx) - P_L(x) + K_L(x)` (`L = 0 mod 4`) is expected;
if it fails on any row, the finite-window claim is withdrawn.

Q2. The equivalence claimed in section 3 counts as ESTABLISHED only if a finite window
`[0, L]` around the centre and a constant `c` exist with
`sum_(t<T)(K_t - 1/2) = o(T)  <=>  (1/T) sum_(t<T) N_j^t -> c` for some fixed `j` in the window,
by algebra alone (no assumption on the density of another column). It counts as REFUTED if the
identity, cut at any finite `L`, ties the local current to the density difference of columns
`0` and `L` rather than to `1/2`, so that the only exact statement is the global one, whose time
average is a spatial alternating sum of event densities over every column `j <= t`.
Expected outcome, stated before the run: refuted in that sense; the time average of the global
current equals `x_0`'s density minus `P_T/T` by telescoping and carries no independent constant.

Q3. Controls: Rule 90/210, `K_t = 0` for all `t` in the quarter-wave form (proved,
`ROUTE-p2-spatial.md` section 2); Rule 150, `K_t = (0,2,2,0)[t mod 4]`. The event decomposition
must reproduce these exactly to `T = 2^20`; a single discrepancy is a bug in this directory.

Q4. The reformulated premise is REFUTED for the singleton if the `11`-density at the centre pair
`(0,1)` over the dyadic blocks `k = 10..19` decays monotonically and the last block is below half
of block 10. It is SUPPORTED (as a finite measurement, not a theorem) if every block from
`k = 10` lies within `3/sqrt(2^k)` of the block-19 value and the profile over `|j| <= 128` is
flat to the same tolerance. Any other pattern is reported as is.

## Rule 210 outcome the result must have

Rule 210's singleton contains no `11` at any time, its centre is eventually zero, and its
quarter-wave current vanishes identically. Every statement made here for Rule 30 must reduce on
Rule 210 to: `K_t = 0`, every `11`-density `0`, current average `0`, and the reformulated premise
false. A statement whose proof survives unchanged on Rule 210 is filed as support, not as a
closing step. Q1 and Q3 are column-blind (support). Q4 uses (C), `11` creation, which no control
has; it is a measurement of the premise, not a proof of it.

## Amendment before any result was read (2026-09-29, same sitting)

The pilot run measured 58 s for the first `2^16` steps of Rule 150 with per-step cost growing
linearly in `t`, so `T = 2^20` would take about four hours per rule. `T` is reduced to `2^18` for
all four rules; the Q4 criterion reads over dyadic blocks `k = 10..17` and the reference block is
`k = 17`. Nothing else changes.

## Computation

`uv run --no-project python`, big-integer rows, at most two processes, each run logged in this
directory. Random-row checks are a separate script. `verify.py` recomputes the identities with an
independent numpy implementation, replays the first `2^12` steps of every orbit, checks the
telescoped sums of the stored series, hashes the artifacts, and must fail on a corrupted series.
