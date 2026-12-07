# Pre-registration: does a 0-initial right half-line lock under a periodic centre drive?

Written before the sweep was run.  2026-09-07.

## The object, and why it is not the ladder or the alt-trace fiber

Rule 30 is `x_i(t+1) = x_{i-1}(t) XOR (x_i(t) OR x_{i+1}(t))`.  The half-line
`i >= 1` therefore needs only `x_0` as its left boundary, so with the seed's
own initial data (`x_i(0) = 0` for all `i >= 1`) the **entire right half-plane
of the lone-seed diagram is a deterministic function of the centre column
alone**.  No freedom, no fiber, no free boundary.

| | ladder / `RESULTS-alt-trace-fiber.md` | this |
|---|---|---|
| direction | leftward inverse transduction | forward, rightward |
| right half | quantified over (free, obstruction F) | **pinned to the seed's zeros** |
| unknown | which right half is compatible | none: `col_1` is determined |

`RESULTS-alt-trace-fiber.md` enumerates right halves at `W = 10, 12` and finds
left-periodic members (the `{1,4}` wallpaper), concluding "any proof must again
use left-finiteness of the seed".  This arm uses the corresponding right-side
initial condition instead of quantifying it away.

## The implication being tested

> **(Lock)**  If the lone-seed centre column were eventually `p`-periodic,
> `col_1` would be eventually periodic too.

(Lock) + Kopra 2023 Thm 3.5 / Jen 1990 Prop. 3 (width-2 traces are never
eventually periodic) would give P1.  This arm does not prove (Lock); it runs
the decisive kill test on the stronger, drive-universal form of it.

## Pre-registration

**Task.**  For every primitive nonconstant necklace `w`, `p = |w| = 2..12`,
set `c(t) = w[t mod p]`, initialise `x_i(0) = 0` for `i >= 1`, evolve Rule 30
on the half-line for `T` steps, and decide whether `col_1` is eventually
periodic.

**Metric.**  Minimal eventual period `q` of `col_1` after discarding a 20%
transient, searched to `Qmax`, and accepted only if the tail holds at least 10
full repetitions.  Otherwise reported as "none <= Qmax", never as aperiodic.

**Controls, asserted before any sweep number is read.**
* `V1` validation: driving the half-line with the **true** centre column must
  reproduce the true lone-seed `col_1`, `col_2`, `col_3` bit for bit.  If this
  fails the harness is not modelling the seed and nothing else counts.
* `V2` constant drives: `w = 0` and `w = 1` (recorded, not swept).
* `V3` rule 90 control: identical harness with XOR.  Rule 90's half-line is
  linear, so a lock there would mean the phenomenon is not the OR.

**Strong outcome.**  Every swept `w` locks for rule 30 and rule 90 does not.
Then (Lock) is plausible and the proof target becomes a driven-CA attractor
lemma on a half-line, which is a different and much smaller object than
anything in this archive.

**Kill conditions.**
* `K1` some `w` gives `col_1` with no period <= `Qmax`, stable under doubling
  `T`.  Then (Lock) in its drive-universal form is FALSE; report the witness.
* `K2` rule 90 locks the same way.  Then the phenomenon is not the OR and
  fails the Rule 90 filter.
* `K3` `V1` fails.  Harness invalid, discard everything.

**Scope recorded in advance.**  A `K1` witness refutes the drive-universal
form.  It does **not** by itself refute the seed-specific (Lock), because a
periodic word need not be realisable as any Rule 30 centre column.  Which of
the two is refuted must be stated when reporting.
