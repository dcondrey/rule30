# Iterated tight-edge lexicographic reduction on the additive-infeasible P1 targets: scope

Date: 2026-09-29. Written before any computation in this directory.

## Question

Every additive rank synthesis on the P1 ladder was refuted by a Farkas
witness: RW survivor graph (e35bcbc156742113), constant-tail queue
(51f05c0b0346405e), M_2 scan (6955b6a12d24974b), OBOC observer cost
(1890167fe4585517). Each is scoped "does not exclude nonadditive ranks". The one
nonadditive success, 1afc245729e6eb60, is a lexicographic count vector refined by
iterated tight-edge reduction. The iterated reduction is the greedy
lexicographic linear ranking function (LLRF) synthesis of Alias, Darte, Feautrier
and Gonnord (SAS 2010); Ben-Amram and Genaim (2014/15) classify its variants.
The catalog has no LLRF record (search for lexicographic|LLRF|tight edge|Alias|
Ben-Amram over all problems, 2026-09-29: only 1afc245729e6eb60 and
9da97afcee68f6e0 are relevant).

For each target, the question is: does a lexicographic vector of ranks from the
refuted additive class rank the target transitions? If not, what is the residual
edge set on which the reduction stalls?

## Pre-registered first check: is the witness a genuine cycle?

A genuine cycle is a closed walk of actual transitions. No rank of any kind
strictly decreases around one. A witness can also block the lexicographic
extension without being a cycle, as follows. Write the class as a polyhedral
cone C of weight vectors, cut out by sign constraints, contrast equalities and
lower-bound rows. Take a homogeneous witness: y >= 0 on transition rows with
sum_i y_i D_i in C* (the dual cone). Then any component z in C that is
nonincreasing on supp(y) satisfies sum y_i (D_i . z) >= 0 with every term <= 0.
So every term is 0, and no component of the class is ever strict on supp(y).
Whether that holds depends on the lower-bound convention:

- **Convention A (fixed class).** Every lexicographic component satisfies the
  same lower-bound rows as the additive class. The reduction then stalls after
  one stage. Its residual equals the union of the homogeneous witness supports,
  and a lexicographic rank exists iff an additive one does.
- **Convention B (ADFG).** Component k must be bounded below only on the source
  states of the edges still unranked at stage k. A witness blocks here only if
  its lower-bound rows lie inside the source states of its own edges. This is
  the one convention under which the lexicographic extension can do more than
  the additive class.

For each target: (1) decide whether any genuine cycle exists; (2) classify the
saved witness as self-contained or not; (3) where it is not, run the reduction
under convention B and report the residual.

## Criteria

- **Certified negative for a target.** At every configuration tested, the stall
  set is nonempty and carries an exact integer witness with y >= 1 on every
  residual edge. The witness uses only the lower-bound rows its convention
  allows.
- **Success for a target.** The reduction removes every required edge, and each
  stage carries an exact integer component checked in integer arithmetic.
  On a finite census or corpus (RW, queue) a success is measured only on that
  census and is not an all-length theorem.
- **Kill for the whole idea.** Every target is a certified negative under both
  conventions.

## Target-specific formulations

- **RW**: the edges of `rw_subinvariant_lp.survivor_edges` (complete census,
  n = 10..14, c = 2, 3, K = 0, 8, 40), taken as state pairs. Two classes are
  run: arm 1 (nonnegative z) and arm 4 (signed contrast weights with the
  sublanguage lower bound). On a DAG, any class containing the length
  direction ranks vacuously, so arm 4 keeps the contrast restriction.
- **Queue**: the budget form `rank <= mixed_budget` has no lexicographic
  analogue. The registered homogeneous version asks for factor weights of
  widths 1..4 with Phi >= 0 on the corpus queues, nonincreasing on every
  transition and strict on retreats. This certifies finitely many retreats per
  orbit, a weaker and different target than the budget.
- **OBOC**: the class is (1) of `p1-period2-oboc/RESULTS.md`, with u >= 0 and
  beta free. Its saved witnesses are homogeneous, so the first check decides
  it. D8 x parity was never resolved and is excluded.
- **M_2**: the witness uses phase-zero nonnegativity rows, so it is not
  homogeneous. A reduction there needs the shortest-path product encoding with
  domain restriction. Attempted last, and stopped at a measured wall if the
  budget does not allow it.

## What an outcome would and would not imply

A certified negative retires lexicographic vectors of the stated additive class
under the stated convention. It says nothing about nonlinear, stack-like or
ancestry ranks. A convention-B success on a finite census gives a candidate
lexicographic invariant to test at larger n. It does not prove mortality, P1,
or any bound at all lengths.
