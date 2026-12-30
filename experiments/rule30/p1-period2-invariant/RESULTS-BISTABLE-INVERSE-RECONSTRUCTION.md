# Bistable inverse reconstruction: exact formulation and first held-out test

Date: 2026-12-30

Status: **RESEARCH DIRECTION FORMALIZED; NO NEW RULE 30 THEOREM CLAIMED.**
This note translates the visual bistability analogy into the existing
period-two inverse-reconstruction language. It deliberately distinguishes
non-identifiability of an observation from non-uniqueness of the inverse
reconstruction once the driving boundary is fixed.

## 1. Correct mathematical translation

The visual illusion has an observation map with multiple compatible latent
states. The corresponding Rule 30 object is not the left reconstruction
alone. For a finite right seed y, let

    rho(y) = (s(2k,1))_{k>=0}

be its driven right-boundary trace under the alternating centre pin, and let
xhat(y) be the left row reconstructed from that trace by left-permutivity.

The exact prefix lemma already in
`RESULTS-RIGHT-SEED-MARGIN.md` says that a finite left row W sustains the
pin through time T precisely when W and xhat(y) agree through depth T.
Consequently a period-two counterexample is equivalent to xhat(y) having
finite support for some finite right seed y.

This is a one-sided inverse problem:

    right seed y  ->  observed trace rho(y)  ->  uniquely determined xhat(y).

There is no ambiguity in the last arrow: once rho is fixed, left permutivity
determines xhat. Any useful analogue of bistability must therefore live in
the first arrow's fibres (different right seeds with the same trace), or in
the finite-support predicate on xhat, not in a claim that the left inverse is
non-unique.

The already-proved trace collisions `u01 <-> u011` and
`u11 <-> u101` are examples of non-singleton fibres. They preserve the
left support edge and hence do not by themselves produce a finite-support
xhat or contradict period-two exclusion. They are a control showing why
observation ambiguity alone is insufficient.

## 2. Target predicate and exact cylinder

For a hard-core endpoint word W in {1,2}^n and tail c in {2,3}, let
s_c(W) be the length of the legal forced endpoint continuation before the
first violation of the binary/hard-core constraints. Let

    h(n) = ceil(n/2) + 1,
    S(n,c) = { W : s_c(W) >= h(n) }.

The existing midpoint-cylinder experiment reports that, for every nonempty
S(n,c) checked through n=23, all surviving W share one right half and one
forced continuation through h(n).

This suggests the following exact conjecture, which is independently
falsifiable:

    (MC) For every n >= 1 and c in {2,3}, if S(n,c) is nonempty,
         then |{W[floor(n/2):] : W in S(n,c)}| = 1
         and |{forced_h(W,c) : W in S(n,c)}| = 1.

Here forced_h(W,c) is the length-h(n) forced continuation, not the entire
infinite continuation. (MC) is a cylinder rigidity statement: survival to
the charged midpoint fixes the observed right half and the initial
continuation, while leaving only a family of left prefixes.

The new script `bistable_midpoint_uniqueness_probe.py` tests (MC) on a
held-out finite range. It reuses the existing exact kernel and
`midpoint_trace`; it does not introduce a second Rule 30 implementation.

## 3. What (MC) would and would not prove

(MC) alone does **not** prove the scale inequality

    s_2(W) <= n,   s_3(W) <= n+1,

nor the period-two separator. It only supplies a rigid cylinder at the
midpoint. To become a proof, it must be paired with a triangular elimination
lemma that converts the remaining free left-prefix constraints into a
smaller tail-2 instance, retaining the boundary annotation. The desired
bridge is the already-identified deterministic halving inequality

    s_c(W) <= ceil(n/2) + 1 + s_2(W_left),

where W_left is the left prefix of length floor(n/2), with the small base
cases handled separately.

The actual new proof obligation is therefore:

