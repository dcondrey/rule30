Rule 210 control for the linear-channel summary obstruction
Date: 2026-10-13. Nodes: p3_summary, p3_extension, p3_construction_bound.
Pre-registration: PREREGISTRATION.txt (written before any measurement).
Parent study: experiments/rule30/p3-newton-summary/RESULTS.md (not modified).

Status: computed and proved; the Rule 30 r*_L obstruction at L <= 3 is shared by
Rule 210 wherever it is a statement about the rule, so this summary family is a
model artifact for P3. No proof of the all-L lemma was attempted (section 4).

1. Transfer of the construction

The r*_L definitions use only the level-L blocking V_L(n,J) of a fine field and the
fact that the fine rule is one-sided of reach two in the right-edge coordinate
j = t - i. Rule 210 there is u(t+1,j) = u_j + u_(j-2) + u_(j-1) u_(j-2) (Rule 90 plus
C*R), also reach two, so the blocking, the three-block update and both closure
criteria transfer verbatim. The Newton round-2 field transfers by linearising the
Rule 210 gate (dg/dL = 1, dg/dC = R, dg/dR = 1 + C) around the Rule 90 reference
a_t = (1+X^2)^t, with driver A_(n,J) = [X^J](1+X^2)^n; Frobenius holds the same way:
  v'_j = v_j + a_(j-2) v_(j-1) + (1 + a_(j-1)) v_(j-2) + a_(j-1) a_(j-2).
fields210.py checks the shift form against a list-based numbered-gate truth-table
derivative implementation (t <= 200) and the Rule 210 rows against a lookup
simulation for the singleton and a random 64-bit seed.

Proved. The Rule 210 singleton orbit is the Rule 90 orbit: u_t = (1+X^2)^t.
Induction: (1+X^2)^t is supported on even j; j-1 and j-2 have opposite parity, so
u_(j-1) u_(j-2) = 0 at every j and the Rule 210 step equals the Rule 90 step.
Proved. Newton round 2 for Rule 210 equals the same orbit: v_0 = a_0, and if
v_t = a_t then v'_j = a_j + a_(j-2) a_(j-1) + (1 + a_(j-1)) a_(j-2) + a_(j-1) a_(j-2)
= a_j + a_(j-2) + a_(j-1) a_(j-2) = a_(t+1,j), because the reference solves Rule 210
exactly and linearisation around an exact solution returns it. So the Rule 210
analogue of the Newton strip object exists and degenerates to the Rule 90 row of
the parent table.

2. r*_L for Rule 210 (same definitions; closure plus centre decode)

| field                          | r*_1 | r*_2 | r*_3 | label            |
| Rule 210 singleton             |  1   |  1   |  1   | proved, every L  |
| Rule 210 Newton round 2        |  1   |  1   |  1   | proved, every L  |
| Rule 210, random 64-bit seed   |  2   |  1   |  1   | computed, t<=4096|
| Rule 210, all inputs (closure) | full | full | full | proved, certified|
| Rule 30, all inputs (closure)  | full | full | full | proved, certified|

Singleton and Newton round 2: by section 1 they are the Rule 90 field, for which
pi = bit 0 closes at every L (parent section 2, Frobenius). The orbit searches
agree: 5 distinct transitions at every L <= 4; m2_closure finds 2, 8, 128 closed
rank-1 projections at L = 1, 2, 3, and m3_kernel_closure finds every nonzero kernel
vector with a proper closure (m2_T4096.log, m3_T4096.log).

