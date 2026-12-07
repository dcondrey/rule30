# The quarter-wave current as a count of local events (2026-09-29)

Target: `docs/rule30/REFERENCE/ATTACK-REFORMULATION.md` section 3, first attacks 1 and 2.
Sources: `aec10b5b09559ca1`, `experiments/rule30/rule90-filter/ROUTE-p2-spatial.md` section 1,
`r30-black-path-flow-singleton-bias-control`, `r30-p2-orbit-closure-coboundary-scope`. Scope and
pre-registered criteria: `SCOPE.md`. Scripts: `event_identity.py` (random rows), `orbit_events.py`
(singleton orbits, big-integer rows), `analyze.py` (`analysis.json`), `verify.py`
(`verification.json`, independent numpy implementation, replay of the first `2^12` steps of every
orbit, three corrupted-input controls). Largest completed orbit: `T = 2^18 = 262144` for all four rules
(`orbit_rule{30,150,90,210}_T262144.npz`, logs `orbit_rule*.log`). The `T = 2^20` runs were started
(`orbit_rule*_T20.log`) and had not completed when this document was written; nothing below uses them.

Notation. `N_j = x_j x_(j+1)` (a `11` at `j`), `H_j = x_j (1-x_(j+1)) x_(j+2)` (a `101` at `j`),
`Z_j = x_j (1-x_(j+1)) (1-x_(j+2))` (a `100` at `j`), `G_j = x_j g(x_(j+1), x_(j+2))` (the OR-firing
`x_j (x_(j+1) OR x_(j+2)) = N_j + H_j` for Rule 30), quarter wave `v = 0,1,0,-1,...`, `P_L(x) =
sum_(1<=j<=L) v_j x_j`, `K_L(x) = sum_(0<=j<L) v_(j+1) q_j`, and `D_j, E_j, G_j, H_j` the time densities
of `x_j, N_j, G_j, H_j` over `[0, T)`.

## 1. The current is a signed count of `11` and `101` events on the whole right half-row (proved)

**The Rule 30 current is exactly `K(x) = sum_(m>=0) [2N_(4m) + 2H_(4m) + N_(4m+1) - 2N_(4m+2) - 2H_(4m+2) - N_(4m+3)]`, a signed integer count of `11` pairs at every site `j >= 0` and of `101` triples at even sites, and equivalently `K = 2 P_even(x) - 2 sum_m (Z_(4m) - Z_(4m+2)) + sum_m (N_(4m+1) - N_(4m+3))` with `P_even = sum_m (x_(4m) - x_(4m+2))`.**
Proof: `x_j (x_(j+1) OR x_(j+2)) = N_j + H_j = x_j - Z_j` and `x_(j+1) x_(j+2) = N_(j+1)`, so
`q_j = 2N_j + 2H_j + N_(j+1) = 2x_j - 2Z_j + N_(j+1)`; substitute into `K = sum_m (q_(4m) - q_(4m+2))`.
Both forms hold on 10,000 random finite rows (`event_identity.json`, `E1`, `E2` zero failures) and on
every row of the `T = 2^18` orbit (`analysis.json`, `event_split_11_101_ok`, `G_is_N_plus_H`). The
count runs over every site `j <= t` of the row, not a window: the weight recurrence
`v_(j+1) + v_(j-1) = [j = 0]` with `v_j = 0` for `j <= 0` has the quarter wave as its unique solution,
so no one-sided weight of finite support exists.

**Cut at any `L = 0 mod 4`, the identity reads `x_0 - x_L = P_L(Fx) - P_L(x) + K_L(x)`: the current in a window of radius `L` is exact up to the single boundary cell `x_L`, and the radius-two window (`L = 4`) gives `x_0 - x_4 = (x_1 - x_3)(Fx) - (x_1 - x_3)(x) + q_0(x) - q_2(x)`.**
Proof: truncating `v` at `L` violates the recurrence only at `j = L`, where `v_(L+1) + v_(L-1) = -1`,
which contributes `-x_L` to the linear part. Checked exactly on 10,000 random rows for `L = 4, 8, 16, 64`
(Rules 30, 150) and `L = 6, 12, 24, 96` with the sixth wave (Rules 90, 210), and by the independent
implementation in `verify.py`. With `L = 0` the identity is `x_0 = x_0`: a window of radius two around the
centre carries no information about the centre value beyond `q_0 - q_2`, a quantity of order one.

