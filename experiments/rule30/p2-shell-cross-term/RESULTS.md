# The shell cross term is P2 restated at every level, and a finite row saturates it

Date 2026-10-12. Node: P2 `shell_max` (`M_k = o(N)`, `N = 2^k`). Pre-registration
`PREREGISTRATION.md`, written before any script here existed. Scripts
`cross_levels.c`, `check_telescope.py`, `analyze.py`, `posthoc_null.py`,
`confirm_twists.py`, `saturating_rows.py`; artifacts `cross-term.json`,
`posthoc-null.json`, `posthoc-joint.json`, `confirm-twists.json`,
`saturating-rows.json`, `levels/`; logs `check-telescope.log`, `analyze.log`,
`posthoc-null.log`, `confirm-twists.log`, `saturating-rows.log`.

Status: **P2 and `shell_max` remain open.** Nothing here bounds `M_k`. What
changes is the description of the atlas next action: "estimate the cross term"
has no slack below P2 itself, and no argument that ignores the lone seed's left
half between distances `2^K` and `2^(K+1)` can supply it.

## 0. Definitions (from the sources)

Signed column `x_t = 2 c_t - 1`. For a signed word `w` of length `n` with
`S_w(u) = x_1 + ... + x_u`: `D = S_w(n)`, `A = sum_(u=1..n) S_w(u)`,
`I = sum_(u=1..n) S_w(u)^2`. For a concatenation `uv`,
`I(uv) - I_u - I_v = n_v D_u^2 + 2 D_u A_v` (record `fd93d20dcb359bfa`;
section 2.1 and section 6.1 of
`docs/rule30/RESULTS-p2/RESULTS-p2-p3-cross-review-2026-09-03.md`; record
`r30-p2-route1-reduces-to-adjacent-block-cross-term`). The convention
`A = sum over u = 1..n` is the one of `shell-maximum-o-n/seam_profile.py`.

Shell `K` is `x_t`, `t in [2^K, 2^(K+1))`. At child length `2^j`
(`j = 0..K-1`) it has `2^(K-j-1)` aligned sibling pairs `(u, v)`, and

```text
P(K, j) = 2^j sum D_u^2,   Y(K, j) = 2 sum D_u A_v,   Lambda(K, j) = P + Y.
```

## 1. The level telescope (proved; validation of the reduction)

**Identity.** For every signed word of length `N = 2^K`,
`I = N + sum_(j=0..K-1) Lambda(K, j)`.

Proof: apply the concatenation law at every internal node of the aligned binary
tree; each leaf is one symbol with `I = 1`. QED.

Checks (`check-telescope.log`), all passing:
1. exhaustively on all 65,812 words of length 2, 4, 8, 16, with `D` and `A`
   computed by direct summation, not by the law;
2. `cross_levels.c` (streaming dyadic stack, 128-bit accumulators) against a
   numpy direct-summation recomputation at all 165 pairs `(K, j)`, `K = 10..20`,
   on the centre column;
3. on the centre column for `K = 10..28`, the telescope sum, the direct in-shell
   energy of `cross_levels.c`, and `I_k` recorded in
   `shell-maximum-o-n/shell-screen.json` (direct squaring there) are equal;
4. the top coupling `Y(K, K-1)` equals `Y` of `shell-maximum-o-n/seam-profile.json`
   for `K = 10..28`;
5. all-ones gives `I = N(N+1)(2N+1)/6` and Thue-Morse `I = N/2` exactly.

Source: `experiments/attack-series/frontier_attack/a20_deep_simulation/ref/wdr_billion.bin`,
offset 239, 29-bit A051023 witness checked. It holds 10^9 bits, below `2^30`;
`find . -name '*.bin' -size +100M` from the repo root shows no longer centre
column, so shell 29 is incomplete and nothing past `K = 28` is measured, as the
atlas requires absent a law to reject.

## 2. What bound on the cross term closes `shell_max` (proved, arbitrary words)

**Tail lemma.** For every signed word of length `N = 2^K` and `1 <= c <= K`,

```text
I = N + sum_(j=K-c..K-1) Lambda(K, j) + E_c,    -N <= E_c <= N^3 / 4^c.
```

Proof. By the telescope inside each of the `2^c` aligned blocks `B` of length
`n = N/2^c`, `sum_(j<K-c) Lambda(K, j) = sum_B (I_B - n)`. Each `I_B` lies in
`[0, sum_(u<=n) u^2]`, and `n(n+1)(2n+1)/6 <= n^3` for `n >= 1`, so
`-N <= E_c <= 2^c n^3 = N^3/4^c`. QED.

**Equivalence.** For the lone-seed column the following are equivalent:
(a) P2; (b) for every fixed `d >= 1`, `Lambda(K, K-d) = o(N^3)`;
(c) for every fixed `d`, `max |D_B| = o(N)` over the `2^d` aligned blocks of
shell `K` of length `N/2^d`.

