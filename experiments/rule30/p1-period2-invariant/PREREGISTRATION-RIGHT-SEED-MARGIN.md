# Pre-registration: the right-seed margin, the exact (PT2) instrument

Date: 2026-09-16, written before the run. Script `forward-boundary/right_seed_margin.py`,
log `forward-boundary/right_seed_margin.log`, record `forward-boundary/right_seed_margin.json`.
Report `RESULTS-RIGHT-SEED-MARGIN.md`. Item 1 of the right-seed-margin generation plan.

## Objects

Rule 30 `s(t+1,i) = s(t,i-1) XOR (s(t,i) OR s(t,i+1))`, centre pinned to `s(t,0) = t mod 2`.
A right seed `y` is a word on cells `1..16` (all `2^16`, zeros beyond); the right half-line
`i >= 1` is run forward with the pin as its left neighbour and `rho_k(y) = s(2k,1)`. The pin
forces column `-1`: `l_t = 1` at odd `t`, `l_(2k) = 1 - rho_k`. Left-permutivity reconstructs
the left half-plane from columns `0` and `-1`: `col_(m+1)[t] = col_m[t+1] XOR (col_m[t] OR
col_(m-1)[t])`, and the reconstructed time-0 row is `xhat_m(y) = col_m[0]`, `m = 1..M`,
`M = 4096`. `xhat_m` depends on `rho_0..rho_(floor((m-1)/2))` only (halving lemma, Lemma 1
transposed).

Prefix lemma (to be stated and proved in the report, and tested by gate G2): for the finite
two-sided configuration with left row `W` (`W_m = s(0,-m)`, zeros beyond its width) and
right seed `y`, plain Rule 30 has `s(t,0) = t mod 2` exactly for `t < m*` where
`m* = min { m >= 1 : W_m != xhat_m(y) }`, and the pin fails at `t = m*`. So the pin holds
forever iff `W = xhat(y)`, which needs `xhat(y)` finite; `(PT2)` at period two is exactly
"`xhat(y)` has infinite support for every finite `y`". A zero run `xhat_(a+1..a+z) = 0` with
`xhat_a = 1` is the finite configuration `(xhat_1..xhat_a, y)` keeping the pin through time
`a + z`, i.e. `floor((a+z)/2)` conditions `C_0..C_k` of the halving lemma.

Statistics per seed: `Z(y, M)` the longest zero run of `xhat_1..xhat_M`; `a(y)` the index of
the `1` before it (`0` for a leading run); `Z_tail(y, M)` the zero run ending at `M`;
`gap_m(y)` the zero run after position `m` when `xhat_m = 1`. The reconstruction depends on
`y` only through `rho(y)`, so every comparison is over distinct `rho` words.

Nulls, each `65,536` samples of `rho` of length `2048` through the same reconstruction:
(N1) fair coin; (N2) uniform on hard-core words (Parry measure of the golden-mean shift);
(N3) uniform on words avoiding `11` and `00000` (Parry measure on the order-4 states), the
two proved uniform members of the forbidden set.

## Gates (any failure stops the run; nothing is reported)

G1. The distinct `rho` prefixes of length `m` over the `2^16` seeds number exactly `|R_m|` of
`uc/r1-hardcore/r_exact_language_m60.json` for `m = 1..8` (`2, 3, 5, 8, 12, 17, 25, 36`; a
prefix of length `m` reads `2m-1 <= 16` cells there), and every distinct length-60 prefix is
in that record's `words_last_length` (`R` is factor-closed, so this also checks every
shorter factor against the 4,189 minimal forbidden factors).
G2. Prefix lemma by plain forward Rule 30 with no boundary: for 200 random `(y, a)` with
`xhat_a(y) = 1`, the finite configuration `(xhat_1..xhat_a, y)` first has `s(t,0) != t mod 2`
at exactly `t = a + gap_a(y) + 1`.
G3. The vacuum seed's `rho^0` reproduces the first 96 symbols recorded in
`forward-boundary/driven_vacuum_trace.log`.

## Hypotheses and kills

(Z1) `max_y Z(y, 4096) <= 2 log2 4096 + 8 = 32`, and the maximum over the prefixes
`M' = 256, 512, 1024, 2048, 4096` grows by at most 3 per doubling. Kill: a seed with
`Z(y, 4096) > 32`. Every such seed is re-run at `M = 8192`; if `Z_tail` grows by at least
2048 it is a `(PT2)` counterexample candidate and is decided by running the reconstructed
finite configuration forward to `2^16` steps (G2 machinery). A candidate that survives that
run is the deliverable of the session and supersedes everything below.

(Z1') `R` does not favour zero runs: the maximum and the 99th percentile of `Z` over the
distinct `rho` words of the seeds are within `+4` of the same statistics of the null (N3)
restricted to the same number of samples. Kill: both exceed the null by 5 or more, in which
case the deep runs are a mechanism to be explained, not extremes.

(Z2) Suffix cylinders: among the 50 deepest runs over distinct `rho` words, the pinned
`rho` windows `rho_(ceil(a/2)) .. rho_(floor((a+z-1)/2))` number at most 25 distinct words.
Kill: 40 or more distinct windows (then the deep runs are not a shared cylinder). The same
count for (N3)'s 50 deepest is reported beside it.

(Z3) Reconciliation with `RESULTS-REALIZABLE-RUN.md` section 7: for `n = 13..41` let
`z_n(2) = max_y gap_(2n+3)(y)` and `z_n(3) = max_y gap_(2n+4)(y)` over seeds with
`xhat_(2n+3) = xhat_(2n+4) = 1`. Through the dictionary (constant cut `c` at depth `n` is a
finite row of width `2n+3`, or `2n+4` with leading `11`) and the prefix lemma, a zero run
`z` after the seed keeps `C_k` through `k = n + floor((z+1)/2)`, so the joint run `j_n(c)` of
that document satisfies `floor((z_n(c) + 3)/2) <= j_n(c) + 1` (the `+1` is the one-step
convention slack recorded in `RESULTS-DIAGONAL-TRANSIENTS.md` section 1). Kill: the
inequality fails at any `(n, c)`; then the instrument and the census disagree and neither is
quoted until resolved. The realized offsets are reported.

Kill anatomy (deliverable regardless): for the ten deepest runs, the seed, `a`, `z`, the
end position `p = a + z + 1` and its parity (odd `p = 2k+1`: the run ends because `rho_k`
differs from the value the run demanded, and whether the demanded continuation is hard-core
and, when decidable, in `R_60`; even `p`: the run ends on a condition `C_k = 0` no right
seed can change without changing an earlier `rho`), the parity split of run ends for all
runs `z >= 10` against (N3), and the zero triangle over the run in cells for the three
deepest.

## Cost

Right half-line `2^16` seeds bit-packed, `4096` steps; reconstruction `4096` columns; three
nulls of `2^16`. Minutes. G2 is 200 forward runs of up to `4200` steps.
