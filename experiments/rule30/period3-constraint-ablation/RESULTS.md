Period-three (011) mortality: constraint ablation
Date: 2026-10-13. Pre-registration: PREREGISTRATION.txt (written before any run).

Outcome: OPEN. No relaxation makes all-word 011 mortality provable. The
ablation identifies three conjuncts that every proof must spend (proved by
explicit immortal witnesses). It also identifies conjuncts whose removal
leaves every finite row mortal on the computed range. Each claim is labelled
proved, computed (with its exact range), conjectured, refuted or validation.
All verdicts are in pinned-wall form only. Theorem (1) and eq. (12) of
tp3-image-rank/RESULTS-CORE-DUALITY.md are proved only for the unrelaxed
system, so no relaxed verdict is transferred to dual words.

------------------------------------------------------------------------
0. The lemma as a conjunction
------------------------------------------------------------------------
L011: every finite left row x >= 0 dies under the following system.
  Step: x_{t+1} = F_{c_t}(x_t), where bit j of F_c(x) is
    f(x_{j+1}, x_j, x_{j-1}), x_{-1} = c and f = Rule 30.
  Centre: c = (011)^infinity from phase 0.
  Acceptance: step t is accepted iff some r has f(low(x_t), c_t, r) = c_{t+1}.
  For Rule 30 the c = 0 step is free, and the c = 1 steps are the pins
    low(x_{3k+1}) = 0 and low(x_{3k+2}) = 1.
  Branch of macro k: low(x_{3k}).
This is the integer form of period3-lifetime-bound/RESULTS.txt.
B(K) := max over x < 8^K of (macros survived) - K.

Conjuncts:
  C1  the row is finite (zero tail)
  C2  the pin at phase 1
  C3  the pin at phase 2
  C4  the guard of branch 0 (both pins, in macros starting with branch 0)
  C5  the guard of branch 1
  C6  the start at phase 0
  C7  the centre word 011
  C8  the map is Rule 30
  C9  the macro alphabet B_0 = 000, B_1 = 111, P_0 = 200, P_1 = 202

Not a conjunct: right-half consistency. r is free at every step, so L011 is
already a relaxation of the CA statement.

Logic. Dropping a conjunct (C1 to C6, and the pin subsets) gives a STRONGER
statement, which implies L011. An immortal finite row under a drop proves
that conjunct load-bearing. A drop that stays mortal on data means a proof
might not need that conjunct.
Substituting a word or a map (C7, C8) gives a DIFFERENT statement, which
does not imply L011. A mortal substitute only shows that there is no
counterexample to an argument uniform over that class. It does not show that
such an argument exists.

Search note. For Rule 30, a nonzero finite row gains exactly one top bit per
step (top bit m: new bit m+1 = 0 XOR (0 OR 1) = 1). A finite immortal row
can therefore never repeat, and could appear only as a cap hit. Every Rule 30
verdict "computed mortal" below rests on zero cap hits, and every row in range
died explicitly. The largest finite lifetime was 34 macros in any scan and
69 in any tree (B(10) = 59 at K = 10). The caps (600 to 3000 macros in the
scans, 700 in the trees) were never approached.

------------------------------------------------------------------------
1. Table: constraint -> relaxed statement -> verdict -> what it reveals
------------------------------------------------------------------------
C1, finiteness
  Relaxed statement: spatially periodic rows.
  Verdict: COUNTEREXAMPLE (proved, exact).
    Witnesses (bit 0 first):
      Y0 = (000111110010)^inf = -424/1365 (2-adic)
      Y1 = (111110010000)^inf = -53/1365
    Each is fixed by one macro, with branch 0 and branch 1 respectively. The
    proof is an exact repeat of the normalized (head, tail) state, by
    ablate_py.rational. They are the coding-tree limits r(0^inf) and
    r(1^inf): all 180 computed bits of r(0^60) and r(1^60) have pure
    period 12 (coding-60.log).
    Period 12 is minimal (computed): among the primitive periodic rows of
    period <= 14, only Y0 and Y1 survive 300 macros (periodic-14.log).
    VALIDATION, not new: Y0 reversed is row 0 of the Rule 30 torus of
    spatial period 12 and time period 3 with centre trace 011 in
    docs/rule30/RESULTS-r1/RESULTS-r1-c011-seam.md section 4 (see also
    r30-prs-generic-right-half-realizations). Y0 is therefore immortal even
    under the right-half consistency that L011 omits. New here: it is the
    macro fixed point at the root of the coding tree, it has minimal period,
    and the companion Y1 belongs to branch 1.
  Relaxed statement: tail 1^inf.
    Verdict: equivalent to C1 (proved). Away from the wall,
    1 XOR (1 OR 1) = 0, so the row is finite after one step.
  Relaxed statement: tail (10)^inf or (01)^inf. These are the only nonzero
    periodic tails of period <= 6 that the map fixes.
    Verdict: computed mortal for every head below 2^12, with lifetime <= 5
    (tails-12.log).
  Reveals: finite support is load-bearing. Interpretation (cf.
    r30-unconditional-front-truncated-torus-locality): a fixed-window
    argument that does not encode the zero tail is satisfied by Y0, so it
    cannot prove L011.

