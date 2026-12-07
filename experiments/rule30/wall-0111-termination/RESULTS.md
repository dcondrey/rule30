# Termination at the 0111 wall: visit budgets, producers and candidate ranks

Dated 2026-10-07. Setting as in `../bare-wall-return/RESULTS.md`: the right row is an integer `y >= 0`
(cell `j` in bit `j - 1`, the wall cell 0 is the drive), `U_b(y) = ((y << 1) | b) ^ (y | (y >> 1))`,
`G = U_1 U_1 U_1 U_0`, `H = {y : y mod 32 in {8, 16, 24}}`, `G(y) mod 2 = 1_H(y)`. Target (Z): every
finite `y` has `G^k(y)` in `H` for only finitely many `k`. A seed is certified at block `e` when the
20-prefix of `G^e(y)` lies in `S20` or its `(13 + 7m)`-prefix lies in `C_m`; certified seeds have no
H-visit from block `e` on (`../safe-invariant/RESULTS.md` section 1).

## 0. Pre-registration (written before any experiment below was run)

**E1, the visit budget `B(r)`.** `V(y)` = number of `k >= 0` with `G^k(y)` in `H`, counted up to
certified entry, so each value is proved, not observed. `B(r) = max V(y)` over `y < 2^r`. An H-visit at
block `k` is a bad sample at block `k + 1`, and a bad sample at block 0 (odd `y`) is not a visit, so
`V(y) = N(y) - (y mod 2)` with `N` the bad-event count of `../entry-descent/adv_budget.py`. Hypothesis
H1: `B(r) <= 2r` for every `r <= 22`. Killed by one seed of width `r` with more than `2r` visits.
`B(r)` finite for every `r` is equivalent to (Z), so the table reduces nothing; it is recorded for the
origin of the extremal seeds' visits.

**E2, candidate ranks on the return table.** The return table is every first return `h -> h'` (gap `tau`)
on the orbit of every seed `y < 2^22` up to certified entry. A candidate rank survives only if it
strictly decreases on every entry of the table; it is killed by the first violating return, which is
stored as a replayable witness. Each candidate reads beyond 49 cells or is global, and none is among the
fifteen refuted ranks of `../bare-wall-return/` section 3 or the lemmas of `../entry-descent/` section 3.
Candidates:
- R1, producer reach `rho(h)`: the deepest cell `j` of `h` (cells beyond the width included, up to
  `4 tau + 5`) whose flip changes whether `G^tau` of the row lies in `H`;
- R2, pumped-language match `eta(h)`: the length of the longest prefix of `h` that is a prefix of a word
  of `P* (Q_A H_A + Q_B H_B)`;
- R3, frontier slack `width(h) - rho(h)`;
- R4, lexicographic `(rho(h), eta(h))`.

**E3, producer reach.** Hypothesis H3: every first return is produced near the wall, `rho(h) <= 49` on
every return of the table. Killed by one return with `rho(h) > 49`. The distribution of `rho(h)` against
`width(h)` and `tau` is reported either way.

**E4, finiteness of the row.** Hypothesis H4: rows with random infinite tails settle like finite ones:
of 1,000 rows with independent fair random cells, at least 99 percent have no H-visit in blocks
1,000 to 2,000. Killed if more than 10 of them have one. If killed, any proof of (Z) must use that the
row is finite, and no proof whose obligations quantify over arbitrary infinite tails can close. A
finite simulation is evidence about these rows, not a statement about all infinite rows.

Added after the runs above, with no kill criterion: the random-row control for E3 (`e3_null.py`,
including its split by gap, chosen after the unsplit histogram was seen), the periodic rows of E4
(`e4b_periodic_tails.py`), the like-for-like finite comparison for E4 (`e4_finite_compare.py`), the
gap analysis of the extremal seeds (`e1_extremal.py`) and the cross-check of `B(r)`
(`check_budget_crossref.py`). They are descriptive.

## 1. Verdict

