# Scope: the left completion of a quiet `0001` boundary

Date: 2026-09-24. This concerns an eventual period-four branch only;
no general P1 conclusion follows from excluding it.

The all-problem catalog was searched for `0001`, `1000`, quiet/silent
sources, run ends, period four, and periodic sources. The existing
three-prefix boundary certificate, onset-basin certificate, wake-cone
report, periodic-realization scope audit, and source-observability
results were inspected. The old cone enumerations, width-four/eight
basins, width-four through twenty-two closure probes, and finite wake
trajectories are not to be rerun.

The quiet-source graph's period-four ambiguity is already present in
the driven `0001` boundary certificate. On its invariant set
`K={0010,0011,0111}`, the right-neighbor block is `(0,e_k,1,1)`,
where `e_k e_(k+1)=0`. The source `c_t(1-r_t)` vanishes identically
on this tail. Thus treating this ambiguity as a separate newly
discovered driven family would duplicate that result.

The additional question here concerns the *left* completion: can the
inverse Rule 30 equation force nonzero entries arbitrarily far left
from `c=(0001)^infinity` and `r_(4k..4k+3)=(0,e_k,1,1)`, for every
hard-core choice sequence `e`? A positive answer would exclude this
branch for every nonzero finite-left origin. The remaining right
extensions and other center periods would still require proof.

Use Boolean polynomials in the future variables `e_k,e_(k+1),...`,
modulo `e_j^2=e_j` and `e_j e_(j+1)=0`. The left-completion map on
four-phase column blocks is exactly

    L(x,y) = shift_time(x) XOR (x OR y).

The first inspection is capped at 28 left columns and 100,000 terms
per intermediate polynomial. It is a search for an exact symbolic
return or forced periodic adjacent columns, not a seed simulation or
an inference from a large finite horizon. Any useful return must be
proved for arbitrary choice sequences before a finite-left exclusion
is asserted. Failure to find one does not exclude wider or nonlinear
arguments.
