# Control-rule filter: route `p2-spatial` (2026-09-29)

Target: route `p2-spatial` in `data/research-metadata/research_routes.json`, nodes
`spatial_identity`, `spatial_potential`, `spatial_current`, `additive_width_obstruction`.
Prize statement: `max_(0<=t<=T)|P_t| = o(T)` with `P_t = sum_(m>=0)(x_(4m+1)^t - x_(4m+3)^t)`, as one
term of `A(T) - T/2 = P_T + sum_(t<T)(K_t - 1/2)`. Protocol: `PROTOCOL.md` in this directory; controls
Rule 90 (`g = r`), Rule 150 (`g = q XOR r`), Rule 210 (`g = NOT q AND r`), all with `g(0,0)=0`, `g(0,1)=1`.

Scripts (run with `uv run --no-project python`, all under two minutes each):
`spatial_identity.py` (identities on random rows, four singleton orbits to `T = 2^14`),
`spatial_rightfront.py` (completed-time images, nilpotent ring words, moving blocks),
`spatial_replays.py` (seed-loss census, row parity, orbit-window horizon),
`spatial_minmass.py` (minimum coherent mass on the linear controls). Stated numbers are their output.

## 1. The identity for the whole family

Write `g = g10 q + g01 r + c q r` over the integers with `c = g11 - g10 - g01`, `g01 = 1` throughout. The
family is `(g10, g11) = (0,0)` Rule 210, `(0,1)` Rule 90, `(1,0)` Rule 150, `(1,1)` Rule 30. Since
`p XOR g = p + g - 2pg`,

```
(Fx)_i = x_(i-1) + g10 x_i + x_(i+1) - q_(i-1),
q_j    = 2 x_j g(x_(j+1), x_(j+2)) - c x_(j+1) x_(j+2).
```

For Rule 30 (`c = -1`) this is the archive's `q_j = 2x_j(x_(j+1) OR x_(j+2)) + x_(j+1)x_(j+2)`. Take any
one-sided weight `v_j` (`v_j = 0` for `j <= 0`). Multiplying by `v_i` and summing, the linear part is
`sum_j x_j (v_(j+1) + g10 v_j + v_(j-1))`, so whenever

```
v_(j+1) + (g10 - 1) v_j + v_(j-1) = [j = 0]                                        (W)
```

one has the exact integer identity, for every finite row and every rule of the family,

```
x_0 = P_v(Fx) - P_v(x) + K_v(x),   P_v(x) = sum_j v_j x_j,   K_v(x) = sum_(j>=0) v_(j+1) q_j.   (I)
```

- `g10 = 1` (Rules 30 and 150): (W) is `v_(j+1) + v_(j-1) = [j=0]`, the quarter wave `0,1,0,-1,...`, and
  `K_v = sum cos(pi j/2) q_j`. The archive identity `aec10b5b09559ca1` holds for Rule 150 with the same
  weights and the same words; only the polynomial `q_j` changes.
- `g10 = 0` (Rules 90 and 210): with the quarter wave the `-P(x)` term is absent, `x_0 = P(Fx) + K(x)`, and
  nothing telescopes (the verbatim archive form fails on 297/400 and 304/400 random rows). (W) is then
  `v_(j+1) - v_j + v_(j-1) = [j=0]`, the sixth wave `0,1,1,0,-1,-1,...`, and (I) holds with it.

Checked exactly on 400 random finite rows per rule (`spatial_identity.py`). So the potential/current
identity is a column-blind mechanism: every rule of the family has one, and the phase of the potential
is fixed by the linear part of the gate, i.e. by `g(1,0)`, not by the absorbing value `g(1,1)`.
The quarter-wave phase structure is therefore not Rule-30-specific: Rule 150, whose centre column is
constant one, has the identical quarter-wave identity `A(T) - T/2 = P_T + sum_(t<T)(K_t - 1/2)`.
This is the `lambda = 1` case of the archive's own `r30-ffs-lambda-extraction-identity`, with the linear
operator `L` of the control in place of Rule 30's.

## 2. The singleton orbits of the controls

| rule | `P_t` | `K_t` | `A(T)` | `P_T + sum_(t<T)(K_t - 1/2)` | `sum_(t<T)(K_t - 1/2)` |
|---|---|---|---|---|---|
| 90, 210 | `[t = 1]` | `0` for all `t` | `1` | not the identity's form | `-T/2` |
| 150 | `sin(pi t/2)` | `(0,2,2,0)[t mod 4]` | `T` | `T/2` | `T/2 - P_T` |
| 30 | `-71` at `T=2^14`, `max|P_t| = 178` | | `0.5052 T` | `A(T) - T/2` | `156` at `T=2^14` |