**(c): nothing new is proved; (Z) remains open. Two candidate ranks (producer reach and frontier slack)
and the near-wall producer hypothesis are refuted with replayable witnesses; a third registered
candidate was degenerate.** The strongest proved statements are unchanged from
`../safe-invariant/` (every seed of width at most 28 settles) and `../entry-descent/` (every `P^m z` with
`z < 2^24` settles). Two seemingly larger classes reduce to these at once and are not claimed as new:
a seed agreeing with a certified seed `p` on its first `W + 4e` cells (window `W`, entry block `e`)
inherits the certificate, since cells `1..W` after `e` blocks read only cells `1..W + 4e`; that is
section 1 of `../safe-invariant/RESULTS.md` restated. A seed whose first 20 cells are zero is in `S20`
at block 0.

## 2. The visit budget B(r) (E1)

**`B(r)` for `r = 0..24` is 0, 1, 1, 2, 7, 7, 7, 9, 9, 9, 10, 16, 16, 16, 17, 19, 19, 29, 30, 30, 30,
34, 34, 34, 35, and H1 (`B(r) <= 2r`) survives to width 24.** `e1_budget.py` runs every `y < 2^24` to
certified entry (latest entry block 241); each value is a maximum of proved counts. Per seed,
`V(y) = N(y) - (y mod 2)` and the entry block agree with the separately written
`../entry-descent/adv_budget.py` arrays for all `2^22` seeds below `2^22` (0 mismatches), and
`check_independent.py` reproduces `B(r)` for `r <= 14` with a plain-list simulator and a certificate
rebuilt from word strings. A second check from the separately stored per-width maxima of
`../entry-descent/adv_budget_W26.json` (`check_budget_crossref.py`: the maximum of `V` is `maxN - 1`
exactly when every argmax seed is odd) agrees at every width up to 24 and gives `B(25) = 37` and
`B(26) = 42`, which rest on that one implementation. The ratio `B(r)/r` is largest at `r = 4` (7 against 8; seed 15, visits at
blocks 9, 12, 15, 29, 32, 68, 71) and is 35/24 at `r = 24`. `B(r)` finite for every `r` is equivalent to (Z), so the table is
evidence about growth, not a reduction.

**The extremal seeds examined spend most of their visits in the 28-block motif and splice in one
recurring non-motif segment.** For the argmax seed at each width 11 to 24 (`e1_extremal.py`), the share of
return gaps lying in maximal runs of the cyclic gap word `(3, 10, 2, 10, 3)` is between 22/29 (0.76) and
15/15 for widths 11 to 14 and 17 to 20, and 23/33 or 23/34 (about 0.68) for widths 21 to 24, except at
widths 15 and 16, whose extremal seed 30442 has none: its gaps are
`2, 6, 3, 29, 3, 2, 6, 3, 12, 2, 10, 3, 21, ...`. The width-24 extremal seed 9105893 runs three motif
periods and then the segment `29, 3, 2, 6, 3, 12, 2, 10, 3` of seed 30442 before two more motif
periods, so the 14 argmax seeds examined are built from a few reused gap segments.

## 3. Candidate ranks (E2): the two real candidates are killed, and one was degenerate

The return table holds 6,044,106 first returns from every seed `y < 2^22` (`scratch/e1_returns.npz`). A rank
must strictly decrease from `h` to the next H-state `h'`. Each of R1 to R4 is non-decreasing on seed 15, return
from block 9 (width 40, `rho = 6`, `eta = 2`) to block 12 (width 52, `rho = 7`, `eta = 2`), the first
witness in seed order:

| rank | value at block 9 | value at block 12 | fate |
|---|---|---|---|
| R1 `rho` (producer reach) | 6 | 7 | killed, rises |
| R2 `eta` (pumped-language match) | 2 | 2 | degenerate: 2 on all of `H` |
| R3 `width - rho` | 34 | 45 | killed, rises |
| R4 `(rho, eta)` lexicographic | (6, 2) | (7, 2) | same order as R1 |

The witnesses are in `e2_ranks_S22.json` (`rank_witnesses`) and are re-derived from definitions by
`check_independent.py`.

**R2 was not a candidate, and R4 is R1.** Every `h` in `H` has cells 1 to 3 equal to 0. `P` and `Q_A`
have cell 2 equal to 1, so no `P` block matches and `Q_A` matches one cell, while `Q_B = 001...` matches
exactly two. Hence `eta(h) = 2` on all of `H`: R2 reads three cells and is excluded in advance by the
49-cell shared-prefix result of `../bare-wall-return/`, and R4 orders exactly as R1. It is recorded as a
registration error, not as a refuted rank, and no replacement was registered after the fact. Only R1
and R3 were real tests.

