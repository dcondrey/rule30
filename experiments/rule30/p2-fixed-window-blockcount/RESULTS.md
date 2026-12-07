# Fixed-window loss restricted by block count: the seed is consistent with the fair-coin null (two dependent b = 16 cells exceed the preregistered envelope), and a fixed block-count floor is not a viable P2-C domain

Date: 2026-10-12. Node: P2 `fixed_window` (P2-C). Preregistration:
`PREREGISTRATION.md` (written before any measurement). Deviations from it: the
null envelope uses 2000 binomial-shortcut fair sequences (exact by construction
for `b <= 2^14`) plus 4 full-bit fair seeds as a check, instead of 40 full-bit
seeds; B = 64 and 128 were added. Scripts:
`seed_energies.py`, `blockcount_minima.py`, `quarter_loss_17_84.py`; logs
`seed-energies.log`, `blockcount-minima.log`, `quarter-loss-17-84.log`; full
numbers in `blockcount-minima.json`.

**Status: no ladder statement changes status. P2-C stays conjectured.** One
result is proved (for i.i.d. fair signs, not Rule 30) and changes what the
node's next action can usefully ask for. Everything about the seed is computed on
k <= 28.

## Objects

Unchanged from `fixed-window-recurrence/verify_fixed_window.py`: shell k is
`c[2^k, 2^(k+1))`, `z = 1 - 2c`, `N = 2^k`, `E_(k,j)` is the sum of squared
aligned block sums at block length `2^j`, `V_(k,j) = E_(k,j)/(N 2^j)`. Relative
loss `rho_l(k,j) = 1 - V_(k,j+l)/V_(k,j) = (E_j - 2^(-l) E_(j+l))/E_j`, on the
extended domain `j + l <= k` of `r30-fwr-extended-domain-minima`. Block count
`b = 2^(k-j)` at the fine level; the coarse level has `b/2^l` blocks. Since
`j + l <= k` already forces `b >= 2^l`, a floor `B <= 2^l` restricts nothing,
which is why B = 64 and 128 were added to B = 4, 8, 16, 32.

P2-C at a pair reads, with `u` the fine block sums divided by `2^(j/2)` and `P`
the averaging projection onto the coarse blocks,
`||Pu||^2 <= (1 - eta) ||u||^2 + C b`.

## 1. Reproduction (computed, exact)

- **5/8 at (6,0)** (l = 2, `j+l <= k/2`) and **19/188 at (9,7)** (l = 2,
  `j+l <= k`): returned by the existing `extended_domain_minima.minima` on
  `p2-cross-science-explore.json`, and again by this directory's implementation
  on energies recomputed from the centre column. At (9,7) a brute-force block
  sum over `center_column(1024)` gives block sums `[20, 12, 12, 8]`,
  `E_7 = 752`, `E_9 = 2704`, `rho = 76/752 = 19/188`.
- l = 3 and 4 extended minima (67/236, 23435591/34213680) also agree exactly.
- **17/84** is a different object: the spatial quarter-wave loss
  `delta_(t,L)` of the seed's positive row (`7d11c7407853907f`,
  `64dcb3b05340ef02`), not a centre-column shell loss. It is reproduced through
  the existing `quarter_wave_seed_loss_scan.scan` and by an independent list
  simulation of row 20 (`01111011101100010001`) and a direct Gaussian-integer
  evaluation, both giving `(E, E_2L, Q, D) = (21, 67, 3, 11)` and `17/84`.

**Data provenance improved (computed).** `seed_energies.py` recomputes every
`E_(k,j)`, k = 1..28, from `wdr_billion.bin` (offset 239, 29-bit witness)
and asserts exact equality with the stored arrays of
`p2-cross-science-explore.json` for all 28 shells, with the separately simulated
band cache `band30_T33554432.bin` for k <= 24, and with `center_column.py` for
k <= 12. Section 7d of `RESULTS-fixed-window-recurrence.md` had an independent
cross-check only for k <= 12. Shells 13..24 now have a second simulation behind
them. Shells 25..28 rest on the WDR file alone.

## 2. Seed minima restricted by block count (computed, k <= 28)

