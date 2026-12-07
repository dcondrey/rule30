# p3-power-node: pre-registration

Date: 2026-10-12. Frozen before any measurement in this directory.

Nodes: `p3_power` (atlas: untried, 0 attached records) and `p3_polylog` (3 attached
records: `r30-p3-decimation-window-collision`, `r30-p3-decimation-window-conditional`,
`r30-p3-chaotic-query-control-query`). Both success criteria (in
`data/research-metadata/research_synthesis.json`) state that excluding a fixed-radius
decimation law, or any parameterized law family, is not success. Nothing below can close
either node; the aim is (i) an extended finite exclusion with an honest null, and (ii)
proved statements locating the model boundary.

## Part A. Decimation-window exclusion beyond R = 8

Law family, exactly as in `docs/rule30/RESULTS-p3/RESULTS-p3-decimation-window.md` (1):
`x_(2n+b) = F_b(ell(n), n mod 2^k, x_(n-R..n+R))` for all n >= R, F_b arbitrary.
R is the window radius. A pair n != n' with equal ell, equal residue mod 2^k, equal
radius-R window and different x_(2n+b) refutes branch b at radius R and every smaller
radius (windows nest). Primary residue modulus k = 2 (the record's n mod 4); k = 6 and
k = 10 are reported as secondary.

Quantity: R*_b(x, N) = largest R for which such a refuting pair exists with
2n+b < N. Computed by sorting, per (ell, residue) bucket, the centre-out interleaved
window key (x_n, x_(n-1), x_(n+1), x_(n-2), ...; 63 bits, radius cap 31) and scanning
adjacent pairs with different outputs (the longest common key prefix among differing-output
pairs is attained by an adjacent pair).

Data: the Wolfram Data Repository 1e9-bit centre column
(`experiments/attack-series/frontier_attack/a20_deep_simulation/ref/wdr_billion.bin`,
payload offset 239, MSB-first, per `crosscheck_wdr_final.json`), cross-checked over its full
overlap with the in-repo gmpy2 computation `depth24h_column.bin` (33,464,991 bits,
MSB-first) and `experiments/rule30-subword-extended/rule30_center_8388608.bin` (LSB-first).
Witnesses with 2n+1 < 33,464,991 are confirmed by two independent sources; larger ones rest
on WDR plus the overlap agreement and are labelled so.

Hypothesis H_A: R*_b(c, N) tracks the Bernoulli birthday bound and is statistically
indistinguishable from a seeded Bernoulli(1/2) sequence at the same N. If so, the extension
is generic: it measures data length, not Rule 30 structure.
Kill for "Rule 30 behaves like the null": R*(c) differs from the median of 5 Bernoulli
seeds by more than 2 at the largest N.

Controls with predicted outcome (any violation voids Part A):
- Thue-Morse: exact law at R = 0 (t_(2n+b) = t_n XOR b). Predicted: no refuting pair at any R.
- d_log, d_n = c_(floor(log2 n)): d_(2n+b) = c_(ell(n)) is a function of ell(n) alone.
  Predicted: no refuting pair.
- Rule 90, Rule 210 singleton centres (1,0,0,...), Rule 150 (1,1,1,...). Predicted: none.
- d_pow, d_n = c_(floor(n^beta)), beta = 1/4 and 9/20 (alpha = 1/2, 9/10), computable in
  O(n^alpha). Predicted: refuting pairs at the radius cap 31 (windows sit inside constant runs).
- e_n = bit floor(ell(n)/2) of n, computable in O(log n). Predicted: refuting pairs at the cap.
- Binary Champernowne word (`r30-p3-chaotic-query-control-query`, O(log^3 n)): no prediction;
  reported.

## Part B. Proved statements (each tested against every control)

B1. The decimation-law exclusion for every fixed R holds for d_pow and for e_n, both
sublinear/polylog computable; it therefore implies no lower bound. Proof required, with the
non-eventual-constancy input cited (`72eeb498d347f11a`).
B2. Inheritance barrier: a property of c inherited by c o g (g = floor(n^beta) or
floor(log2 n)) cannot be the key lemma; tabulate standard properties.
B3. Non-uniform barrier: a lower bound for c against non-uniform models charging computation
(circuits of size 2^(alpha*ell)) implies E not in SIZE(2^(alpha*ell)), hence P = BPP
(Impagliazzo-Wigderson 1997); against non-uniform models not charging computation the bound is
zero (`r30-p3ca-fixed-input-category-error`). So any key lemma must use uniformity.
B4. Uniform time: the time hierarchy gives languages in E with no o(2^ell) algorithm, but only
through diagonalisation or reduction; state what a Rule-30-specific reduction must supply.
B5. Existing in-model bounds (local derivation, macrotable tiling) already cover every alpha
at once and fail on d controls, but do not fail on the Rule 90 control; record this.

What would change a ladder statement: Part A replaces "decimation exclusions reach only
R <= 8" in `p3_polylog` by the measured R*, with the null comparison. Part B adds control
requirements (Champernowne, e_n, Rule 90) and the non-uniform barrier to both nodes'
success text; it changes no status.