Proof. (a) => (c): a block sum is a difference of two global prefix sums at
times below `2N`, each `o(N)` under P2. (c) => (b): at level `K-d` there are
`2^(d-1)` pairs with `n = N/2^d`, and `|n D_u^2 + 2 D_u A_v| <= |D_u| (n^2 + n(n+1)) <= 3 n^2 |D_u|`.
(b) => (a): given `eps`, take `c` with `4^-c < eps`; the tail lemma gives
`limsup I_K/N^3 <= eps`, so `I_K = o(N^3)`, which is P2 by the integrated-energy
lemma (`509466321cbcac2b`) and the dyadic-shell lemma (`15f8e38dbf62486b`). QED.

The equivalence (a) <=> (c) is not new. It is the flexible-energy and
block-energy form of P2, kernel-checked in `r30-lean-p2-bridge-equivalences`
(see also `d75b85cf5d71f356`, `861b69c6da1d2689`). Here `P(K, j)` is half the
level-`j` block energy weighted by `2^j`. The additions are the cross-term form
(b), the explicit tail lemma, and the finite-level insufficiency below.

So the cross term carries the whole of P2 and has no slack below it: a
level-`(K-d)` cross term can be small through cancellation
(`n D_u = -2 A_v`), but (b) for all `d` forces (c), block-level P2. A
quantitative form: `sum_j |Lambda(K, j)| <= C N^(3-delta)` gives
`M_K <= 2 (C N^(3-delta) + N)^(1/3)` by `I >= M^3/8` (`48ae4c4daa811709`).

**No finite set of top levels suffices.** For every `c >= 1` there is a sign
sequence whose top `c` levels total `O(N^2)` at every shell while P2 fails.
Put `w_K = (+^m -^m)^(2^(c-1))`, `m = N/2^c`, in every shell `K >= c`. Children
of length `>= 2m` have `D = 0`, so `Lambda(K, j) = 0` for `j >= K-c+1`; at
`j = K-c` each pair gives `m^3 - 2m * m(m+1)/2 = -m^2`. Every shell sums to
zero, so `S(2^K + m) = S(2^c) + m` and `S(t)/t` does not tend to 0. This is the
`shell_balanced_sawtooth` control of `RESULTS-shell-maximum-o-n.md` at
scale `2^-c`, and the run construction of `b325d4f521a407d7` with the block
length fixed at a constant fraction of `N`. QED. A route-1 proof therefore needs the estimate at every fixed
depth `d`, not at the half seam alone.

## 3. A finite row saturates the cross term (proved, construction plus simulation)

**Proposition.** For every `K >= 1` and every word `w in {0,1}^(2^K)` there is a
finite Rule 30 row that equals the lone seed on cells `[-(2^K - 1), infinity)`,
has the lone seed's centre column for `t < 2^K`, and has centre word `w` on
shell `K`.

Proof. This is the inverse-trace reconstruction (`4df598efc9aa5d84`, from
left-permutivity `f0cff3e99eb35dc9`). Fix the lone seed's right half and
prescribe the centre column up to `T - 1 = 2^(K+1) - 1`. Cell `-m` is the only
new input reaching the centre at time `m` and toggles it, so cells `-1, -2, ...`
are fixed in order. For `m < 2^K` the prescribed values agree with the lone
seed's, so by uniqueness these cells are the lone seed's zeros. Cells left of
`-(T-1)` are set to 0, which makes the row finite. QED.

With `w` all ones, `Lambda(K, K-1) = N^3/4 + N^2/4` and `I_K = N(N+1)(2N+1)/6`,
which is the all-ones maximum. `saturating_rows.py` builds the row from the
right half-plane and left inversion. A separate forward simulation of the
finite row reproduces the prescribed column for `K = 3..11`, the row agrees
with the lone seed on `[-(2^K - 1), infinity)`, and the leftmost one sits at
`-14, -29, ..., -4095`. At `K = 11`, `Lambda(K, K-1)/N^3` is 0.2501 for the
constructed row against `4.6e-6` for the lone seed. The same construction runs
unchanged for Rule 90, which is also left-permutive, and gives the same
numbers. So the proposition uses no Rule 30 specifics. The first version of
the agreement check used `[-2^K, infinity)`, and it failed at `K = 5` because
cell `-2^K` first reaches the centre at time `2^K`, inside the shell. The
corrected range `[-(2^K - 1), infinity)` is the one the proof gives.