Restricted minimum of `rho_l` over pairs with `b >= B`, against 2000 fair-coin
null sequences over the same k <= 28. The null is exact for `b <= 2^14` (see
the script docstring: disjoint block sums of fair signs are independent
binomials). The seed's pairs with `b > 2^14` never set the minimum (their
minimum is 0.4946, 0.7413, 0.8700, 0.9344 for l = 1..4). "pct" is the fraction
of null minima at or below the seed's.

| l | B | seed min | at (k,j) | null 5% | null median | null 95% | pct |
|---|---|---|---|---|---|---|---|
| 2 | 4 | 0.1011 (19/188) | (9,7) | 0.000 | 0.127 | 0.313 | 0.38 |
| 2 | 8 | 0.1700 | (14,11) | 0.109 | 0.291 | 0.432 | 0.15 |
| 2 | 16 | 0.5596 | (13,8) | 0.259 | 0.421 | 0.531 | 0.98 |
| 2 | 32 | 0.5596 | (13,8) | 0.406 | 0.521 | 0.600 | 0.76 |
| 2 | 64 | 0.6037 | (13,7) | 0.507 | 0.593 | 0.648 | 0.61 |
| 2 | 128 | 0.6429 | (26,19) | 0.585 | 0.642 | 0.680 | 0.52 |
| 3 | 4, 8 | 0.2839 (67/236) | (9,6) | 0.224 | 0.454 | 0.632 | 0.10 |
| 3 | 16 | 0.6459 | (16,12) | 0.411 | 0.591 | 0.707 | 0.75 |
| 3 | 32 | 0.7356 | (13,7) | 0.567 | 0.682 | 0.759 | 0.86 |
| 3 | 64 | 0.7356 | (13,7) | 0.666 | 0.748 | 0.797 | 0.39 |
| 3 | 128 | 0.7877 | (26,19) | 0.734 | 0.788 | 0.822 | 0.50 |
| 4 | 4, 8, 16 | 0.6850 | (23,19) | 0.516 | 0.712 | 0.817 | 0.39 |
| 4 | 32 | 0.8332 | (14,9) | 0.669 | 0.784 | 0.852 | 0.85 |
| 4 | 64 | 0.8455 | (26,19) | 0.761 | 0.836 | 0.879 | 0.61 |
| 4 | 128 | 0.8455 | (26,19) | 0.826 | 0.871 | 0.899 | 0.17 |

l = 1 (B >= 4) and the coarse-count variant (`b/2^l >= B`) are in the log.

**Preregistered kill condition: fired at two cells, both on the high side.**
The seed's minimum lies above the null's 95th percentile at (l = 2, B = 16)
(0.5596 against 0.531, percentile 0.9845) and at (l = 1, B = 16) (0.2719
against 0.2693, percentile 0.955). By the criterion in `PREREGISTRATION.md`, H2
is rejected at those two cells. Both minima come from the b = 16 level, so the
two are dependent. The coarse cells (l = 1, B = 8) and (l = 2, B = 4) cover the
same pairs and add nothing. Every other fine and coarse cell is inside
[0.05, 0.95]. Calibration on the four full-bit fair sequences, which are null
draws by construction: they fall outside [0.05, 0.95] in 4 of their 96 fine
cells (seed0 l1_B4 0.954, l1_B16 0.049, l1_B128 0.0075; seed1 l1_B16 0.019).
The Rule 30 seed falls outside in 2 of 24 fine cells from one shared feature.
That rate is within what null draws show, which is the basis for calling the
seed consistent with noise.

