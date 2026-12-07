# Scope: general-period right-trace exclusions and source-boundary dynamics

Date 2026-09-29. Pre-registration for attacks 1 and 2 of section 2 of
`docs/rule30/REFERENCE/ATTACK-REFORMULATION.md`. Written before any computation in this
directory ran. Nothing here changes the status of P1, P2 or P3.

## Prior art (catalog search, all problems)

- `c227f1a19f95bfdf`, `42631811e7474f41`, `r30-io3-rule90-five-zero-control`: the alternating
  centre only; `11` and `00000` excluded from the zero-phase samples of column 1, Rule 90 control
  fails the five-zero exclusion.
- `ac7b1c4410540ce9` (`docs/rule30/RESULTS-r1/RESULTS-r1-general-period.md`): the sample language
  under the *relaxation* `col_2` free (`experiments/rule30/alt-trace-frontier/sample_filter.py`)
  is regular for every period and finite-type only at `p = 2`; for word `001` its minimal
  forbidden words grow without bound. The relaxation uses only the OR saturation on column 1
  (`s(t,1) = 1 => s(t+1,1) = 1 XOR c_t`), so it is the latch-only part of the exclusion; the
  exact light cone was never enumerated for `p >= 3`.
- `a09844403c7a21f5`: longest forced run of zero samples for `0^(p-1)1`, `p = 2..10`, exact cone.
- `r30-descent-wave-mersenne-source`: `F_30 = F_90 XOR s`, `s_i = x_i (1 - x_(i+1))`.
- `r30-gap-pin-biconditional-eventually-periodic`: column `-1` is eventually periodic iff the
  zero-set samples of column 1 are.
- No catalog record measures `11`-block lifetimes (`rg -i 'lifetime'` hits are cap18 frontier
  lifetimes and torus lifetimes, not block lifetimes on the singleton orbit; no hit for
  `11-block`, `11 block`, `block lifetime`).

## Questions

**Q1 (right-trace exclusions).** For each rule `R` in {30, 210, 90}, each period `p = 2..8`, each
nonconstant word `w` of length `p` up to rotation (the constant words `0^p` and `1^p` are added as
controls), and each phase `j`, let `S_R(w, j, N)` be the set of binary words `u_0 ... u_(N-1)`
with `u_t = x(t, 1)` for some spacetime diagram of `R` whose centre satisfies `x(t, 0) = w_((j + t) mod p)`
for `t >= 0`, `N = 2p + 4`. Because any bi-infinite row has a predecessor (surjectivity) and the
left half-plane is free (left permutivity fixes `x(t,-1)` from the desired centre), the row at
time 0 restricted to positions `1..N` is arbitrary, so `S_R(w, j, N)` is exactly the set of
column-1 words produced by the `2^N` initial right rows of width `N` over `N` steps under the
prescribed drive: the computation is exact, not a sound over-approximation. Define

- the phase-free factor language `F_R(w, N) = union_j S_R(w, j, N)` and its prefix closure,
- `E_R(w)` = the minimal forbidden factors of `F_R(w, N)` of length at most `N` (a word is minimal
  forbidden if it is not in the language and every proper factor is), and
- the zero-set sample language: the same words restricted to the times with `c_t = 0`, exact to
  the sample length that `N` steps reach, extended with a second run at `N = 24` for Rules 30 and
  210 (documented per word).

**Q2 (source-boundary dynamics).** On the singleton orbit through `t = 2^16`, the density of
`10` boundaries (source support) and of `11` pairs as a function of distance from the centre;
the exact histogram of `11`-block lifetimes, where a `11`-block at time `t` is a maximal run of
at least two ones, a block at `t + 1` continues the block at `t` of largest spatial overlap
(ties to the left; no overlap is a birth), a block without a successor dies at `t`, and the
lifetime is the number of rows the block occupies; the same measurements on Rule 30 from a
uniform random row of width `2^17 + 1` with periodic boundary (the uniform measure is invariant
for a surjective CA, so this is the stationary reference).

**Q3 (reformulated R1 on driven half-planes).** With `c` periodic and `rho` the column-1 trace,
left permutivity gives `l_t = x(t,-1) = c_(t+1) XOR (c_t OR rho_t)` for Rule 30 and
`c_(t+1) XOR ((NOT c_t) AND rho_t)` for Rule 210, and the source `s_t(-1) = l_t (1 - c_t)`.
Prediction (analytical, to be checked exhaustively over all `rho` words of length 24 and every
period `<= 6` word): on the zero set of `c`, `s_t(-1) = c_(t+1) XOR rho_t` for both rules, so
the source column at `-1` is eventually periodic on `Z(c)` exactly when `rho` is, with the same
eventual period: the frequencies are identical, not higher or lower.

## Pre-registered criteria

- Regression (must hold or the code is wrong): Rule 30, `w = 01`: the zero-set sample exclusions
  are exactly `{11, 00000}` through the sample length reached; the full-trace exclusions contain
  the two-row identity. Every word forbidden under the relaxation (`sample_filter.minimal_forbidden`)
  is forbidden exactly (the relaxation is a superset language).
- Q1 success ("all-period filter"): `E_30(w)` nonempty for every nonconstant `w`, `p = 2..8`.
  Kill: some `w` with `E_30(w)` empty, to be reported as "no local obstruction at that period".
- Q1 Rule 210 control outcome: `E_210(w) != E_30(w)` for every `w`. For the zero word the task
  brief predicts `E_210(0^p)` empty because the Rule 210 singleton realises that centre; the
  one-step latch predicts instead that `11` is excluded for Rule 210 (`rho_t = 1 =>
  rho_(t+1) = c_t = 0`) while `10` is excluded for Rule 30 (`rho_(t+1) = 1`). Whichever holds is
  recorded; realisability of a centre does not empty its exclusion set. Rule 90: `E_90(w)` empty
  for every `w` (each step reads a fresh initial cell with coefficient one).
- Q1 admissibility split: each minimal Rule 30 exclusion is classified as *latch-only* (already
  excluded by the relaxation, hence (A)-type and shared with Rule 210 up to the complemented
  absorbed value) or *cone-only* (needs (B)/(C) through the light cone). The count of cone-only
  exclusions per word is the deliverable; zero cone-only exclusions for a word means (D) adds
  nothing over the latch at that word.
- Q2 success: a lifetime histogram with at least `10^5` blocks on the orbit and on the random
  reference, reported exactly; the tail is called exponential only if the ratio
  `P(L > k+1) / P(L > k)` is stable (spread under 0.05) over at least eight consecutive `k` in
  the tail with at least 100 blocks each. Otherwise "not resolved".
- Q3: the identity holds exhaustively (success) or a counterexample is printed (kill; would
  contradict left permutivity).

## Budget

Total under three hours; at most two processes; `N = 24` extension in the background with a log.