Consequence. The shell-`K` centre word depends only on row-0 cells in
`(-2^(K+1), 2^(K+1))`, and the family above differs from the lone seed only
at cells `-(2^(K+1) - 1) .. -2^K`. A bound on the shell-`K` cross term below
saturation must therefore use the lone seed's zeros at left distances in
`[2^K, 2^(K+1))`. No argument built from the local rule, permutivity, the right
half and the centre history before `2^K` can provide one. This is the
finite-row family that saturates the bound. It names the left-edge band, the
region where route 3's boundary term lives, as the only possible source of the
estimate.

## 4. Structural facts examined (labels as stated)

- **Linear part (proved).** Rule 30 = Rule 150 XOR `(q AND r)`. The Rule 150
  lone-seed centre column is identically 1: mod 2,
  `(1+z+z^-1)^t = prod over set bits i of t of (1 + z^(2^i) + z^(-2^i))`, and a
  signed sum of distinct powers of two is zero only when every sign is zero.
  Simulated for 8192 steps with 0 exceptions. The linear part alone therefore
  saturates the cross term (`Lambda(K, K-1)/N^3 -> 1/4`), and Rule 90 does the
  same (`c_t = 0` for `t >= 1`). All the cancellation the estimate needs comes
  from the nonlinear AND/OR defect. Related Rule 150 dyadic identities:
  `cf862dc7f6175a1c`.
- **Thue-Morse split (proved, no bound).** Under `c_t = theta(t) XOR R_t`
  (`0081391386ad06b3`), `x_t = -tau_t b_t` with `tau = (-1)^theta`,
  `b = (-1)^R`. On an aligned block of length `2^j >= 2`, `tau` is plus or minus
  the Thue-Morse word, so `D(tau) = 0` there. Thue-Morse alone therefore has
  `P = Y = 0` for `j >= 1` and `I = N/2` exactly (checked `K = 10..28`). The
  split turns every block sum of `x` into a Thue-Morse-twisted block sum of `b`,
  but `b -> tau b` is a bijection of signed words. No bound on the cross term
  follows unless one is proved for `R_t`, and none is. The analogous
  nonnegative-coupling premise in the four-adic recurrence is refuted
  (`r30-tfm-radial-coupling-and-monotonicity-refuted`).
- **Left permutivity (proved, negative).** It is what makes section 3 work. It
  shows the column can be anything, so it cannot by itself bound the column.
- **Strongest proved run bound (proved, no bound).** Theorem A
  (`r30-pss-theorem-a-counting-rate`) bounds a 1-run starting at `T` by
  `2 ceil((T+1)/2) + 2`, at least `T + 2`. That allows a run covering a whole
  shell, so it does not exclude `Lambda(K, K-1)` at saturation. Among the
  records checked, no proved fact about the lone seed puts the top cross term
  below saturation.

## 5. Measurements, `K = 10..28` (computed)

Index set: every `(K, j)` with at least 4096 pairs, 136 pairs. `z(K, j)` is
`Y(K, j)` divided by its exact iid standard deviation, and
`p(K, j) = P(K, j)/2^(K+j-1)`. The pre-registered bands are the 1st to 99th
percentile over 20 seeded iid sequences of `2^29` bits.

| sequence | `Q = mean z^2` | `zbar` | `max |z|` | `max |p-1|` | outside band |
|---|---:|---:|---:|---:|---|
| iid band | 0.816 .. 1.238 | -0.095 .. 0.224 | 2.446 .. 4.098 | 0.035 .. 0.063 | |
| centre column | 0.783 | +0.083 | 2.218 | 0.054 | Q, max|z| (low) |
| residual `b` | 0.786 | -0.019 | 2.702 | 0.059 | Q (low) |
| biased iid | 1.8e6 | +502 | 9276 | 168 | all |
| all-ones (= Rule 90, Rule 150) | 6.5e10 | +9.1e4 | 1.8e6 | 3.3e4 | all |
| Thue-Morse | 2.0e6 | -290 | 1.2e4 | 1 | all |

Every pre-registered control fails, as required. That includes Thue-Morse,
which satisfies P2 and fails all four screens, so passing the screens is not
necessary for P2.

The centre column falls **below** the band on `Q` and on `max |z|`. Under the
registered rule that is a finding, and it is not reported as one here. This is
a deviation from the pre-registration, made for the following reason. With 20
seeds, the 1st to 99th percentile band is in effect the sample minimum and
maximum, so each statistic has a two-sided false-alarm rate of about 2/21, and
the four statistics together have about one in three. The registered rule was
too loose to carry the label. The deviation is under-dispersion of the
coupling, not a sign: `zbar = +0.083` is inside the band, so there is no
anti-persistence lever.