High side means the seed lost more than noise at b = 16, the "Rule-30-specific
floor" branch of the preregistration. The pointwise calibration below drifts the
other way (seed losses slightly smaller than the null's). Neither is large enough
on k <= 28 to support a claim.

**Where the dips stop (computed).** Per-shell restricted minimum at l = 2:
values below 0.3 occur at B = 4 for k = 7, 9, 14, 23, 27 (0.273, 0.101, 0.170,
0.257, 0.258) and at B = 8 for k = 9, 14, 27 (0.246, 0.170, 0.258). At B >= 16
every per-shell minimum on k <= 28 is at least 0.5596. The dips at B = 4, 8 do
not thin out with k on this range: two of them sit at k = 23 and 27. The cutoff
at B = 16 is the null's upper tail (98th percentile, the kill-condition cell above). k <= 28
cannot separate a floor from slow decay, and no trend is reported.

**Per exact block count (computed).** Over every `(l, b)` with `b <= 2^14`
(50 cells), the seed's minimum over k has null percentile between 0.015 and
0.97. Two cells fall outside [0.05, 0.95], one at each end (l = 1,
b = 16384: 0.015; l = 2, b = 16: 0.967). With 50 cells about five are expected. 19/188 is a typical
minimum of about 27 draws at b = 4: the null median minimum there is 0.136.

**Pointwise calibration (computed, descriptive).** For pairs with `j >= 4` and
`b <= 2^14`, the rank of each seed `rho` among the 2000 null values at the same
(l, k, b) gives p-values with mean 0.483 / 0.472 / 0.464 / 0.456, fraction
under 0.05 of 0.053 / 0.068 / 0.061 / 0.051 and KS distance 0.048 / 0.056 /
0.090 / 0.097 for l = 1..4 (245, 221, 198, 176 pairs). The pairs within one
shell are nested and dependent, so no significance level is attached. The mean
p sits slightly below 0.5 at every l, meaning the seed's losses run a little
smaller than the null's. The effect is under 0.05 in p and is recorded,
not interpreted.

This agrees with `r30-p2-aligned-block-profile-random-walk-law`, which found the
aligned-block absolute-sum profile within 2.25% of the simple-random-walk law
through shell 28.

## 3. Controls (computed)

| control | range | restricted min, every l = 1..4, B = 4..128 |
|---|---|---|
| Rule 90 singleton | k <= 18 | 0 |
| Rule 150 singleton | k <= 18 | 0 |
| Rule 210 singleton | k <= 18 | 0 |
| periodic `(110)^omega` | k <= 24 | below 5e-10 (not exactly 0; e.g. 2.6e-13 at (24,22), l = 1) |
| balanced runs `H = 2^floor(3k/4)` (zero mean, P2 true) | k <= 24 | 0 (136 degenerate pairs) |
| biased Bernoulli p = 0.6 | k <= 24 | 4e-6 to 1.7e-4 |
| fair Bernoulli, 4 full-bit seeds | k <= 24 | inside the null; percentiles 0.0075 to 0.95 |

The CA rule step formulas are checked against a truth-table simulation for 80
steps, and Rule 30's against `center_column.py` for 8192 steps. Every control
where P2 fails or where cancellation is structured drives the restricted
loss to 0. The fair full-bit seeds, which do not use the binomial shortcut, land
inside the null distribution, which checks the shortcut.

**The restricted loss separates the seed from drift and from structured
cancellation. It does not separate the seed from fair coins.** Every restricted
minimum the seed attains on k <= 28 is one that random sequences also attain at
comparable rates.

## 4. Fair coins violate every fixed block-count floor (proved, i.i.d. model only)

**Proposition A.** Let `z` be i.i.d. uniform signs. Fix `l >= 1`, a block count
`b = 2^m >= 2^l`, `eta > 0` and `C >= 0`. With probability 1, P2-C fails at the
pair `(k, k - m)` for infinitely many k.

*Proof.* Put `j = k - m`. Let `u_k` be the vector of the b fine block sums of
shell k divided by `2^(j/2)`. Failure at `(k, j)` is the event
`F_k = {||P u_k||^2 > (1-eta) ||u_k||^2 + C b}`. Shells are disjoint, so the
`F_k` are independent. As `k -> infinity` with b fixed, each coordinate is a
normalized sum of `2^j` fair signs. By the multivariate CLT, `u_k` converges in law
to `G ~ N(0, I_b)`. The set `U = {x : ||Px||^2 > (1-eta)||x||^2 + C b}` is open.
It is also nonempty: any `x` in the range of P with `||x||^2 > C b / eta` lies
in it. So `P(G in U) > 0`, and by the portmanteau theorem
`liminf P(F_k) >= P(G in U) > 0`. Then `sum_k P(F_k) = infinity`, and by the
second Borel-Cantelli lemma `F_k` occurs infinitely often almost surely. ∎

So for fair coins the restricted minimum over `b >= B` tends to 0 for every
fixed B, and no `C` rescues it. The dips never stop for a fixed floor. They only
become rarer as B grows. Under the Gaussian approximation the loss at b blocks
is `Beta(b(1-2^-l)/2, b 2^-l/2)`, which has mass of order `eta^(b(1-2^-l)/2)`
below `eta`. This is an approximation and the exact Bernoulli runs above are
the reference.

**Proposition B.** Same model, `C = 0`, any `eta < 1 - 2^(-l)`. There is
`A = A(l, eta)` such that, almost surely, P2-C fails at only finitely many pairs
with `b >= A log k`. Hence it holds on that domain for all pairs with some finite
random `C`, and the stated domain `j + l <= k/2` (`b >= 2^(k/2 + l)`) is
eventually inside it.

*Proof.* `X_i = (fine block sum)^2 / 2^j` are i.i.d. with mean 1. They are
sub-exponential with a ψ1-norm bounded by an absolute constant, because a sum
of fair signs scaled by `2^(-j/2)` is 1-sub-Gaussian by Hoeffding. The same
holds for the `b/2^l` coarse terms `Y_i`. Bernstein's inequality gives
`P(|mean X - 1| > delta) <= 2 exp(-c b min(delta, delta^2))`, and the same
bound with `b/2^l` for Y. Since `E_j = 2^j b mean X` and `E_(j+l) = 2^j b mean Y`, off both events
`rho = 1 - 2^(-l) (mean Y)/(mean X) >= 1 - 2^(-l)(1+delta)/(1-delta) >= eta` for
`delta` small in terms of `l` and `eta`. So the failure probability of a pair is
at most `4 exp(-c' b)` with `c' = c' (l, eta) > 0`. Summing over dyadic
`b >= A log k` bounds shell k by `const * k^(-c' A)`, which is summable for
`A > 1/c'`. First Borel-Cantelli gives finitely many failures, and `C` is the
largest `||Pu||^2/b` among them. ∎

**Consequence for the node.** A restriction "block count >= B" with B fixed
(4, 8, 16, 32 or any other) cannot serve as a uniform P2-C target. A typical
random sequence violates it, so a proof of it for Rule 30 would establish
non-random behaviour that the data on k <= 28 does not show. A useful domain
needs a floor that grows with k, at least like `A log k`. The node's own domain
`j + l <= k/2` already has this with a wide margin. The extended-domain dips
(19/188 and the like) are therefore not evidence against P2-C as stated. They
are the expected small-b fluctuations of a random-like sequence.

## 5. What remains (open)

The Rule 30 statement is unchanged: P2-C on `j + l <= k/2`, or on any domain
`b >= f(k)` with `f(k)/log k -> infinity`, for the singleton seed. On such a
domain P2-C at `C = 0` follows from the two-scale energy concentration
`|E_(k,j)/2^k - 1| <= delta` at both `j` and `j + l`. That is a deterministic
"variance law" for the centre column at mesoscopic scales, strictly stronger
than P2, and no structural property of Rule 30 in the catalog supplies it. A
positive loss floor alone is not the missing certificate either
(`r30-qw-seed-loss-census-t65536`, scope note). No proof attempt at fixed
`(l, B)` was made, because Proposition A shows that statement is false for
generic sequences and the seed tracks them.

## Claim labels

- Reproduction of 5/8, 19/188, 67/236, 23435591/34213680, 17/84: computed, exact.
- E arrays for k <= 28 agree with the stored arrays; second simulation agrees for
  k <= 24: computed, exact.
- Seed restricted minima inside the fair-coin 5%-95% null envelope for every
  (l, B) and both count conventions except the two dependent b = 16 cells
  (l = 1, 2; B = 16), which lie above it; the out-of-envelope rate matches that
  of fair full-bit sequences; k <= 28: computed.
- Controls drive the restricted loss to 0: computed, finite ranges stated.
- Proposition A and Proposition B: proved, for i.i.d. fair signs only.
- No Rule 30 lemma is claimed.
