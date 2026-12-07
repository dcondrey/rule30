P2 rigidity ablation: preregistration
Date: 2026-10-13. Written before any measurement in this directory.

Object. The theorem of catalog record r30-nonstationary-reverse-kernel-rigidity
(experiments/rule30/nonstationary-entropy-rigidity/RESULTS.md sections 1-4, 8):
an F-invariant law mu with continuous reverse kernels g_i of common signed
variation v_M satisfying (R) liminf 5^ceil(M/2) v_M = 0, and (H2) a
full-support weak limit of leftward spatial translates, is fair Bernoulli.

Question 1 (analytic). For each hypothesis separately (F-invariance,
existence of continuous kernel versions, common modulus, the rate in (R),
H2), decide: explicit invariant non-fair law satisfying all the others
(load-bearing), written proof without it (removable), or open.
Decisive outcome that changes a ladder statement: a proof that the rate in
(R) is removable for the general nonstationary domain would change the P2
regularity premise from "fast reverse-kernel decay" to "common modulus of
continuity". Kill condition: an invariant non-fair law with continuous,
equicontinuous kernels and full-support left limit (that would make the rate
load-bearing).

Question 2 (computed, finite proxies on the actual singleton). Simulate full
singleton rows exactly (bit-packed C) to T = 2^20 and record 14-bit windows
at sites a = 0, -64, -256, -1024, -4096, -16384.
 - H2 proxy: number of absent k-words and min_w freq(w) 2^k at each window,
   k <= 12.
 - H1 proxy: squared conditional bias Q_M = E[s(ctx_M)^2] of X_a given
   X_(a+1..a+M), and the variation proxy max_ctx |s(ctx_(M+2)) - s(ctx_M)|,
   M <= 12 (below log2 T = 20 because of the section 12 conditioning barrier).
Null: fair iid rows with the same sample count (multinomial surrogate,
seeded). Positive controls that must fire: Rule 90 singleton (center zero
for t>=1, words absent at the origin window), Rule 150 and Rule 210
singletons. A Rule 30 proxy is reported only as "indistinguishable from the
iid floor at M<=k, T<=2^20" or as an exceedance with its size; no proxy is
taken as evidence that H1 or H2 holds for any limit law.
Dependence on n/T (zero background at site -n for t<n) is reported.
