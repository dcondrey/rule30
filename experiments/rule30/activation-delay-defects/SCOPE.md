# Activation delays and finite-origin defect counts

Date: 2026-09-24.

This investigation addresses the nonzero, potentially aperiodic neighbor
branch left open by the isolated-pulse theorem. It does not extend another
period or width sweep.

For an eventually periodic nonconstant center, every maximal zero run has
a nondecreasing right-neighbor word, since its updates are OR gates. The
word is specified by one activation delay. The targets are exact comparison
metrics for these delays and a finite-origin lower bound for their changes.

The database was searched across all problems for activation delays,
first activation, pulse collisions, discrepancy derivatives, transition
counts, and doubled logarithmic bounds. Full-source searches were also
made. Relevant prior work is:

* [Finite-origin mismatch proof](../../../docs/rule30/RESULTS-r1/RESULTS-r1-periodic-realization-scope.md):
  a left-neighbor mismatch in every interval `[T,2T+P-1]` under the stated
  periodicity assumptions.
* [Mismatch sharpness report](../../../docs/rule30/RESULTS-r1/RESULTS-r1-mismatch-sharpness.md),
  section 3: `D_2(t)=D_1(t) XOR D_1(t+1)` under the Rule 30 center-one pin.
  This equation is already proved and is not to be presented as new.
* [Glue-error budget](../../../docs/rule30/RESULTS-r1/RESULTS-r1-mismatch-followup.md):
  independently driven halves cannot silently be treated as a genuine orbit.
* [Isolated-pulse bound](../isolated-pulse-bound/RESULTS.md): the zero-run
  restriction alone does not bound period-shift disagreements.
* [The `0001` observer](../../../docs/rule30/RESULTS-r1/RESULTS-r1-0001-boundary-certificate.md):
  its residual bit is a special activation delay, not a new independent state.

The new claims to check are the exact conversion of delay distance to
left-neighbor disagreement counts, two second-left events per changed
delay, and a doubled logarithmic lower bound using center-one endpoints.
The origin and center equation remain explicit hypotheses. No autonomous
update of the delay vector, upper mismatch bound, or prize solution is
assumed. Existing simulations and defect-identity tests remain frozen.

The verification is extended in `FiniteOrigin.lean` from threshold counts
to the finite-origin implication itself. The formal input consists of the
negative-half Rule 30 equations, its singleton initial data, and the actual
center equation. The output is the paired-disagreement lower bound at
every dyadic scale and period multiple. This formalizes the existing
written argument; it is not another dynamical experiment or a new upper
bound. `DelayMetric.lean` is built unchanged as an imported dependency.
