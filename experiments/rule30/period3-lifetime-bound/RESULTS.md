Period-three (011) coding-origin lifetimes: exact census to K = 28, no bound proved
Date: 2026-10-13. Pre-registration: PREREGISTRATION.txt (written before any run).

Outcome: OPEN. No proof of a finite B(K) for all K was found. The stop rule
fired after the exhaustive census and two proof strategies. Results below are
labelled proved, computed, refuted or conjectured. Nothing here closes the
period3 node, TP3-011, TP3-001 or P1.

Definitions are those of tp3-image-rank/RESULTS-CORE-DUALITY.md: R(v) for v in
{0,1}^K is built from the empty word by Theta_d(u) = P_d (u|B_d) with B_0=000,
B_1=111, P_0=200, P_1=202; tau counts successful 011 zero-tail-dual
transitions; R_K = {R(v) : |v| = K}; B(K) = max over R_K of tau. The integer
form uses the pinned wall map H_c(x) = (x>>1) XOR (x OR (x<<1)) XOR
c(1 - low(x)), schedule 011 from phase zero, pins low(x_1) = 0 and low(x_2) = 1
in every macro; r(v) < 8^K is the unique integer accepting K macros with
branch history v, and tau(R(v)) = tau_int(r(v)) - K (eqs. (10)-(12) there).

------------------------------------------------------------------------
1. The B(K) target is equivalent to full 011 mortality (proved)
------------------------------------------------------------------------
Claim. "For every K there is a finite B(K) with tau(w) <= B(K) for all w in
R_K" holds iff every finite 011 zero-tail-dual word is mortal.

Proof. R_K has at most 2^K elements. If each has finite tau, the maximum over
the finite set is finite; the converse is immediate. So the target is
equivalent to "every R(v) is mortal". By eq. (13) of the core-duality report,
tau(u) <= K + B(K) with K = ceil(2|u|/3) for every dual word u, so
mortality of all R(v) gives mortality of all dual words; R(v) are themselves
dual words, giving the converse. QED.

The next_action's phrasing ("sufficient", "no constant independent of K is
required") therefore buys no relaxation: the K-dependent target is the whole
011 mortality problem. Only an explicit bound B(K) <= f(K) with a proof would
be new leverage, and the induction needed to prove one is what fails in
section 4.

------------------------------------------------------------------------
2. Coding-tree structure (proved, elementary)
------------------------------------------------------------------------
(a) If tau(R(v)) >= 1 and the first accepted branch of R(v) is d, then
R(vd) = Theta_d(R(v)) = D(R(v)), so tau(R(vd)) = tau(R(v)) - 1. The dual
step is Theta_d restricted to its guard, so the words are equal.
(b) The integer side gives the same thing: r(vd) = r(v) + 8^K q with q the
next three-bit digit, and q = 0 exactly in case (a).
(c) M(K) := K + B(K) is the exact maximum macro lifetime over all integers
x < 8^K at phase zero. Every x < 8^K either fails before K macros or equals
r(v) for its history. M is nondecreasing, so B(K+1) >= B(K) - 1.
(d) Every coding-tree node has exactly two children, so every finite branch
word extends to an infinite one. Its residues converge to an immortal 2-adic
point. Every surviving residue is therefore a prefix of an immortal 2-adic
pinned row. This is the false-cycle control (section 5).

Consequence of (a). The only children whose lifetime can exceed the
parent's minus one are the unguarded ones, Theta_{d'}(R(v)) with R(v)
failing the d'-guard. All lifetime growth along the tree enters through the
unguarded branch maps.

------------------------------------------------------------------------
3. Exhaustive census, K <= 28 (computed)
------------------------------------------------------------------------
origin_census.c builds all 2^K words R(v) incrementally for K <= 28
(536,870,911 tree nodes in total) and computes each tau with the literal
dual. That is 8.5 min per half on 2 cores (census-28-time.log). Halves are
split by v_0 (census-28-v0_*.log) and merged by merge_census.py
(census-28-merged.txt).

  K    : 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28
  B(K) : 1 0 0 2 1 1 2 3 4 4  5  5  5  5  5  6  6  6  7  7  6  9 10  9  9 10 10 11 11

Extremal words, v_0 first:
  K=3   111
  K=7   0100001
  K=8   01111011
  K=21  000010000101100110010
  K=22  0000100110110111000100
  K=27  000011010000010110001101101
  K=28  0001101010000010101110110011
  Full list in census-28-merged.txt.