## 2. Time averages on the singleton orbit, and why no equivalence with a `11`-density constant exists

**On the Rule 30 singleton through `T = 2^18`, `A(T) = 131389`, `P_T = -152`, `sum_(t<T) K_t = 131541`, so `sum_(t<T)(K_t - 1/2) = 469` and the current averages `0.50179`; per step the signed count is the difference of two counts of order `t/8`: `2(G0 - G2)/T = 0.411` and `(N1 - N3)/T = 0.0908`.** (computed)
The stepwise identity `x_0^t = P_(t+1) - P_t + K_t` holds at every `t`, the telescoped sum holds
exactly, `max|P_t| = 781`. Per step the four residue classes of `11` pairs each average `8191.7` to
`8192.1` and the two OR classes `12287.9` and `12288.1`: the signed count is a cancellation of the
alternating spatial sum, and the net `1/2` per step is not located at any site.

**Summed over time, the cutoff current measures a density difference, not a constant: `sum_(t<T) K_L^t = A_0(T) - A_L(T) + P_L(x^T)` exactly, so `(1/T) sum_t K_L^t -> D_0 - D_L`, and at `L = 4` the radius-two signed event count `sum_t (q_0^t - q_2^t)` equals `A_0(T) - A_4(T)` to the digit (`218 = 218`); residuals for `L = 4, ..., 124` are `0` to `9`, all within `L/2`.** (proved identity, computed values)
Consequently the local statement "the signed `11`/`101` count in a fixed window has time average `c`"
is equivalent to "columns `0` and `L` have the same density", for every `L`, and to nothing about `1/2`.
The only exact statement involving `1/2` is the global one, `sum_(t<T)(K_t - 1/2) = A(T) - T/2 - P_T`,
which is `aec10b5b09559ca1` telescoped.

**The identity fixes, column by column, the combination `Q_j = 2E_j + 2H_j + E_(j+1) = D_j + D_(j+2)` (up to `O(1/T)`), never `E_j` alone; the time average of the current is `sum_j v_(j+1) Q_j = sum_j D_j (v_(j+1) + v_(j-1)) = D_0`, a tautology, and every pair `(E, H)` with `3E + 2H = 1` is compatible with all column densities equal to `1/2`, including `E = 0`, `H = 1/2`, realised by the period-two Rule 30 orbit `(10)^Z <-> (01)^Z`, which has no `11` at any time.** (proved)
The column balance is the linear expansion `x_j^(t+1) = x_(j-1)^t + x_j^t + x_(j+1)^t - q_(j-1)^t`
summed over `t`; it holds with residual at most `1` at every window column `-126 <= j <= 124` of every
orbit (`column_balance_violations = []`). So the answer to attack 1 of section 3 is negative in the
precise sense pre-registered in `SCOPE.md` Q2: `sum_(t<T)(K_t - 1/2) = o(T)` is not equivalent, through
the identity, to any `11`-event density near the centre taking a specific value. The identity cannot
even force a positive `11`-density from `P2`, since a `11`-free orbit of density `1/2` satisfies it.
The reformulated premise (positive lower density of `11` in every empirical limit) is therefore
logically independent of the potential/current identity, and turning P2 into an event count through
this identity is not possible.

**Near the centre the event densities sit at the Bernoulli(1/2) values: over `T = 2^18` at `j = -2..2`, `D = 0.499-0.501`, `E = 0.249-0.250`, `G = 0.374-0.376`, `H = 0.124-0.126`, against `1/2, 1/4, 3/8, 1/8`, so `3E + 2H = 1.000`.** (computed)
The current average `1/2` at Bernoulli values decomposes as `Q_j = 2(1/4) + 2(1/8) + 1/4 = 1 = D_j + D_(j+2)`.

## 3. The controls (computed, with the proved control facts of `ROUTE-p2-spatial.md`)