## 4. Producer reach (E3): returns are produced like those of random rows

**H3 is killed: the next return can be decided by a cell deeper than 49.** Seed 2224 (width 12) is in
`H` at block 0 and next at block 36; flipping cell 65 of the block-0 row (beyond its width, inside the
zero tail) changes whether block 36 is an H-visit (`rho = 65`, re-derived by `check_independent.py`).
Over the whole table the largest reach is 105, and 28,140 returns have `rho(h)` beyond the width of
`h`: their next visit depends on cells of the zero tail.

**Reach shows no producer signature: per gap, the chains match random H-rows.** `e3_null.py` draws
random rows of `4 tau + 40` cells in `H` whose first return is at exactly `tau` (3,000 per `tau`). The
share of returns whose deciding cell lies within 11 cells of the cone edge `4 tau + 5`, chains against
null, is 1.0 against 1.0 at `tau = 2` and 3, 0.018 against 0.014 at `tau = 6`, 0.0016 against 0.002 at
`tau = 8`, and 0 against 0 for `tau = 10, 12, 14`; the median slack `4 tau + 5 - rho` is 8, 10, 15, 21, 27, 35, 39
on the chains and 8, 10, 15, 21, 28, 36, 39 on the null for those `tau`.
The all-gaps histogram, which peaks at slack 8 to 11, is dominated by the 4.76 million returns with
`tau <= 3` and is not evidence of a far-reaching producer. So the cells that decide a return are not
a near-wall motif (H3 fails) and not an anomalously deep channel either: single-flip sensitivity
cannot tell a long A-stay chain from a random row with the same gap. A producer description, if one
exists, has to be a property of the whole row that this statistic does not see, for example the
correlation between successive returns' deciding cells, which nothing here measures.

## 5. Rows with infinite tails (E4)

**H4 survives: rows with random or periodic infinite tails settle like finite seeds.** Of 1,000
rows with independent fair cells (`e4_infinite_tails.py`, simulated exactly on cells 1 to 64 through
block 2,000), none has an H-visit in blocks 1,000 to 2,000 and all are certified, the latest at block
77; the mean certified block is 12.06 and the mean number of visits 2.26. For the 2,097,152 finite
seeds of exact width 22 the mean entry block is 12.18 and the mean `V` 2.26, and over 200 random
subsamples of 1,000 of them the maximum entry block has median 95 (range 71 to 202; at most 77 in 9
percent), so the random rows' maximum of 77 is within the finite seeds' spread (`e4_finite_compare.py`). Of the 2,046 periodic rows `w^infinity` with `|w| <= 10`
(`e4b_periodic_tails.py`), none has a visit in blocks 1,000 to 2,000, and all but one are certified;
the exception is `P^infinity` (`w = 50`, period 7), which is exactly periodic and never visits `H`.
No difference between the zero tail and these infinite tails is visible at this sample size, and
nothing found here forces a proof to use the finiteness of the row. These
are finite simulations of particular rows; they say nothing about all infinite rows, and the cyclic
proof shape (finitely many window families with arbitrary tails) still meets the obstruction of
`../bare-wall-return/RESULTS.md` section 3: at windows 20 and 32 the window graphs contain cycles
through bad states, so obligations of the form "this window with any exterior" cannot close, and any
progress thread must use which exterior sequences real rows can produce.

## 6. The remaining gap

(Z) is equivalent to: every finite seed has finitely many H-visits during its single stay in the
component `A` (`../bare-wall-return/`). A rank must decrease across returns while the row grows by
`4 tau >= 8` cells, must read beyond 49 cells, and, by sections 3 and 4, cannot be built from the
reach of single-cell sensitivity. The long chains are
spliced from a few reused gap segments, chiefly the 28-block motif; what ends a motif run is not
identified, and that is the step a producer-based proof would need: a quantity that each motif
period consumes and no quiet stretch restores.

## Reproduction

