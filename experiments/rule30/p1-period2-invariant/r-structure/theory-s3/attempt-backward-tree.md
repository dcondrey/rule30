# Attempt: S3 by backward determinism (Angle B)

Date: 2026-09-16. Status: **not proved**. Target was S3; the argument does not reach S3, S3-hc or
S3-hc5. What it yields: three small lemmas [U], one correction to `PROOF-STATE-CAPSULE.md` section 2,
a proof that no finite-valued wall state can carry the suggested induction [U], and the measured
shape of the obstruction [C].

Labels: U proved here or cited; C finite computation; CONJ conjecture.

## Target

S3 on the zero-wall half-line: no finite seed `W` has `s(2k+1,-1) = 1` for all `k`. Rows are
`x in {0,1}^N`, `x_m = s(t,-m)`; `F(x)_1 = x_2 XOR x_1`, `F(x)_m = x_(m+1) XOR (x_m OR x_(m-1))`;
`C(x) = x_1 XOR x_2`; `Fin` = eventually-zero rows, `Fin_L` those of width `L` (`x_L = 1`).
`(L1)` for `W` is `C(F^(2k)(W)) = 1` for all `k`.

## Argument

1. [U] `F` is exactly two-to-one on `{0,1}^N`: given `y = F(x)` and `alpha = x_1`, left-permutivity
   gives `x_2 = y_1 XOR alpha`, `x_(m+1) = y_m XOR (x_m OR x_(m-1))`; every `alpha` yields a preimage.
2. [U, Lemma 1] For `y in Fin_L` the `alpha`-preimage is finite iff `(x_(L-1), x_L) = (1,0)`, and then
   it has width `L-1`; otherwise it is eventually all ones (`E1`). So every finite row has 0, 1 or 2
   finite preimages, `y_(L-1) = 1` is necessary for any, and `F(E1) subset Fin`.
3. [U, Lemma 2] The two candidate preimages of `y` coincide from position `m` on as soon as they agree
   at `m-1, m`; the joint automaton of the unmerged pair has 10 reachable states and spectral radius
   `lambda = 1.6956` (largest root of `x^4 - 2x^3 + x^2 - 2x + 2`). Hence rows with exactly one finite
   preimage number `O(lambda^L)` among `2^(L-1)`, `F(Fin_(L-1))` has density `1/4` in `Fin_L`, and `F`
   is two-to-one onto its image up to an exponentially small fraction. [C] The in-degree-1 count is
   exactly `U_1(L-2)` = `1, 2, 2, 4, 8, 12, 20, 36, 60, 100, 172, 292, 492, 836, 1420, 2404, 4076`
   for `L = 2..18`, the number of words keeping the pair unmerged from the start `y_1 = 1`.
4. [U] Let `X_inf = {x : F^(2k+1)(x)_1 = 1 for all k}`. By the halving lemma
   (`RESULTS-FORWARD-HALVING-LEMMA.md`) the map `rho_k(x) = 1 - F^(2k)(x)_1` is a bijection
   `X_inf -> {0,1}^N` (triangular with unit diagonal in the odd bits, even bits forced), and
   `rho(F^2 x) = sigma(rho(x))`. So `(X_inf, F^2)` is the full one-sided 2-shift, `F^2` is two-to-one
   on `X_inf`, and S3 is `X_inf intersect Fin = empty`. The set `P = {rho : xhat(rho) in Fin}` is
   `sigma`-invariant, width rises by exactly 2 per shift on it, and it contains no eventually periodic
   point (eventually-periodic lemma). Same content as the prefix lemma; nothing new.
5. [U] A counterexample `W` of width `w` is a forward orbit `R_t = F^t(W)`, all finite, `R_t` of width
   `w + t`, with `R_(2k+1),1 = 1`. Read backward it is the chain `R_(t+1) -> R_t` with
   `alpha_t = R_t,1`: forced to 1 at odd `t`, free (`1 - rho_k`) at even `t`. The finiteness
   condition of step 2 holds automatically along a forward orbit, so backward determinism adds no
   constraint at the wall: it is the halving lemma read leftward.
6. Attempted closure (the suggested statement): "a row of width above `f(q)`, `q` its wall state,
   loses `(L1)` within `B` steps". [U, Lemma 3] This is false for every finite-valued state
   function `q`, not only for windows: for `w > max_q f(q)` it asserts a uniform bound `B`, while for
   every `w` and every window `q` of length `m` satisfying its own conditions there is a width-`w` row
   with wall window `q` surviving at least `floor((w-1)/2)` conditions. The controllable phase, not
   the free phase, kills the statement.
