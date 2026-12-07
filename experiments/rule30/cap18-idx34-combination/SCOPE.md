# Scope: does the periodic-tape orbit obstruction close or shrink seam 34?

Date: 2026-09-29. Target node: `cap18_idx34`
(`30322(2)^a100(0)^b32`). Inputs:
[../cap18-idx34-periodic-tapes/RESULTS.md](../cap18-idx34-periodic-tapes/RESULTS.md)
(every eventually periodic tape has `sig(t)` outside every `V_N`; `V_inf`
membership is shift-invariant) and
[../cap18-prefix-relations/RESULTS-ORDERED-DEFECT.md](../cap18-prefix-relations/RESULTS-ORDERED-DEFECT.md)
(every finite signed column word `W(0)` lies in some `V_N`).

## Precise question

1. Which mortality notion does closure of seam 34 have to deliver: for the
   capacity-18 rung, for the kernel-checked `capacity -> mortality` edge
   (`mortality_of_capacity_budget`) and for `mortality -> pt2`?
2. Does unbounded survival of one endpoint give an infinite surviving tape,
   and does unbounded survival over the family give an immortal limit point,
   with the actual transition structure?
3. With `S = {t : sig(t) in V_inf}` the residual set, is "no seam-34 endpoint
   has its tape in `S`" a strictly smaller obligation than seam-34 mortality,
   or a restatement? What is "S empty" equivalent to?
4. Does any catalogued result exclude aperiodic tapes in `V_inf`?
5. The distance from seam-34 closure to P1.

## Pre-registered criteria

- Success (reduction): a written proof that the combination replaces the
  seam-34 obligation by a statement that is implied by it and does not imply
  it back, with the new statement precisely stated.
- Success (closure): a proof of individual or uniform mortality of seam 34.
- Kill (circularity): a proof that the residual statement is equivalent to
  the original obligation (per member), or implies a strictly larger open
  node. Either outcome is reported as "closes nothing" in the Net effect.
- Computation is used only to check implementation-level identities the
  proofs rely on (letter triangularity, 2-power orders at small depth,
  frontier column = positive letter word applied to zero, zero-input
  continuation = Z run of the birth suffix). No finite-depth sample is
  promoted to an all-depth statement; lifetime samples of finite columns or
  zero continuations are not claims.

## What an outcome would and would not imply

- A reduction would change the `cap18_idx34` next action; it would not by
  itself close the capacity-18 rung (three other open seams) or the
  `capacity` node (every K).
- A circularity result says only that this combination gives no leverage; it
  does not say seam 34 is open in any stronger sense than before.
- Nothing here bears on the 2-adic parameter limits except where stated
  with proof.
