# Scope: comparison of the three 2-adic Rule 30 machines (tasks C, D)

Date: 2026-09-29.

## Question C

Three clusters use separate 2-adic maps:

1. P1 signature map `H_c(x)=(x>>1) XOR (x OR (x<<1)) XOR c(1-low x)`
   (tp3-image-rank/RESULTS-CORE-DUALITY.md), with the open AP-zero lemma:
   for every finite `x>=0`, `p>=2`, `0<=r<p` some `m` has `low(H_0^(mp+r)(x))=0`.
2. P3 generators `G(x)=x XOR ((x<<1) OR (x<<2))`, `A0=G`, `B0=G XOR 1`,
   `C0=G XOR (3-2 low x)`, core `H=(x>>2) XOR ((x>>1) OR x)` and itinerary `Phi`
   (docs/rule30/RESULTS-p3/RESULTS-p3-itinerary-conjugacy.md).
3. P2 right-front map `(RE)_j=E_j XOR (E_(j-1) OR E_(j-2))`
   (quarter-wave-global-energy/RESULTS.md section 2).

Precise sub-questions:

- C1. Exact algebraic identities among `H_0`, `H_1`, `H`, `G`, `B0`, `C0`, `R`.
- C2. For the maps that are 1-Lipschitz bijections of Z_2 (and only those),
  the induced permutation mod 2^m, m<=20: cycle type and the orbit tree
  (how each level-m cycle lifts: doubles or splits). Non-conjugacy by a tree
  automorphism is certified only by an invariant mismatch; agreement at finite
  m certifies nothing.
- C3. `H_0` and `H` are not 1-Lipschitz (bit j reads bit j+1, resp. j+2), so
  "the permutation mod 2^m" does not exist for them; no cycle type is tabulated.
  Instead: whether their itinerary codings give an isometric conjugacy
  `H_0^2 ~ H`, and whether that conjugacy maps finite integers to finite integers.
- C4. Whether any proved P2 or P3 prefix-period fact implies the AP-zero lemma.

Pre-registered outcomes for C:
- Success (exact relation): an identity or conjugacy proved on all of Z_2,
  checked bit by bit on random 2-adic samples at precision >= 64 and exhaustively
  on small moduli.
- Success (transfer): a proof that a P2/P3 fact implies AP-zero for some (p,r)
  family. Kill: any transfer whose conclusion would be a first-zero bound uniform
  in x is refuted by the finite truncations (A3) of CORE-DUALITY; any transfer
  from a statement valid on all of Z_2 is refuted because AP-zero fails on Z_2.
- Non-conjugacy is claimed only with a named invariant that differs.

## Question D

Evaluate the bridge lemma "c eventually periodic => digits h-1 of B^(h+1+e)(0)
admit a bounded summary". Sub-questions:
- D1. Identify, with an independent Rule 30 row engine, which singleton cells
  the two bits of `digit_(h-1)(B^(h+1+e)(0))` are, for all h up to a bound.
- D2. State what r30-p3-itinerary-conjugacy-finite-state,
  r30-p3-autonomous-profile-bound-profile, r30-p3-finite-dimensional-transport-actual,
  r30-p3-heisenberg-column-profiles-finite-group exclude (whole-orbit, fixed-depth,
  all-time objects versus the coupled diagonal readout).
- D3. Classify the lemma under each precise reading: true, false, equivalent to
  P1, or not engaging the exclusions.

Kill/decision criteria for D: if a reading's conclusion is refuted unconditionally
by a proved theorem, that reading is logically equivalent to P1 (not a conversion);
if a reading's conclusion is not covered by any exclusion, it cannot convert them.

## What an outcome would and would not imply

No outcome here proves P1, P2 or P3. An exact relation between the machines is a
unification of existing coordinates, not a new obstruction. A non-transfer result
bounds which arguments can reach AP-zero; it does not refute AP-zero.