```
uv run --offline --no-project --with numpy python -B e1_budget.py 24 22
uv run --offline --no-project python -B e1_extremal.py
uv run --offline --no-project --with numpy python -B e2_ranks.py 22
uv run --offline --no-project --with numpy python -B e3_null.py 3000 7
uv run --offline --no-project --with numpy python -B e4_infinite_tails.py 1000 2000 20261007
uv run --offline --no-project --with numpy python -B e4b_periodic_tails.py 10 2000
uv run --offline --no-project --with numpy python -B e4_finite_compare.py 200 1
uv run --offline --no-project --with numpy python -B check_independent.py 14
uv run --offline --no-project python -B check_budget_crossref.py
```
`scratch/e1_returns.npz` (the return table and per-seed `V`, entry block) is regenerated by `e1_budget.py`.

# Part II. The never-settling set

`N` is the set of right rows `x in {0,1}^{1,2,...}`, finite or infinite, with infinitely many H-visits.

## 7. Pre-registration for part II (each entry states when it was written)

**E5, rows periodic in time.** A row with `G^n(x) = x` gives a space-time diagram whose columns are
`q = 4n` periodic in time. Writing columns as words on the cycle `Z_q` and `s` for the shift
`s(c)(t) = c(t + 1)`, the rule `x_j(t+1) = x_(j-1)(t) XOR (x_j(t) OR x_(j+1)(t))` reads
`b OR c = s(b) XOR a` for consecutive columns `a, b, c`, so `c = (r AND NOT b) OR F` with
`r = s(b) XOR a`, `F` any subset of `b`, and the pair `(a, b)` is admissible only if `b` is a subset of
`r`. An infinite admissible column sequence starting at the drive column is the same thing as an
infinite row with `G^n(x) = x`. Hypothesis H5: no such row with `n <= 10` has an H-visit (the earlier
check in `../bare-wall-return/adversary/adv_periodic_rigidity.py` covers `q <= 16`). Killed by one explicit
row, eventually periodic in space, whose exact evolution over `n` blocks returns it to itself on a
prefix long enough to contain one spatial period past the preperiod, and which visits `H`.

**E6, rows with bounded visit gaps (registered after E5 for `n <= 8` was run, before any E6 run).**
For a gap bound `D` and horizon `T`, the instance `GAP(D, T)` asks for a row (its first `4T + 5` cells
decide every visit at blocks `0..T`) with an H-visit in every block window `[k, k + D]`,
`0 <= k <= T - D`. If `GAP(D, T)` is satisfiable for every `T`, the nested nonempty closed sets give, by
compactness, a genuine infinite row with all gaps at most `D`, so `N` is nonempty. If `GAP(D, T)` is
unsatisfiable for one `T`, no row, finite or infinite, has eventual visit gaps at most `D` (apply it to
`G^k(x)`). Hypothesis H6(D): `GAP(D, T)` is satisfiable for every `T <= 400`, tested for
`D = 10, 12, 16, 20, 29, 36` (10 is the largest gap of the 28-block motif, 29 and 36 occur in the
extremal chains). Killed for that `D` by an unsatisfiable instance, which is then a proof for that `D`.
Satisfying rows are re-checked by exact simulation with `wlib.G`.

**E7, time-periodic rows by SAT (registered after the first E6 instances, before any E7 run).** E5's
enumeration cannot reach the 28-block motif's period `q = 112`. `e7_periodic_sat.py` encodes columns
`c_1 .. c_(M+1)` on `Z_q` with the rule at every column `j = 1..M` and every `t`, the closure
`c_M = c_(M-p)`, `c_(M+1) = c_(M-p+1)` (so repeating columns `M-p+1..M` gives an infinite admissible
sequence), and a one in `c_1` at some `t = 0 mod 4`. A model is an infinite row, eventually periodic
in space with preperiod `M - p` and period `p`, with `G^(q/4)(x) = x` and infinitely many H-visits.
Hypothesis H7: no model exists for `n = q/4` in `{9, ..., 32}`, `M <= 48`, `p <= 24`. Killed by one
model, re-checked by exact evolution of a long prefix with `wlib.G` (cells `1..L - 4n` of `G^n(x)` equal
those of `x`, and the visits occur). Unsatisfiable instances say nothing beyond their `(n, M, p)`.

