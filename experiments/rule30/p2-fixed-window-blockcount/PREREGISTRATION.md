# Preregistration: fixed-window loss restricted by block count

Date: 2026-10-12. Node: P2 `fixed_window` (P2-C).

## Objects (reused, not redefined)

From `experiments/rule30/fixed-window-recurrence/verify_fixed_window.py`:
shell k is `c[2^k, 2^(k+1))`, `z = 1 - 2c`, `N = 2^k`; `E_(k,j)` is the sum of
squared aligned block sums at block length `2^j` (`ordered_levels`);
`V_(k,j) = E_(k,j) / (N 2^j)`. Relative loss at window `l`:
`rho_l(k,j) = 1 - V_(k,j+l)/V_(k,j) = (E_j - 2^(-l) E_(j+l)) / E_j`.
Pairs with `E_j = 0` are degenerate and reported separately.
Domain: `j + l <= k` (the extended domain of `r30-fwr-extended-domain-minima`),
restricted to fine-level block count `b = 2^(k-j) >= B`, `B in {4, 8, 16, 32}`.
The coarse-level count `2^(k-j-l) >= B` is reported as a secondary variant.
Note `j + l <= k` already forces `b >= 2^l`, so `B <= 2^l` is no restriction.

Data: centre column from `wdr_billion.bin` (10^9 bits, k <= 28), cross-checked
against `p2-cross-science-explore.json` E arrays and, for k <= 24, the
independent band cache `band30_T33554432.bin`.

## Hypotheses and what they change

H1 (null model). If Rule 30 block sums behave like independent fair coins, then
for b blocks of Gaussian-like sums `rho_l ~ Beta(b(1-2^-l)/2, b 2^-l/2)`, a law
with positive mass near 0 for every fixed b. Then for every fixed B the
restricted minimum over k tends to 0 as k grows (infinitely many independent
trials at b = B), and dips "stop" only on a domain where b grows at least like
a multiple of log k. This is a statement about the null, checked on fair
Bernoulli controls; it is not a Rule 30 claim.

H2 (seed). The seed's restricted minima for each (l, B) lie inside the
Bernoulli control envelope (5%-95% over 40 seeds) at k <= 28.

Ladder consequences:
- If H1 holds and H2 holds: a fixed-B restricted inequality with C = 0 is not a
  viable uniform target (random sequences violate it a.s.); the node's
  statement should keep a domain with block count growing in k (the stated
  `j + l <= k/2` gives b >= 2^(k/2)). No status change; scope note only.
- If the seed's restricted minima sit strictly above the Bernoulli envelope
  with a visible floor: evidence for a Rule-30-specific mechanism worth a proof
  attempt at that (l, B).
- If below the envelope: seed-specific cancellation at that scale, a lead
  against P2-C on the extended domain.

## Controls that must fail for any claimed lemma

- Rule 90 singleton (centre z = +1 after t = 0): rho = 0 at every pair.
- Rule 150 singleton (centre density -> 0): rho -> 0 at large j.
- Rule 210 singleton (centre eventually zero, `r30-rule210-width-growth-control`).
- Biased Bernoulli p = 0.6 and periodic `(110)^omega`: rho -> 0 at large j.
Any restricted-loss lower bound claimed for the seed must fail on all five.
Fair Bernoulli (40 seeds) is the noise reference, not a failing control.

## Kill conditions

- Reproduction: the existing code and an independent implementation must both
  return 5/8 at (6,0) (l=2, j+l<=k/2) and 19/188 at (9,7) (l=2, j+l<=k);
  17/84 (a spatial-row quarter-wave statistic, a different object) is
  reproduced from its own definition. Any mismatch stops the run.
- H2 is rejected at an (l, B) if the seed minimum falls outside the envelope.
