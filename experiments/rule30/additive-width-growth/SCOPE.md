# Interaction-width growth and local additive conservation

Date: 2026-09-24.

The existing exact conservation searches stop at density width 12 and
twisted density width 11. Those searches are not rerun or extended.
The source-layer reformulation raises the separate question whether it
can admit an additive conserved quantity that was hidden in the original
row variables.

The proposed all-width argument uses the unique Boolean monomial
expansion of a local additive functional after equal spatial monomials
have been combined. Its width is the largest diameter plus one of a
monomial with nonzero coefficient. The claim is that Rule 30 strictly
increases this width under pullback. At widths at least two, fixing the
last two input bits to zero and back-solving the interior isolates a
nonzero mixed difference at two new outer sites. The width-one case
uses the ordinary integer polynomial for Rule 30 and separately handles
coefficients of order two.

The argument concerns identities on all finite configurations. It does
not rule out an invariant restricted to the singleton orbit, a nonlocal
functional, an inequality, or a nonadditive quantity. No implication to a
prize problem is presumed.

Verification will use a Lean proof of the all-length boundary
back-solving identity and a written proof of the canonical interaction
argument. The Lean scope will be stated separately from the complete
mathematical claim. No old rank calculation or seed simulation is part
of this verification.
