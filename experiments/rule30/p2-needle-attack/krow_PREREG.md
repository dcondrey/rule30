# Preregistration: killing-row / survival-row aligned extremal state comparison

Date: 2026-09-06. Frozen before any run. Directory
`experiments/rule30/p2-needle-attack/`, files `krow_*`.

## 0. The gap this fills, stated so it is not a rebuild

`estate_RESULTS.md` (2026-09-05) compared the extremal forcing STATES across
`n` and found no family. Every comparison in that file used **one row anchor:
row 0**, the live state `edge[:-1]` immediately after the padded source
`(0)^n W`. It varied the INDEX-axis origin (prefix = shallow/newest cell,
suffix = deep/cut cell), the relation (agreement run, containment, `2^k`
cocycle signature, alpha-support geometry), the stride (1, 2, 4), the arm and
the tail. It never varied the ROW anchor.

Both `estate_RESULTS.md` §Verdict and `RESULTS-TERMINAL-CLASS-ARCHAEOLOGY.md`
§12 flag this explicitly as the one alignment not covered, and instruct that
the negative must not be read as excluding it.

This prereg covers exactly that residual: compare the states at a row anchored
to the survival run (the killing row, and rows counted back from it) instead
of at row 0.

**Why it is not the same test.** The states at different `n` have different
survival lengths (max_survival 8-13 over n=10..20, non-monotone). A row-0
comparison forces two states into correspondence at a moment that is a
different distance from each one's kill event. The substantive hypothesis the
residual encodes is *convergence*: the forcing runs a transient and the
extremal states approach a common configuration at the moment of death, which a
row-0 comparison cannot see. This is the reverse of the row-0 hypothesis
(common origin, divergent futures), not a restatement of it.

## 1. Objects

For an extremal live state at cell `(n, c, arm)` with survival `s`, let
`S(t)` be the live state (`edge[:-1]`) just before forcing row `t`, for
`t = 0..s`. `S(0)` is the object `estate_*` already tested. `|S(t)| = 2n+t-1`.

Row anchors tested:

| anchor | row |
|---|---|
| `K0` | `t = s` (killing row: the row whose forced symbol breaks the hard-core run) |
| `K1` | `t = s-1` (last surviving row) |
| `K2` | `t = s-2` |
| `R0` | `t = 0` (CONTROL: must reproduce `estate_RESULTS.md` §2) |

Index-axis alignments: `prefix` (from index 0, shallow/newest) and `suffix`
(from the cut end, deep/oldest). Both, as in the prior test.

## 2. Null model

The null population at cell `(n, c, arm)` is the stored `typical_sample`
(non-extremal reachable live states, <=1500, seed 0). Each typical state is
forced under the SAME rule and anchored at ITS OWN killing row (its own
hard-core survival `s'`), so the null answers the correct question: "does a
generic state, viewed at its own moment of death, agree with an extremal state
viewed at its moment of death, as well as two extremal states do?"

`A_a` = max agreement (longest common prefix or suffix, per alignment) between
an anchored extremal state at `n` and one at `n+stride`.
`A_b` = 95th percentile of anchored-extremal(`n`) vs anchored-typical(`n+stride`).
Separation `= A_a - A_b`.

Typical states with `s' < 1` (resp. `< 2`) are excluded from the `K1` (resp.
`K2`) null, and the exclusion count is reported.

## 3. Questions, strong outcomes, kill conditions

**(Q1) Cross-n family at a survival-anchored row.**
- Family iff `separation >= 2` on `>= 70%` of consecutive pairs in some
  (arm, tail, alignment, anchor in {K0,K1,K2}).
- STRONG: additionally the anchored states are equal across `n` on a majority
  of pairs, up to a fixed length-normalizing operation, in some cell family.
- KILL: best fraction over all (arm, tail, alignment, anchor) `< 0.70`.

**(Q2) Convergence, i.e. does the kill anchor beat row 0.**
- STRONG: `K0` (or `K1`, `K2`) separation fraction exceeds the `R0` fraction by
  `>= 0.30` in the same (arm, tail, alignment). This is the direct test of the
  convergence hypothesis and can fire even if Q1's absolute threshold does not.
- KILL: no anchor beats `R0` by `>= 0.30` anywhere.

**(Q3) Fixed operation at the kill anchor.**
- `o1` anchored `S_n` is a low-index prefix of anchored `S_{n+1}`;
  `o2` anchored `S_n` is a high-index suffix of anchored `S_{n+1}`.
- STRONG: either holds on `>= 70%` of pairs in some (arm, tail).
- KILL: both `< 70%` everywhere.

Strides 1, 2, 4 for Q1 and Q3, as in the prior prereg.

## 4. Controls that must pass before any result is read

1. `R0` anchor + prefix/suffix must reproduce `estate_RESULTS.md` §2 numbers
   (best fraction 0.20 at stride 1, 0.22 at stride 2, 0.29 at stride 4).
2. Recomputed `S(0)` from the stored `full_edge` must equal the stored
   `live_state` for every extremal record.
3. Re-forcing each extremal record from `S(0)` must reproduce the stored
   `continuation` and `survival` exactly.
4. Forcing typical states must find exactly one legal symbol per row (the same
   determinism the extremal forcing asserts); any violation is a hard stop.
5. `|S(t)| = 2n+t-1` asserted at every anchor.

## 5. What a positive result would and would not buy

A positive Q1/Q2 would restore ONE prerequisite of the endpoint-restart cocycle
template: a family of extremal states, seen at the right moment. It would NOT
by itself put the template in range. `estate_RESULTS.md` §6 records a second,
independent obstruction: the template needs an autonomous finite quotient of
BOUNDED dimension, and the live-state dimension grows as `2n` with a dense,
reshuffling kill support. A family at the kill anchor would have to be
accompanied by a bounded-window kill rule, which is a separate question this
prereg does not test. Any positive here is reported as "one of two
prerequisites recovered", never as "the template applies".

A negative closes the last flagged alignment on this door and the archaeology
§12 residual can be marked resolved.

## 6. Not tested here

Killing-row alignment of the SOURCE words or continuation STRINGS
(`RESULTS-FIBER-EXTREMAL-FAMILY.md` already negative on strings; the state is
the new object). Anchors past the killing row. Non-hard-core survival
definitions.
