# Pre-registration: P2 routes 2 and 3, cheapest exact tests

Written 2026-09-19 before any script in this directory exists. Context:
`docs/rule30/RESULTS-p2/RESULTS-p2-p3-cross-review-2026-09-03.md` section 6.1,
which reduces route 1 to the adjacent-block cross term, i.e. to routes 2 and 3.
Neither test can prove P2. Each can close the concrete form of its route or
expose a structure nobody has recorded.

## T3 (route 3): spatially twisted local additive conservation laws

Route 3 asks for a telescoping identity whose boundary terms sit on the cone
edges. The interior must then be a space-time divergence: a local density
`rho` on `m`-windows and flux `J` on `(m+1)`-windows with, for every word
`x_0..x_(m+1)` and `y_j = rule30(x_j, x_(j+1), x_(j+2))`,

```text
rho(y_0..y_(m-1)) - rho(x_1..x_m) = J(x_0..x_m) - omega * J(x_1..x_(m+1)),
```

so that `sum_i omega^i rho(window_i)` is exactly conserved on finite rows.
`omega = 1` is the untwisted case, closed through `m = 12` by records
`r30-bco-no-local-additive-conserved-density` and `6d7df7d6c91608fe`, whose
scope leaves twisted identities open. The quarter-wave identity
(`RESULTS-quarter-wave-current-target.md`) is the `omega = i` linear case with
a nonzero nonlinear current `K`; T3 asks whether any `rho`, linear or not,
removes the current.

Trivial solutions: `rho = g(u_0..u_(m-2)) - omega g(u_1..u_(m-1))`, dimension
`2^(m-1)` for every `omega` (constants included). Density dimension
`d(m, omega)` = dimension of the solution space projected to `rho`.

- Parameters: `omega` a primitive `p`-th root of unity, `p in {1,2,3,4,6,8}`;
  `m = 1..10` (further if time allows).
- Arithmetic: exact rank over `GF(q)`, `q = 1000000009` (`24 | q-1`), with
  `omega` mapped to an element of multiplicative order `p`. Rank mod a prime
  above `q` is at most the rank over `Q(omega)`, so `d_q = 2^(m-1)` certifies
  `d = 2^(m-1)` exactly. `d_q > 2^(m-1)` is only a candidate until confirmed
  at a second, independent prime and by checking the recovered law on random
  finite rows by direct full-line summation.
- Controls: Rule 30 at `p = 1` must reproduce `d = 2^(m-1)` (the catalog
  record); Rule 184 at `p = 1` must give `2^(m-1) + 1`; Rule 204 (identity)
  must give `2^m` at every `p`. Any control failing stops the run.
- Outcome A (class closed): `d_q(m, omega) = 2^(m-1)` at every tested
  `(m, p)`. Route 3's local-divergence form is excluded at those parameters;
  a route-3 identity needs a growing window, history, or seed-specific terms.
- Outcome B (finding): some `(m, p)` has a confirmed nontrivial twisted
  conserved density. That is a new exact structure of Rule 30; its relation to
  `x_0` is then a separate question, not presumed.

## T2 (route 2): the nonlinear residual of the digit coupling

Over GF(2), Rule 30 is Rule 150 plus the product `x_i x_(i+1)`, and Rule 150
iterated `L = 2^j` times is `x_(-L) + x_0 + x_L`. Hence exactly

```text
c_(t+L) = c_t XOR x^t_(-L) XOR x^t_L XOR R_j(x^t),
```

with `R_j` the nonlinear residual on the window `[-L, L]`. `R_j` does not
depend on `x_(-L)` (left permutivity). Route 2's "exact residual region" is
the set of cells `R_j` depends on; the digit coupling helps only if that set
or the residual itself is small.

- Exact part, `L = 1, 2, 4, 8` (up to 17 input cells, full truth tables):
  influence of every cell on `R_j`, `Pr[R_j = 1]` on uniform inputs.
- Orbit part, lone seed, shells `k = 14..20`, `L = 2^j` for `j = 0..10`:
  the normalized sums over the shell of `(-1)^(c_t XOR c_(t+L))`,
  `(-1)^(x_(-L) XOR x_L)` and `(-1)^(R_j)` at time `t`.
- Kill (route 2 in this form closed): for `L = 4, 8` every cell of
  `(-L, L]` has nonzero influence, and on the orbit `|sum (-1)^(R_j)| / N`
  stays within `4/sqrt(N)` for `j >= 3` at every tested shell. Then the
  residual region is the whole cone and the residual is balanced, so the
  linear part explains none of the correlation.
- Finding: a cell set of size `o(L)` carries the residual, or the orbit
  residual is biased beyond `4/sqrt(N)` for some `j >= 3` at more than one
  shell.

Expected outcome, stated so it can be wrong: T3 outcome A at every tested
parameter; T2 kill fires. Both outcomes are reported whichever happens.