Random seed (the same seed as the parent's Rule 30 generic-orbit control): 41, 24,
16, 12 distinct transitions at L = 1..4. Computed only, t <= 4096: these closures
survive because witnessing pairs are absent (the parent's section 4 regime), the
values are non-monotone in L, and nothing is proved for the infinite orbit.

All inputs: allinput_closure.c computes, for every nonzero k in F2^(2^L), the least
K containing k with F(x+d) - F(x) in K for every x in F2^(3*2^L) and d in K^3 (by
chaining, d ranges over one basis vector at one block position), F = rule^(2^L) on
three blocks. For both Rule 30 and Rule 210, cl(k) = F2^(2^L) for all 3, 15, 255 k
at L = 1, 2, 3, so only pi = 0 closes on all inputs (allinput_L12.log,
allinput_30_L3.log, allinput_210_L3.log). Rules 90 and 150 give a proper closure for
every k at L = 1, 2 (the controls). Certificates (certificates/allinput_rule*_L*.txt)
list for each k the witnesses x:d in order; check_allinput.py recomputes F by a
list-based numbered-gate simulation, checks that each d lies in the current K^3 and
that the span reaches F2^(2^L), and passes for all 6 files (check_allinput.log,
certificates/check_allinput.json). Two corruptions are detected in every file:
an altered witness (d leaves K^3) and a dropped last witness (span short by one)
(check_allinput_corrupt.log).

Validation, not a finding: Rule 30 all-input full closure at L = 3 is implied by
the parent's orbit certificate (orbit transitions are a subset of all inputs). It
reproduces L = 1, 2 of the parent and serves as a check of allinput_closure.c.

3. Verdict

Wherever the obstruction is a statement about the rule (all inputs), Rule 210, whose
centre is 0 for n > 0 and for which P3 is false, needs full width exactly as Rule 30
does at L = 1, 2, 3. Rule 210 needs fewer channels only on orbits: on the singleton
because that orbit is linear (section 1), on the random seed because the orbit is
too poor to supply witnesses (computed). The parent's L = 1, 2 results are all-input
and so are not Rule 30-specific; the parent's L = 3 orbit result separates Rule 30
from Rule 210 only through orbit richness, which is not a P3 property of the
summary model. The linear-channel summary family, judged at the level of the rule,
is a model artifact for P3; its finite-L full-width results carry no Rule 30-specific
content beyond orbit complexity.

4. Why no proof was attempted

The proposed route is the all-input lemma: for every L and nonzero k, the closure
of {k} under the blocked map is the whole space, via the triangular left-permutive
block update. Rule 210 satisfies that statement at L = 1, 2, 3 (certified above),
and Rule 210 is left-permutive with the same edge derivative dg/dR = 1 + C as Rule
30. A proof along this route therefore cannot fail on the Rule 210 control, which
the brief requires; it could at most prove an all-input fact shared by every
nonlinear left-permutive rule of the family, with no P3 content.

5. Next step

Any Rule 30-specific statement in this family must use orbit content (the parent's
route (b), a lifting lemma on the actual orbit). The singleton control for that
route is degenerate (Rule 210 = Rule 90 there), so its control has to be a generic
Rule 210 orbit, which at L >= 2 already closes at r = 1 on t <= 4096.

Reproduction (from 13-rule30; binaries and m2_data are regenerated, not kept)
  export PYTHONDONTWRITEBYTECODE=1
  uv run python experiments/rule30/p3-newton-summary-rule210/fields210.py
  uv run python experiments/rule30/p3-newton-summary-rule210/export210.py 4096 1 2 3 4
  cd experiments/rule30/p3-newton-summary-rule210
  cc -O2 -o m2_closure ../p3-newton-summary/m2_closure.c
  cc -O2 -o m3_kernel_closure ../p3-newton-summary/m3_kernel_closure.c
  cc -O2 -o allinput_closure allinput_closure.c
  for f in m2_data/*_L[123]_T4096.bin; do ./m2_closure $f; done
  for f in m2_data/*_T4096.bin; do ./m3_kernel_closure $f; done
  for R in 30 210 90 150; do for L in 1 2; do ./allinput_closure $R $L certificates/allinput_rule${R}_L${L}.txt; done; done
  ./allinput_closure 30 3 certificates/allinput_rule30_L3.txt     # about 3 min, 1 core
  ./allinput_closure 210 3 certificates/allinput_rule210_L3.txt   # about 5 min, 1 core
  cd ../../.. && uv run python experiments/rule30/p3-newton-summary-rule210/check_allinput.py
  uv run python experiments/rule30/p3-newton-summary-rule210/check_allinput.py --corrupt
