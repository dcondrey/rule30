# Pre-registration: does a four-sheet index-15 survivor always have a four-sheet child?

Date: 2026-09-19, written before the script exists and before any parent-child
count was computed. Script (to be written): `cap18_four_sheet_propagation.py`.
Artifact: `cap18-four-sheet-propagation.json`. Data: the three completed layers of
`capacity18-guarded-15.json`, unchanged.

## 1. Settled, not the question

- Layer `d` (13, 14, 15) of the guarded lift for `213(13)^a1213(13)^b03` holds
  the old survivors `G_(d-1)`, the reachable cover over them and the survivors
  `G_d` (`RESULTS-guarded-two-block-lift.md` sections 2 to 4).
- For `q` in `G_(d-1)` let `R(q)` be its reachable new pairs (its cover rows)
  and its children the cover rows over `q` that pass all `d` guards. The
  balanced guard lemma gives exactly two children when `|R(q)| = 4`.
- Already published per layer: `|R| = 4` for 73 of 125 states of `G_12`, 122 of
  216 of `G_13`, 164 of 351 of `G_14`; order-4 cycle monodromy on 13, 11, 20
  states. Window, monodromy-plus-mask, free-group and small-nucleus keys for the
  per-state outcome are refuted. None of that links a parent to its children.

## 2. The question

Candidate inductive invariant (I): every `q` in `G_n` with `|R(q)| = 4` has a
child `q'` in `G_(n+1)` with `|R(q')| = 4`. If (I) held at every depth, the
survivor tree would be infinite and uniform mortality of index 15 would fail.
Only two generations are measurable: parents in `G_12` (children's `R` from
layer 14) and parents in `G_13` (children's `R` from layer 15). A child in
`G_15` would need the depth-16 cover, which hit its cap.

## 3. Preconditions, required before any outcome is read

1. Cover and route files match the manifest's sha256.
2. The live cover states of layer `d` are exactly the old survivors of layer
   `d+1`, as sets (216 and 351 states).
3. Liveness agrees with the chronological guard evaluated from scratch
   (`accepts()` of `guarded_two_block_lift_statistics.py`, imported unmodified).
4. Every parent with `|R| = 4` has exactly two children.
5. Per-layer histograms reproduce `capacity18-guarded-15.statistics.json`.

## 4. Outcomes, fixed now

- **(K) Kill.** Some parent with `|R| = 4`, in either generation, has both
  children with `|R| < 4`. Then (I) is false as stated. Report the failure
  count against the chance floor below.
- **(Y) Survives the screen.** No such parent in either generation. That is a
  two-generation screen at N = 73 and N = 122, not a proof: the propagation
  step is unproved, and even an all-depth proof would give an immortal 2-adic
  parameter, not an immortal natural pair `(a,b)`.
- **Chance floor.** If a child's four-sheet status were independent of its
  parent at the child layer's base rate `p` (122/216, then 164/351), the
  expected failures are `73(1-p)^2`, about 13.8, and `122(1-p)^2`, about 34.6.
- **Expected outcome.** (K), near or below the floor. Nothing known forces a
  child's return cycle to be rich, and every refuted key says the per-state
  outcome depends on deep history.

Exploratory, reported whatever (K) or (Y) says, and labeled exploratory:
the full parent `|R|` (2, 3, 4) by children's `|R|` table; the weaker
invariant with `|R| >= 3`; the same propagation for membership in an order-4
monodromy cycle, the report's named reproduction mechanism.

## 5. What this cannot do

Two finite generations of one seam decide neither uniform nor individual
mortality, the other three open seams, the capacity-18 rung or P1.