7. Second attempted closure: use merging (step 3) to shrink the survivor set. [C] Merging is real,
   already at `t = 1` among survivors for every `w = 6..14`, and the free-phase plateaus of the census
   are merge classes: at `w = 15` the plateau `6 6 6` is one row with six seeds, at `w = 19` the final
   `14` is two rows with 2 and 12 seeds, at `w = 20` the `15 15` is two rows (5 and 10). Counted in
   distinct rows the free phase is a plain fair coin (`w = 24`: `218 109 64 37 17 11 7 1`). But
   merged seeds share a future, so merging changes the count of distinct rows and never the fate of
   any orbit. It cannot enter a death argument.
8. Third attempted closure: compactness on the backward tree. In `{0,1}^N` every row has an infinite
   `(L1)`-backward tree (branching at even times), so Koenig's lemma produces points of `X_inf`, which
   exist in abundance (step 4), never finite ones; inside `Fin` the tree is finite (width falls by one
   per step and step 2 sends the other branch to `E1`, whose own preimages have tails `(001)^omega`).
   No compactness route.

## Where it fails

The backward chain is the forward orbit. Its two constraints live at opposite ends of a row whose
width grows: finiteness `(1,0)` at the left edge, `(L1)` at the wall, separated by the middle that
the diagonal-transients result already shows the settled edge never reaches. The only finite-state
object the angle offers is the language `J_t` of rows with a finite `(L1)`-consistent backward chain
of depth `t`; it is regular for each `t` but its state count grows by a factor 4 to 8 per unit depth
(`4, 18, 64, 422, 3378` reachable subsets, `3, 12, 44, 259, 1510` distinct residuals at `t = 1..5`),
and any fixed-`t` statement is void anyway because wide seeds are still in their controllable phase
at depth `t`. Every finite-valued wall state fails by Lemma 3. What survives is a bound growing with
`w`: the free-phase bound "every width-`w` survivor of the controllable phase dies within `B` more
even steps" would prove the corresponding target, and

- for S3 it is false [C]: the `(L1)`-only free phase is 18 at `w = 39` and grows about `0.4 w`
  (`RESULTS-FORWARD-SURVIVOR-W40.md`);
- for S3-hc it is open: free phase `5..8` on `w = 30..40` (reproduced here exactly);
- for S3-hc5 it is open: free phase `4..8` on `w = 30..40`, maximum 8 at `w = 37` on the same
  argmax word as the hard-core census, so the `00000` exclusion removes seeds but not depth.

The fair-coin null with the trace entropy `0.124` predicts a free phase growing like `0.03 w`
under either filter, which widths `30..40` cannot separate from a constant. So the smallest
sufficient statement is not finite-state, and the data do not favour it. CONJ: the hard-core free
phase is unbounded but `o(w)`, which would leave `RW` true and every bounded-`B` proof false.

## New lemmas actually proved

**Lemma 1 (finite-preimage criterion, E1 dichotomy).** Let `y in Fin_L`, `x` its `alpha`-preimage.
Then `x in Fin` iff `(x_(L-1), x_L) = (1,0)`, in which case `x` has width `L-1`; otherwise
`x_m = 1` for all `m >= L+2`. Consequently `y_(L-1) = 1` whenever `y` has a finite preimage.
*Proof.* For `m > L`, `y_m = 0`, so `x_(m+1) = x_m OR x_(m-1)`, and `x_(L+1) = 1 XOR (x_L OR x_(L-1))`.
Case `(1,0)`: `x_(L+1) = 0`, then all zero, width `L-1`. Case `(0,0)`: `x_(L+1) = 1`, then all one.
Cases `(0,1)`, `(1,1)`: `x_(L+1) = 0`, `x_(L+2) = 1`, then all one. A finite preimage has width
exactly `L-1` because the left edge moves one cell per step. If `x_(L-1) = 1` and `x_L = 0` then
`x_L = y_(L-1) XOR (x_(L-1) OR x_(L-2)) = y_(L-1) XOR 1`, so `y_(L-1) = 1`. Checked on all
`y`, `L <= 18`, zero violations.

**Lemma 2 (merge absorption, asymptotic two-to-one).** Let `x^0, x^1` be the two candidate preimages
of `y`. If `(x^0_(m-1), x^0_m) = (x^1_(m-1), x^1_m)` then `x^0_n = x^1_n` for all `n >= m-1`. The pair
`((x^0_(m-1), x^0_m), (x^1_(m-1), x^1_m))` evolves under `y_m` by `(p,q) -> (q, y_m XOR (p OR q))` in
each component; from the starts `((0,b),(1,1-b))`, `b = y_1`, exactly 10 unmerged states are
reachable, two of which merge on either input, and the unmerged transition matrix has
characteristic polynomial `x^6 (x^4 - 2x^3 + x^2 - 2x + 2)`, spectral radius `lambda = 1.695621`.
Hence at most `c lambda^L` rows of width `L` have exactly one finite preimage; the rest of
`F(Fin_(L-1))` consists of rows with two, so `|F(Fin_(L-1))| = 2^(L-3) + O(lambda^L)`.
*Proof.* Absorption: both components obey the same recursion with the same input from the same
state. The automaton is finite and listed in `backward-tree_merge.log`; the count of unmerged words
of length `n` is a sum of entries of `M^n`, bounded by `c lambda^n`. Since `|Fin_(L-1)| = 2^(L-2)` is
the total in-degree, `#(in-degree 2) = (2^(L-2) - #(in-degree 1))/2`.

