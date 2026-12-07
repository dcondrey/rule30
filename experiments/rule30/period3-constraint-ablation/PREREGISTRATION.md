Period-three (011) mortality: constraint ablation. Pre-registration.
Date: 2026-10-13. Written before any computation in this directory.

Object (node period3, P1). Lemma L011: every finite left row x >= 0 dies
under the pinned wall map in the form of
experiments/rule30/period3-lifetime-bound/RESULTS.txt and
tp3-image-rank/RESULTS-CORE-DUALITY.md eqs. (10)-(13):
  x_{t+1} = F_{c_t}(x_t), bit j of F_c(x) = f(x_{j+1}, x_j, x_{j-1}),
  x_{-1} = c, f = Rule 30; centre schedule c = 0,1,1 repeated from phase 0;
  step t is accepted iff some r in {0,1} has f(low(x_t), c_t, r) = c_{t+1}
  (for Rule 30: c_t = 1 forces low(x_t) = 1 - c_{t+1}; c_t = 0 is free).
All verdicts are stated in this pinned-wall form only. Theorem (1) and
eq. (12) of the core-duality report are proved for the unrelaxed system and
are not transferred to any relaxed one.

Conjuncts to ablate, one at a time:
 C1 finiteness (zero tail) of x;  C2 pin at phase 1 (low(x_1)=0);
 C3 pin at phase 2 (low(x_2)=1);  C4 guard of branch 0 (pins enforced in
 macros whose start bit is 0);    C5 guard of branch 1;
 C6 phase-zero start;             C7 centre word 011 (vs 001, others);
 C8 the local map Rule 30 (vs every rule with the same pin pattern);
 C9 macro alphabet B_0=000, B_1=111 (checked for independence first).
Not a conjunct: right-half consistency. r is free at every step, so the
lemma is already a relaxation of the CA statement; it is not ablated.

Questions per relaxation: does every finite row still die? Smallest immortal
finite row if not. If all die on the computed range: is B(K) bounded,
growing, or matching Rule 30? Pairwise only where an interaction needs it;
pre-specified pair: 011 without the phase-1 pin vs schedule 001 (both leave
one pin low=1 at phase 2; they differ only in the wall injection c at t=1).

Proof standard. Immortality is "proved" only by an exact repeat of
(x, phase) of a finite row (or of the head of an eventually periodic row
over an exactly invariant tail). A run hitting the step cap is "computed:
survives >= cap". Mortality of a relaxed system is "proved" only with a
written argument; finite data give "computed (range)".

Validation (must pass before any variant is reported): the generic
simulator reproduces census-28-merged.txt B(K) and histograms for K <= 18
and Rule 210 B(K) = 0 for K <= 14, and its Rule 30 step agrees with H and
macro imported from period3-lifetime-bound/verify_integer.py.

Controls: Rule 210 (proved mortal, positive pipeline control); the
constructed weakened schedules C2/C3/C4/C5 are the false-cycle control that
the prior directory pre-registered and did not run. Deviation expected:
single-pin variants have about 4^K survivors, so K = 28 is out of reach;
the reached K is reported.
