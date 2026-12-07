# Scope: eventually periodic scalar tapes against the finite signed-word orbit

Date: 2026-09-29. Target node: `cap18_idx34`. Parent record:
`r30-cap18-idx34-ordered-defect-dictionary`
(`experiments/rule30/cap18-prefix-relations/RESULTS-ORDERED-DEFECT.md`, section 6).

## Question

Section 6 of the parent proves that every column `W(0)`, for `W` a finite signed
word in the four column-letter automorphisms, lies in
`V_N = {x : H^N x is eventually zero}` for some `N`, where `H = A^-1`, and that
the two constant-tape terminal signatures `(03)^inf`, `(30)^inf` lie in no `V_N`.
It leaves nonconstant infinite guarded tapes open.

For an infinite scalar tape `t` in `{0,1}^N`, let `sig(t)` be the unique infinite
temporal column whose length-`j` prefix is the retained
`cumulative_history_transfer.signature(t[:j])` (chronological guards retained).
The question: for every eventually periodic tape `t = w v^inf` with primitive
period `|v| <= P` (and preperiod `w` in a stated range), is `sig(t)` in some
`V_N`? If yes, give `N` explicitly; if no, prove it by a finite cycle of tails
under `H`.

## Pre-registered criteria

- Success (uniform exclusion): a written proof, plus an independently verified
  finite certificate, that for every primitive period `v` with `|v| <= P` (P
  stated in advance of the run as 8, extended only if cheap) and every
  preperiod, `sig(w v^inf)` lies outside every `V_N`; or a proof over a
  structured infinite family.
- Success (exception): an explicit tape with `sig(t)` in `V_N`, certified
  by an exact computation of `H^N sig(t)` being eventually zero, with the
  reduction from the infinite column to a finite check written out.
- Kill / wall: if `sig(t)` for some periodic `t` is not provably eventually
  periodic (its tail cannot be reduced to a finite object), the tail-cycle
  method does not apply to that tape; this is reported as the wall, with the
  measured evidence, not papered over by prefix sampling. A fixed-depth
  prefix agreement is never promoted to a statement about the infinite column.

## What an outcome implies and does not imply

- Exclusion for a tape `t` means: no pair of integer parameters `a,b` of either
  sign (no finite signed column word at all) produces `t` as the infinite
  future scalar tape of the family-34 endpoint (4). It says nothing about
  finite physical lifetimes, uniform mortality of seam 34, or noninteger
  2-adic parameter limits, whose columns need not lie in any `V_N`.
- An exceptional tape in some `V_N` would not show that any finite word
  realizes it: `V_N` membership is only the necessary condition used by the
  obstruction. It would identify a tape the obstruction cannot exclude.
- Aperiodic tapes are out of scope.
