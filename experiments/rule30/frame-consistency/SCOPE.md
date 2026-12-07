# Frame consistency: scope and pre-registration

Date 2026-09-29. Directory `experiments/rule30/frame-consistency/`. A written-mathematics
task with one small check; no census, no background jobs.

## Question

Let `s(t,x)` be the lone-seed Rule 30 diagram, `c_t = s(t,0)`, `r_t = s(t,1)`, and let
`Phi(c,r)` be the left-permutive reconstruction of the closed left half-plane `x <= 0` from
the two columns (`s(t,x-1) = s(t+1,x) XOR (s(t,x) OR s(t,x+1))`, applied column by column
leftwards). The left light-cone frame is `L_j[t] = s(t,-t+j)`, with the proved recurrence
`L_j[t] = L_(j-2)[t-1] XOR (L_(j-1)[t-1] OR L_j[t-1])` (`df6106beed811854`,
`e186a5b52c7a2597`) and the depth table `3, 8, 29, 400, 87867` for periods
`2, 4, 8, 16, 32`.

The frame-consistency obligation FC to be written down: *no eventually periodic `c` is
consistent with the singleton's known left frame*, quantified over the infinite tail of `c`
only, with no onset variable. The task is to (1) state FC precisely for a chosen frame
property `Pi`; (2) classify FC against P1 and R1 (`73a5bb062873a7de`, `23894e5200c348d9`
prove R1 <=> P1), expecting collapse; (3) state and evaluate the Rule 210 analogue; (4) run
at most one small computation if it decides a step of (2) or (3).

## Pre-registered outcomes

- **Collapse** (expected): with `Pi` = the singleton's frame cell by cell, FC is `c* is not
  eventually periodic` verbatim, i.e. P1, and carries no content. Reported as a restatement,
  attached to `formal_reductions`, no rung.
- **Non-collapsing variant**: with `Pi` a proper all-time property of the frame (edge
  structure, nested periodicity, the depth table), FC_Pi is at least as strong as P1. It is
  a candidate only if (i) `Pi` is proved for the singleton for all time, (ii) FC_Pi is not
  a family-wide theorem that any Rule 30 diagram with the same edge structure satisfies, and
  (iii) FC_210 is false.
- **Kill**: if every proved all-time frame property is shared by every diagram whose seed is
  supported on `x >= 0` with `s(0,0) = 1` (the class `E`), then FC_Pi is either P1 (when `Pi`
  pins the singleton) or the strictly stronger and open statement "no diagram in `E` has an
  eventually periodic column 0", and in neither case is FC a closing step.

## Rule 210 control outcome required

Rule 210's singleton centre is `1 0 0 0 ...`, eventually periodic, and its left frame is the
Rule 90 frame, `L_j[t] = C(t, j/2) mod 2` for even `j`, `0` for odd `j`. FC_210 must be
**false**: the eventually periodic centre of Rule 210 is consistent with its own frame. If
FC_210 came out true or vacuous, FC would be inadmissible (`ATTACK-REFORMULATION.md`,
section 1). The admissibility test also asks which of (A)-(D) a *proof* of FC would use; a
statement with no proof passes the test vacuously and is not a closing step.

## The one computation

`frame_check.py`, under one minute: from the singleton diagram, verify the frame recurrence
cell by cell to `T = 3000`, verify the depth-table entries `3, 8, 29, 400` for periods
`2, 4, 8, 16` in both readings (first depth whose eventual minimal period is `g`; largest
depth `D` with `L_i` eventually `g`-periodic for all `i <= D`), and compute the same table for
a handful of other seeds in `E` (`11`, `101`, `1001`, `10001`, `1 0^7 1`) and for the Rule
210 singleton. The decision it makes: whether the small depth-table entries are a property of
the singleton (then `Pi` = "depth table" partially pins the seed) or of the class `E` (then it
does not). Nothing beyond depth 420 or horizon 3000 is computed. Success and kill criteria
above do not depend on the numerical values beyond this dichotomy.
