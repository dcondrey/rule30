# Edge-diagonal transients: the pin acts on every diagonal inside its chaotic transient

Date: 2026-09-16. Pre-registration `PREREGISTRATION-DIAGONAL-TRANSIENTS.md` (written before
the run). Script `forward-boundary/diagonal_transients.py`, log
`forward-boundary/diagonal_transients.log` (exit 0). No second implementation; the two
external gates below are the check.

**`[K]` for generator 1, both pre-registered
hypotheses held. (A) For the single-cell seed the left-moving diagonal `D_d(t) = s(t, d - t)`
becomes periodic only at `tau_d ~ 1.30 d` (least squares through the origin on `d = 50..2000`,
log line 3), later than its crossing of the centre at `t = d` on 1,951 of 1,951 depths; the
regular region at time `t` reaches depth `0.76 t` to `0.80 t` (lines 14 to 17), so the centre
column, at depth `t`, sits outside it at every time. (B) In the pinned left half-line the
slope is the same, `tau_d / d = 1.25` to `1.33` for every seed (lines 22 to 59), the
transient excess `tau_d - t_d` over the pinned range `w <= d <= w + 2M` has median 38 to 70
on the eleven hard-core argmax seeds (pin kept `M = 20..30` even steps) and 30 to 61 on
twenty random width-40 seeds (pin kept 0 to 4), and the fraction of pinned depths with
`tau_d <= t_d` is 0.000 for all 38 seeds (group medians line 61 to 63). The pin does not
shorten transients; the deepest survivors look exactly like random seeds. The centre column
never reads a diagonal's periodic block, and the doubling law of the left frame is not a
proof tool for `(PT2)`. `[U]` The diagonal recursions themselves are exact and one line each:
`D_d(t+1) = D_{d-2}(t) XOR (D_{d-1}(t) OR D_d(t))` (reset when `D_{d-1} = 1`, toggle by
`D_{d-2}` otherwise), and for the right-moving diagonals `E_j(t) = s(t, w_R + t - j)`,
`E_j(t+1) = E_j(t) XOR (E_{j-1}(t) OR E_{j-2}(t))` (pure toggle, no reset). `[C]` The reset
chain reproduces the known first depths of periods 2, 4, 8, 16 at 3, 8, 29, 400 (gate,
line 19).**

## 1. Objects

`D_d(t) = s(t, -w_L - t + d)` with the left edge at `-w_L - t` (`D_0 = 1`); `P_d` the minimal
period on the second half of the simulated window, `tau_d` the least `T` with
`D_d(t) = D_d(t + P_d)` for all `t >= T`; resolved only when the window's tail holds at least
eight periods. The crossing time of the centre is `t_d = d - w_L`. (A) two-sided single cell,
`T = 8192`, `d <= 2000`. (B) left half-line with `s(t,0) = t mod 2`, `T = 4096`, `d <= 1500`;
`M` is the number of even steps `k` from 0 with `s(2k+1, -1) = 1` (the `(L1)` count, one more
than the survivor convention of `forward_survivor_plateau_w2-40.log`, and without the
hard-core filter, so `M >= M_hc + 1`).

## 2. Gates

(A) First depths with `P_d = 2, 4, 8, 16` are `3, 8, 29, 400` (NKS p. 871 as cited in
`docs/rule30/RESULTS-other/RESULTS-ordered-wedge-glide.md` section 3): PASS, line 19. A wrong diagonal
extraction would have missed at least the 400. (B) The `(L1)` survival `M` of every argmax
seed equals the census value plus one at all seven `(L1)`-argmax widths and at ten of the
eleven hard-core argmax widths; at `w = 37` it is 30 against `26 + 1`, which is the hard-core
filter the census applies and this count does not.

## 3. Result

(A) `tau_d` at `d = 100, 200, 400, 800, 1200, 1600, 2000` is `134, 257, 498, 1032, 1559, 2099,
2621` (lines 7 to 13): excess `tau_d - d` grows linearly, about `0.3 d`. Regular width at
`t = 256, 512, 1024, 2048`: `198, 411, 795, 1559` depths (ratios 0.77, 0.80, 0.78, 0.76). The
transient ends about `0.3 d` after the crossing.

(B) Per seed (lines 22 to 59): slope `tau_d / d` between 1.228 and 1.326 with no dependence on
`M`; median excess on the pinned range 38 to 70 (survivors) and 30 to 61 (random); fraction
of pinned depths with `tau_d <= t_d` exactly 0 for all 38 seeds. Group medians (line 61 to
63): hard-core argmax `M = 23`, excess 58, slope 1.27; `(L1)` argmax `M = 32`, excess 63,
slope 1.27; random `M = 0`, excess 40.5, slope 1.28.

## 4. Reading

The pin condition on a diagonal is imposed while the diagonal still remembers its birth and
its chaotic inputs, about `0.3 d` steps before it settles, for the single seed and for the
seeds that keep the pin longest alike. So the pin cannot be rewritten as a condition on the
periodic blocks of the reset chain, and the left frame's doubling law, however well it were
understood, would not reach the centre. This kills generator 1 as stated. Two things survive
as facts: the two edge recursions (reset chain on the left, toggle chain on the right, which
is why the right edge's periods double every few cells and the left frame's only at 3, 8, 29,
400, 87867), and the measured linear regular region, depth `0.77 t` at time `t`, which is
neither the `O(log t)` of the capsule's "static right-boundary penetration" row nor the
`Theta(t)` distance of the centre, but a fixed fraction that the centre stays outside.

## 5. Scope

One implementation; gates are external (NKS depths, the census survivals). Single seed to
`d = 2000`; 38 width-30..40 seeds on the pinned half-line to `d = 1500`. No claim about
`(PT2)`, `RW` or `R`.

## 6. Reproduction

```sh
uv run --no-project --with numpy python forward-boundary/diagonal_transients.py 8192 2000   # 40 s, exit 0
```