**E8, what the 28-block motif consumes (registered before any E8 run).** `MOTIF(m, w)` asks for a
finite seed of width at most `w` whose H-visits in blocks `0..28m + 1` are exactly
`1 + {0, 10, 13, 16, 26} + 28i` (`0 <= i < m`, the rotation the E6 solver produced), i.e. `m` full motif
periods from block 1. `w_min(m)` is the least `w` for which it is satisfiable, found by increasing `w`.
Hypothesis H8: the motif consumes seed cells at a positive rate, `w_min(m) >= w_min(1) + c (m - 1)` with
`c >= 1` for `m <= 6`. Killed if `w_min(m)` stops increasing in `m` (two consecutive equal values for
`m >= 3`), which would mean a fixed finite seed can carry ever more periods. The finite values are
evidence about the mechanism, not a proof for any `m` beyond those computed.

**E9, time-periodic near-wall strips (registered after an unregistered exploratory probe
showed the pattern, before the recorded runs).** `STRIP(n, M)`: columns `c_1 .. c_(M+1)`
on `Z_q`, `q = 4n`, the rule at `j = 1..M` and every `t`, and a one in `c_1` at some `t = 0 mod 4`; no
closure, column `M + 1` free. Unsatisfiable means: no row, finite or infinite, whose first `M + 1`
cells repeat with period `n` blocks from some block on has an H-visit in that regime. `M_n` is the least
such `M`. Hypothesis H9: `M_n <= 80` for every `n <= 32`. Killed by an `n` with `STRIP(n, 80)`
satisfiable. Each `M_n` is a finite proof for its own `n` only; the all-`n` statement is not claimed.
`check_e9.py` recomputes `M_n` for `n <= 6` by layered enumeration of column pairs, without a solver.

*Amendment to E8 (before any result was used).* As registered, `MOTIF(m, w)` constrained blocks
`0..28m + 1`; block `28m + 1` is the first visit of the next period, so the instance demanded that the
motif stop after exactly `m` periods. The horizon is amended to blocks `0..28m`, which leaves block
`28m + 1` free; the runs under the registered horizon are superseded and not
reported. Hypothesis and kill criterion are unchanged.

*Amendment to E9 (before the results were written up).* Within a block, cell `j` at time `4k + s`
depends on cells up to `j + s` at time `4k`. `STRIP(n, M)` needs columns `1..M+1` periodic at every
time step, which holds when the first `M + 4` cells repeat with period `n` at block times; repetition
of the first `M + 1` cells at block times makes only columns `1..M - 2` periodic. The class E9 speaks
about is therefore stated in column terms, or as the first `M_n + 4` cells at block times.

**E10, cycle lengths in the window-20 graph (registered after E9 for `n <= 24`, before any E10 run).**
A closed walk of length `n` through a state with `x_1 = 1` in the window-`L` graph, repeated forever,
makes cells `1..L + 4` periodic at block times, hence columns `1..L + 1` periodic at every step, so
`STRIP(n, L)` is satisfiable and `M_n > L`. Prediction P10: at `L = 20` no closed walk of length
`n` in `{1, 2, 4, 5, 7, 8}` (where `M_n <= 20`) passes through a bad state. `e10_window_cycles.py`
builds the window-20 graph from scratch with vectorised `U_b`, finds its strongly connected components,
and propagates walks from every bad state in a nontrivial component for `n <= 18`. Killed (meaning a
bug on one side) by any closed bad walk of a predicted-absent length. The lengths that do occur are
reported.

## 8. What the definitions give about `N`

**`N` is invariant under `G` in both directions, is a `G_delta` set, and is not dense.** `x` and `G(x)`
have the same visits shifted by one block, so `x in N` iff `G(x) in N`. `N` is the set of rows lying in
infinitely many of the clopen cylinders `{x : G^k(x) in H}`, a countable intersection of open sets.
It misses every cylinder contained in `lift(S20)` or in some `C_m`, so it is not dense.

