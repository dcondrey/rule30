# The 4,4,2^m seam, 2026-09-09

Target: rho_k = 00001 00001 (001)^(k+2), k >= 0. This arm imports
the frozen cone, numeric_rho, DRUP checker and Rule 90 control without edits.

First diagnostic: measure shortest infeasible canonical prefixes for k=0..10.
Binary search is sound because prefix feasibility is monotone. Save SAT
predecessor rows and forward-replay them. Save and check boundary DRUP proofs.
A SAT prefix is not an infinite realization. Search cap initially 6h+64;
per-query timeout 90 seconds; a timeout is UNKNOWN, never UNSAT.
This is diagnostic evidence, not a census used as induction.

Mechanism to test: reachable row-prefix sets under the gap-2 block (six
Rule 30 updates), then the 4,4 excursion (twenty updates). Finite row prefixes
have an uncontrolled right boundary: retain every boundary input. Their
evolution is initially a relation, not an assumed partial function. Starting
from the full finite universe, iterated images under the same relation are
nested and stabilize. Test the excursion on that fixed point and, if needed,
the full excursion-and-return relation. All actual half-plane trajectories
project into this relaxation. Empty sets / absence of suitable cycles can
therefore prove exclusion; a surviving strip path alone cannot prove realization.

Kill conditions: if a stabilized abstraction admits the excursion, the simple
empty-excursion argument at that width is killed. If it admits repeated
excursion-and-return cycles with uncontrolled exterior drive, the abstraction
has not settled realizability; either refine with a justified state or report
the exact surviving states and the lifting gap. Do not extrapolate n(k),
assume deterministic finite-width evolution, or assume a common temporal
period for the whole half-plane.

Use OR-saturation explicitly; reuse controls.rule90_control unchanged. Both
pure regimes are positive controls. No fixed-window criterion for eventual
periodicity of an unknown word is being proposed: the target words are fully
specified.