**Cylinder-to-halving lemma.** Under the exact midpoint survival constraints,
the unique right half and unique forced continuation determine a conjugacy
from the residual left-prefix constraints to a tail-2 instance on the left
half, with no loss of the endpoint boundary state.

A proof must provide the conjugacy explicitly and verify its boundary state
at the seam. Literal equality of raw endpoint symbols is already known to
fail in the half-block audit; a boundary-mode conjugacy is required.

If this lemma is proved, the deterministic halving inequality follows. The
existing induction in `RESULTS-PROJECTED-DIAGONAL-HALVING.md` then yields
the constant-tail separator and hence the period-two exclusion, subject to
the documented small bases and existing reduction chain. This still proves
only the period-two rung, not full Problem 1.

## 4. Kill conditions and controls

The finite kill test for (MC) is explicit. A single n,c with two surviving
words whose right halves differ, or whose forced_h continuations differ,
refutes (MC). The probe prints both exact words and the differing projection.

The held-out probe is not a proof even if it passes. The all-length statement
requires a finite transducer/induction or another uniform argument. Do not
upgrade a census to a theorem.

Controls that must remain in force:

1. Compare only actual hard-core source words and preserve the exact tail c.
2. Keep the complete forced continuation through h(n), not only a scalar
   survival count.
3. Keep the source split convention floor(n/2) exactly as in the existing
   midpoint experiment.
4. Preserve the distinction between a trace fibre and the inverse row xhat.
5. Do not infer an all-length bound from finite periodicity of a fixed-depth
   cut: that periodicity is already known and does not control the growing
   depth required by the separator.

## 5. Relation to the bistability analogy

The useful lesson from the illusion is not "two hidden states explain the
same picture, therefore Rule 30 has two inverse histories." That would be
mathematically wrong for the fixed driven trace.

The defensible translation is:

- the observed centre/endpoint trace is a projection of a larger state;
- distinct right seeds can lie in the same observational fibre;
- the proof-relevant question is whether all members of a fibre agree on
  the finite-support/continuation predicate;
- a midpoint cylinder may make that predicate rigid enough to expose a
  smaller-scale recurrence.

This makes the analogy a source of a concrete, falsifiable structural
question rather than a proof technique by itself.

## 6. Current evidence boundary

The following are inherited results, not new results of this note:

- the prefix lemma and unique left reconstruction from rho;
- the two exact trace-collision families;
- the midpoint survivor-cylinder observations through length 23;
- the empirical and finite exact support for the one-credit/halving targets;
- the all-length reductions from a proved halving inequality to the
  constant-tail separator and period-two exclusion.

The new contribution here is the explicit formulation (MC), a held-out
kill-test script, and the precise missing cylinder-to-halving bridge.
No computation has been run by this note, and no status of P1 or PT2 changes.


## 7. Audit correction and next proof-search artifact

The original probe's default range was changed to 21..23, but its module
docstring still described that range as held out. That description was
incorrect: the source report already lists nonempty midpoint cylinders at
(21,2), (23,2), and (23,3). The probe has now been rewritten as a
**documented-cylinder regression test**. It freezes the three reported
survivor counts, unique right halves, and unique forced continuations, and
checks them against a fresh enumeration. Empty cells remain explicitly
inconclusive. The script has been committed, but its computation has not
been executed in this session.

A companion note, `RESULTS-MIDPOINT-SEAM-RESEARCH.md`, isolates the
algebraic candidate for the missing conjugacy. The newest boundary action
lies in an eight-element affine group parameterized by
(alpha,beta,gamma) in F_2^3. This gives a finite candidate seam annotation,
but not yet a finite transducer: no complete transition table has been
derived, and the triple has not been shown to determine the residual
legality language.

The next meaningful experiment is therefore to record the full affine
triple and dependency-edge state at the midpoint, then compare the parent
residual legality trace with the child tail-2 trace. The test must preserve
the first illegal index, not merely compare total survival lengths. A
failure of a fixed translation within one affine mode would refute this
particular eight-mode conjugacy proposal.