**No uniform entry bound into the certified sets exists, whatever `N` is, so compactness cannot
finish (Z) by that route.** The relay row `P^infinity` is fixed by `G` (block lemma of
`../safe-invariant/RESULTS.md` section 2), has no H-visit, and never lies in `lift(S20)` or any `C_m`
(`e4b_periodic_tails.json`, the one uncertified periodic row). So the certified set is not entered by
every row, and the closed sets "not certified by block `K`" all contain it. If `N` were empty, (Z)
would follow at once, since finite rows are rows, with no compactness step. A window whose graph has no
closed walk through a bad state would give a uniform visit bound for all rows; section 3 of
`../bare-wall-return/RESULTS.md` exhibits such walks at windows 20 and 32, and section 11 shows when a
window of this kind exists.

## 9. Rows periodic in time do not visit H (E5, E7, E9)

**No row, finite or infinite, with `G^n(x) = x` for some `n <= 9` visits `H`: H5 survives for `n <= 9`
(`n = 10` was not run; E9 covers it with `M_10 = 22`).**
`e5_time_periodic.py` enumerates every admissible column 1 with a one at a zero phase and searches
the column pairs depth first until a pair repeats, with memoised dead pairs. For `n = 1..9` the search
is exhausted without a repeat (10,860,481 candidate columns and 17,123,616 pairs at `n = 9`). In a
finite pair graph an infinite admissible sequence must repeat a pair, so exhaustion is a proof for
each `n`. `check_e5.py` recomputes it for `n <= 6` as a greatest fixed point over breadth-first
reachable pairs, with columns as tuples checked cell by cell: no surviving column 1 with a visit, and
in the sanity mode with all column-1 words the only survivor is `(01)^(2n)` for `n <= 4`, which is the
earlier rigidity result.

**E9: for every computed period, a strip of bounded width already excludes visits.** `M_n` is the
least `M` with `STRIP(n, M)` unsatisfiable (`e9_strip_sat.py`, CaDiCaL):

| `n` | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 18 | 20 | 24 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `M_n` | 2 | 9 | 22 | 9 | 8 | 22 | 8 | 11 | 22 | 22 | 27 | 31 | 29 | 26 | 30 | 26 | 25 | 56 | 32 |

So for each listed `n`: no row, finite or infinite, whose columns `1..M_n + 1` are periodic with period
`n` blocks from some block on (in particular whenever its first `M_n + 4` cells repeat with period `n` at
block times from then on) has an H-visit in that regime, and a finite row with this property settles. The
values respect divisibility (`M_n <= M_(kn)`, since an `n`-periodic strip is `kn`-periodic), as they
must. Evidence level: `check_e9.py` recomputes `M_n` for `n <= 5` by layered enumeration of column
pairs, with no solver, and agrees (2, 9, 22, 9, 8); `check_e9_glucose.py` re-solves `STRIP(n, M_n - 1)`
(satisfiable, model checked cell by cell) and `STRIP(n, M_n)` (unsatisfiable) with Glucose 4 for every
listed `n`. For `n >= 6` the unsatisfiable side is two solvers agreeing, with no checked refutation
certificate. Each `M_n` is a statement about its own `n`; nothing here bounds `M_n` for all `n`, and
`M_20 = 56` shows it is not monotone in a useful way. H9 (`M_n <= 80` for `n <= 32`) survives for
the listed `n`; `n = 17, 19, 21..23, 25..27, 29..31` were not run, and the runs for `n = 28` and `n = 32` were stopped
unfinished after about 40 minutes, so `M_28` is unknown.

**E7 adds closure and finds nothing either.** 40 instances of the eventually-space-periodic encoding,
`n` in `{7, 8, 9, 10, 12, 16, 28}` with `M` from 30 to 48 and spatial period `p <= 14`, are all
unsatisfiable (`e7_periodic_sat.json`); the sanity runs without the visit clause recover `P^infinity`
at `n = 1` and `n = 28` (`e7_sanity_nobad.json`). Only `n = 12` at `M = 30` and the `n = 28` instances
are not already implied by E9. E7 covered a part of its registered range (`n <= 32`, `M <= 48`,
`p <= 24`), so H7 neither survives nor dies as registered.

**Consequence for `N`.** A row in `N` never settles into a near-wall regime that is periodic in time
with one of the listed periods on the listed widths. The finite seeds' motif runs, whose first 18 to 22
cells repeat for a few periods, are not contradicted: a finite run is not an eventual regime.

## 10. Bounded visit gaps (E6): satisfiable as far as run