C2, phase-1 pin dropped (phase-2 pin only)
  Verdict: computed mortal for every x < 8^14 = 2^42.
  B(0..14) = 1 4 4 3 7 11 10 15 16 15 14 18 21 23 22.
  Reveals: not load-bearing on this range.

C3, phase-2 pin dropped (phase-1 pin only)
  Verdict: computed mortal for every x < 8^14.
  B(0..14) = 4 3 6 5 7 7 11 13 14 16 16 18 20 22 22.
  Reveals: not load-bearing on this range.

C4, branch-0 guard dropped
  Verdict: computed mortal for every x < 8^11.
  B(0..11) = 1 2 7 7 14 13 17 17 19 22 25 32.
  Reveals: not load-bearing.

C5, branch-1 guard dropped
  Verdict: computed mortal for every x < 8^11.
  B(0..11) = 4 6 10 9 10 14 16 18 21 24 26 30.
  Reveals: not load-bearing.

C2-C5, a single (branch, phase) pin kept
  Verdict: computed mortal for every x < 8^10, B(10) = 59, 48, 53, 49 for
    (b0,p1), (b0,p2), (b1,p1), (b1,p2).
  Every nonempty pin subset: computed mortal for every x < 2^14
    (pinset-scan14.log).
  Empty pin subset: every row is immortal (proved: nothing is ever checked).
  Reveals: the pins are load-bearing only jointly. On the data, one
    recurring pin suffices.

C6, start at any phase, or after any finite centre prefix
  Verdict: equivalent (proved). After at most two steps, or after the
    prefix, the row is a finite row at phase 0.
  Reveals: not load-bearing.

C7, centre word substituted
  001 (pins (*,*,1)): computed mortal to 8^12.
    B(0..12) = 0 0 2 4 5 8 12 11 20 19 18 17 18.
  010: computed mortal to 8^12.
    B(0..12) = 0 2 2 3 5 8 7 11 20 19 18 17 19.
  01, 0111, 0011, 0001: computed mortal for every x < 2^16
    (other-words-scan16.log).
  1: proved mortal (tp3-termination-signature).
  0: no pins, so trivially immortal (proved).
  Reveals: no counterexample to an argument uniform over centre words that
    contain a 1. Words without a 1 have no pins.

C8, map substituted
  Pin class. The rules with f(000) = 0 and the Rule 30 pin pattern are
    exactly {30, 46, 210, 226} (enumerated over all 256 rules in
    rule46-check.log). Only 30 and 210 are left-permutive.
  Rule 46: COUNTEREXAMPLE (proved, section 2). The empty row is immortal.
  Rule 210: proved mortal (r30-tp3-rule210-pin-cascade-control); computed
    B = 0 for K <= 20.
  Rule 226: computed B = 0 for K <= 20, with exactly one surviving residue
    per K.
  OR replaced by XOR (Rule 150) or OR dropped (Rule 90): the next centre
    always depends on r, so there are no pins and x = 0 is immortal (proved).
  Reveals: the OR absorption, which creates the pins, is load-bearing. A
    proof must also use some property that excludes Rule 46; left
    permutivity is one.

C9, macro alphabet
  Not an independent conjunct (argument). Under Theorem (1), B_d and P_d
  encode the two pins, and grouping steps into macros changes no step.
  Ablating C9 therefore means ablating C2 to C5.

Pairwise
  (C2, C7) Dropping the phase-1 pin under 011 and switching to 001 both leave
    only the phase-2 pin low = 1. They differ only in the wall injection c_1.
    Both are computed mortal, with B(12) = 21 and 18. On the data the
    injection at t = 1 changes no verdict.
  (C8, C2/C3) Rule 210 per row, every x < 2^16 (rule210-pins-16.log):
    - both pins: L(x) <= n + 2 steps;
    - phase-1 pin only: L(x) <= n + 4 steps (computed);
    - phase-2 pin only: 1090 rows exceed n + 4, and x = 9 (n = 4) lives
      44 steps.
    The Rule 210 bound is carried by its phase-1 pin. For Rule 30, neither
    single pin gives bounded B on the range: both reach 22.
  (C2, C3) Both dropped: trivially immortal, as above.

