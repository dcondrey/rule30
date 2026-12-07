# Pre-registration: P2 weak density, polynomial-ones track (2026-10-12)

## Questions and hypotheses
Q1. Theorem A (`r30-pss-theorem-a-counting-rate`) re-derived from the zero-trace fiber
theorem and the sharp finite horizons of the zero-tail note (`thm:fiber`, `thm:horizon`,
`thm:onehorizon`; catalog "Sharp finite horizon for the zero-center trace"). Hypothesis: the
0-run bound is `thm:horizon` at w = T applied to F^T(e); the 1-run bound as stated
(2*ceil((T+1)/2)+2) is slack by 2 against `thm:onehorizon`; the counting step follows from the
run bounds alone (checked by iterating the worst-case recurrence, independent of Rule 30).
Kill: any T <= 2^20 violating a stated inequality, or the worst-case recurrence falling below
the stated formula.

Q2. Second implementation: for c_T = 0 and m the first right-hand one of F^T(e), the zero run
from T has length exactly the first depth j >= 1 with x_T(-j) != P_m(j), P_m = 0^(m-1) 1 then
j mod 2 (and the analogue for 1-runs against the checkerboard). Kill: one mismatch at any run
start T <= 2^20.

Q3. Sharpness over arbitrary finite rows is already proved (thm:horizon extremizers). Replayed
exhaustively for small w as validation only, not discovery.

Q4. Ancestry interpolation: H*(r,k) = max over nonzero rows y of radius r of the length of a
centre zero run starting at time k' >= k (bounded horizon window) compared with the arbitrary-row
bound 2*ceil((k'+r)/2)+1. Hypothesis (open, no prediction of direction): the maximal run from a
radius-r ancestor drops below the radius-(k'+r) bound once k' exceeds some function of r.
This is a measurement over a finite family; it is not a proof of anything for the singleton.

Q5. Singleton measurement: longest zero run of the centre column to 2^20, together with the
decomposition run = m + (alternating depth beyond m).

## Scope line fixed in advance
A run bound L(T) <= (1-c)T changes only the base of the logarithm in N_1(T) >= log T. Beating
the logarithmic rate needs L(T) = O(T^(1-delta)) (giving N_1(T) >= T^delta'-type growth only if
much stronger; even L(T) = T/log T gives N_1 ~ log^2 T). A constant-factor or additive gain is
reported as such and not as progress toward density.

## Controls that must fail for any claimed lemma
- Rule 90 singleton (left-permutive; centre 1 only at t = 0): the zero fiber admits finite rows,
  so the analogue of thm:horizon must fail; any lemma that also "proves" Rule 90 has nonzero
  centre infinitely often is wrong.
- Rule 210 singleton (left-permutive, x' = x_{-1} XOR (NOT x_0 AND x_1)): centre to be computed
  here, not assumed.
- Rule 150 singleton: centre has density 0 with zero runs of linear length; any proposed o(T)
  zero-run lemma whose proof uses only permutivity/locality must fail on it.

## Addendum (2026-10-12, written after the first preimage-closure output was seen)
Q6. Stripe persistence. Long runs are alternating blocks just left of the centre (stripe
formula). Hypothesis: the backward preimage closure of the alternating class under Rule 30 is
finite with a bounded transient, which together with the empty exterior of the singleton's
light cone at earlier times bounds an alternating block by a constant times its left end's
depth inside the cone. Kill: closure not closed under a period cap of 256, or Rule 90's
closure from (01) also closed with bounded transient (its singleton row at T = 2^k - 1 is
alternating across the whole cone, so the lemma must fail there). The outcome is at best a
change of log base; it is not progress toward density.

Correction to the control list above: the Rule 150 singleton centre is constant 1 (central
trinomial coefficients are odd), not density 0; it is the control for 1-run statements.