`GAP(10, T)` is satisfiable for `T = 20, 40, 80` (`e6_gap_sat.json`, 0.5 s, 3 s and 330 s), and each
model, re-simulated with `wlib.G`, has every gap at most 10. The `T = 80` model is a finite seed of width
96 whose visits are the 28-block motif from block 1 (gaps `10, 3, 3, 10, 2` repeated). Only `D = 10`
and `T <= 80` were run; the registered `D` values and `T <= 400` were not reached at this solver cost,
so H6 neither survives nor dies as registered, and no instance proves anything about `N`.

## 11. Cycle lengths in the window-20 graph (E10): an independent match with E9

**P10 holds, and the match is exact in both directions for `n <= 18`.** `e10_window_cycles.py` rebuilds
the window-20 graph with vectorised `U_b` over all `2^24` rows and recovers the two nontrivial
components of `../bare-wall-return/` exactly (`A`: 14,179 states, 1,619 with `x_1 = 1`; `B`: 44 states,
15 bad). Closed walks through bad states occur in `A` at lengths 10, 11, 12, 13, 14, 16, 17 and 18 and
in `B` at 3, 6, 9, 12, 15 and 18, and at no length in `{1, 2, 4, 5, 7, 8}`. Every length that occurs has
`M_n > 20` in the E9 table (`n = 17` was not computed there), and every computed `n <= 18` with
`M_n > 20` occurs. So the strip computation predicts the window graph's bad cycle lengths, which
`STRIP(n, 20)` only bounds from above. The shortest bad cycle in `A` has length 10, the longest gap of
the 28-block motif.

**A sandwich between strips and window cycles.** A closed walk of length `n` through a bad state in the
window-`L` graph, repeated, gives columns `1..L + 1` periodic with the rule at `j <= L`, so `STRIP(n, L)`
is satisfiable. Conversely a model of `STRIP(n, L + 3)` has columns `1..L + 4` periodic with the rule at
`j <= L + 3`, and since cell `j <= L` after one block reads only cells up to `L + 4`, its 20-prefixes and
exteriors at block times form a closed walk of length `n` through a bad state at window `L`. Hence
`M_n >= L + 4` forces length `n` to be present at window `L`, and presence forces `M_n >= L + 1`. At
`L = 20` this makes E10 a two-sided test, and it passed: `n = 11..16, 18` (`M_n >= 24`) must be present
and are; `n = 1, 2, 4, 5, 7, 8` (`M_n <= 20`) must be absent and are; `n = 3, 6, 9, 10` (`M_n = 22`) are
not decided by the sandwich and are present; and `n = 17` being present gives `M_17 >= 21` with no
solver.

**A single recurrence is already a closed walk.** If on any row the `L`-prefix at block `k` equals the
`L`-prefix at block `k + n` and some block in between is bad, the prefixes in between are a closed walk of
length `n` through a bad state at window `L`, so `M_n > L`. For every `L >= M_n` such a recurrence never
happens on any row, finite or infinite. Seed 12002928, whose H rows at blocks 66 and 122 share 49 cells
with ten bad blocks between (`check_recurrence.py`), gives `M_56 >= 50` without a solver, so
excluding recurrences of gap 56 needs windows of at least 50 cells.

**Compactness over the strip width.** `M_n` is finite exactly when no row with `G^n(x) = x` visits `H`:
if every `STRIP(n, M)` is satisfiable, the nested nonempty closed sets of `q`-periodic column sequences
have a common point, which is such a row. So the time-periodic exclusion holds for every `n` in the E9
table, at the evidence level stated there. And some finite window graph has no closed walk through a bad
state exactly when `sup_n M_n` is finite: if `M_n <= W` for all `n`, no bad closed walk exists at window
`W`, and if window `L` has none, every `M_n <= L + 3`. In that case every row has at most as many bad
samples as the graph has states, `N` is empty and (Z) holds for all rows, and that is precisely the case
in which a cyclic proof over window obligations exists. The bad cycles at window 32 give `M_n >= 33` for
some `n`, and `M_20 = 56` makes length 20 present at every window up to 52 (`M_20 >= L + 4`), so no
window of at most 52 cells works.