Post-hoc calibration (`posthoc-null.json`, `posthoc-joint.json`; not
pre-registered) used 200 further iid seeds, plus the same seeds multiplied by
Thue-Morse to give a paired null for the residual reading. The centre's `Q` sits
at a lower-tail fraction of 0.035 and its `max |z|` at 0.010. The null `Q` has
mean 1.000 and sd 0.119, which corresponds to about 140 effective independent
`z`. The residual `b = x tau` has `Q = 0.786`. Its paired null shares a law with
the plain one, and over the pooled 400 null values both observed `Q` lie at
about 0.0175. Under the null, `Q(x)` and `Q(x tau)` correlate at only 0.03, so
the two low readings are nearly independent, with a joint tail of order `3e-4`.
That made under-dispersion a candidate law, so a confirmatory test was
pre-registered as an addendum (`PREREGISTRATION.md` section 5) before it ran:
three further twists of the same column, alternating, Rudin-Shapiro and period
three (`confirm_twists.py`, `confirm-twists.json`). The twisted `Q` values are
0.944, 0.947 and 1.084, at null fractions 0.33, 0.33 and 0.74. None reaches the
null's 10th percentile and only one exceeds the median, so the registered
verdict is **inconclusive**. The under-dispersion does not carry over to the
other twists. It stays a computed observation confined to the untwisted and
Thue-Morse-twisted readings, and it is not a law.

The diagonal screen `Pd` is inside the band (`max |p-1| = 0.054`), so the
shells carry no block-level bias through `K = 28`. This agrees with S1 of
`RESULTS-aligned-block-seam.md`.

Top-level shares `f_c(K)` (the fraction of `I_K - N` carried by the top `c`
levels, `c = 1..5`) and `rho(K)` (total coupling over total diagonal) are
recorded per `K` in `cross-term.json` and `analyze.log`. Neither has a
consistent location. Over `K = 10..28` the rank of the Rule 30 `f_1` among the
20 iid seeds runs from 2 to 19, and `rho` changes sign 10 times. At `K = 28`
the top two levels carry negative energy (`f_2 = -1.20`; rank 0 of 20 iid seeds
for `f_2`, `f_3`), together with the smallest `I/N^3` in the range
(`1.75e-10`). This is one shell and is not a law.

## 6. What changes

- **Proved:** the level telescope; the tail lemma; the equivalence of P2 with
  `Lambda(K, K-d) = o(N^3)` for every fixed `d`, and with block-level P2; the
  insufficiency of any fixed number of top levels (sawtooth family); the
  saturating finite-row proposition, for Rule 30 and Rule 90 alike; Rule 150's
  constant centre column.
- **Computed (`K = 10..28` only):** the level profile of `P` and `Y`. The
  pre-registered band fired low on `Q` and `max |z|`. That rule was
  miscalibrated at 20 seeds (section 5). Post-hoc, the untwisted and
  Thue-Morse-twisted readings both sit near the 2 percent lower tail. The
  pre-registered three-twist confirmation is inconclusive and does not carry
  the effect. No coupling sign is found.
- **Open, unchanged:** P2 and `shell_max`.
- **Ladder text.** The `shell_max` next action can be restated precisely. The
  cross-term estimate is needed at every fixed depth, and is then equivalent
  to block-level P2 (section 2). Any estimate has to read the lone seed's left
  zeros in the band `[2^K, 2^(K+1))` (section 3), which makes it the route-3
  left-edge boundary term and not a separate seam computation. Extending
  `K` past 28 has no confirmed law to reject: the only candidate,
  under-dispersion of the coupling, failed to carry over to further twists.

## 7. Reproduction

From this directory:

```sh
cc -O2 -o cross_levels cross_levels.c
W=../../attack-series/frontier_attack/a20_deep_simulation/ref/wdr_billion.bin
mkdir -p levels levels/posthoc levels/posthoc_tm
./cross_levels wdr 29 $W > levels/centre.txt
./cross_levels resid 29 $W > levels/resid.txt
./cross_levels ones 29 > levels/ones.txt; ./cross_levels tm 29 > levels/tm.txt
./cross_levels biased 29 20261012 > levels/biased.txt
for s in $(seq 1 20); do ./cross_levels iid 29 $((20261012+s)) > levels/iid_$s.txt; done
for s in $(seq 1001 1200); do ./cross_levels iid 29 $((20261012+s)) > levels/posthoc/iid_$s.txt; done
for s in $(seq 1001 1200); do ./cross_levels iidtm 29 $((20261012+s)) > levels/posthoc_tm/iid_$s.txt; done
for tw in alt rs p3; do ./cross_levels twist 29 $W $tw > levels/twist_$tw.txt; done
```

then, from the `13-rule30` root, `uv run python experiments/rule30/p2-shell-cross-term/X.py`
for `X` = `check_telescope`, `analyze`, `posthoc_null`, `confirm_twists`,
`saturating_rows`. The compiled binary is not kept. Each
`cross_levels` run takes about 2.5 s on one core.
