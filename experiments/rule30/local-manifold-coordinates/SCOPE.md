# Local autonomous coordinates and a nonlocal real encoding

Date: 2026-09-24.

The question is whether an exact finite-dimensional description can close the
Rule 30 update while retaining the singleton center observable. The proposed
arguments distinguish a coordinate function of a fixed finite spatial window
from a real coordinate whose digits encode an entire half-row.

## Prior-work comparison

The research database was searched across all problem records for finite local
factors, autonomous finite-window observables, Cantor encodings, real-number
encodings, base-four representations, and Lipschitz maps. The same mechanisms
were searched in the source documents, including unregistered experiments.
Relevant existing results are:

* [Geometric and wave lifts](../geometric-wave-lift/RESULTS.md): the local gate
  graph is a smooth manifold, but its graph coordinates do not close the full
  dynamics; smooth interpolation derivatives are not determined by the bits.
* [Cubic-surface lift](../vieta-manifold-lift/RESULTS.md): a local Vieta invariant
  fails to be a simultaneous-row invariant.
* [Additive width growth](../additive-width-growth/RESULTS.md): no nonzero
  universal finite-width local-additive observable has fixed-dimensional
  linear closure. This does not address arbitrary nonlinear updates of one
  fixed finite window.
* [Local phase observations](../../../docs/rule30/RESULTS-other/RESULTS-local-phase-observation-theorem.md):
  finite spatial phase statistics can hide later phase information.
* [The Anashin construction](../../../docs/rule30/early-reports/RESULTS-anashin.md):
  the comoving 2-adic model is exact, but the desired center is a moving digit.
* [Cantor-return gap](../../../docs/rule30/RESULTS-r1/RESULTS-r1-cantor-return-gap.md)
  and [wall-trace audit](../p1-period2-invariant/r-structure/theory-s3/refute-knot-theory.md):
  these concern a driven one-sided map and its trace encoding, rather than an
  encoding of the full two-sided row with a fixed center readout.

The work here is an all-width proof and an exact digit encoding. No existing
trajectory, closure-width search, curvature measurement, phase sweep, source
decoder test, or signature test is to be repeated.

## Statements to verify

1. A fixed finite-window function with an autonomous update valid on every
   finite-support Rule 30 input is constant. Its codomain and update can be
   arbitrary; neither linearity nor continuity is assumed.
2. Encoding the two half-rows in base four produces an exact autonomous map
   on a compact subset of the real plane, with a fixed center readout.
3. This map has a global Lipschitz extension, but no differentiable extension
   at the encoding of any finite-support row. The differentiability statement
   is about this specified encoding and regular changes of its coordinates.
4. These properties also occur for rules whose singleton center is eventually
   constant, so none constitutes a prize solution.

The finite-window theorem is to be checked in Lean for every width. Exact
small-pattern arithmetic is to check the differentiability witnesses. The
infinite-series estimates and their limiting implication require written
proofs; finite patterns alone cannot certify them.

### Extension to arbitrary vanishing weights

The adjacent-defect argument also suggests a stronger statement: if
`E(x)=sum_i w_i x_i` takes values in a finite-dimensional real vector space
and `||w_i|| -> 0` as `|i| -> infinity`, a universal autonomous update cannot
be differentiable at the encoding of any finite row unless all weights vanish.
Only finite input rows are needed, so summability is not assumed. A second
defect at separation two tests the possible cancellation left open by the
adjacent-defect identity. The database and full source were additionally
searched for differentiable weighted-observable closure, summable coordinates,
vanishing weights, and Fréchet derivatives. The existing additive-width theorem
addresses linear autonomous closure, not this smooth nonlinear case.

This extension is to use the frozen adjacent-pattern receipt, one new
separation-two pattern, and an exact linear-inequality certificate. It does
not require rerunning the earlier encoding checks.

## Scope limits

The universal finite-input quantifier is essential. A coordinate defined only
on the singleton orbit is not excluded. Arbitrary nonlocal embeddings and
all smooth realizations are not excluded. Infinite-precision real coordinates
must not be counted as constant-cost data in P3. No P1, P2, or P3 status changes
without a further proof concerning the singleton center sequence.