B is not monotone (B(20) = 6 < B(19) = 7; B(23) = 9 < B(22) = 10). The K=23
argmax is the K=22 one extended by its own dual branch, case 2(a).

The tail counts #{v : tau(R(v)) >= j} track 2^K 4^-j at every K. At K = 28
they are 268.4M, 67.0M, 16.8M, 4.22M, 1.05M, 264k, 66.1k, 16.6k, 4.40k,
1.28k, 208, 8, against 2^28/4^j = 268M, 67.1M, 16.8M, 4.19M, 1.05M, 262k,
65.5k, 16.4k, 4.10k, 1.02k, 256, 64. That is two fair coins per accepted macro, the
Bernoulli null already measured after signature entry in
tp3-termination-signature. No growth law is fitted.

Corollaries (computed, through eqs. (12)-(13) of the core-duality report,
which are written proofs):
 - Every integer x < 8^28 = 2^84 dies under phase-zero 011 macros. The exact
   maximum is 39 macros. The previous exhaustive range was x < 2^24
   (r30-tp3-signature-census-2-24).
 - Every 011 zero-tail-dual word of length L <= 42 is mortal
   (ceil(2L/3) <= 28), with tau(u) <= 39. The previous range was length 18
   (r30-tp3-residual-lifetime-census-18).

Independent checks:
 - verify_integer.py rebuilds the 2^K survivors of x < 8^K digit by digit
   with its own integer map, asserting exactly 2^K survivors. It compares
   every tau(R(v)) with a separate Python word-dual implementation, all v for
   K <= 16. Histograms equal the C output line for line.
 - replay_witnesses.py (replay-witnesses.log) replays the argmax and
   max-delta witnesses for K = 1..28 through both the word dual and the
   integer orbit of r(v).
 - It also checks 3M(K) <= L(3K) <= 3M(K) + 2 against
   tp3-termination-signature/census-24.json (step lifetimes) for K = 1..8.
   All agree; the K = 8 witness r(v) = 10710304 is that census's longest
   start.
 - R(1^7) has tau 3, as recorded.

------------------------------------------------------------------------
4. Proof strategies attempted
------------------------------------------------------------------------
S1. Induction along the coding word with the hereditary potential Phi = tau
(refuted for each constant tested).
Lemma S1(c): tau(R(vd)) <= tau(R(v)) + c for all v, d. With tau(R(empty)) = 1
this gives B(K) <= 1 + cK. The census gives the exact maximum increment at
each K. The smallest K refuting each c, with a witness vd (v_0 first):
  c=0,1  K=3   111                          (0 -> 2)
  c=2    K=7   0100001                      (0 -> 3)
  c=3    K=9   001101101                    (0 -> 4)
  c=4    K=10  0001110110                   (0 -> 5)
  c=5    K=15  000010101101101              (0 -> 6)
  c=6    K=18  011110110111010101           (0 -> 7)
  c=7,8  K=21  000010000101100110010        (0 -> 9)
  c=9    K=25  0000001000001101100001011    (0 -> 10)
  c=10   K=27  000011010000010110001101101  (0 -> 11)
In every tabulated witness the parent R(v) is already dead (tau = 0) and the
child is an unguarded Theta. (The K = 22 maximum-increment witness in
replay-witnesses.log has parent tau 1.) By 2(a) the guarded child always
loses one, so the increment is not inherited along a lineage at all.
Scope: only Phi = tau is refuted. A potential Phi >= tau with
Phi(child) <= Phi(parent) + c is equivalent to the linear bound
B(K) <= Phi(empty) + cK. For example Phi(R(v)) = 1 + |v| satisfies the
recurrence with c = 1 and dominates tau for every K <= 28. The data support
that form; it is open, and proving it is the whole problem.

The global recursion B(K+1) <= B(K) + c is refuted for c <= 2 at K = 20 -> 21
(6 -> 9). No finite census refutes an all-c version. These are the
smallest counterexamples in the computed range, not a proof that no linear
f(K) exists.

