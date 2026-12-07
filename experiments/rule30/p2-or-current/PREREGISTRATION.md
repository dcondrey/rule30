# Preregistration: an OR-dependent intermediate statement for P2

Date: 2026-10-12. Written before any script in this directory existed.

## Question

P2 must fail for the Rules 90, 150 and 210 singletons, so any proof uses the
OR. Is there a statement that is (a) strictly weaker than P2 and nontrivial,
(b) true on the Rule 30 singleton through 2^22 steps, (c) false or vacuous on
the three controls, and can it be proved?

Inputs: `0e974aca4fb8f4f5` (A(T)-T/2 = P_T + sum(K_t-1/2)),
`r30-filter-p2-spatial-current-only`, `babddbe10678a104` (OR pairing,
W <= 2 max(D,S)), `r30-quiet-source-sharp-count-bound` (3C <= T+5A+3),
`0081391386ad06b3` (c_t = theta(t) XOR R_t), `r30-pss-theorem-a-counting-rate`
(N_1(T), N_0(T) >= log2 T - O(1); runs of length at most about T),
`19766d9ca09f1f2d` / `fd1afc7c97082d28` (all-one trace forces the checkerboard
left half), `r30-cgr-eventual-zero-centre-prune`.

Settled points used without retesting: finite-window potential certificates
cannot bound the centre density on either side (all-zero fixed point has
density 0; checkerboard has a column of density 1; `ba5bc613b4cf103e`,
obstruction 1 of `docs/rule30/early-reports/RESULTS-p2-single-seed.md`).

## Candidates and their status against requirement (c)

Controls (closed forms, to be confirmed by the same simulator): Rule 90 and
Rule 210 singleton centres are eventually zero; the Rule 150 centre is the
central trinomial coefficients mod 2, all odd, so it is identically one.

- **S1, two-sided density bound**: there is eps > 0 with
  eps <= liminf A(T)/T <= limsup A(T)/T <= 1 - eps. Implied by P2, strictly
  weaker. Fails on all three controls (density 0, 0, 1). The one-sided forms
  are excluded as candidates: liminf >= eps holds on Rule 150, limsup <= 1-eps
  holds on Rules 90 and 210.
- **S2, centre source not eventually zero** (a_t = c_t(1-x_1^t), the defect of
  Rule 30 against Rule 90). Implied by P2 through the quiet-source bound.
  On linear rules the defect is identically zero by definition, so (c) holds
  only vacuously; the literal c(1-r) is also evaluated on the controls and
  reported.
- **S3, sublinear runs**: the longest 0-run and 1-run of c starting at times
  <= T are o(T). Implied by P2. Theorem A gives about T. Fails on all three
  controls (linear runs of 0 for 90/210, of 1 for 150).
- **S4, OR pair estimate** min(D_k,S_k) >= eps 2^(k-1): sufficient for W_k <=
  (1-eps)N, not known to be implied by P2. Measured, not a candidate for (a).
- The Thue-Morse form sum (-1)^(theta(t)+R_t) = sum (-1)^(c_t), so its o(T)
  statement is P2 itself, not an intermediate. Recorded, not tested.
- The current sum: |sum(K_t-1/2)| <= (1/4-eps)T implies S1 through
  |P_T| <= floor((T+3)/4), but is not implied by P2 without P_T = o(T).
  Measured, not a candidate for (a).

## Measurements (Rule 30 singleton, t < 2^22; K_t, P_t for t < 2^21)

Per dyadic shell [2^(k-1), 2^k): density of c, density of a, longest 0-run,
1-run and source gap starting in the shell, D_k and S_k at even-time pairing,
min and max of A(T)/T over T in the shell, min and max window density for
window lengths 2^10, 2^12, 2^14, 2^16, 2^18. The same simulator runs the
three controls to 2^20.

Regression gates (must reproduce before any number is used): at T = 131072,
P_T = 122, 2A(T)-T = -138, 2 sum K - T = -382 (A over t < T); the centre
equals `experiments/rule30-subword-extended/rule30_center_8388608.bin` on the
common range after its bit order is checked; an independent Python scalar
simulation agrees on columns -1..2, K and P for t < 4096; the identity
A(T)-T/2 = P_T + sum(K-1/2) holds at every T.

Predictions (fair-coin heuristic; a miss is reported, not explained away):
- S1: A(T)/T in [0.49, 0.51] for all T >= 2^14; every window of length 2^14
  has density in [0.45, 0.55].
- S2: source density per shell in [0.2, 0.3]; longest source gap per shell
  below 64.
- S3: longest runs per shell grow at most linearly in k (no run longer than
  3k in shell k).
- S4: min(D_k,S_k)/2^(k-1) >= 0.4 for k = 10..22.

Kill conditions: S1 is dead as a computed statement if a window of length
>= 2^14 leaves [0.4, 0.6]; S2 if a source gap exceeds 2^(k-4) in shell k;
S3 if a run exceeds 2^(k-4) in shell k. These finite outcomes can only
refute or fail to refute; no finite range proves S1-S3.

## Proof attempts and stop rule

1. Exact run lemmas: a 1-run of length L from time T is equivalent to the
   alternating left block x_(-j)^T = [j even], 0 <= j < L (finite form of the
   all-one fiber theorem); a 0-run forces column 1 nondecreasing on the run
   and confines the left segment of row T to at most L+1 words. Each must fail
   for Rule 150 or Rule 90 (named control witness).
2. Reductions: which open catalogued statements each of S1, S2, S3 implies or
   is implied by, so that its difficulty is located.
3. One attempt to push S3 below Theorem A's linear run bound using lemma 1.
   Stop rule: the attempt ends when it reduces to a statement about the
   singleton row's interior that is itself not proved, and that reduction is
   reported as the obstruction. No further mechanisms are opened.