**What this means for the obligations and producers of the reviews.** At window `L`, a self-regenerating
producer (a left window from which some continuation returns to itself through `H`) is the same thing as
a closed walk through a bad state, which the sandwich ties to `M_n`. The backward producer sets as
separate objects (windows from which `H` is reachable within `j` blocks) were not built; the closed-walk
characterisation above replaces the regeneration question they were meant to answer. A cyclic proof
whose obligations are windows with arbitrary exteriors has back-links along the bad closed walks, so its
progress has to come from which recurrences real rows can make, and the recurrence statement above is
the only such progress available here.

## 12. How many seed cells the motif needs (E8)

**The least width carrying `m` exact motif periods from block 1 is 12, 12, 20, 21 and 26 for
`m = 1..5`** (`e8_motif_width.py`, each instance re-simulated with `wlib.G`; witnesses 2125, 2125,
1038437, 2033997, 63664387). `check_e8.py` recomputes `m = 1..4` by exhaustive simulation of every seed
below `2^21` and agrees (12, 12, 20, 21). The run was stopped after `m = 5`. H8 as worded
(`w_min(m) >= w_min(1) + (m - 1)`) is false at `m = 2`, since seed 2125 carries two periods at width 12,
while its registered kill criterion (two equal consecutive values for `m >= 3`) did not fire; the
mismatch between the hypothesis and its criterion is a registration error. The values say that each
further period has so far cost between 0 and 8 more seed cells, about 3.5 per period on average from
`m = 1` to `m = 5`. This measures how the visit budget grows with width; it is not a separation
between finite and infinite rows.

## 13. Verdict of part II

**(c) again; (Z) is open.** The answer to "is `N` nonempty among genuine rows" is: **undecided, and no
explicit row in `N` was found.** What is now excluded:

- every row with `G^n(x) = x`, `n <= 9`, from visiting `H` (exhaustive, section 9);
- every row whose columns `1..M_n + 1` become periodic with period `n` blocks, for each `n` in the E9
  table, from visiting `H` in that regime (SAT, two solvers; enumeration for `n <= 5`);
- every row with `G^n(x) = x` for each `n` in the E9 table, by compactness over the strip width;
- on every row, a recurrence of the `L`-prefix after `n` blocks with a bad block between, for every
  `L >= M_n` (section 11); at window 20, bad closed walks of length 1, 2, 4, 5, 7 or 8.

So a row in `N`, if one exists, recurs on bad `L`-prefixes only at gaps `n` with `M_n > L`, for every
`L`, while it must keep returning to `H`. The
separation property of finite rows is therefore not reached: no property of rows in `N` is known, because no row in
`N` is known. The remaining gap is unchanged in substance from section 6 and sharper in form. If
`sup_n M_n` is finite, `N` is empty and (Z) follows for all rows; if it is infinite, every window graph
keeps bad closed walks, and (Z) needs an argument that a finite row cannot keep making recurrences at
the gaps that remain open at its window, or `N` contains rows that do. The computed values (2 to 56,
with `M_20 = 56` and `M_56 >= 50`) do not show which.

## Reproduction of part II

```
uv run --offline --no-project python -B e5_time_periodic.py 7 300000
uv run --offline --no-project python -B e5_time_periodic.py 9 30000000 8
uv run --offline --no-project python -B check_e5.py 6 bad
uv run --offline --no-project python -B check_e5.py 4 all
uv run --offline --no-project --with python-sat python -B e6_gap_sat.py 10 20 40 80
uv run --offline --no-project --with python-sat python -B e7_periodic_sat.py nobad 1 10 7 28 30 7
uv run --offline --no-project --with python-sat python -B e8_motif_width.py 1 1 400   # then m = 2..5 from the previous w
uv run --offline --no-project --with python-sat python -B e9_strip_sat.py 80 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 18 20 24
uv run --offline --no-project --with numpy --with scipy python -B e10_window_cycles.py 18
uv run --offline --no-project python -B check_e9.py 5 30
uv run --offline --no-project --with python-sat python -B check_e9_glucose.py
uv run --offline --no-project --with numpy python -B check_e8.py 21
uv run --offline --no-project python -B check_recurrence.py 12002928 66 122
```
`e7_periodic_sat.json` collects the E7 instances run with `e7_periodic_sat.py n M p ...` (listed in the file).