**Lemma 3 (no finite-valued wall state).** Let `m >= 1` and `q in {0,1}^m` satisfy `C_k(q) = 1` for
all `k` with `2k+2 <= m`. For every `w >= m+2` some row of width `w` with `x_1..x_m = q` satisfies
`C_0 = ... = C_(floor((w-3)/2)) = 1`, i.e. survives `floor((w-1)/2)` conditions. Therefore no
statement "`q(x)` in a finite set, width `> f(q(x))` implies `(L1)` fails within `B` steps" holds
for any `B`.
*Proof.* By the halving lemma `C_k = x_(2k+2) XOR G_k(x_1..x_(2k+1))`. Fix `q`, choose the odd
positions above `m` freely, set `x_(2k+2) = 1 XOR G_k` for each `k` with `m < 2k+2 <= w-1`, and
`x_w = 1`. The conditions with `2k+2 <= m` hold by hypothesis. With finitely many states,
`w > max f` gives the uniform bound `B`, contradicted once `floor((w-1)/2) > B`.

**Correction.** `PROOF-STATE-CAPSULE.md` section 2 and `RESULTS-FORWARD-BOUNDARY-CENSUS.md` say
the forward map on finite rows is "exactly two-to-one, the two preimages differing only in the
boundary-adjacent cell". Both clauses are false as stated: in-degrees 0, 1, 2 all occur
(`86, 20, 22` at `L = 8`; `96266, 4076, 30730` at `L = 18`), and the two candidates always differ
at position 2 as well (`x_2 = y_1 XOR alpha`). The true statement is step 1 on `{0,1}^N` and
Lemma 2 on `Fin`.

## What was computed

All under `r-structure/theory-s3/scripts/`, each run with
`uv run --no-project --with numpy python <script>`, exit 0.

- `backward-tree_structure.py 18 24`, log `backward-tree_structure.log`. A: in-degree table
  `L = 2..18`, criterion and E1 checks PASS, `y_(L-1) = 0` with a finite preimage: 0 cases. B:
  seed profile `N_w(k)` against distinct-row profile `D_w(k)` and the final plateau's merge classes,
  `w = 4..24`. C: `S_q(w)`, the maximal survival of width-`w` rows with wall window `q`, `m = 4, 6`,
  `w <= 24`: every window reaches 19 or 20 at `w = 24` (18 to 21 at `w = 23`) against the floor 11; no window dependence.
- `backward-tree_merge.py 14`, log `backward-tree_merge.log`. D: `|F^t(Fin_w)|`, `t <= 3w`,
  `w <= 14`: all seeds collapse to about `2^(0.6 w)` distinct tails (`25, 63, 151, 361` at
  `w = 8, 10, 12, 14`), still slowly falling at `3w`. E: the joint automaton, its 10 states,
  characteristic polynomial, radius `1.695621`, unmerged-word counts `n <= 20`. F: survivor merge
  times, first merge at `t = 1` for every `w = 6..14`.
- `backward-tree_depth_dfa.py 5 10`, log `backward-tree_depth_dfa.log`. Cascade NFA for `J_t` and
  `I_t` (without `(L1)`), `t = 1..5`: reachable subsets `9, 72, 641, 9041, 145520` (`I_t`) and
  `4, 18, 64, 422, 3378` (`J_t`), distinct residuals `6, 37, 353, 4564, 52356` and
  `3, 12, 44, 259, 1510`; accepted-word counts equal the direct image census at every width, PASS.
- `backward-tree_hc5_census.py 40`, log `backward-tree_hc5_census.log`. Hard-core levels are the
  Fibonacci numbers `3..17711`, and every hard-core row of Table 2 of
  `RESULTS-FORWARD-SURVIVOR-W40.md` is reproduced. New: hc5 level counts `3, 5, 8, 12, 18, ..., 7301`
  at `L = 4..40`; `free_hc5(w)` for `w = 12..40` is
  `0 1 2 2 4 2 2 1 8 2 6 2 4 2 5 3 3 5 5 5 4 6 6 6 5 8 6 6 6`, maximum 8 at `w = 20` and `w = 37`.
