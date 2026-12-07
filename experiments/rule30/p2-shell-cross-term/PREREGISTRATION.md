# Pre-registration: the adjacent-block cross term of the Rule 30 shells, level by level

Date 2026-10-12. Written before any script in this directory existed and before
any number below was computed. Node: P2 `shell_max` (`M_k = o(N)`, `N = 2^k`).
Atlas next action: estimate the cross term `n_v D_u^2 + 2 D_u A_v`
(record `r30-p2-route1-reduces-to-adjacent-block-cross-term`).

## 1. Definitions (taken from the sources, not re-invented)

Signed centre column `x_t = 2 c_t - 1` (the convention of
`experiments/rule30/shell-maximum-o-n/seam_profile.py`). For a signed word `w`
of length `n`, with `S_w(u) = x_1 + ... + x_u`:
`D(w) = S_w(n)`, `A(w) = sum_(u=1..n) S_w(u)`, `I(w) = sum_(u=1..n) S_w(u)^2`
(section 2.1 of `docs/rule30/RESULTS-p2/RESULTS-p2-p3-cross-review-2026-09-03.md`,
record `fd93d20dcb359bfa`). For a concatenation `uv`,
`I(uv) - I_u - I_v = n_v D_u^2 + 2 D_u A_v`.

Shell `K` is the word `x_t`, `t in [2^K, 2^(K+1))`, an aligned dyadic block.
At child length `2^j` (`j = 0..K-1`) it splits into `2^(K-j-1)` sibling pairs
`(u, v)`. Per level:

```text
P(K, j) = 2^j  * sum over pairs D_u^2        (diagonal part, >= 0)
Y(K, j) = 2    * sum over pairs D_u A_v      (coupling part)
Lambda(K, j) = P(K, j) + Y(K, j)
```

Telescope to be verified (task 1): `I_K = 2^K + sum_(j=0..K-1) Lambda(K, j)`.

## 2. Hypotheses and what each result changes

- **T (telescope).** The identity above. Checked exhaustively on all words of
  length 16, on random words, and on the centre column against the `I_k`
  recorded in `shell-maximum-o-n/shell-screen.json` (computed there by direct
  squaring, an independent implementation). This is validation of the
  reduction, not a finding.
- **Analytic targets (task 3), stated before computing.** (a) which levels
  carry the energy that matters for `I_K = o(N^3)`, with an explicit tail bound;
  (b) whether a bound on finitely many top levels can suffice; (c) whether a
  finite Rule 30 row agreeing with the lone seed on everything a local argument
  sees can saturate the cross term (via inverse-trace reconstruction, record
  `4df598efc9aa5d84`). These are proved or not; no data enters them.
- **Z (coupling null screen).** Under iid fair `+-1`, `E Y = 0` and
  `Var(2 D_u A_v) = 4 n * n(n+1)(2n+1)/6` with `n = 2^j`, pairs independent, so
  `z(K, j) = Y(K, j) / sqrt(2^(K-j-1) * 4 n * n(n+1)(2n+1)/6)`.
  Index set: `K = 10..28`, every `j` with at least 4096 pairs (`K - j - 1 >= 12`).
  Statistics: `Q = mean z^2`, `zbar = mean z`, `max |z|`.
  Band: the central 98 percent (1st to 99th percentile) of each statistic over
  20 seeded iid sequences of the same length (`2^29` bits, same index set).
  - Rule 30 outside the band on any statistic: **finding** (block-level
    coupling departs from the iid null). A significantly negative `zbar` would be
    the anti-persistence a route-1 bound could exploit and would be named as the
    lever; a positive one would be the shape a bound must defeat.
  - Inside the band: **validation only** (pseudorandomness of the centre column
    is long known empirically). It says nothing about `M_k`.
- **Pd (diagonal null screen).** `p(K, j) = P(K, j) / 2^(K+j-1)` (iid mean 1),
  same index set, statistic `max |p - 1|`, same 20-seed band. A second-moment
  analogue of S1 in `RESULTS-aligned-block-seam.md`; a bias screen.
- **Reported without a screen.** The top-level share
  `f_c(K) = sum_(j >= K-c) Lambda(K, j) / (I_K - 2^K)` for `c = 1..5`, with the
  Rule 30 value's rank among the 20 iid seeds; and `rho(K) = sum_j Y / sum_j P`.
  Neither concentrates under iid at the top levels, so a band would fire on the
  null.

No statement about `K > 28`: the only long column in the tree is
`experiments/attack-series/frontier_attack/a20_deep_simulation/ref/wdr_billion.bin`
(10^9 bits, below `2^30`; `find . -name '*.bin' -size +100M` from the repo root
lists no longer centre column), and the atlas forbids extension without a law
to reject. Shell 29 is partial and is not used.

## 3. Controls (must fail where stated, or the pipeline is broken)

| control | P2 | expected on Z / Pd |
|---|---|---|
| iid fair, 20 seeds | true a.s. | defines the band |
| iid `P(+1) = 1/2 + 1/K` per shell | true | Pd fails (bias), Z fails (positive coupling) |
| all-ones | false | both fail; `Lambda` saturates |
| Rule 90 singleton centre (`c_t = 0`, `t >= 1`) | false | = all-ones up to sign; `X` is even in a global sign flip, so identical numbers |
| Rule 150 singleton centre | to be measured | if constant, same as all-ones |
| Thue-Morse `tau_t = (-1)^theta(t)` | true | `D = 0` on every aligned block of length `>= 2`, so `P = Y = 0` for `j >= 1`; Pd fails low; Z degenerate (`z = 0`). P2-true and failing: the screens are not necessary for P2 |
| residual `b_t = x_t tau_t` (record `0081391386ad06b3`, sign form) | unknown | reported, no prediction |

The Rule 90/150 and Thue-Morse rows fix what the screens can and cannot say: a
Rule 30 pass is a pseudorandomness statement, not P2 evidence.

## 4. Kill conditions on the analytic claims

- The telescope is killed by one word with `I != 2^K + sum Lambda`.
- The saturating family is killed if the reconstructed finite row, simulated
  forward by an independent simulator, fails to reproduce the prescribed centre
  word, or differs from the lone seed inside the cells it is claimed to share.

## 5. Addendum (2026-10-12, written after screen Z ran, before the test below)

Screen Z fired low on the centre column (`Q = 0.783`, `max |z| = 2.218`), and a
post-hoc paired null (200 iid seeds and the same seeds times Thue-Morse,
correlation of the two `Q` values 0.03) puts the centre column and its
Thue-Morse twist jointly in a tail of about `3e-4` under independence. Both
readings are post-hoc. A confirmatory test on new statistics of the same data:

- Twists `rho_t`: alternating `(-1)^t`; Rudin-Shapiro `(-1)^(number of 11 in binary t)`;
  period three `(+1, +1, -1)` by `t mod 3`. For each, `Q` of `x_t rho_t` over
  the same 136-pair index set. Under the iid null `x rho` is iid, so the null is
  the pooled 400 post-hoc `Q` values (mean 1.008).
- **Confirmed** (a candidate law to reject past `K = 28`): all three twisted `Q`
  are at or below the pooled null's 10th percentile.
- **Killed** (under-dispersion not robust to twisting, treated as chance or
  specific to the two readings): two or more of the three are above the pooled
  null's median.
- Anything else: inconclusive, reported as such.