Growth. For every Rule 30 relaxation, B is computed unbounded on its range in
the weak sense that every constant below max B is refuted:
  - single pin: every constant <= 21;
  - one guard dropped: <= 31;
  - single (branch, phase) pin: <= 58;
  - 001, 010: <= 19.
Every relaxed variant has B(K) > K at some K, so the prior conjecture
B(K) <= K (full lemma only) does not transfer. No growth law is fitted.

------------------------------------------------------------------------
2. Proof for Rule 46 (row C8)
------------------------------------------------------------------------
Let a_K = 3(8^K - 1)/7, which has bits 11(011)^{K-1}. Then
a_{K+1} = 8 a_K + 3, and bits 0..11 of a_K agree for every K >= 4.
Claim: M(a_K) = a_{K+1} for every K >= 0, every pin being accepted.

Base: K <= 4 is computed (rule46_check.py, which also checks every K <= 300).

Step: assume the claim for some K >= 4. One macro has radius 3, and the wall
reaches only output bits <= 2.
 - Bits j >= 9 of M(a_{K+1}) read input bits j-3..j+3 of 8 a_K + 3. These
   are a_K's bits j-6..j, so the output bit equals bit j-3 of
   M(a_K) = a_{K+1}, which is bit j of a_{K+2}.
 - Bits j < 9 read only input bits 0..11 and the wall. These agree with
   those of a_4, so the output bits are those of M(a_4) = a_5, which are
   a_{K+2}'s.
 - Each pin reads only bits 0..2, which agree with a_1's.
QED.

Rule 46 is not left-permutive (f(100) = f(000) = 0).

------------------------------------------------------------------------
3. What a mortality proof must spend
------------------------------------------------------------------------
Proved necessary:
 (i) Finite support. Y0 and Y1 are exact macro fixed points that pass every
     pin.
 (ii) A property of the map that excludes Rule 46, such as left
     permutivity.
 (iii) At least one c = 1 step per period, from the OR absorption; it creates
     the pins.

Droppable on the computed range: either pin, either branch guard, all but one
(branch, phase) pin, and the phase-zero start (proved droppable).

Conjectured, as the smallest statement consistent with the data (stronger
than L011, so a proof of it proves L011): for every finite x, column 0 of
the Rule 30 left half driven by (011)^infinity is not constant on any one
residue class of times mod 3. column-targets-14.log checks all six
(phase, value) targets and finds every x < 2^14 dying (computed).

Under left permutivity, column 0 and the drive determine the half-plane
sideways, and finiteness is a vanishing triangle. A proof of the conjecture
must therefore derive a contradiction from one constrained residue class of
column 0 together with the vanishing triangle. Y0 shows that the triangle
cannot be omitted. Rule 210 shows (pairwise row) that its cascade's closing
power comes from one specific pin. For Rule 30, the data show no pin that
plays that role.

------------------------------------------------------------------------
4. Validation and controls
------------------------------------------------------------------------
 - ablate.c reproduces period3-lifetime-bound/census-28-merged.txt B(K) and
   its histograms line for line for K <= 18 (v-rule30-011-K18.log). It also
   reproduces Rule 210 B = 0 for K <= 14.
 - ablate_py.py is an independent implementation:
   - its lifetime equals verify_integer.run (imported) on every x < 2^12;
   - its aggregates over 16 configurations equal those of ablate.c
     (crosscheck-12.log against ablate-scan12.log);
   - ep_step is checked against the finite map;
   - the integer macro applied to truncated Y0/Y1 fixes their low 12m - 6
     bits.
 - For every configuration, the K = 4 tree maximum B(4) + 4 equals the
   2^12 scan maximum.
 - Failing (false-cycle) controls that fire: Y0/Y1 (C1), Rule 46 (C8), and
   the empty pin subset. These are the weakened-schedule controls that the
   prior directory pre-registered and did not run.
 - Deviation: the trees reach K = 14 for a single pin, K = 11 for a dropped
   guard, and K = 10 for a single (branch, phase) pin, not K = 28. The node
   counts are about 4^K, 5^K and 6^K. The empty-pin line of
   pinset-scan14.log ends on an overflow; that line is the trivially
   immortal case.

Reproduce (from this directory):
  cc -O2 -o abl ablate.c; ./run_trees.sh   (two jobs at a time, about 25 min)
  uv run python ablate_py.py crosscheck 12; uv run python ablate_py.py coding 60
  uv run python ablate_py.py periodic 14 300; uv run python ablate_py.py tails 12 300
  uv run python rule46_check.py; uv run python column_targets.py 14 400
  uv run python rule210_pins.py 16
