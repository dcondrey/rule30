# p3-unmeasured: scope and pre-registration

Date: 2026-09-29. Frozen before any computation in this directory.

Frame. Any omega(log n) lower bound for P3 would imply P1, so nothing below is
read as a lower bound on P3. All three parts are measurements of quantities the
catalog names but never measured, plus two short proofs where the quantity is
pinned by construction.

## (a) Causal-decoder valuations alpha_s and delay M(k)

Question. K is the ABC itinerary automaton of
`experiments/rule30/p3_itinerary_conjugacy.py` (`k_digits`, initial state C),
alpha_s = v_4(K^(2^s)(0)), P_m the primitive period of 0 under K mod 4^m.
Does inequality (8), alpha_s <= 2 alpha_(s-1) + 1, hold for s beyond 8, and what
is the delay M(k) = min{m : P_m >= 2 P_k} of equation (4a)?

Method. Direct iteration of K on a truncated residue (truncation is exact: K is
a prefix map, digit j of the output depends only on input digits 0..j) in C,
with a (state, 4-digit byte) lookup table. Precision D digits, D fixed per run.

Gates, all required before a new number counts:
1. The C stepper reproduces the saved table: P_1..P_11 = 2,8,16,32,64,64,64,
   256,256,256,256 and alpha_0..alpha_8 = 0,1,1,2,3,4,7,7,11.
2. The C stepper agrees digit-for-digit with Python `k_digits` over the first
   2^16 steps at 32 digits.
3. First return of every depth m occurs at a power of two (the proved
   power-of-two property); the stepper records first-return times of every
   depth and asserts it.
4. M(k) is computed twice: from the first-return table (min m with P_m >= 2P_k)
   and from the identity M(k) = alpha_(log2 P_k) + 1; they must agree.

Precision guard. If K^(2^s)(0) is zero at all D digits, alpha_s is recorded as
the censored lower bound alpha_s >= D, never as a value. M(k) is reported as
censored where P_k exceeds the step cap or where alpha at log2 P_k is censored.

Reading.
- Refutation: any s with alpha_s >= 2 alpha_(s-1) + 2. It is then exhibited
  as the collision L = 0 versus L = 2^(s-1) at k = alpha_(s-1)+1 and
  re-verified independently in Python from the saved residues.
- No violation: finite data only, reported with the slack
  2 alpha_(s-1) + 1 - alpha_s and the plateau lengths. Nothing universal follows.
- Also reported: the growth of alpha_s in s (equivalently log2 P_m in m) and
  M(k)/k. M(k) <= 2k at every k is the finite form of (5).

## (b) Resolution width of the wrong-centre CNF

Prior art that is not redone. `experiments/overnight-arms/frontier_attack/`
already holds: a4 (every-step-checked unit derivation of floor(3n^2/2) steps;
leaf-counting bound length >= mu(n) - 1 with mu the MINIMUM sufficient cell set,
exact for Rule 30 only at n = 4, 6, 8 and a wall at n = 10), a13 (a checked
n^2/2 + n derivation, tree-optimal at n <= 3; the DRUP trap: CDCL refutes at
decision level 0 and logs 0 lemmas, so pysat proof logging measures nothing
here), a16 (PC degree exactly 2 at every n, equal to ANF degree; constant-column
rules 160 and 128 tie or exceed Rule 30). None of the three is in the catalog.
Pysat proof logging is therefore excluded as an instrument before running.

Question. What is the minimum refutation width of F_n AND (wrong centre unit),
on the a4/a13 light-cone diamond clause encoding, for Rule 30, Rule 90 and
Rule 150, and does it depend on n?

Prediction, stated before any run. Width is pinned at the axiom floor for all
three rules at every n >= 2: unit resolution gives the upper bound and any
refutation that must use a full-arity axiom gives the lower bound. If so, width
is a constant, like a16's degree, and is not a complexity measure on this
encoding. The only computation is a sanity check: width-bounded saturation at
small n, confirming refutation at the predicted width and failure one below.

Kill for the prediction: saturation at width w_axiom - 1 (derived clauses)
succeeds at some n, or saturation at the predicted width fails.

## (c) ARM5 cancellation under carry-DP and spatial groupings

Question. ARM5 (§4-6) found that grouping the kernel-surviving error events by
time row or dyadic time block leaves half the groups with odd parity. Does
grouping by the carry-DP state of trinom_mod2, or by spatial position, give
fewer odd groups than chance?

Groups are defined from coordinates only, never from E:
- carry-DP classes: key (d mod 2^j, k mod 2^j), d = n-1-t, k = |x| + d, for
  j = 1..8. These fix the DP input to bit j.
- spatial: key x (signed column), key |x| (the kernel depends only on |x|),
  and dyadic x-blocks of width 2^j.

Null. For each group g with m_g kernel-surviving cells and per-cell error
densities, the matched analytic null is
E[odd_g] = (1 - prod_i (1 - 2 p_i))/2, p_i the local density of E (per row,
per distance-from-left-edge class for the ordered wall). Plus an empirical
null: E replaced by independent Bernoulli draws at the same local density,
20 seeds. The deterministic left edge (depth <= 30 from the left boundary) is
reported separately and excluded from the main count, since its ordered
diagonals would fake cancellation.

Cancellation criterion: the observed number of odd groups is below the
empirical null by more than 4 null standard deviations at every tested n, and
the deficit ratio (observed/null) does not drift back toward 1 with n. Anything
else is the ARM5 result again. Even a positive would only license looking for a
cheap evaluation of the group parities; it would not by itself give o(n).

n values: non-power-of-two points of ARM5's grid 200*1.15^k, several up to the
feasibility limit of a numpy implementation (targets near 1070, 2475, 4045).
Gate: reproduce ARM5 N_eff and nonzero-row counts at the n values ARM5
tabulates (N_eff(1070) = 19203, nonzero rows 523 at 1070, 1998 at 4045).
