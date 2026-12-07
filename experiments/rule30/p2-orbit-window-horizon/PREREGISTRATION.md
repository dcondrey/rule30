# Pre-registration: how far the lone-seed collision kill of orbit-only boundary corrections reaches

Written 2026-09-19 before any script in this directory exists. Context:
`experiments/rule30/p2-seam-routes/RESULTS.md` section 1 leaves route 3 open
only for "a growing window, history, or an identity that holds only on the
lone-seed rows". The orbit-only local form is the class of
`docs/rule30/RESULTS-other/RESULTS-quarter-wave-current-collision.md`:

```text
K_t - rho = h(W_r(t+1)) - lambda * h(W_r(t)),   W_r(t) = x^t[-r..r],    (1)
```

with `h` arbitrary on windows and `lambda, rho` constants, `K_t` the
quarter-wave current of record `aec10b5b09559ca1`. That note excludes (1) for
`r <= 5` from two hand-found witness pairs and states it did no extended
search. Nobody has measured how far the kill reaches. This test can prove
nothing about P2; it can close the orbit-only local class at the radii the
data reaches, or find that the lone-seed windows repeat more than chance.

## Quantities

Simulate the lone seed for `T = 2^20` steps (full rows, no truncation).
For every `t` record `c_t`, `P_t`, `K_t` computed directly from the row, and
the centre window of radius 31.

- **E1, every `lambda` and `rho` (pair collisions).** `r_pair(T)` = largest
  `r` for which some `s < t < T - 1` have `W_r(s) = W_r(t)`,
  `W_r(s+1) = W_r(t+1)` and `K_s != K_t`. Such a pair refutes (1) at radius
  `r` for all `h, lambda, rho`, and at every smaller radius.
- **E2, `lambda = 1` (the P2 telescoping case).** With `lambda = 1`, (1) along
  the orbit forces `h(W_r(t)) = h(W_r(0)) + Phi(t)`,
  `Phi(t) = sum_(u<t) K_u - rho t`, so (1) is solvable iff `Phi` is constant on
  each window's visit set. Each return `W_r(s) = W_r(t)` fixes
  `rho = (sum_(s<=u<t) K_u)/(t-s)`. `r_one(T)` = largest `r` with two returns
  giving different `rho`; (1) with `lambda = 1` is then refuted for every
  `rho` and `h`. `r_half(T)` = largest `r` with one return violating
  `rho = 1/2`.
- **Null model.** `D_r(T)` = number of distinct `W_r(t)`, `t < T`, against
  the uniform-random expectation `2^n (1 - (1 - 2^-n)^T)`, `n = 2r + 1`, and
  the birthday radius `r_b(T)`, the largest `r` at which the uniform model
  expects at least one repeated window (`T^2 / 2^(n+1) >= 1`). For
  `T = 2^20` this is `r_b = 19`.

## Gates (any failure stops the run)

- G1: `c_t` equals the committed `center_sim.c` column, or
  `p2-seam-routes/column_sim.c` column 0, on all `T` bits.
- G2: `c_t = P_(t+1) - P_t + K_t` (record `aec10b5b09559ca1`) at every
  `t < T - 1`, with `K` computed directly from `q_i`, not from the identity.
- G3: an independent pure-Python evolution reproduces `c_t, P_t, K_t` and
  `W_31(t)` for `t < 4096`, and the two recorded witness pairs (radius 5,
  times 20 and 31; radius 2, times 29 and 41) are found by the search.
- G4 (null-model control): the E1/E2 search run on an i.i.d. fair-coin
  sequence of windows and currents with the same `T` returns radii within
  1 of `r_b`, so the search detects what the null predicts.

## Outcomes

- **A (dichotomy, expected).** `r_pair, r_one` are within 2 of `r_b` and
  `D_r(T)` is within 5% of the uniform expectation for every `r`. Then (1) is
  refuted at every radius where the orbit repeats a window, and above that
  radius the windows along `t < T` are distinct, so `h` is a free function of
  time and (1) holds trivially. The orbit-only local class has no
  intermediate regime on this data: a surviving correction must use radius at
  least about `log2 T` at time `T`, where it carries no locality. Route 3 is
  then left with history-dependent or nonlocal terms only.
- **B (finding).** `r_pair` or `r_one` exceeds `r_b + 2`, or `D_r(T)` is below
  95% of the uniform expectation at some `r >= 8`. The lone-seed centre
  windows repeat more than chance; which windows, and whether the repeats
  carry equal `K`, is then reported without presuming a correction exists.
- **C (finding).** At some `r <= r_b` the orbit repeats windows but no
  killing pair or return exists, so (1) is consistent on all data at that
  radius. The candidate `h` is then solved for explicitly and tested on
  `T = 2^21` before anything is claimed.

Kill for the lever: outcome A. It fires on the plausible negative that the
centre windows are as random as they look.

Not covered: `h` depending on time or on more than one past window
(history), non-centred or growing windows `W_(r(t))`, corrections summed
over the half-row.