**Rules 90 and 210 (identical singleton orbits): every event count `N_r, G_r, H_r` is zero at every `t <= 2^18`, `K_t = 0` for all `t` (quarter form `x_0^t = P_(t+1) + K_t` exact), the sixth-wave form `x_0 = P6(Fx) - P6(x) + K6(x)` is exact with `|P6_t| <= 1` and `sum K6_t = 2`, current average `0`, centre density `2^-18`.**
The sixth-wave current is `K6 = sum_j v6_(j+1) q_j` with `q_j = 2 x_j x_(j+2)` (Rule 90) or
`2 x_j (1-x_(j+1)) x_(j+2)` (Rule 210): on the singleton no `1?1` triple ever has a one to its left in the
weighted positions, and the alternating count vanishes identically.

**Rule 150: `K_t = (0,2,2,0)[t mod 4]`, `sum_(t<T) K_t = T`, current average `1 = D_0`, `|P_t| <= 1`; the event densities are `E_0 = 1/3` (`11` at the centre pair), `H_0 = 1/3`, `G_0 = 2/3`, `E_(-1) = 1/3`, `E_1 = 0`, `E_2 = 1/6`, with `q_j = 2G_j + 2N_(j+1)` (`c = -2`), so `Q_0 = 2(2/3) + 0 = 4/3 = D_0 + D_2 = 1 + 1/3`.** The cutoff residuals are `0` for every `L`.
Rule 150 has a positive `11`-density at the centre (exactly `1/3`, constant across every dyadic block)
and a false P2: a positive `11`-density near the centre is not sufficient for anything, and Rule 150 is
the control that shows the reformulated premise must be about the empirical limits, not about the
centre pair alone.

**Rule 210 outcome of every statement above: `K_t = 0`, all event densities `0`, current average `0`, cutoff residuals `0`, the premise false.** Sections 1 and 3 are column-blind algebra (support, no
(A)-(D) used); section 2's negative result is likewise column-blind.

## 4. The `11`-density near the Rule 30 centre is stable across dyadic time blocks (computed)

**The time density of `11` at the centre pair `(0,1)` over the dyadic blocks `[2^k, 2^(k+1))`, `k = 10..17`, is `0.2520, 0.2554, 0.2537, 0.2543, 0.2508, 0.2509, 0.2478, 0.2511`; every block is within `3/sqrt(2^k)` of the `k = 17` value (largest deviation `0.0043` at `k = 11` against tolerance `0.066`), the profile over `|j| <= 64` narrows from `[0.233, 0.278]` at `k = 10` to `[0.248, 0.252]` at `k = 17` with block mean `0.2500`, and no monotone decay is present.**
By the pre-registered criterion Q4 the reformulated premise is SUPPORTED as a finite measurement on
the singleton through `2^18` and not refuted; the measurement uses (C), `11` creation, which is why
the same number is `0` on Rules 90 and 210 at every block. It proves nothing about empirical limits:
the values are indistinguishable from the Bernoulli null `1/4` (the ARM6 / `automaticity_probe.py`
finding), and a limit with `11`-density `1/4` is exactly what every measure route already assumes.

## 5. What this settles

- Attack 1 of section 3: refuted as stated. `K_t` is a whole-half-row signed count (section 1); its
  time average is the centre density by construction (section 2); the identity constrains
  `2E_j + 2H_j + E_(j+1)`, which admits `E = 0`. No window and no constant exist.
- Attack 2 of section 3: the OR-count is the quantity the identity ties to `D_0`, on every rule of
  the family; the `11`-density is not tied to anything by it. On Rule 150 the centre `11`-density is
  `1/3` with a false P2; on Rule 30 it is `1/4` through `2^18`, stable, and consistent with P2.
- Finite instance settled that the prize does not: none. This directory's proved content is
  reformulation and support (attach to `formal_reductions` if catalogued), not a rung.

## 6. Unfinished

`T = 2^20` for all four rules, exact commands (from this directory, sequential pairs, ~20 min each):
`uv run --no-project python orbit_events.py --rule 30 --log2T 20` then `--rule 90`, and
`--rule 150` then `--rule 210`; then `uv run --no-project python analyze.py` and
`uv run --no-project python verify.py`. Acceptance: `telescoped_ok` true for 30 and 150,
`telescoped6_ok` for 90 and 210, `column_balance_violations = []`, and the centre `11` block series
extended to `k = 19` within the Q4 tolerance.
