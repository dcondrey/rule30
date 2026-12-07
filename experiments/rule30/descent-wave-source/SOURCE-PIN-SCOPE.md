# Scope: the right run-end source in the center pin

Date: 2026-09-24.

The all-problem catalog was searched for run ends and combinations of
source, mismatch, left neighbor, zero set, and logarithmic bounds.
The existing two-layer source scan, three-site source-band decoder,
finite-origin mismatch proof, mismatch budget, Rule 90 sharpness
control, driven-halfline report, and trace-left-edge report were
inspected. Their finite tests are not to be rerun.

The proposed identity is a consequence of the already established
two-layer scan, now applied to the center pin. With
`b_t=x_(i+1)^t (1-x_(i+2)^t)`, it asserts

    x_(i-1)^t = x_i^(t+1)
                  XOR (x_i^t OR b_t OR b_(t+1)).

The task is to verify this identity and derive its exact implication
for a hypothetical eventual period of the singleton center. Any
source mismatch bound must retain the actual origin and compatible
center equation. No right-source periodicity or sublogarithmic
mismatch upper bound is assumed.

The verification domain is the local four-bit gate, its time-shifted
Boolean discrepancy inequality, and formal telescoping of event
counts. This is not a larger trajectory scan or an extension of the
old period or closure-window searches.