Rule 90, 210 (identical orbits, `r30-rule210-width-growth-control` section 3): `P_t = [t = 1]` is proved.
For odd `t = 2t'+1`, `(z + z^-1)^t = (z + z^-1) E(z^2)` over `F_2` with `E` the Rule 90 row at time `t'`, so
`x_(2m+1)^t = y_m XOR y_(m+1)` where `y` is that row; `y` lives on one parity class, so each XOR is an
integer sum and `P_t = sum_(m even)(y_m + y_(m+1)) - sum_(m odd)(y_m + y_(m+1)) = y_0 = x_0^(t')`, which is
one only at `t' = 0`. For even `t` every odd site is zero. Then `x_0^t = P_(t+1) + K_t` gives `K_t = 0` for
every `t`. The sixth-wave potential is also bounded (`|P6_t| <= 1` through `2^14`).
Rule 150: `P_t = sin(pi t/2)` and `K_t = (0,2,2,0)[t mod 4]` verified for `t <= 4096`, `|P_t| <= 1` through
`2^14`; the current identity is exact with `A(T) = T`.

Consequences for the two obligations, read on the controls with the route's own centring `1/2`:

- `spatial_potential` (`P_t = o(t)`): TRUE on all three controls, trivially (`|P_t| <= 1`).
- `spatial_current` (`sum_(t<T)(K_t - 1/2) = o(T)`): FALSE on all three controls (`-T/2`, `-T/2`, `+T/2`).

## 3. Classification of the records

