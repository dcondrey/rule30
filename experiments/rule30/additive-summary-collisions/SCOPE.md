# Claim card: nonlinear updates of additive summaries

Date: 2026-09-26.

**Exact statement and quantifiers.** For every nonzero, finite-width,
periodically weighted local additive functional E on finite Rule 30 rows,
with values in any abelian group, construct finite y,z with E(y)=E(z) and
E(Fy) != E(Fz). The group may be a product, so this includes any finite
collection of such statistics and arbitrary nonlinear update maps.
Investigate whether fixed finite histories and a fixed minimum ancestry
depth can repair the collision.

**Domain and retained information.** All finite-support rows, the complete
value of E, a fixed finite spatial coefficient period, and exact Rule 30
updates. Spatial position modulo that period is retained. No singleton
restriction is imposed or inferred. The encoding E itself is additive;
only its proposed update is allowed to be arbitrary.

**Closest results and counterexamples.** The all-width interaction theorem
in `../additive-width-growth/RESULTS.md` gives four rows with zero input
mixed difference and nonzero output mixed difference. It already excludes
linear and affine closure at every width and spatial weight. The separated
block construction in `../row-parity-delay/RESULTS.md` gives a stronger
finite-state obstruction for parity alone. A finite-window coordinate is
different from a sum over the whole row. Nonperiodic binary place-value
weights can encode the complete row injectively and must remain outside
the proposed theorem. Nonlinear postprocessing of a count can retain the
invariant predicate that the row is nonempty; that is also outside it.

**What is mathematically different.** Realize the two sides of the mixed
difference as summaries of two separated-block rows. Equality of input
values then contradicts every single-valued update, rather than only an
additive update. Apply the construction to a vector of pulled-back
observables to retain a finite past and a fixed amount of ancestry.

**Uncertainty and consequence.** The critical question is whether the
four-row relation can be converted to an actual equal-summary pair without
losing spatial phases or introducing interactions between blocks. Success
removes nonlinearity of the update, finite history, and fixed ancestry as
repairs for this universal summary class. Failure must identify the exact
lost hypothesis. Neither outcome establishes a singleton query bound.

**Smallest decisive test.** Integer population and mod-two population use
different width-one branches of the existing witness construction. Their
four rows must assemble to equal initial values and unequal successors.
Only after those checks pass, check a vector of all width-three monomial
counts, periodic weights, canceled leading terms, width 37, and a small
history with two finite ancestor steps. These are construction controls,
not a larger rank search or an orbit census.

**Controls.** A spatial coboundary must normalize to zero. Rule 150 parity
is conserved and cannot satisfy the claimed Rule 30 output distinction.
Injective nonperiodic place-value weights and the nonempty-row predicate
must be recorded as exact limitations. Corrupting an assembled witness
must be rejected by a checker using an independent Rule 30 implementation.

**Scaling gate.** No width or horizon sweep is authorized by a promising
finite result. Arbitrary width and ancestry must come from a written proof.
Only fixed construction controls are needed once that proof is available.
