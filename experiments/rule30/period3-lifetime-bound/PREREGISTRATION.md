Period-three (011) coding-origin lifetime bound: pre-registration
Date: 2026-10-13. Written before any computation in this directory.

Target (ladder node period3, P1; next_action): for every K, a finite B(K)
bounding tau(R(v)) over all v in {0,1}^K, where R(v) is the full
coding-origin word (empty word, then the total unguarded maps
Theta_d(u) = P_d (u|B_d), B_0=000, B_1=111, P_0=200, P_1=202) and tau
counts successful 011 zero-tail-dual transitions (definitions exactly as in
experiments/rule30/tp3-image-rank/RESULTS-CORE-DUALITY.md, eqs. (10)-(13)).

Logical remark to be checked in writing first: R_K is a finite set, so
"B(K) finite for every K" is equivalent to "every R(v) is mortal", which by
eq. (13) of the core-duality report is equivalent to mortality of every
finite 011 dual word. The B(K) target is therefore a reformulation, not a
relaxation; only an explicit bound B(K) <= f(K) with a proof gives new
leverage.

Integer form used for computation: r(v) = sum q_j 8^j < 8^K is the unique
integer whose phase-zero pinned wall-map orbit (H_c, schedule 011, pins
low(x_1)=0, low(x_2)=1 per macro) accepts K macros with branch history v,
and tau(R(v)) = tau_int(r(v)) - K (eq. (11)-(12)).

H1 (computed): max_v tau(R(v)) for K <= Kmax (as large as fits in <= 2 cores,
< 30 min), with extremal v. Kill/support: if B(K) is bounded by a constant on
the whole range, a K-independent bound is a live conjecture; if it grows,
only K-dependent bounds remain and the growth law is reported (computed only).

Proof strategies (each must be stated as an explicit lemma; finite data can
refute a lemma but never prove one):
 S1 Induction on the coding word: tau(R(v d)) <= tau(R(v)) + c, or a
    potential Phi with Phi(R(v d)) bounded by Phi(R(v)) + c and tau <= Phi.
    Kill: a counterexample v,d for every c tested; smallest one reported.
 S2 Finiteness/zero-tail: a lemma bounding how long a finite integer (zero
    bits beyond its length n) can agree with an immortal 2-adic pinned orbit,
    proved by forcing from the zero tail, in the style of the proved
    all-ones-run bound (tp3-termination-signature section 3).
    Kill: the forced cells from a zero tail plus pins leave a satisfiable
    infinite extension (exact SAT or exhaustive check), or the lemma fails on
    data.

Controls:
 - Rule 210 is NOT a failing control here: Rule 210 011 mortality is a
   proved theorem (r30-tp3-rule210-pin-cascade-control), so the statement is
   shared. Any proof is checked to remain valid (not contradicted) on Rule 210.
 - Failing control: infinite (2-adic) left rows. Immortal 2-adic pinned
   orbits exist, so every claimed lemma must use finite support and must be
   false on some 2-adic row; this is checked explicitly.
 - Constructed false-cycle control: a weakened pin schedule under which some
   finite row is immortal; any claimed proof step must fail there.

Outcome classes: proved (written proof + failing control), computed (exact
range), conjectured, refuted. No .md files; no catalog edits.