| id | class | where the OR enters / why not | control replay |
|---|---|---|---|
| `aec10b5b09559ca1` identity | HOLDS-FOR-SOME (150 verbatim; 90/210 in the g10=0 or sixth-wave form of section 1) | The derivation line "`(Fx)_i=x_{i-1}+x_i+x_{i+1}-N_i-2N_{i-1}-2H_{i-1}`" is the only rule-specific step and it only fixes the polynomial `q_j`; the weight recurrence `w_{j-1}+w_{j+1}=1_{j=0}` needs `g10 = 1`, which Rule 150 shares. Column-blind. | exact on 400 rows per rule |
| `0e974aca4fb8f4f5`, `8c2055c9eb76884e` telescoped identity | HOLDS-FOR-SOME (as above) | Telescoping uses only `P_0 = 0`. | exact through `T = 2^14` on 30 and 150; on 90/210 the sum `A(T) = sum(P_(t+1) + K_t)` is the exact form |
| `r30-ffs-lambda-extraction-identity` | HOLDS-FOR-SOME | Same algebra at general `lambda`; the control has the same identity with its own `L`. | not rerun |
| `b58daae024a9d0b7` elementary bound `|P_t| <= floor((t+3)/4)` | HOLDS-VERBATIM | Uses only "the support bound `x_i^t=0` for `i>t`", i.e. the speed-one right edge, shared by all four; the saturating row `(0100)^Z` saturates at time zero for every rule and all four rules are surjective. | trivially true on the controls (`|P_t| <= 1`) |
| `fb45c3917e4a4d6d` phase matrix `C` | HOLDS-VERBATIM | `C` is the action `S(x,a)=(sigma x,a+1)` on `Z/4Z`; no gate enters. | none needed |
| `r30-additive-interaction-width-all-lengths` | HOLDS-FOR-SOME (210 yes; 90 and 150 no) | Width `m>=2` back-solving "`x_(j-1) = v_j XOR (x_j OR x_(j+1))`" (6) and the mixed difference at sites `-1,m` go through for every left-permutive gate with a solvable middle (CONTROL-210 section 2 does it with `NOT x_j AND x_(j+1)`). The width-one branch "`w(F*E) = 2` if `w(E)=1` and every `2c_i = 0`" uses the odd coefficient of `x_i x_(i+1)` (the `-N_i` term); Rules 90 and 150 have only even nonlinear coefficients, and there the theorem is false: under Rule 90 the `Z/2` parity functional pulls back to the zero functional (`sum_i(x_(i-1)+x_(i+1)) = 0`), under Rule 150 it is conserved. Nonlinearity, not absorption. | parity of every Rule 90 row is 0 for `t>=1`; conserved under 150 (`spatial_replays.py`) |
| `r30-rule210-width-growth-control` | HOLDS-VERBATIM (it is the Rule 210 control) | Records that width growth does not reach the singleton. | as written |
| `r30-row-parity-delayed-collision` | HOLDS-FOR-SOME (210 yes; 90/150 no) | Discrepancy formula (3) "`F(a+b)_i + F(a)_i + F(b)_i = a_i b_(i+1) + b_i a_(i+1)`" is the cross term `q r`, present with odd coefficient in 30 and 210, absent in 90 and 150. | first odd-parity time of `{0,2n-1}`: 210 gives exactly `n` for `n<=20`, as Rule 30; 90 and 150 never |
| `r30-row-parity-finite-word-universality` | HOLDS-FOR-SOME (210 yes; 90/150 no) | Same cross term; the triangular basis `v_n(t)` is what needs it. | `N=6`: rank 7/7 on 30 and 210, 1/7 on 90 and 150 |
| `r30-qw-seed-loss-census-t65536` | FINITE-ONLY | Rule 30 orbit census. | `16<=t<=4096`, dyadic `L<=sqrt(t)`: Rule 30 reproduces the single sub-quarter loss `17/84` at `t=20` and the published per-scale minima; Rule 150 has 3891 sub-quarter cases (min 0.011), Rules 90/210 have 2826 (min 0.001). Qualitatively different, and the record's own scope says it "buys nothing toward `P_t = o(t)`". |
| `r30-qw-singleton-biased-completed-time-tail` | FINITE-ONLY (exact orbit fact; mechanism column-blind) | "`R^(2^r)` fixes the prefix through `r`" holds for every triangular `R_g` (checked `r<=9`, all four); `R^(-15)delta_0` is eventually periodic for all four. The value `-1/12` is Rule 30's. | Rule 30: `111(000010101011)^inf`, mean `-1/12` reproduced. Rule 150: `(111 0^13 111 0^29)^inf`, mean 0. Rules 90/210: `(101 0^29)^inf`, mean 0. |
| `r30-qw-fixed-seed-coherent-prefix-unbounded` | HOLDS-VERBATIM for the lemma, HOLDS-FOR-SOME for the witness | "Any periodic R-nilpotent word `b` with `R^s b=0` has finite `a=R^k b^+`... prefix returns at `2^r-k`" uses only causality and triangular invertibility. Coherent nilpotent ring words: Rule 30 three on ring 12 (the mass-11 seed reproduced, returns `r=5..10` coherent); Rule 90 every period-4 word; Rule 210 `1000`; Rule 150 none on rings 4 and 12. | On 90 and 210 the seed `{0,-2}` (mass 2) is coherent on the entire row at every `t = 2^r-3` (`r<=13` checked; proof in section 4). The obstacle is column-blind and stronger on the controls. |
| `r30-qw-singleton-moving-block-compensated-drift` | FINITE-ONLY (machine-checked orbit fact; block law column-blind) | Block law `P(t+1) - g10 P(t) + K(t) = flux` holds for all four with the same coefficients. | Rule 30: `[0,3]` `+16`, `[4,7]` `-16` per 32-step cycle, reproduced. Rule 150: `[0,3]` `+4` per 8 steps, i.e. the same `+1/2` per step as Rule 30 although its density is 1; `[4,7]` `-2` per 8. Rules 90/210: all blocks 0. "The outer layer absorbs the centring" is thus not a Rule 30 signal. |
| `r30-reset-coupled-current-biased-control` | USES-OR | "Every predecessor displayed in these four arrows ends in one. Its last output is therefore independent of the next exterior bit" and "prefix `101` is invariant: its three outputs are `1,0,1` regardless of cell four" (section 3 proof): absorption `x_2 OR x_3 = 1` when `x_2 = 1`, plus the long-zero reset return. | not run: the driven-wall domain is Rule 30-specific and the record is a scope control, not a chain step |
| `r30-p2-orbit-window-horizon-refuted-or-vacuous`, `-clocked-`, `-history-` | FINITE-ONLY | Rule 30 orbit statistics. | `T=2^14`, `r<=18`: Rule 30 killing pairs to `r=12`, none from `r=16` (vacuous). Rule 90/210: no killing pair at any `r`, every return forces `rho = 0` (`h = 0` solves). Rule 150: killing pairs for `r<=4`, none from `r=8`, every return forces `rho = 1`. On the controls the boundary-correction identity is satisfied at the true density from a small radius on, so "refuted or vacuous" is Rule 30's answer. |
| `r30-qw-current-not-additive-difference-on-orbit` | FINITE-ONLY | Exact linear algebra on the Rule 30 orbit. | Implied on 90/210: `K_t = 0` for every `t`, so `Phi = 0` with `rho = 0` solves it. Not run on 150. |
| `r30-qw-min-coherent-mass-exact-201`, `-mass-growth-conjecture-refuted-85`, `-three-one-coherence-classification` | FINITE-ONLY | Rule 30 branch-and-bound. | `M(n)`, `n = 1,5,...,41`: Rule 30 `1,2,2,3,3,5,5,7,7,6,6`; Rule 150 `1,2,2,3,4,inf,inf,5,6,5,6`; Rule 90 `1,2,inf,2,inf,inf,inf,2,7,11,14` (`inf`: no coherent seed exists) with `M(2^r-3) = 2` for all `r>=2`. |
| `7e629c5e72b38269`, `26148fc4dbb879d5` finite-origin families | FINITE-ONLY | Rule 30 extremizer constructions. | The analogous obstruction is stronger on 90/210: mass 2 reaches `P = (t+3)/4` at `t = 2^r-3`, so `P(F^t a)^2 <= C t mass(a)` is false there. |
| `2f79c8086c888e78` fair-right-noise matrix | USES-OR (in a stochastic model) | "`c_{t+1} = 1 XOR (c_t OR r_t)`" gives `[[1/2,1/2],[1,0]]` and stationary `1/3`; with `g = r` or `q XOR r` the chain is fair. A model of the boundary, not a theorem about the orbit. | none |

