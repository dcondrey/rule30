# Pre-registration: level-L channel summaries for the binary-index extension

Date: 2026-10-12. Written before any measurement in this directory.

## Question

Nodes `p3_extension`, `p3_summary`, `p3_construction_bound`. The Newton strip
transform gives an exact first time-space halving for the second Newton round
(RESULTS-p3-newton-strip-floquet.md section 6). Iterating halving L times
turns a field u(t,j) (right-edge coordinate j = t - i, cone 0 <= j <= 2t) into
level-L channel vectors

    V_L(n,J) = ( u(2^L n, 2^L J + b) )_{b = 0..2^L-1}  in F2^(2^L).

Because the fine rule is one-sided of reach two, V_L(n+1,J) is an exact
function of (V_L(n,J-2), V_L(n,J-1), V_L(n,J)), and c_(2^L n) = bit 0 of
V_L(n,n). The full block is always a closed summary of 2^L bits per coarse
site, i.e. of size proportional to the scale m = 2^L. The question is whether
a smaller summary closes.

## Summary class (fixed before running)

Linear-channel summaries: a linear map pi_L : F2^(2^L) -> F2^(r) such that, on
the actual singleton orbit up to the stated horizon,

  (closure) pi_L(V_L(n+1,J)) is a function (arbitrary, nonlinear) of
            pi_L(V_L(n,J-2)), pi_L(V_L(n,J-1)), pi_L(V_L(n,J))
            [for the Newton round-2 field also of the driver bits A_(n,J-2..J)];
  (decode)  bit 0 of V_L(n,n) is a function of pi_L(V_L(n,n)).

r*_L is the least r admitting such pi_L. The binary-index extension of
p3_extension additionally needs pi_(L+1) to be computed from pi_L of the two
halves; omitting that requirement only lowers r*_L, so a lower bound on r*_L
from closure+decode is a lower bound for the full extension model.

## Measurements

M1. For L = 1..8: F2 rank and affine rank of the span of all actual V_L(n,J),
    and the number of distinct V_L(n,J) and of distinct input contexts
    (triples), at fixed fine horizon. Fields: Rule 30 true field, Rule 30
    Newton round 2, Rule 150 (= Newton round 1, A_n), Rule 90, i.i.d. random
    null on the same cone (seeded).
M2. Exhaustive r*_L over every subspace (all row spaces) for L = 1, 2, 3, with
    every horizon and the collision certificates saved. Same fields.

## Predictions and kill conditions

- Positive control (must pass): Rule 150 and Rule 90 give r*_L = 1 at every
  tested L (pi = bit 0, by Frobenius A_(2^L n)(X) = A_n(X^(2^L))). If the
  method reports r*_L > 1 for either, the method is broken and no Rule 30
  number is reported.
- Rule 90 centre alone is degenerate (bit_n((1+X^2)^n) = 0 for n > 0 by
  Lucas); it is a control for the field, not for the centre.
- Wrong base state control: the r = 1 Rule 150 summary started from the base
  state 1+X (not the singleton) must disagree with direct Rule 150 simulation
  of the singleton centre.
- Rule 30 outcome A: r*_L = 2^L for L = 1..3 -> computed (finite horizon)
  support for "linear-channel summaries need full width", i.e. state linear in
  m in this class. It becomes a Rule 30-specific statement only if the random
  null does not behave the same way; otherwise it is labelled generic.
  A uniform-in-L statement is claimed only with an all-L proof.
- Rule 30 outcome B: r*_L < 2^L at some L -> the projection is a candidate;
  it is a lead only after closure is re-verified at a larger horizon and an
  exact closed update + decoder is replayed against direct simulation.
- Changes: outcome A adds a model-restricted obstruction to p3_summary /
  p3_extension (linear channel projections of the iterated Newton halving);
  outcome B would change p3_extension's next action. Neither is a P3 bound.
