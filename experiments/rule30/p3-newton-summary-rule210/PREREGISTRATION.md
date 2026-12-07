Pre-registration: Rule 210 control for the linear-channel summary obstruction
Date: 2026-10-13. Written before any measurement in this directory.
Nodes: p3_summary, p3_extension, p3_construction_bound.

Question. experiments/rule30/p3-newton-summary/RESULTS.md proves (finite
certificates) that linear projections of level-L blocks V_L(n,J) need full width
r*_L = 2^L at L = 1, 2, 3 for Rule 30, while Rules 90/150 need 1. Rule 210
(x' = L XOR ((NOT C) AND R) = Rule 90 + C*R, singleton centre 0 for n > 0, so P3
is false for it) was never tested. If Rule 210 also needs full width, the
obstruction is not Rule 30-specific and carries no P3 content.

Transfer of the construction. The r*_L definitions (closure of a linear
projection under the one-step three-block update, decode of the centre bit)
use only the blocked fine field and the fact that the fine rule is one-sided of
reach two in the right-edge coordinate j = t - i. Rule 210 in that coordinate is
u(t+1,j) = u_j XOR ((NOT u_(j-1)) AND u_(j-2)), also one-sided of reach two, so
the blocking and the three-block update transfer verbatim. The Newton round-2
field transfers by linearising the Rule 210 gate around the Rule 90 reference
a_t = (1+X^2)^t (the linear part of Rule 210), with driver bits A_(n,J) =
[X^J](1+X^2)^n (Frobenius holds the same way).

Fields (t <= 4096 unless stated): Rule 210 singleton; Rule 210 from the same
random 64-bit seed as the Rule 30 control; Rule 210 Newton round 2 (with driver);
and all inputs (every context of F2^(3*2^L)) at L = 1, 2, 3 for both Rule 210 and
Rule 30.

Measurement. Same criteria and code as the Rule 30 study: m2 exhaustive subspace
enumeration and m3 kernel closure on the orbit; an all-input kernel closure; an
independent certificate checker. Report r*_L with decode and, because the Rule
210 centre is trivial, also the closure-only quantity: the number of nonzero k
with cl(k) proper.

Outcomes.
- Rule 210 needs full width (no proper cl(k)) at every L <= 3: the obstruction
  is shared by a rule with a trivial centre and false P3; the summary family is a
  model artifact for P3. Stop; no proof attempt.
- Rule 210 admits a proper closed kernel at some L where Rule 30 does not: the
  family separates; attempt the all-input full-closure lemma for Rule 30 with
  Rule 210 as the control the proof must fail on.
Controls that must fail for any claimed lemma: Rule 90, Rule 150 (r* = 1 already
established) and Rule 210.