Counts by record id: HOLDS-VERBATIM 3 plus the lemma half of `r30-qw-fixed-seed-...` (`b58d...`, `fb45...`,
`r30-rule210-...`), HOLDS-FOR-SOME 8 (`aec1...`, `0e97...`, `8c20...`, `r30-ffs-...`, width, both row-parity
records, the witness half of `r30-qw-fixed-seed-...`), USES-OR 2 (a scope control and a stochastic model,
neither a chain step), FINITE-ONLY 12, UNCLEAR 0.

## 4. Two proved control facts used above

Rule 90 seed `{0,-2}` at `t = 2^r - 3`, `r >= 2`. Over `F_2`, `(1 + z^-2)(z + z^-1)^t = (z + z^-3)(z^4 + z^-4)^(2^(r-2)-1)`
since `(z+z^-1)(1+z^-2) = z + z^-3` and `(z+z^-1)^4 = z^4+z^-4`. All binomial coefficients of exponent `2^(r-2)-1`
are odd, so the second factor is `sum_(m in M) z^(4m)` with `M = {2k - (2^(r-2)-1)}`, an arithmetic progression of
odd integers with step 2 (for `r >= 3`; `r = 2` is the row `z + z^-3`). The row is then one exactly at `4m+1`
and `4(m-1)+1`, `m in M`, which together are every site `= 1 mod 4` in `[-t-2, t]`, and zero elsewhere. Hence `P_t = (t+3)/4` with mass 2, and the row is
coherent on the whole positive half-row. The same holds for Rule 210, whose orbit from a one-parity-class
seed is the Rule 90 orbit. Checked for `r <= 13` (`spatial_minmass.py`).

Rule 90 singleton: `P_t = [t = 1]`, `K_t = 0`, section 2.

## 5. OR entry point

The route's intended chain is: (a) the exact identity (`spatial_identity`); (b) the elementary bound
`|P_t| <= floor((t+3)/4)`; (c) `P_t = o(t)` on the seed (`spatial_potential`); (d) `sum_(t<T)(K_t - 1/2) = o(T)`
(`spatial_current`), with `additive_width_obstruction` and the census/orbit records as scope controls.

(a) and (b) are column-blind. (c) is a statement that is TRUE on every control, trivially: the controls'
potentials are bounded. So no proof of (c) is forced to use the OR, and (c) cannot separate Rule 30 from a
rule whose prize statement is false; the route's own `unlocks` field already concedes that a separate current
estimate is necessary. (d) is FALSE on every control with the `1/2` centring: `-T/2`, `-T/2`, `+T/2`. Any
proof of (d) must use a property that fails for all three controls, and the first (and only) place in the
chain where that can happen is `spatial_current`. No record attached to the route supplies such a step: the
two USES-OR records are a driven-wall control and a stochastic model.

The levers named in the route's `next_action` fare as follows on the controls. A global initial-mass energy
estimate `P(F^t a)^2 <= C t mass(a)` is false for Rules 90 and 210 (section 4), so a proof of it for Rule 30
would have to use the gate, but it is a lever for (c), which the controls do not need. The moving-block flux
accounting is column-blind and Rule 150 shows the same outer-block `+1/2` per step with density one. The
completed-time/orbit-closure levers are column-blind mechanisms whose Rule 30 values (`-1/12`, `-16` per 32)
differ from the controls' (0), which makes them finite Rule 30 facts, not all-`n` mechanisms.

## 6. Verdict

OR ENTERS AT `spatial_current` (the `o(T)` current bound), and only as a requirement: everything before it,
the identity, the elementary potential bound and the target `P_t = o(t)` itself, is column-blind support, and
the target is true on all three controls. The quarter-wave phase is the signature of `g(1,0) = 1`, shared with
Rule 150, not of the OR. No record on the route attacks (d) with a property that fails on the controls; the
route as constituted can at most prove a milestone that the controls satisfy for free.
