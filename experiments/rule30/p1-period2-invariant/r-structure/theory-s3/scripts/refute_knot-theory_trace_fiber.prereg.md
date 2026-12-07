# Pre-registration: fiber census of the trace map, and the gluing gap

Written 2026-09-19, before the confirmation run. Declares an earlier exploratory
scan honestly rather than retrofitting a pre-registration over results already seen.

Map: `f(x)_i = x_i XOR (x_(i+1) OR x_(i+2))`, the mirror of `G`, same topological
entropy. `trace_T(x) = (x_0, f(x)_0, ..., f^(T-1)(x)_0)` depends only on cells
`[0, 2T-2]`, so enumerating all `2^(2T-1)` words on those cells is exact and
complete: no relaxation, unlike the finite column game (F4).

## What was already run, and is exploratory

A scan at `T <= 16` has already been run and its results seen. It is reported as
exploratory throughout, and nothing below is pre-registered for `T <= 16`. It
produced: the `W(T)` control; `argmax fiber = the alternating trace` at every
`T <= 16`; the Renyi rates; the gluing table `m*(a,b)` at `T = 15`. This
pre-registration covers the confirmation run at `T = 17, 18` and the two
multiplicativity grids, which have not been run.

## Objects

`fiber(u) = #{x in {0,1}^(2T-1) : trace_T(x) = u}`.

Identity (U, proved, not under test). The trace is determined by `x_0` together
with `Delta c_0(t) = c_0(t) XOR c_0(t+1) = c_1(t) OR c_2(t)`, and `c_1, c_2` do not
depend on `x_0`. So `fiber(u) = 4^(T-1) * P[OR word = Delta u]` under the uniform
Bernoulli measure, `W(T) = 2 * #OR words of length T-1`, and the fiber census *is*
the OR-word distribution. Write `P_e` for that distribution on words of length
`n = T-1`, and

- `p_n = max_e P_e` (Renyi order infinity),
- `C_n = sum_e P_e^2` (Renyi order 2, the collision probability).

Bound (U, proved, not under test). `h(trace) >= -limsup (1/n) log2 C_n >= -limsup (1/n) log2 p_n`,
each rate being an entropy rate of the stationary trace process under the uniform
measure, which `f` preserves, and Renyi rates are non-increasing in order. Both are
therefore candidate routes to `h_top(G) > 0`, weaker than the true value but
positive if the corresponding probability decays exponentially. The bound needs an
UPPER bound on `p_n` over all `e`; identifying where the max sits does not supply one.

## Under test

**T1, argmax.** The fiber is maximised exactly at the two alternating traces, i.e.
the OR word `1^n` is the most likely, at `T = 17` and `T = 18`.
Kill: any `T` in that range whose argmax is not alternating, or `nargmax != 2`.

**T2, multiplicativity of `p`.** `p_(n+m) >= p_n * p_m` for EVERY pair `(n, m)`
with `n, m >= 1` and `n + m <= 17`, not a sample. A run at `T` supplies the OR-word
length `n = T - 1`, so `T = 2..18` supplies `n = 1..17`. If it holds, `-log p` is superadditive, so
`-(1/n) log2 p_n` decreases to its limit and every finite value is an UPPER bound
on the rate: no finite computation of `p` can certify positivity.
Kill: one violating pair. That inverts the conclusion into a finite certificate
`h >= -(1/n) log2 p_n > 0`, so the kill is the outcome worth not missing.

**T3, multiplicativity of `C`.** Same grid, `C_(n+m) >= C_n * C_m`, same inversion
if it fails. Two pairs were spot-checked in the exploratory scan and held; the grid
has not been run.

**T4, gluing gap.** `m*(a,b) = min{m : for all u in L_a, v in L_b, exists w in {0,1}^m
with u w v in L}`. Computed from `L_T` by marginalising, which is exact because `L`
is factorial. Under test: whether `m*` is bounded by a constant on the enlarged
range `a + m + b <= 18`.
Why it matters: if `m*` is bounded by `m0`, then `W(a+m0+b) >= W(a) W(b)`, since
distinct `(u,v)` give distinct `u w v`, and Fekete gives `h >= log2 W(S)/(S+m0)`,
which is positive and, at `S = 20`, near the `X_11` upper bound of `0.773`. If
instead `m* <= m0 + alpha(a+b)` with `alpha > 0`, iterating `n_(k+1) = 2 n_k (1+alpha) + m0`
gives `g(n_k) >= 2^k g(n_0)` with `n_k ~ (2(1+alpha))^k n_0`, so
`g(n_k)/n_k >= g(n_0)/((1+alpha)^k n_0) -> 0` and the route yields nothing.
Kill: `m*` not bounded by a constant in the tested range. It can fire, and the
exploratory `T = 15` table suggests it will; the confirmation is whether the
enlarged range changes that reading.
Truncation: entries with no `m` satisfying `a + m + b <= T` are undecided by the
run, not failures, and the log must mark them as such.

## Controls that must pass

1. `W(T)` for `T = 1..18` reproduces E1's table `2, 4, 8, 16, 30, 54, 96, 170, 302,
   536, 924, 1576, 2670, 4518, 7626, 12840, 21542, 36048`. Independent
   reimplementation, so a mismatch invalidates the run.
2. `sum_u fiber(u) = 2^(2T-1)` exactly, at every `T`.
3. `fiber(u) = fiber(u XOR 1^T)`, since the fiber depends on `u` only through
   `Delta u`.
4. `p_1 = 3/4` exactly: the OR word of length 1 is `1` unless `x_1 = x_2 = 0`.
5. Renyi ordering `-log2 p_n / n >= ...` inverted: the order-infinity rate must be
   at most the order-2 rate, which must be at most F6's sampled Shannon rate
   (about `0.64` at `n = 25`), which must be at most the `W` ratio (about `0.73`).
   A violation means one of the four is wrong.

## Strong outcome

A violation of T2 or T3. That is a finite certificate for `h_top(G) > 0`.

## Expected outcome

T2 and T3 hold, T1 holds, T4 fires. Then: the gluing route is dead for a named
structural reason (`1^a` has a unique realizer, so the follower set after it is
rigid for about `a/2` steps), and every counting or Renyi quantity available
approaches its limit from above, so none of them can close the conjecture by
computation. That is a statement about a family of routes, not a failed search.

## Not decided by this run

Whether `m*` is genuinely linear in `a + b` or merely increasing. Whether the
argmax stays alternating for `T > 18`. Any upper bound on `p_n` valid for all `n`,
which is what the entropy bound actually needs. The conjecture itself.