The failing lemma is precise: there is no hereditary control of
tau(Theta_{d'}(u)) by tau(u) when u fails the d'-guard. The unguarded
section u|B_{d'} of a dead word behaves as a fresh word.

S2. Finiteness / zero-tail forcing, the analogue of the proved all-ones-run
bound (tp3-termination-signature section 3). That proof works because the
pins force every bit of the immortal row, which is the alternating row, so a
finite row must differ from it within its bit length. The analogue for 011
needs an infinite set of bit positions j at which every immortal pinned
2-adic row has the same value.

Computed (forced_bits.py, forced-bits-16.log): over the 2^16 residues
accepting 16 macros, every bit position 0 <= j < 48 takes both values.
Every residue extends to an immortal row (2(d)), so no time-zero bit below 48
is forced. The forced set the section-3 mechanism needs is empty in that
range. This is consistent with the exact SAT pin cascade of
tp3-001-forced-phase (cascade.py, cascade.json; same phase-zero start, same
pins (*,0,1), column j = bit j). Its r30_011 run forces cells only in columns
0, 1, 3 and 7, all at times t >= 1 (first forced times 1 or 2, period 3), and
none at t = 0. Its pins only hold through the triangle, which is weaker than
immortality. A forced time-0 cell there would therefore have contradicted
the census here, and there is none.

The weaker forbidden-zero-block form would also suffice: no immortal row has
m zero base-8 digits starting at digit K with m > f(K). It is again
equivalent to a lifetime bound, exactly: B(K) is the maximum, over immortal
2-adic pinned rows y, of the number of consecutive zero base-8 digits of y
starting at digit K. (tau(R(v)) >= m iff r(v) survives K+m macros, iff some
immortal y = r(v) mod 8^K has digits K..K+m-1 zero, using 2(d).) The census shows m >= 11 at K = 28 (33 zero bits from bit
84), so any such f must exceed the B(K) values above.

Precise failing lemma: no single time-zero bit of the immortal set is forced
in 0 <= j < 48. Windows were not tested beyond the zero-digit runs measured
by the census itself. Agreement between a finite
row and the immortal set behaves as fair coins (section 3 tails), so a
forcing proof has nothing to propagate. S2 is in large part a restatement of
the record already refuted by that cascade; the forced-bit census is the
only new evidence it adds.

------------------------------------------------------------------------
5. Controls
------------------------------------------------------------------------
 - Rule 210 is not a separating control. Its 011 mortality is a proved theorem
   (r30-tp3-rule210-pin-cascade-control; r30-tp3-rule210-control-refuted
   records that period-three exclusion does not separate the rules).
   It serves as a positive control for the pipeline instead.
   verify_integer.py --rule210 (Rule 210 map, pin low = c_next) finds exactly
   2^K coding-origin residues and B_210(K) = 0 for every K <= 14. This matches
   the proved phase-0 law L(n) = 3 floor((n+1)/3) + 1 at n = 3K. The census
   therefore detects a bounded B when one exists, and for Rule 30 it does not
   find one.
 - Failing (false-cycle) control: by 2(d), every infinite branch word gives an
   immortal 2-adic row. Any lemma claimed for finite rows must use
   r(v) < 8^K, the finite support. S1 and S2 were formulated so that they are
   false on 2-adic rows; neither survived on finite ones.
 - Deviation from the pre-registration: the constructed weakened-schedule
   control (a schedule with an immortal finite row) was not run. No proof
   step survived to be tested against it.

------------------------------------------------------------------------
6. Status of the ladder statement
------------------------------------------------------------------------
 - The period3 next_action target ("for every K a finite B(K)") is proved
   equivalent to all-word 011 mortality (section 1). It is not a weaker
   sufficient condition.
 - B(K) is computed exactly for K <= 28. This gives exhaustive 011 mortality
   for x < 2^84 at phase zero and for dual words of length <= 42.
 - A K-independent bound is refuted for every constant <= 10 (B(27) = 11). Its
   existence for larger constants is not excluded by finite data. The 4^-j
   tails make it implausible; that is conjecture, not proof.
 - Conjectured (not proved): B(K) <= K for all K >= 1 (false at K = 0, where
   B(0) = 1). Computed for 1 <= K <= 28, where B(K) <= K/2 + 1 also holds.
 - Open lemma needed for any inductive proof: a bound on
   tau(Theta_{d'}(u)) for a word u failing the d'-guard, in terms of |u| or of
   a non-hereditary quantity. S1 shows it cannot be tau(u).

Reproduce (from 13-rule30):
  cc -O2 -o /tmp/oc experiments/rule30/period3-lifetime-bound/origin_census.c
  /tmp/oc 28 0 > a.log; /tmp/oc 28 1 > b.log   # ~8.5 min each
  cd experiments/rule30/period3-lifetime-bound
  uv run python merge_census.py census-28-v0_0.log census-28-v0_1.log
  uv run python verify_integer.py 16; uv run python verify_integer.py 14 --rule210
  uv run python replay_witnesses.py census-28-merged.txt
  uv run python forced_bits.py 16
