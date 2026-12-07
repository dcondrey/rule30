# Period two under the right-seed bridge: decision

Dated 2026-10-09. Artifacts in `period2/` (code, logs). Catalog records cited by id are in
`data/research-metadata/rule30_research_db.jsonl`.

## Target and bridge

Rule 30 `x_i(t+1) = x_(i-1)(t) XOR (x_i(t) OR x_(i+1)(t))`, lone seed, centre column `c`. Period two is excluded when
for every onset `T` and every `w in {00, 11, 01, 10}` the tail of `c` from `T` is not `w^inf`. The bridge
(`r30-rsm-eventually-periodic-traces-safe`) reduces each `w` to

  (Aux_w) for every finite right seed `y`, the masked response `h(t) = (1 XOR c(t)) x_1(t)` of the half-line driven
  by `x_0 = w^inf` from `y` is eventually periodic,

because an eventually periodic `h` makes column `-1` eventually periodic, left permutivity then makes every column
`i <= -1` periodic from one time with one period, and the left edge of a finite configuration, which advances one
cell per step, contradicts that. (Aux_w) is sufficient for the exclusion of `w` and strictly stronger than it: a seed
whose response never settles refutes (Aux_w) without producing a finite configuration whose centre column is `w^inf`.

## Verdicts

| `w` | (Aux_w) | argument | status |
|---|---|---|---|
| `11` | holds | `c == 1` kills the mask: `h == 0` | tail excluded (also `72eeb498d347f11a`) |
| `00` | holds | `x_1(t+1) = x_1(t) OR x_2(t)` under `c == 0`: `x_1` monotone, eventually constant, `h = x_1` | tail excluded (also `72eeb498d347f11a`) |
| `10` | = (Aux_01) | tail `(10)^inf` from `T` is tail `(01)^inf` from `T + 1` | same as `01` |
| `01` | fails to every tested depth | empty seed and about 96 % of all seeds show no eventual period; see below | tail not excluded by the bridge |

`verify_period2.py` reproduces the two proofs numerically and runs the `01` census; `logs/verify_period2_w8.log` is
its output at the defaults (width 8, horizon 20,000, period `<= 500`, tail `>= 5,000` even-time samples).

## The alternating drive: what the census shows

Drive `01` from `t = 0` (`c(t) = t mod 2`), seed `y` on positions `1..W`, response `h = x_1` at even times. A seed is
"captured" when `h` has an eventual period `p <= pmax` whose periodic tail spans at least `tailmin` samples at the
horizon; otherwise it is "uncaptured" at that horizon. `cone.c` (bit-parallel, `O(T^2/64)` per seed) produced:

| width | horizon | `pmax` / `tailmin` | captured | periods (even-time units) | latest capture onset | uncaptured | log |
|---|---|---|---|---|---|---|---|
| 8 | 20,000 | 500 / 5,000 | 11 of 256 | 2 (9), 7 (2) | sample 6 | 245 | `census_w8_T20k.err` |
| 8 | 200,000 | 2,000 / 20,000 | 11 of 256, the same eleven | 2 (9), 7 (2) | sample 6 | 245 | `census_w8_T200k*` |
| 10 | 100,000 | 2,000 / 20,000 | 40 of 1,024 | 2 (28), 7 (12) | sample 46 | 984 | `census_w10_T100k*` |
| 12 | 20,000 | 500 / 5,000 | 160 of 4,096 | 2 (118), 7 (42) | sample 49 | 3,936 | `census_w12_T20k*` |
| 16 | 20,000 | 500 / 5,000 | 2,495 of 65,536 | 2 (1,913), 7 (577), 5 (5) | sample 80 | 63,041 | `census_w16.log` |

The width-12 line reproduces the catalog's own count (`r30-dhs-settling-census-p2-8`: 3,936 of 4,096 fail, the 160
that settle have period 2 or 7). Three regularities matter for the decision:

1. Capture is decided early or never. Every captured seed is captured by sample 80 (time 160); raising the horizon
   from 20,000 to 200,000 at width 8 captures no further seed and finds the same eleven. The uncaptured set is not a
   population of slow settlers.
2. The captured fraction is flat in the width: 4.3 %, 3.9 %, 3.9 %, 3.8 % at widths 8, 10, 12, 16, with only the
   periods 2, 7 and (at width 16) 5. These are the regimes certified in `r30-rsm-width16-decided-seeds` (period-2
   shields, period-7 traps) and `ba37969e4c8f2d55` (`u_124`, period 5; `u_104`, period 7). No captured orbit tested
   here enters a single-prefix invariant cylinder (`cylcheck.c`: seeds at position 6, 17 and 40, widths to 400, no
   `B^m`-invariant prefix for `m <= 7`), so the period-2 and period-7 captures are the reachability-certified kind,
   not open cylinders.
3. The uncaptured responses are statistically stationary. The empty seed (right half-line all zero, the simplest
   finite seed) run to 4,000,000 steps has no eventual period `p <= 100,000` with a tail of 100,000 samples
   (`logs/zero_seed_4M.log`); its density of ones is 0.21425 over 2,000,000 samples and 0.21443 over the first
   100,000, with the period-7 defect count flat at 4,270 to 4,300 per 10,000 samples across a 400,000-step run; after
   an initial stretch of 146 samples of the period-7 word `0000101` it leaves that
   regime and never re-enters, the longest later run free of period-7 defects being 4 samples (400,000-step run).
   Single-cell seeds at positions 1..40 behave the same except positions 6 (period 2) and 17, 40 (period 7).

The actual right halves of the lone-seed orbit, `y_T = x_(1..T)(T)` for `T = 1..120`, driven in the phase the onset
hypothesis fixes (drive `01` if `c(T) = 0`, else `10`), are captured for `T = 69` and `T = 118` only (period 2) and
uncaptured at horizon 100,000 for the other 118 (`logs/real_rows_T120.log`). So the bridge excludes the alternating
tail at two of the first 120 onsets and is silent at the rest; those two onsets are excluded trivially anyway by the
computed column.

## What is proved and what is not

Proved: (Aux_11), (Aux_00) and hence the exclusion of both constant tails; the equivalence of `10` with `01`.

Not proved, and not provable by this kind of computation: that the empty seed's response is aperiodic. Every negative
verdict above is "no period `<= pmax` with a periodic tail `>= tailmin` at horizon `T`". The catalog already withdrew
the stronger inference for this family of computations (`12196b62c8d5d083`). A proof that a specific driven response
is not eventually periodic would be a Rule 30 aperiodicity theorem for an explicit configuration: the empty-seed cone
is the right half of the orbit of the left-infinite configuration obtained by left-permutive extension of
`(c, x_1)`, and nothing in the finite-support argument applies to it. No such theorem is available at any period.

Not supported by the data: the finite-family route of the period-four work (a finite set of prefixes closed under
every continuation with a forced response). The only periods seen are 2, 5 and 7, so a finite union of certified
regimes could in principle capture every captured seed; the obstruction is not a growing family of periods but the
96 % of seeds that no regime captures.

## Lemma M machinery at `q = 1`

Run as instructed, for the record. `r0_pair_language.py 1 8` and `1 8 both` (`logs/r0_pair_language_1_8*.log`):
at `q = 1`, `h = 2`, the abstract R0 system has one admissible lower word and zero solutions at every position
`R = 1..8`, so "zero C' failures" is vacuous. `two_scale_general.py R Rp` for `R = 1..3`, `Rp = 0..2`
(`logs/two_scale_1_Rp.log`): C' holds at upper positions 1 and 2 for every lower run length tried, and at position 3
with lower run length 1 a failure walk exists (16 starts), the known open general level of `LEMMA_M_NOTES.md`
section 3. This machinery concerns the strip-exponent cascade; for the empty seed the strip is identically zero
(period 1) and it says nothing about (Aux_01).

## Decision

The bridge (Aux_w) closes the two constant tails and cannot close the alternating tail: (Aux_01) is false to every
depth tested, for the empty seed, for about 96 % of all seeds of width up to 16, and for 118 of the first 120 right
halves of the actual orbit. Closing period two needs an argument that uses more of the finite left half than the
periodicity of column `-1`; the exclusion of the alternating tail from the actual centre column remains open.

CONCLUSION: PERIOD 2 IMPOSSIBLE TO CLOSE - Aux_w false for w=01 with seed 0 (empty right half-line; finite-horizon
refutation to 4,000,000 steps, no aperiodicity proof)

## Addendum, 2026-10-09: three proposed bridges that avoid (Aux_01) for all seeds

Scripts and logs in `period2/` (`left_reconstruct.py`, `left_depth_census.py`, `debruijn_cycle.py`,
`debruijn_cycle2.py`, `logs/left_*`, `logs/window_abstraction.log`).

**1. Left reconstruction at the onset.** With `c = 01^inf` from `T` and the right half the cone of `y_T`, left
permutivity gives `x_(-k)(T)` from `x_1(T .. T+k)`; a reconstructed 1 beyond `-T` refutes the onset. This is a
per-onset check, and per onset the computed column refutes the tail already; the content is the uniformity in `T`.
Computed: for the actual rows `T = 1..200` the first reconstructed 1 beyond the support appears at depth `k - T`
between 1 and 7 (mean 1.86), and for every seed of width `W <= 12` with zeros beyond `W` the depth is at most 7
(maximum depth 4, 7, 7, 5, 6, 10, 8 at widths 6, 8, 10, 12, 14, 16, 18 over all 2^W seeds, the worst seeds being one or two isolated cells far from the centre; `logs/left_depth_census_w6_18.log`). Equivalently every row
supported in `[-W, W]` loses the alternating column within a few steps past its half-width, the period-two analogue of
the sustain overhang `K(W) <= 22` that `r30-frs-period-four-sustain-overhang` computed to width 130 for period four.
A bound on this depth uniform in `W` would exclude the alternating tail from every finite configuration; no argument
for such a bound exists, the catalog's exact two-sided cascade closes no necklace of period at most 12
(`r30-tps-partial-forcing-cascade-never-closes`), and the one-sided left census already shows the left half alone
sustaining the pin for about its width (`r30-fbc-controllable-phase-halving`, `r30-fhl-halving-theorem`). For the
empty seed the reconstructed left row `x_(-k)(0)`, `k <= 10,000`, has density 0.4988 and no zero run longer than 12,
so it is not eventually zero to that depth; that is a statement about one left-infinite word and proving it for all
`k` is the same kind of problem as the aperiodicity of the response.

**2. Finite-window emptiness.** State = window `x_(-W..W)` and drive phase, the two cells outside the window
adversarial, centre forced to alternate. A sustaining finite row induces an infinite walk, so emptiness would be a
proof; the converse fails because an adversarial walk need not be realisable. From windows whose cells left of the
centre are all zero the graph is EMPTY at `W = 2..7` (8 to 222 reachable states), but that start set is the onset
shape `T = 0` only; the onset `T` leaves zeros at distance more than `T` from the centre, outside any fixed window
once `T >= W`. From arbitrary start windows, the case every onset `T >= W` needs, the graph is NONEMPTY at every
`W = 2..6` (cycles of length 4, 8, 10, 14, 10), as the catalog's ladders already report to `Q = 14` with the pin on
(`r30-p1a3-nonempty-to-q14`, `r30-p1ca-necklace-sweep-no-empty`). The abstraction refutes only the onsets `T < W`.

**3. Complexity lower bound for `c(n)`.** An eventually periodic column makes `c(n)` constant-time computable from
`n`, so an unconditional superconstant lower bound would exclude every period at once. The proposed adversary
argument does not apply: `c(n)` is a function of `n` alone with no input to query, the intermediate rows are a fixed
object about which an adversary cannot answer inconsistently, and a query bound in a model that forces reading
intermediate rows says nothing about algorithms that do not. A lower bound for a single fixed sequence is at least
as hard as its aperiodicity, which is the target; the catalog records the prediction-matrix-rank formulation as
conditional (`c(n)` from `n` alone has `log n` input).

None of the three changes the decision. Each reduces to one of the two open statements already identified: an
all-`W` bound on the two-sided sustain overhang, or an aperiodicity theorem for one explicit configuration.

## Addendum 2, 2026-10-09: the all-width overhang bound, measured

Code and logs in `period2/`: `period2_sustain.py` (exact sustain time by SAT, both phases; it imports the gated
encoder of `../../../finite-row-sustain/sustain_sat.py`), `zero_run_envelope.py` and `small_seed_runs.py`
(certified lower bounds from small seeds), `empty_seed_runs.py` (the empty seed to depth `10^6`),
`verify_period2_sustain.py` (independent replay), `left_only_sustain.py`, `actual_onset_depths.py`,
`onset_transfer.py`, `edge_diagonals.py`; the right-half enumeration is
`../../../finite-row-sustain/extremal_rows.py --words 01` and the tail count `tail_count.py --words 01` beside it.
Logs and state: `logs/period2_sustain*.{log,json}`, `logs/extremal_01.{log,json}`, `logs/zero_run_envelope_*`,
`logs/small_seed_runs_*`, `logs/empty_seed_runs_1M.log`, `logs/tail_count_01.{log,json}`, `logs/window_*.log`,
`logs/left_only_sustain_w22.log`, `logs/actual_onset_depths_6000.log`, `logs/onset_transfer_6000.log`,
`logs/edge_diagonals_N6000.log`.

**The object.** For a phase `f` in {0, 1} and a half-width `W`, `T_01(W, f)` is the largest `T` such that some row
supported in `[-W, W]` has `x_0(t) = (t + f) mod 2` for every `t` in `[0, T]`; the overhang is
`K(W, f) = T_01(W, f) - W`, and `K(W)` is its maximum over `f`. `T_01(W, f) >= W` always: by the unique left
completion (`r30-dac-unique-left-completion`) the cells `x_(-k)(0)`, `k <= W`, can be chosen to give any centre
prefix of length `W`, so the content is `K`. The depth `d` of addendum 1 is `K + 1` at phase 0 (the first
reconstructed 1 beyond the support sits at position `W + K + 1`). By the reduction of `extremal_rows.py`,
`T_01(W, f) = W + max_R Z_R(W)`, where `R` runs over the `2^W` right halves and `Z_R(W)` is the zero run, starting at
position `W + 1`, of the left completion `L_R` (the left half forced by the alternating centre and the driven right
half-line from `R`). The alternating tail is absent from every finite configuration at every onset exactly when
`T_01(W, f) < infinity` for every `W` and `f` (a tail from time `T` on a seed of half-width `W_0` is a row of
half-width `W_0 + T` holding the column from time 0). A bound `K(W) <= D` with `D` independent of `W` is the finite
proof shape: the zero exterior would destroy the column within `D` steps of reaching the centre, and a proof would be a
check around that delay. The computation measures `K` at finitely many widths and proves nothing at the others; its
two readings were fixed before it ran (docstring of `period2_sustain.py`): `K` flat across the range is evidence for a
uniform `D`, `K` rising is evidence against.

**Exact values.** Three computations agree wherever they overlap. (i) SAT: the encoder of `sustain_sat.py` (CNF
generated from the rule's truth table, one variable per space-time cell, centre constraints as assumptions, CaDiCaL
1.5.3), started at the known-satisfiable `T = W` and stepped up by one until the first UNSAT, which is exact; its
brute-force gate (every row at `W <= 4`, both phases, 10 agreements) ran first. (ii) Enumeration of all `2^W` right
halves by left completion, `W <= 30`, both phases. (iii) Every SAT witness row replayed by exact integer simulation
(`verify_period2_sustain.py`). SAT and enumeration agree at every `(f, W)` both cover (18 pairs, `W = 6, 8, ..., 20` and 30);
above the enumeration the upper bounds rest on CaDiCaL's UNSAT answers alone. Solver time for the one UNSAT proof per
width: under a second to `W = 30`, 2 to 4 s at 40 and 50, 20 to 30 s at 60 and 70, 150 to 190 s at 80, 1,500 to 1,700 s at 100, 3,200 to 3,500 s at 110, 6,600 to 6,700 s at 120. At `W = 130` neither phase reached UNSAT within the three-hour budget
(12,400 s and 13,600 s); the last satisfiable depths, `T = 147` at phase 0 and `T = 146` at phase 1, are witness rows
replayed by `verify_period2_sustain.py`, so `K(130, 0) >= 17` and `K(130, 1) >= 16` are certified and the exact
values are open (recorded as budget, not as values).

| `W` | 6 | 8 | 10 | 12 | 14 | 16 | 18 | 19 | 20 | 30 | 40 | 50 | 60 | 70 | 80 | 90 | 100 | 110 | 120 | 130 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `K(W, 0)` | 3 | 6 | 6 | 4 | 5 | 9 | 7 | 6 | 14 | 8 | 8 | 9 | 9 | 10 | 11 | 11 | 14 | 14 | 12 | >= 17 (budget) |
| `K(W, 1)` | 1 | 1 | 5 | 3 | 4 | 7 | 6 | 16 | 15 | 7 | 7 | 9 | 8 | 12 | 12 | 12 | 15 | 15 | 15 | >= 16 (budget) |
| `K(W)` | 3 | 6 | 6 | 4 | 5 | 9 | 7 | 16 | 15 | 8 | 8 | 9 | 9 | 12 | 12 | 12 | 15 | 15 | 15 | >= 17 (budget) |

(`W = 19` from the enumeration, `W = 30` from both, the rest from SAT; wherever both exist they are identical.) The sustain time is
piecewise constant in `W`: a record row found at one width stays extremal, its `K` falling by one per width, until a
new record appears. The records are `T = 6, 8, 9, 14, 16, 19, 21, 25, 34, 37, 38` at
`W = 1, 5, 6, 8, 9, 14, 15, 16, 20, 29, 30` (phase 0) and `T = 2, 5, 6, 7, 8, 9, 15, 18, 20, 23, 24, 35, 37` at
`W = 1, 2, 5, 6, 7, 8, 9, 14, 15, 16, 17, 19, 30` (phase 1). The largest overhang below width 19 is 9 (phase 0,
`W = 16`; the census maximum depth 10 of addendum 1). At `W = 19` it is 16: the smallest of the 6,376 extremal right
halves is the six-cell seed `010111` (positions 1 to 6, zeros beyond), whose left completion carries a run of sixteen
zeros at positions 20 to 35, and the others add cells beyond position 6 that leave the relevant part of the response
unchanged (the count doubles with each position allowed).

**Certified lower bounds at every width.** Restricting `R` to seeds whose last 1 is at position `<= w_0` gives
`LB(W) <= K(W)` at every `W >= w_0` from the left completions of `2^(w_0)` seeds to depth `D`, and each value is an
explicit row supported in `[-W, W]` (left half `L_R(1..W)`, centre, right half `R`) that holds the column through
`W + LB(W)` and fails at `W + LB(W) + 1`. `zero_run_envelope.py` tracks the running maximum
`M(X) = max_(W <= X) LB(W)` and replays every record row by exact simulation before recording it. Records `(W, K >=)`:

| seeds | phase 0 | phase 1 |
|---|---|---|
| width `<= 16`, depth 1,500 | (1, 5) (8, 6) (16, 9) (20, 14) (93, 17) (164, 20) (516, 22) (604, 23) (1032, 24) (1158, 25) | (1, 1) (2, 3) (9, 6) (16, 7) (19, 16) (165, 18) (211, 19) (294, 20) (377, 21) (615, 25) |
| width `<= 12`, depth 5,000 | ... (20, 14) (123, 15) (314, 18) (378, 19) (1238, 25) | ... (19, 16) (294, 20) (377, 21), none further to 5,000 |
| empty seed, depth `10^6` | (1, 5) (163, 7) (863, 10) (3697, 12) (26358, 13) (78324, 16) (193422, 17) (264572, 19) (564972, 22) | (2, 3) (16, 5) (558, 8) (3698, 10) (5895, 11) (16528, 12) (41070, 19) (564973, 20) |

So `K(615) >= 25`, `K(1158) >= 25`, and from the empty right half alone `K(564972) >= 22`. The densities of ones of
the empty seed's left completion to `10^6` are 0.49931 (phase 0) and 0.50085 (phase 1).

**Reading.** The overhang does not stay near 10. Its exact value is 16 at `W = 19`, between 8 and 15 at the widths 30
to 120 and at least 17 at width 130, and the running maximum over widths `<= X` is at least 14, 17, 20, 23, 25 at `X = 20, 100, 200, 700, 1200`,
and at least 22 at `X = 565,000` from the empty seed alone. Every scale examined raised the certified lower bound and
none showed a plateau. This is the picture of the period-four words (`r30-frs-period-four-sustain-overhang`: `K` in
`[0, 22]` to width 130, block means rising about one step per ten widths), with the period-two overhang somewhat higher
at equal width (16 at `W = 19` against a period-four maximum of 10 or 11 below width 20). The mechanism recorded there
applies here. Over the `2^W` right halves the 40-step left tails take few distinct values (`tail_count.py --words 01`:
100, 521, 1,241, 1,809, 2,463 at `W = 8, 12, 16, 20, 24` at phase 0 and 103, 537, 1,238, 1,946, 2,319 at phase 1,
against 1,562, 702 and 283 for the three period-four words at `W = 24`), `K(W)` runs near the base-two logarithm of
that number (10.3 to 11.3 at `W = 16` to 24 against measured 7 to 15), and the zero-run records of the empty seed's
left completion grow with `log_2 W` the way those of a fair-coin sequence would (density 0.499). Under that mechanism
`K(W)` grows without bound, slowly; the measurements neither prove this nor show any sign of the opposite. A uniform
`D` would have to exceed 25, and nothing in the data points to one. The finite proof shape, a check around a fixed
delay, is not supported.

**Window abstraction, both start sets.** State = window `x_(-W..W)` and phase, the two boundary cells adversarial,
centre forced to alternate (`debruijn_cycle.py`, `debruijn_cycle2.py`). From windows whose cells left of the centre are
all zero the graph is EMPTY at every `W = 2, ..., 12` (reachable states 8, 16, 30, 58, 114, 222, 434, 854, 1,682,
3,318, 6,562; `logs/window_abstraction.log`, `logs/window_zeroleft_w8_12.log`). That start set contains the lone-seed
row at time 0 only (at every `T >= 1` the row has `x_(-T)(T) = 1`, the advancing left edge), so it refutes nothing the
computed column does not. From arbitrary start windows the graph is NONEMPTY at every `W = 2, ..., 8` (cycles of length
4, 8, 10, 14, 10, 10, 10; `logs/window_abstraction.log`, `logs/window_arbitrary_w7_8.log`), and it is nonempty at
every `W` without computation: the left completion of any right half-line (the empty one will do) against the
alternating centre column is a bi-infinite configuration whose Rule 30 orbit has `x_0(t) = t mod 2` for every
`t >= 0` (`r30-dac-unique-left-completion`); its windows `x_(-W..W)(t)`, with the actual cells at `-W-1` and `W+1`
as the adversarial choices, form an infinite walk in the finite graph from a start state with centre 0, and an infinite
walk in a finite graph contains a cycle. The abstraction cannot see that a configuration is finite once the onset
exceeds the window, so emptiness for arbitrary starts fails at every width and the route cannot close at any `W`.

**Three narrower targets, each tested.** The uniform bound over all finite rows is stronger than the exclusion needs,
so three ways of narrowing it were pre-registered with their kill conditions and run (all in `period2/`).

1. *Only the actual onsets.* The orbit's rows `y_T` have provable structure that adversarial rows lack, so the
   refutation depth `d(T)` of addendum 1 might be bounded over the actual onsets even though `K(W)` is not.
   `actual_onset_depths.py` to `T = 6000`: depths 1 to 12 and one 19, with counts 3,040, 1,512, 742, 353, 174, 92,
   37, 30, 10, 6, 2, 1 for depths 1 to 12, a geometric halving; the running maximum is 2, 3, 6, 7, 8, 9, 12, 19 at
   `T = 1, 6, 20, 184, 245, 1217, 2170, 5253`, against the fair-coin expectation `log_2 T + 1`. The orbit's own rows
   behave like independent fair coins at every onset; no bound over actual onsets is in sight.
2. *The left half-line alone.* At an odd-phase time the centre update reads `0 = x_(-1)(t) XOR 1`, so an alternating
   centre forces `x_(-1)(t) = 1` at every odd-phase `t`, a condition on the left half-line, which evolves from its own
   finite row with `x_0` as boundary and never reads the right half. Let `S_L(W, f)` be the largest `T` such that
   some left row supported in `[-W, -1]` keeps the condition through `T` under the alternating boundary, and
   `K_L = S_L - W`; then `K <= K_L`. `left_only_sustain.py` over all `2^W` left rows to `W = 22`: `K_L` equals or
   exceeds `K` at every width, by 1 to 3 to `W = 10` and by 6 to 15 from `W = 11` on (the left alone sustains to
   `W + 14 .. W + 19` at `W = 11 .. 22`, the two-sided row to `W + 3 .. W + 9` except at `W = 19 .. 22`). So the
   even-phase coupling to the right half is what ends the sustain, and since `K_L >= K >= 25` at `W = 615`, `K_L`
   drifts as well. The left-only problem is strictly easier for the adversary and gives no bound.
3. *A transfer lemma between consecutive onsets.* An induction over `T` would need the refutation at `T + 1` to follow
   from the refutation at `T` and bounded local data. `onset_transfer.py` groups the onsets `T <= 6000` by
   `(d(T), x_(-m..m)(T))`: for `m <= 4` one key leads to next depths spread up to 18; at `m = 8` the keys are already
   distinct for 5,947 of 5,999 onsets, so the determinism seen at `m = 16` is the uniqueness of the window, not a
   function. No bounded transfer lemma exists.

**The two half-lines and their diagonals.** Writing `h(s) = x_1(2s)` at phase 0, the centre equations at odd and even
times give `x_(-1)(2s+1) = 1` and `x_(-1)(2s) = NOT h(s)`, and propagating through the left update yields the exact
identities `x_(-2)(2s) = h(s)`, `x_(-2)(2s+1) = h(s+1)`, `x_(-3)(2s) = x_(-3)(2s+1) = NOT h(s+1)`,
`x_(-4)(2s) = h(s) AND h(s+1)`; on the right, `x_1(2s+1) = h(s) OR x_2(2s)` and
`h(s+1) = NOT (x_1(2s+1) OR x_2(2s+1))`, so `h` never contains `11` and `x_(-4)` vanishes at even times. The two
half-lines evolve independently from their finite rows under the same alternating boundary, and the hypothesis is
exactly two conditions on them, one left-only and one coupling:

*Proposition (equivalence).* Fix phase 0 and a finite row with left half `l` supported in `[-W, -1]`, centre
`x_0(0) = 0` and right half `R` supported in `[1, W]`. Let the left half-line evolve from `l` and the right half-line
from `R`, each under Rule 30 with the boundary `x_0(t) = t mod 2` and no other coupling. The row's centre column is
`t mod 2` for every `t >= 0` if and only if for every `s >= 0`: (a) `x_(-1)(2s) != x_(-2)(2s)`, a condition on `l`
alone, equivalent to `x_(-1)(2s+1) = 1` and, for `s >= 1`, to `x_(-2)(2s) = x_(-2)(2s-1)`; and (b)
`x_1(2s) = x_(-2)(2s)`. *Proof.* Every cell other than the centre reads the centre only as its boundary, so the
independently driven half-lines are the orbit of the row with the alternating column exactly when the centre update
`x_0(t+1) = x_(-1)(t) XOR (x_0(t) OR x_1(t))` holds at every `t`, by induction on `t`. At `t = 2s+1` it reads
`0 = x_(-1)(2s+1) XOR 1`; the left update at `2s` gives `x_(-1)(2s+1) = x_(-2)(2s) XOR x_(-1)(2s)`, so this is (a).
At `t = 2s` it reads `1 = x_(-1)(2s) XOR x_1(2s)`, which under (a) is (b). For `s >= 1` the left update at `2s-1`
gives `x_(-1)(2s) = NOT x_(-2)(2s-1)`, which turns (a) into `x_(-2)(2s) = x_(-2)(2s-1)`. (Phase 1 is phase 0 one step
later.) ∎

Hence the alternating tail is absent from every finite configuration if and only if no finite pair `(l, R)` satisfies
(a) and (b) for all `s`; equivalently the two countable families `L* = {(x_(-2)(2s))_s : l finite, (a) for all s}`
and `H = {(x_1(2s))_s : R finite}` are disjoint. `L*` empty is the left-only statement `S_L(W) < infinity` for every
`W` of item 2 above, sufficient but stronger than needed. The two-sided SAT instances encode (a) and (b) together, so
every SAT witness is a pair `(l, R)` satisfying both through time `W + K(W)`. The left-half-plane theorem (column `-1` of a finite
left row under a periodic boundary is never eventually periodic) says only that under the hypothesis `h` is aperiodic,
which removes the 4 percent of seeds with periodic responses and nothing else; every pin and every coupling equation is
satisfied by the SAT witnesses through `W + K(W)`, so no mismatch is forced at any bounded horizon.

In edge coordinates the left half-plane is a tower of one-bit automata: the diagonal `e_j(t) = x_(j-W-t)(t)`, born at
the centre at time `j - W` with value `c(j - W)`, obeys `e_j(t) = e_(j-2)(t-1) XOR (e_(j-1)(t-1) OR e_j(t-1))`, so
by induction every `e_j` is eventually periodic, its period dividing the lcm of its predecessors' periods unless
`e_(j-1)` is eventually zero, in which case `e_j` is a running parity of `e_(j-2)` and the period may double. On the
lone seed to time 6,000 (`edge_diagonals.py`, periodic tail at least 400 steps) the first 91 left-edge diagonals have
periods 1, 2, 4 or 8 only, doubling at `j = 3, 8, 29` and nowhere else, with transients growing from 0 to about 37 at
`j = 90` (about `0.4 j`); the right-edge diagonals `x_(t-j)(t)`, running parities at every `j`, have periods 1, 2, 2,
4, 8, 8, 16, 32, 32, 64, ..., 1,024 at `j = 26` and above 2,048 from `j = 27`. So at time `t` every left diagonal with
`j` below about `0.71 t` has finished its transient and contributes a period-8 pattern to the parity along the
right-moving ray that defines `x_(-1)(t)`, while the pins of the hypothesis act on newborn diagonals and about
`0.29 t` diagonals nearest the frontier are still in transient when the ray reads them. The generator is finite-state
in its old part and carries a number of unresolved bits at the frontier that grows with `t`; the transient slope
places the regular/irregular boundary of the lone-seed pattern about 0.29 of the way from the left edge to the
centre, consistent with the known picture. The exclusion is therefore the disjointness of `L*` and `H` of the proposition, two countable
families of sequences that are aperiodic whenever they meet; the certified overhangs say the families share prefixes
of length `(W + 25)/2` even-time values at `W = 615`, the shared length grows with `W`, and no bound on it has been
derived. The exclusion remains open, with this as its explicit obstruction.

**What was not used.** No statement about the aperiodicity or eventual behaviour of any infinite object enters the
results above: every exact value is a SAT answer cross-checked by enumeration and replay, every lower bound is an
explicit finite row replayed by simulation, and the window result for arbitrary starts is a theorem that needs only
left permutivity. The statistics of the empty seed's left completion describe one sequence to depth `10^6` and serve
only as certified lower bounds at the widths named, never as evidence that `L_0` is not eventually zero. That
statement, "no left completion `L_R` of a finite right half is eventually zero", is the exclusion of the alternating
tail from finite configurations restated (`L_R` zero beyond `M` is a row of half-width `M` holding the column for
ever); for the actual orbit only `R = y_T` at phase `c(T)` matter. It remains open, and the measurements say the
uniform-overhang route would not have replaced it by a finite check.

CONCLUSION: OVERHANG DRIFTS (exact K(W) to W = 120 via SAT, K >= 17 at W = 130 on solver budget, K = 16 at W = 19; certified K >= 25 at W = 615 and
K >= 22 at W = 564,972 from the empty seed) / WINDOW NONEMPTY AT EVERY W (theorem; computed to W = 8) - PERIOD 2 NOT
EXCLUDED BY THIS BRIDGE, DECISION STANDS - NEEDS APERIODICITY THEOREM FOR EXPLICIT CONFIGURATION

## Addendum 3, 2026-10-10: where the complexity lives

Four further measurements, each pre-registered with a reading before it ran; code and logs in `period2/`
(`rule_family_sustain.py`, `completion_dependency.py`, `factor_complexity.py`, `response_complexity.py`,
`response_families.py`, `response_entropy.py`, `response_entropy_seeds.py`, `response_balance.py`; logs under
`logs/` with the same stems).

**Changing the rule.** Rule 30 is `f(l, c, r) = l XOR (c OR r)`, one of the sixteen left-permutive rules
`l XOR g(c, r)`, and the sustain encoder of `sustain_sat.py` accepts any rule. Only the eight rules with
`f(0, 0, 0) = 0` keep a zero background, so only those are comparable; for the odd-numbered eight the encoder's
forced-zero exterior is a different system. Period-two overhang `K(W, f)` by SAT, `W = 0 .. 24`, both phases
(`logs/rule_family_sustain_W24*.log`): Rule 240 (`g = 0`, the shift) alternates 0 and 1; Rule 180 (`g = NOT c AND r`)
alternates 0 and 1; Rule 210 (`g = c AND NOT r`) repeats `0/1 3/0 2/1 1/0 0/3 1/2` with period six in `W`, so
`K <= 3`; Rule 30 drifts as recorded above. Rule 150 (`g = c XOR r`, linear) alternates 0 and 1; Rule 90 (`g = r`, linear) repeats the same period-six
pattern as Rule 210, `K <= 3`; Rule 60 (`g = c`, linear) reaches the cap `K >= 40` at every `W >= 1` (the row `11`
has a period-two centre for ever, as in the encoder's own gate); Rule 120 (`g = c AND r`) stays between 0 and 6 to
`W = 24` with no visible trend (`0/1 1/1 0/1 1/2 2/3 3/4 4/3 5/6 4/5 3/4 2/3 3/2 4/3 5/6 4/5 3/4 2/3 1/2 4/3 3/2
2/3 3/4 6/5 5/5 4/5`), against Rule 30's 16 at `W = 19`; whether Rule 120 is bounded is not decided by this range
(`logs/rule_family_sustain_W24_even.log`). The mechanism behind the bounded cases is visible
when the local rule is solved for its left input under the alternating column. For Rule 210,
`x_(-1)(t) = c(t+1) XOR (c(t) AND NOT x_1(t))` gives `x_(-1) = 1` at every even time regardless of `x_1`, then
`x_(-2) = 1` at every odd time, `x_(-3) = 1` at every even time, and so on: every other cell of the left
completion is a forced 1, so a row supported in `[-W, W]` loses the column within two steps of `W`. For Rule 30
the same algebra forces only `x_(-1)(odd) = 1`, `L(1) = NOT h(0)` and `L(2) = h(0)`, so `L(1) OR L(2) = 1`, and
nothing deeper: a bounded overhang is exactly a response-independent forced 1 at bounded spacing in the
completion, and Rule 30 has it at the first two positions only.

**How far the completion looks back.** `L(k) = x_(-k)(0)` is a Boolean function of `h(0 .. (k-1)/2)`. If it
depended on a bounded window of `h`, the finiteness condition would be a finite-automaton condition on the response
alone. Measured by flipping single bits of random `h` (300 samples, with and without the no-`11` constraint every
realisable response obeys; `logs/completion_dependency_K200.log`): `L(200)` depends on 92 of its 100 available
bits, and the influence of `h(j)` on `L(k)` is 0.50 at every distance from 1 to 16 and still 0.44 at distance 40;
the newest bit has influence 0.75 (1 at odd `k`, where the dependence is permutive, 1/2 at even `k`). The
completion is a maximally mixing function of the response; no window reduction exists.

**The response has low entropy; the completion creates the randomness.** Factor complexity `p(n)`, the number of
distinct length-`n` factors, over 300,000 to 400,000 samples (`logs/factor_complexity_N300k.log`,
`logs/response_entropy_400k.log`):

| `n` | 8 | 12 | 20 | 40 | 60 | 80 | 100 | 120 |
|---|---|---|---|---|---|---|---|---|
| `h_0` (empty seed's response) | 20 | 33 | 59 | 209 | 661 | 2,163 | 6,558 | 17,757 |
| no-`11` maximum `F(n+2)` | 89 | 610 | 28,657 | 2.7e8 | 2.5e12 | | | |
| `L_0` (its left completion) | 256 | 4,096 | 260,848 | sample limit | | | | |
| `c` (actual centre column) | 256 | 4,096 | 260,800 | sample limit | | | | |

`L_0` and `c` are indistinguishable from a fair-coin sequence at this sample size (`p(16) = 64,843` and `64,821`
of 65,536; `p(20)` within 50 of each other). `h_0` is not: `p(n) = 3n - 1` for `n = 3 .. 11`, and from `n = 30`
to 100 `log_2 p(n)` grows by 0.080 to 0.095 per sample before the sample size saturates it, against 0.694 for an
unconstrained no-`11` sequence. So the response has topological entropy of roughly 0.085 bits per even-time
sample (about 0.04 per time step), eight times below its ceiling, while its left completion is at the ceiling.
`h_0` is not `k`-automatic: its `k`-kernels for `k = 2, 3, 5, 7` have the maximal `k^d` distinct elements to depth
6, with and without a burn-in of 2,000 (`logs/response_families_w10.log`). Every seed of width 10 behaves the same
way (`logs/response_complexity_w10.log`, `logs/response_families_w10.log`, `logs/response_entropy_seeds_w10.log`):
of 1,024 responses, 28 are eventually period 2 (density 0.5), 12 period 7 (density 2/7), and the other 984 are
aperiodic with `p(60)` between 275 and 388 and density between 0.213 and 0.215; five of them followed to 300,000
samples have densities 0.21414 to 0.21441 and the same growth rate 0.07 to 0.095 of `log_2 p(n)`; only 31 of the
1,024 have their length-400 window after the burn-in occurring in `h_0`, so the aperiodic responses are different
sequences sharing one density and one entropy. The density of `h_0` over 2,000,000 samples is 0.2142475 (0.21443 over the first 10^5,
0.21421 over the first 10^6); it is not 3/14 = 0.2142857, against which the discrepancy `|ones(N) - 3N/14|` grows
linearly to 133 at `N = 1.7 * 10^6`. Against its own final density the running maximum of the discrepancy is 67 at
`N = 1.7 * 10^6`, far below the `sqrt(N)` of about 1,300 that a fair-coin sequence shows and far above the `O(1)` of
a rotation coding: the response is strongly balanced without being a Sturmian-type sequence
(`logs/response_balance_2M.log`).

**Reading.** The right half-line under the alternating drive is a low-entropy system with a universal invariant
density near 0.2142, not the chaotic member of the pair; the right-edge tower's doubling periods describe its edge
diagonals, not its boundary response, and the "mixer" label of addendum 2 belongs to the completion. The
completion is Rule 30 itself: solving `o = l XOR (c OR r)` for `l` gives `l = o XOR (c OR r)`, the same Boolean
function with the roles of output and left input exchanged, so the left half-plane is Rule 30 run sideways from
the pair (column 0, column 1), with time as its spatial coordinate. The finite-row condition is therefore that
sideways Rule 30, started from the alternating column and a low-entropy response, has an eventually zero edge
`x_(-k)(0)`; the full complexity of the problem sits in Rule 30's own action on a structured input, and nothing is
gained by analysing the drive or the response further unless the response's exact structure (its forbidden words
and the origin of the density 0.2142) can be pinned down, which these runs did not attempt beyond the entropy and
kernel tests. The exclusion stays open; the measured obstruction is now located.

## Addendum 4, 2026-10-11: the entropy-mismatch shape, measured

The last proof shape left open by addenda 1 to 3 is a counting mismatch between two families of sequences. For
phase 0 write `h(s) = x_1(2s)` for the response of the right half-line and `L(k) = x_(-k)(0)` for its left
completion, a Boolean function of `h(0 .. (k-1)/2)` (addendum 3). `H` is the set of responses of finite seeds,
`Z_M` the set of sequences whose completion vanishes beyond position `M`, and the alternating tail is absent from
every finite configuration exactly when `H` and every `Z_M` are disjoint. `L(2j+1)` is permutive in `h(j)`, so
`L(2j+1) = 0` determines `h(j)` from `h(0 .. j-1)` and `L(2j+2) = 0` is a check on the same bits; each element of
`Z_M` is the determined continuation of a prefix of length about `M/2`. The shape is: (I) `H` has entropy
`h_H < 1` provably, and (II) determined continuations do not stay in a set of that entropy. Both were measured
before either was attempted. Code and logs in `period2/`: `response_prefixes.c` (exhaustive prefix language),
`response_language_sat.py` and `response_language_analysis.py` (exact language by SAT extension and its analysis),
`h0_factors.c`, `checks_restricted.c` (seed-weighted survival), `prefix_survival.py` (prefix-weighted survival),
`prefix_overhang.py` (exact overhang from the language with a replayed witness), `determined_continuation.c` and
`determined_continuations.py` (task 3), `rule120_sustain.py` and `rule120_forcing.py` (task 4); logs under `logs/`
with the same stems (`response_prefixes_n16_w1_24.log`, `response_prefixes_n16_w25_31.log`,
`response_prefixes_n20_w1_30.log`, `response_language_sat_n48.{log,json.gz}`, `response_language_sat_n48_f1.{log,json.gz}` (the language itself),
`response_language_analysis_n48.log`, `phase_language_comparison_n48.log`, `h0_factors_400k.log`,
`checks_restricted_W12_24.log`, `prefix_survival_n48_W12_94.log`, `prefix_survival_rates_n48.log`,
`prefix_overhang_n48_f0_W12_94.log`, `prefix_overhang_n48_f1_W12_94.log`, `determined_continuations_n18_B60.log`,
`determined_continuations_n48_B70.log`, `rule120_sustain_f0.{log,json}`, `rule120_sustain_f1.{log,json}`). The extension to `n = 64` (2026-10-11, same day,
later) adds `response_language_sat_split.py`, `counting_law.py`, `phase_language_comparison.py` and the logs
`response_language_sat_n64_part{0..4}of5.log`, `response_language_sat_n64_f1_part{0..4}of5.log`,
`response_language_sat_n64_merge.log`, `response_language_sat_n64_f1_merge.log`, `response_language_sat_n64.json.gz`,
`response_language_sat_n64_f1.json.gz`, `prefix_overhang_n64_f0_W80_126.log`, `prefix_overhang_n64_f1_W80_126.log`,
`response_language_analysis_n64.log`, `phase_language_comparison_n64.log`, `counting_law_n48_f{0,1}.log`,
`counting_law_n64_f{0,1}.log`; addendum 5 lists the rest of that day's files.

**1. The response language is exact to length 48, grows like a polynomial, and is not finite-state (task 1).**
Let `P_n = {h_R(0 .. n-1) : R finite}`. The prefix of length `n` depends on `x_1 .. x_(2n-1)(0)` only (light
cone), so `P_n` equals the set realised by seeds on positions `1 .. 2n-1`, and the set of all factors of all
responses is the same set (a factor from sample `s` is the prefix of the response of the finite row at time `2s`),
so `P` is a factorial, prefix-closed language, the language of a subshift `X_H`. Two computations give it.
`response_prefixes.c` enumerates every seed on `1 .. w` and records the realised prefixes: for `n <= 16` every
seed to `w = 31` (the cone bound), for `n <= 20` every seed to `w = 30`. `response_language_sat.py` extends each
word of `P_(n-1)` by one bit and decides each extension by one incremental CaDiCaL call on the cone triangle
(clauses from the Rule 30 truth table of `sustain_sat.py`), skipping extensions that contain `11`, which is
forbidden by the identity `h(s+1) = NOT (x_1 OR x_2 OR x_3)(2s)` of addendum 2; a satisfying model marks every
prefix of its full response as realised, an UNSAT answer proves the word is the prefix of no finite seed's
response and so a factor of no response. The two agree at every `n <= 20` (`response_language_sat_n48.log`
prints the agreement per level), and the SAT run reaches `n = 48` in 1,214 s (32,656 satisfying models, 158,535
UNSAT answers, 71,241 words skipped for `11`). Above `n = 20` exactness rests on CaDiCaL's UNSAT answers, the
standard of addendum 2. The language was then extended to `n = 64` by `response_language_sat_split.py`: the words of
`P_48` are dealt round-robin to five workers, each extends its subtree level by level in its own CaDiCaL triangle (the
same clauses, assumptions, skip rule and realised-branch marking), and the merge unions the parts, checks disjointness,
prefix closure and that every word extends, and recomputes the minimal forbidden words (`response_language_sat_n64_merge.log`,
`response_language_sat_n64_f1_merge.log`; 7,500 to 7,750 s per worker at phase 0, 7,040 to 7,180 s at phase 1, ten
workers in parallel). A single-process run of `response_language_sat.py 64` was stopped at level 54 after 4,599 s
because its time per level grew by about 1.25 per level (its budget would have ended it short of `n = 64`), and its
counts agree with the merge at every level 1 to 54 (phase 1: to level 49); a run to `n = 80` was stopped at level 52
for the same reason (`response_language_sat_n80.log`), the levels 65 to 80 costing some weeks of machine time at that
growth.

| `n` | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 24 | 28 | 32 | 36 | 40 | 44 | 48 | 52 | 56 | 60 | 64 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `\|P_n\|` | 2 | 3 | 5 | 8 | 12 | 17 | 25 | 36 | 50 | 68 | 91 | 119 | 156 | 199 | 251 | 316 | 393 | 487 | 596 | 721 | 1,493 | 2,904 | 5,153 | 8,534 | 13,730 | 21,389 | 32,656 | 48,878 | 71,672 | 103,220 | 146,510 |

The per-sample growth `log2 (|P_n| / |P_(n-1)|)` falls steadily: 0.351 at `n = 14`, 0.309 at 18, 0.275 at 20,
0.252 at 23, 0.178 at 35, 0.167 at 40, 0.151 at 48, 0.143 at 52, 0.136 at 56, 0.130 at 60, 0.124 at 64
(`response_language_analysis_n48.log`, `response_language_analysis_n64.log`). Over `n = 24 .. 48`
a polynomial `|P_n| ~ n^4.42` fits `log |P_n|` with rms residual 0.019 and an exponential `2^(0.182 n)` with
0.067; over `n = 32 .. 64` the fits are `n^4.85` (rms 0.036) and `2^(0.150 n)` (rms 0.055). The growth rate is still
falling at the last level, and the fitted exponent rises with the range (the reading of this as a language of zero
entropy is withdrawn in addendum 5, section 4).
This is a different quantity from the 0.085 bits per sample of addendum 3, which is the factor growth of the
single response `h_0`: `h0_factors.c` on 400,000 samples of `h_0` (density 0.214248) gives `p(n) = 20, 33, 46,
59, 78, 100, 131, 167, 209, 260, 324` at `n = 8, 12, ..., 48` and 519, 836 at `n = 56, 64`, against
`|P_48| = 32,656`: the union over all seeds is a hundred times larger than one orbit at `n = 48` and grows about
twice as fast per sample, and the orbit closures of different seeds are different (addendum 3), so `X_H` is much
larger than the closure of `h_0` while still, as far as the data go, of zero entropy. The width at which `L_n(w)`
stabilises is `w*(n) = 12, 14, 15, 15, 17, 17, 20, 20, 21` for `n = 12 .. 20`, about `n + 1` against the cone
bound `2n - 1`: a response prefix of length `n` is decided by the first `n + 1` or `n + 2` seed cells (an
observation about these `n`, not a theorem).

Minimal forbidden words (words outside `P` whose two one-shorter factors are in `P`): `11`, `00000`, `101001`,
`0100101`, `010010001`, `0101000101`, `0101010000`, `01010001001`, `10010001001`, `010010000101`,
`010100010001`, `100100010000`, `0001000010001`, `1001000010001`, `00100010000101`, `01000010001001`,
`10101000010000` to length 14; so every response has runs of zeros of length at most 4 between its ones, and the
run-length sequence over `{1, 2, 3, 4}` forbids the pairs `(1, 2)`, `(2, 1)`, `(2, 3)` and longer patterns. Their
number per length is 1, 1, 1, 1 at lengths 2, 5, 6, 7, between 1 and 3 to length 18, 8 at 19 to 21, then
11, 13, 16, 9, 20, 25, 26, 33, 35, 41, 39, 45, 49, 57, 43, 51, 62, 76, 71, 84, 71, 95, 109, 110, 112, 128, 132 at
lengths 22 to 48, 1,612 in all, then 146, 135, 147, 182, 191, 197, 216, 218, 275, 273, 300, 297, 322, 369, 393, 418
at lengths 49 to 64, 5,691 in all, growing with the length. The follower-set counts `|{F_k(w) : w in P_n}|`,
`F_k(w) = {u in {0,1}^k : wu in P_(n+k)}`, are 3 at `k = 1` and 7 at `k = 2` for every `n >= 8` and grow in both
`n` and `k` beyond: at `n = 20` they are 23, 49, 76, 109, 143, 178, 217, 254, 296, 355 for `k = 3 .. 12`, at
`n = 35` they are 24, 43, 88, 141, 219, 309, 431, 594, 790, 1,000, at `n = 48` 22, 42, 92, 152, 246, 361, 512, 737,
1,037, 1,360 and at `n = 52` 22, 43, 95, 155, 250, 366, 533, 792, 1,133, 1,520 (`response_language_analysis_n64.log`). A sofic shift presented by a right-resolving
automaton on `Q` states has at most `2^Q` follower sets, so no presentation on 9 or fewer states exists, and the
counts show no sign of a ceiling: no finite-state description of `H` was found, and the forbidden-word set grows
without one. The certified upper bounds on the entropy are nevertheless strong: the shift of finite type `X_l`
whose allowed `l`-blocks are `P_l` contains `X_H`, and `h_l = log2` of the spectral radius of its block graph is
0.6942 for `l <= 4` (the `11` bound), 0.5515, 0.4891, 0.3949, 0.3269, 0.3078 at `l = 6, 9, 12, 15, 18`, 0.2874,
0.2640, 0.2469, 0.2217, 0.1968, 0.1822 at `l = 21, 24, 27, 30, 33, 36`, 0.1572, 0.1425, 0.1348, 0.1309 at
`l = 39, 42, 45, 48`, and 0.1293, 0.1249, 0.1240, 0.1240, 0.1220, 0.1217 at `l = 51, 54, 57, 60, 63, 64`. So (I)
holds with `h_H <= 0.1217` on the certificate of the exact language to length 64 (0.1309 at length 48, and
`h_H <= 0.3198` on exhaustive enumeration alone, `l = 16`); whether `h_H` is 0 is not decided by the growth data
(addendum 5, section 4), and the deliverable "sofic with automaton `A`" is not available. The phase-1 language (drive `(t+1) mod 2`,
response `x_1(2s+1)`; `response_language_sat_n48_f1.json.gz`, `phase_language_comparison_n48.log`) has 29,447 words
at `n = 48` and 131,185 at `n = 64` (`response_language_sat_n64_f1.json.gz`, `phase_language_comparison_n64.log`; 6,040
minimal forbidden words to length 64) and is contained in the phase-0 language at every `n` computed, as it must be (a phase-1 row one step
later is a phase-0 row), with the same first five forbidden words.

**2. The checks eliminate one bit per position over the language, and the overhang is the logarithm of the
language (task 2).** Two weightings. Seed-weighted, `checks_restricted.c` over every seed of width `<= W`,
`W = 12 .. 24`: `rho_j = ` fraction of seeds whose completion vanishes on `W+1 .. W+j`. Its maximum run reproduces
`K(W, 0) = 4, 3, 5, 6, 9, 8, 7, 6, 14, 13, 12, 11, 10` for `W = 12 .. 24`, the SAT and enumeration values of
addendum 2, and the conditional survival `rho_j / rho_(j-1)` per position `k = W + j` is anything but uniform:
at `W = 20` it is 0.32, 0.58, 0.59, 0.44, 1.00, 0.57, 0.76, 1.00, 1.00, 1.00, 1.00, 1.00, 0.56, 1.00 for
`j = 1 .. 14` (positions where every surviving seed passes), at `W = 24` it is 0.51, 0.48, 0.52, 0.76, 0.64,
0.78, 0.68, 0.83, 0.45, 1.00, at `W = 16` it is 0.53, 0.42, 0.78, 0.40, 0.63, 0.85, 0.25, 0.17, 1.00, with
`rho` at the last position `1.5 * 10^-3`, `1.2 * 10^-2`, `1.2 * 10^-2` at `W = 16, 20, 24`. The lumps are
multiplicities: the checks `L(W+1 .. W+j)` depend on the prefix `h(0 .. n_j - 1)`, `n_j = floor((W+j-1)/2) + 1`,
only, and many seeds share a prefix. Prefix-weighted, `prefix_survival.py` over the exact language:
`sigma_j = |S_j(W)| / |P_(n_j)|` with `S_j(W) = {u in P_(n_j) : L_u(W+1 .. W+j) = 0}`. Over the widths `W = 40, 44, ..., 92` the first four values
lie in 0.49 to 0.52, 0.23 to 0.27, 0.10 to 0.14 and 0.047 to 0.074, close to `2^-j` (at `W = 80` the run is
0.493, 0.243, 0.130, 0.063, 0.033, 0.016, 0.006, 0.003, 0.001, 0.001, then 0), and the mean drop in
`log2 sigma` per position is 1.03, 0.96 bits at odd and even `k` (`W = 40`), 1.09, 0.97 (`W = 80`), 1.03, 0.96
(`W = 84`), 0.98, 1.02 (`W = 88`), between 0.90 and 1.43 over all `W >= 40` (`prefix_survival_rates_n48.log`).
Each check, odd or even, removes half of the surviving prefixes: `rho_j` is bounded away from 1 and the counting
shape survives this test in its cleanest form.

The same table decides the overhang exactly. The largest `j` with `S_j(W)` nonempty bounds `K(W, f)` from above
(every seed of width `<= W` has its prefix in `P_(n_j)`), and `prefix_overhang.py` turns it into a value: one
surviving prefix at that `j` is realised by a seed on `1 .. W` through a dedicated SAT instance, the row (left
half `L_u(1 .. W)`, centre, seed) is replayed by exact integer simulation and must hold the column through `W+j`
and fail at `W+j+1`. Where the language is too short to decide the next position the value is recorded as a
lower bound only. The result agrees with the SAT sweep of addendum 2 at every width both cover (with the language to `n = 48`, 11 widths at
each phase plus the truncated bound at `W = 90`; with the language to `n = 64`, the widths 80, 90, 100, 110 at each
phase plus the truncated bound at 120, `prefix_overhang_n64_f0_W80_126.log`, `prefix_overhang_n64_f1_W80_126.log`)
and with the right-half enumeration at all 19 widths each covers, and it is exact at every width in between, which the
SAT sweep had at `W <= 20` and multiples of ten only:

| `W` | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 | 29 | 30 | 31 | 32 | 33 | 34 | 35 | 36 | 37 | 38 | 39 | 40 | 41 | 42 | 43 | 44 | 45 | 46 | 47 | 48 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `K(W, 0)` | 4 | 3 | 5 | 6 | 9 | 8 | 7 | 6 | 14 | 13 | 12 | 11 | 10 | 9 | 8 | 7 | 6 | 8 | 8 | 7 | 6 | 6 | 7 | 7 | 7 | 6 | 9 | 9 | 8 | 7 | 9 | 8 | 9 | 9 | 9 | 11 | 10 |
| `K(W, 1)` | 3 | 2 | 4 | 5 | 7 | 7 | 6 | 16 | 15 | 14 | 13 | 12 | 11 | 10 | 9 | 8 | 7 | 6 | 7 | 8 | 8 | 8 | 7 | 6 | 8 | 8 | 8 | 7 | 7 | 9 | 8 | 7 | 9 | 11 | 10 | 11 | 11 |

| `W` | 49 | 50 | 51 | 52 | 53 | 54 | 55 | 56 | 57 | 58 | 59 | 60 | 61 | 62 | 63 | 64 | 65 | 66 | 67 | 68 | 69 | 70 | 71 | 72 | 73 | 74 | 75 | 76 | 77 | 78 | 79 | 80 | 81 | 82 | 83 | 84 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `K(W, 0)` | 10 | 9 | 10 | 9 | 8 | 11 | 10 | 10 | 9 | 8 | 9 | 9 | 12 | 11 | 12 | 11 | 10 | 9 | 12 | 11 | 10 | 10 | 10 | 9 | 10 | 10 | 10 | 10 | 11 | 10 | 10 | 11 | 10 | 14 | 13 | 12 |
| `K(W, 1)` | 10 | 9 | 11 | 10 | 10 | 9 | 12 | 11 | 10 | 10 | 9 | 8 | 10 | 10 | 9 | 10 | 10 | 14 | 13 | 12 | 11 | 12 | 11 | 10 | 9 | 10 | 10 | 10 | 11 | 10 | 10 | 12 | 11 | 10 | 12 | 11 |

| `W` | 85 | 86 | 87 | 88 | 89 | 90 | 91 | 92 | 93 | 94 | 95 | 96 | 97 | 98 | 99 | 100 | 101 | 102 | 103 | 104 | 105 | 106 | 107 | 108 | 109 | 110 | 111 | 112 | 113 | 114 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `K(W, 0)` | 13 | 14 | 14 | 13 | 12 | 11 | 12 | 16 | 17 | 16 | 15 | 14 | 13 | 13 | 15 | 14 | 13 | 12 | 12 | 13 | 12 | 14 | 16 | 15 | 14 | 14 | 14 | 13 | 12 | >= 14 |
| `K(W, 1)` | 11 | 16 | 15 | 14 | 13 | 12 | 11 | 15 | 14 | 15 | 14 | 13 | 14 | 13 | 12 | 15 | 14 | 14 | 13 | 12 | 11 | 13 | 15 | 14 | 13 | 15 | 15 | 14 | 13 | 12 |

(With the language to `n = 48` phase 0 is exact to `W = 81` and phase 1 to `W = 85`; the language to `n = 64` makes
phase 0 exact to `W = 113` and phase 1 to `W = 114`, and beyond those widths the logs hold replayed lower bounds at
the language cap, `K(114, 0) >= 14` and `K(115, 1) >= 14`, falling by one per width to `K(126, 0) >= 2` and
`K(126, 1) >= 3`; the SAT value 12 at `W = 120` sits above the truncated bound 8, as it must.) The dense table shows
the drift as the records `K = 14` at `W = 20`, then 16 at `W = 92` and 17 at `W = 93` (phase 0; 14 again at
`W = 82, 86, 87, 106, 110, 111`, 16 at 107), and 16 at `W = 19` and `W = 86` (phase 1; 15 at 87, 92, 94, 100, 107,
110, 111), with `K` between 6 and 13 at the other widths from 25 to 114. The family that was `>= 14, 13, 12` at
`W = 82 .. 84` with the shorter language is exactly 14, 13, 12. The table also exhibits the counting law directly:
`K(W, f) = log2 |P_(n_K)| - c` with `c = 3.00` (phase 0, mean over the 52 exact widths `30 <= W <= 81`, standard
deviation 1.05, range 0.7 to 4.9) and `c = 2.61` (phase 1, 56 widths to `W = 85`, standard deviation 1.20, range -0.4
to 4.8; `counting_law_n48_f0.log`, `counting_law_n48_f1.log`), the only outliers below `W = 30` being the two record
families (`c = -5.4` at `W = 20`, `-7.2` at `W = 19`). Out of sample, over the widths `80 .. 113` and `80 .. 114`
that the language to `n = 64` decides, `c = 2.59` (phase 0, 34 widths, standard deviation 1.46, range -1.0 to 5.0)
and `c = 2.68` (phase 1, 35 widths, standard deviation 1.34, range -0.7 to 5.2; `counting_law_n64_f0.log`,
`counting_law_n64_f1.log`); the new records sit at the top of the range, `c = -1.0` at `W = 93`, `-0.1` at 92, 0.9
at 107, 1.0 at 82 (phase 0) and `-0.7` at `W = 86` (phase 1). The overhang is the base-two logarithm of the number
of realisable prefixes of length `(W + K)/2` less about three, which is what a loss of one bit per check over the
language gives, and with the fit over `n = 32 .. 64` (`|P_n| ~ n^4.85`) and the out-of-sample `c` it predicts
`K(615) = 25.8` and `25.4` at the two phases against the certified `K(615) >= 25` of addendum 2 (the fit to `n = 48`
gave 24), and `K(130) = 15.4` and `15.1` against the certified `>= 17` and `>= 16`: width 130 is a record family above
the law, like 19, 20, 86 and 93. So the overhang grows like `4.4` to `4.9 log2 W`: finite at every width computed,
unbounded, slowly, and explained.

**3. Determined continuations leave the language within a few bits, and the maximum of that exit is the overhang
in disguise (task 3).** `determined_continuation.c` fixes, for a prefix `u` of length `m`, `h(j)` for
`j >= m` by `L(2j+1) = 0` (permutivity asserted at every step; 200 random prefixes replayed by an independent
Python completion), and `determined_continuations.py` measures three exits relative to `m`: `e11`, bits until a
`11` is complete; `eP`, bits until the word leaves `P_n` (certified while `n <= 48`); `eZ`, bits until the first
even check `L(2j+2) = 0` fails; and `eC = min(eZ, eP)`, the number of determined bits a row with left half
`[-2m, -1]` can carry at all, so that `2 eC` is the zero run of the completion past position `2m` up to parity
and `max eC` over `P_m` is `K(2m, 0)/2` up to the same. Over every realisable prefix `u in P_m`, `m = 8 .. 34`,
with 70 determined bits each (`determined_continuations_n48_B70.log`): `max eP = 12, 11, 10, 9, 8, 9, 11, 10, 9,
9, 9, 12, 11, 13, 12, 11, 13, 12, 11, 11, 15, 14, 13, 15, 16` for `m = 8 .. 32` (undecided within the language
at `m = 33, 34`), mean 2.0 to 2.8; `max eZ = 8, 5, 9, 8, 7, 7, 6, 9, 8, 10, 12, 11, 8, 7, 11, 10, 11, 10, 9, 12,
13, 13, 13, 13, 12, 14, 10` for `m = 8 .. 34`, mean 1.8 to 2.6; `max eC = 5, 4, 8, 7, 6, 5, 4, 5, 4, 4, 4, 5, 5,
5, 5, 5, 6, 5, 5, 6, 6, 5, 5, 6, 6, 5, 6`, mean 1.4 to 1.9. Over every no-`11` prefix of length `m = 8 .. 16`
(realisable or not): `max eZ = 8, 7, 9, 8, 7, 7, 6, 9, 10`, which is half the left-only overhang `K_L(2m)` of
addendum 2 (14 to 19 at `W = 11 .. 22`), as it must be, and `max e11 = 12, 15, 37, 37, 36, 35, 34, 33, 32`, the
last seven being one sequence seen from successive prefixes: the five prefixes of length 10 ending in `0010010`
(unrealisable ones among them) continue as `1000101001000100100001000000001000011 ...`, free of `11` for 37
bits but containing eight consecutive zeros, so outside `H` by the forbidden word `00000` at its 27th determined
bit. So the finite statement is
certified: every realisable prefix of length `m <= 34` has its determined continuation out of the language or
failing an even check within 8 bits, within 6 for `m >= 24`. It is not uniform in `m`: `eC` is `K(2m, 0)/2` up
to parity, `K(100 .. 120, 0) = 14, 14, 12` (addendum 2) gives `eC = 6` or 7 at `m = 50 .. 60`, and
`K(615) >= 25` gives `eC >= 12` at `m` about 300. The exit mechanism has no bounded window: it is the overhang.

**4. Rule 120 drifts (task 4).** `rule120_sustain.py` runs the encoder of `sustain_sat.py` for
`f = l XOR (c AND r)` by linear ascent, both phases, each width exact (UNSAT) in at most 657 s to `W = 114`
(`rule120_sustain_f0.log`, `rule120_sustain_f1.log`; the state files resume, and the runs continue beyond this
width). Phase 0, `K(W, 0)` for `W = 0 .. 114`: `0 1 0 1 2 3 4 5 4 3 2 3 4 5 4 3 2 1 4 3 2 3 6 5 4 3 4 4 3 4 4 5 5
4 4 5 4 5 4 5 5 4 4 5 7 6 7 6 7 6 8 7 8 7 8 9 8 9 10 9 8 7 6 6 8 7 6 6 6 6 6 6 7 6 6 6 6 5 6 6 6 6 6 6 7 7 8 9 8
7 7 6 6 7 6 8 7 6 7 6 6 7 6 6 6 5 6 6 8 7 8 7 8 7 7`, records 6, 7, 8, 9, 10 at `W = 22, 44, 50, 55, 58`; phase 1: `1 1 1 2 3 4 3
6 5 4 3 2 3 6 5 4 3 2 3 2 3 4 5 5 5 4 3 3 3 5 5 6 6 5 4 4 5 4 5 6 5 5 5 5 6 7 6 7 8 7 7 8 7 8 9 8 9 8 9 8 7 6 5
7 7 6 6 6 7 7 6 6 6 6 5 6 5 6 5 6 6 6 7 6 7 6 7 10 9 8 8 7 6 6 6 7 6 6 6 7 6 8 7 7 7 6 6 6 7 8 7 8 9 8 7`, records 7, 8, 9, 10 at
`W = 45, 48, 54, 87`. The values to `W = 24` are those of addendum 3; beyond them the overhang sets new records
at five widths and sits between 5 and 10 to `W = 114` with no period in `W`: Rule 120 drifts like Rule 30, more
slowly (10 against 17 by `W = 100`). Its forcing algebra (`rule120_forcing.py`, 3,000 random column-1
sequences, cells to `k = 16`, `t = 6`): `x_(-1)(2s) = 1` and `x_(-3)(2s) = 1` for every response and nothing
else is forced, so the row at time 0 carries forced ones at positions 1 and 3 only, one more than Rule 30's
`L(1) OR L(2) = 1` and two positions short of the bounded spacing that addendum 3 identified in the bounded
rules. The same script run on Rules 180 and 210 shows that addendum 3 interchanged their Boolean names: Rule 180
is `g = c AND NOT r` (forced ones at every odd position of the row, the algebra written there under the name 210)
and Rule 210 is `g = NOT c AND r`; the overhang patterns stand as recorded against the rule numbers.

**5. The proof attempts (task 5).** (I) is proved in the weak form by `11` (`h_H <= 0.694`) and in the strong
form `h_H <= 0.1217` by the certified language to length 64, with no automaton behind it: the language is not sofic
on fewer than ten states, and whether its entropy is zero is open (addendum 5, section 4). (II) reduces, by section 2, to a statement that
needs far less than the shape asked for: since `|P_n| <= C 2^(h n)` with `h <= 0.1309`, the survivor count
`|S_j(W)| <= |P_(n_j)| 2^(-a j)` reaches zero at every `W` as soon as the checks remove `a > h/2 = 0.066` bits
each on average, against the measured 1.0; and reaching zero at every `W` is the exclusion. The missing piece is
a proof of any positive uniform rate `a`. At odd `k = 2j+1` the check asks the bit forced by sideways Rule 30
from `h(0 .. j-1)`, a function of influence 1/2 at every distance (addendum 3), to equal the one or two
continuations the right half-line can realise, a function of the seed; at even `k` it asks a second such
function to vanish. The data say the two agree exactly half the time over the language at every width to 94;
a proof would have to show they are never perfectly correlated along an infinite path, which is the statement
that the two half-lines of the proposition of addendum 2 do not synchronise, in counting form. No finite
computation gives it for all `W`, and the exact extinction time `K(W)` is unbounded: 16 by width 19, 14 by
widths 20, 66 and 82, 17 by width 93, at least 25 by width 615. No sustaining finite row was found: the
survivor count reaches zero at every width computed.

CONCLUSION: ENTROPY-MISMATCH SHAPE FAILS AT II - for every `W` the surviving-prefix set
`S_j(W) = {u in P_(n_j) : L_u(W+1 .. W+j) = 0}` must become empty at some `j`, and it does at every `W` computed,
shrinking by one bit per check and dying at `j = K(W) = log2 |P_((W+K)/2)| - 3` (standard deviation 1 to 1.5, exact
to W = 113 and 114 at the two phases, records 17 at W = 93 and 16 at W = 86) with `|P_n| ~ n^4.4` to `n^4.9`, so
`K(W)` is finite at every width and grows without bound and no finite certificate covers all `W`; (I) holds with
the certified entropy bound `h_H <= 0.1217`; DECISION STANDS

## Addendum 5, 2026-10-11: the survivor count is non-increasing, extinction is the left-finite statement, and the complexity data decide less than addendum 4 read into them

Code and logs in `period2/`: `response_language_sat_split.py` (the language to `n = 64` by subtree, five workers per
phase, merged; `logs/response_language_sat_n64_part{0..4}of5.log`, `logs/response_language_sat_n64_f1_part{0..4}of5.log`,
`logs/response_language_sat_n64_merge.log`, `logs/response_language_sat_n64_f1_merge.log`, the languages
`logs/response_language_sat_n64.json.gz`, `logs/response_language_sat_n64_f1.json.gz`; the single-process runs stopped at
levels 54 and 49, `logs/response_language_sat_n64.log`, `logs/response_language_sat_n64_f1.log`, and the run to `n = 80`
stopped at level 52, `logs/response_language_sat_n80.log`), `prefix_overhang.py` (phase-1 prefix length corrected, see
section 2; `logs/prefix_overhang_n64_f0_W80_126.log`, `logs/prefix_overhang_n64_f1_W80_126.log`,
`logs/prefix_overhang_n48_f1_W12_94.log` regenerated), `response_language_analysis.py`
(`logs/response_language_analysis_n64.log`), `counting_law.py` (`logs/counting_law_n48_f{0,1}.log`,
`logs/counting_law_n64_f{0,1}.log`), `phase_language_comparison.py` (`logs/phase_language_comparison_n64.log`),
`completion_anf.py` (`logs/completion_anf_k20.log`), `h0_factors.c` and `h0_factor_counts.py`
(`logs/h0_factors_2M.log`, `logs/h0_factor_counts_2M.log`). The numerical extensions of addendum 4 (tables, growth, bounds,
Rule 120) are written into addendum 4 itself; this addendum records what they and three proofs change.

**1. Dependence and permutivity of the completion (proved).** Under the pinned pair (column 0 equal to `(t + f) mod 2`,
column `-1` equal to `NOT h(s)` at the times `2s + f` and to 1 at the others) write `x_(-k)(t)` for the cells of the left
half-plane that left permutivity determines from the pair. For phase 0: if `k + t` is odd, `x_(-k)(t)` depends on
`h(0 .. (k+t-1)/2)` only and is permutive in `h((k+t-1)/2)`; if `k + t` is even it depends on `h(0 .. (k+t-2)/2)` only.
*Proof.* Induction on `k` with `x_(-k)(t) = x_(-k+1)(t+1) XOR (x_(-k+1)(t) OR x_(-k+2)(t))`. For `k = 0` the cell is the
drive; for `k = 1`, `x_(-1)(2s) = NOT h(s)` and `x_(-1)(2s+1) = 1`. For `k + t` odd the term `x_(-k+1)(t+1)` has odd index
sum `k + t` and is permutive in `h((k+t-1)/2)` by induction, while `x_(-k+1)(t)` and `x_(-k+2)(t)` have index sums
`k + t - 1` and `k + t - 2` and depend on `h(0 .. (k+t-3)/2)`; an XOR with a function of the other variables preserves
permutivity. For `k + t` even all three terms depend on `h(0 .. (k+t-2)/2)`. ∎ At phase 1 the same induction from
`x_(-1)(2s) = 1`, `x_(-1)(2s+1) = NOT h(s)` gives dependence on `h(0 .. floor((k+t)/2) - 1)` with permutivity when `k + t`
is even. In particular `L(k) = x_(-k)(0)` depends on `floor((k + 1 - f)/2)` bits and is permutive in the newest one when
`k - f` is odd, which is the `n_j` of addendum 4 at phase 0 and one less than it at phase 1 when `W + j` is odd. The
`prefix_overhang.py` of commit e7eae997 used the phase-0 count at both phases; the extra bit is free at the check, so the
phase-1 survivor counts it printed were inflated by that bit at those `j` (the values `K` and the witnesses were unaffected, the
language cap was one position early). The corrected script reproduces every exact phase-1 value to `W = 84`, decides
`K(85, 1) = 11`, and raises each truncated phase-1 bound at `W = 86 .. 94` by one (`logs/prefix_overhang_n48_f1_W12_94.log`).

**2. The survivor count is non-increasing (proved), and extinction is the left-finite statement.** With `n_j` the count of
section 1, `S_j(W) = {u in P_(n_j) : L_u(W+1 .. W+j) = 0}`. *Lemma.* `|S_(j+1)(W)| <= |S_j(W)|` for every `j >= 1`.
*Proof.* If `n_(j+1) = n_j` the check at `W + j + 1` adds no bit and `S_(j+1)` is a subset of `S_j`. Otherwise
`n_(j+1) = n_j + 1` and, by section 1, `L(W+j+1) = h(n_j) XOR phi(h(0 .. n_j - 1))`, so of the two extensions of a word
`u in S_j` at most one has `L(W+j+1) = 0`; the map `w -> w[:-1]` from `S_(j+1)` to `S_j` is injective. ∎ The survivor
lists of the overhang logs confirm it at all 83 widths of each phase (`prefix_overhang_n48_f0_W12_94.log`, and the
regenerated phase-1 log; the superseded phase-1 log showed 14 increases, all of them the doubled count of section 1).
*Corollary.* For each `W` and `f`, `S_j(W) = EMPTY` for some `j` if and only if no left-finite diagram, left support in
`[-W, -1]`, right half-line arbitrary (finite or infinite), has centre column `(t + f) mod 2` for every `t >= 0`.
*Proof.* A left-finite sustaining diagram has a response `h` whose prefix of length `n` depends on the cells `1 .. 2n - 1 + f`
of its right half-line only (light cone), so truncating the half-line there is a finite seed with the same prefix: every
prefix of `h` lies in `P`. Its left half is the completion `L_h`, zero beyond `W`, so `h(0 .. n_j - 1) in S_j(W)` for every
`j`. Conversely, if every `S_j(W)` is nonempty, the survivors form an infinite tree of bounded branching and have an infinite
path `h` (König), every prefix of `h` is in `P`, so `h` lies in the subshift `X_H` and some right half-line realises it
(the realisers of each prefix form a nonempty closed set and these sets are nested), and `L_h(k) = 0` for every `k > W`:
a left-finite sustaining diagram. ∎ The extinction measured in addendum 4 therefore verifies S4 of the catalog
(`0ed76db6a943d6d6`: no left-finite diagram with an arbitrary right half has an exactly alternating centre column) at
every left width `W <= 81` (phase 0) and `W <= 85` (phase 1) from the language to `n = 48`, and at every `W <= 113` and
`W <= 114` from the language to `n = 64` (section 2 of addendum 4, logs named above); the catalog's left-finite
verification `r30-far-left-frontier-all-words` reached left depth 12. For the lone seed this adds nothing, since an onset
`T_0 <= W` is refuted by the computed column; the content is the statement about left-finite diagrams. The corollary
also settles the proof shape of addendum 4: the survivor count never grows, so "(II) with a removal rate `a > h_H / 2`"
was never the missing piece. Extinction means the count reaches zero, and no bound on the entropy of `H` excludes a bounded
number of immortal paths. (II) is S4 itself, width by width; the entropy of `H` is irrelevant to it.

**3. Determined continuations are forward evolutions (proved).** For a prefix `u` of length `m` the determined continuation
`D(u)` of addendum 4, task 3, is the even-time column `-1` (negated) of the finite left row `L_u(1 .. 2m)`, zero beyond
`2m`, evolved under the alternating boundary, and its first failing even check is at position `T* + 1`, where `T*` is the
first odd time at which that row has `x_(-1)(T*) = 0`. *Proof.* Let `g = D(u)` and `F` the finite row. The pinned
half-plane of `g` has time-zero row `L_g`, which agrees with `F` on every position `<= T*` (odd positions beyond `2m` by the
construction of `D`, even ones by the choice of `T*`), so the two forward evolutions agree on the light cone `i + t <= T*`,
and column `-1` of `F` is pinned through time `T* - 1`. The forward rule is permutive in its left input, so `x_(-1)(T*)`
of `F` is permutive in `x_(-(T*+1))(0)`, the one cell of `F` in its light cone that differs from `L_g`; the pinned
half-plane has `x_(-1)(T*) = 1`, so `F` has `x_(-1)(T*) = 0`, and no earlier pin fails. ∎ Every finite left row of width
`2m` whose pins hold through time `2m - 1` is `L_u(1 .. 2m)` for `u` its own even column `-1`, so the exit `eZ` of task 3
is the left-only sustain of addendum 2 and `max eZ = K_L(2m) / 2` up to parity, as observed there; the left-only
overhang `K_L` is the mortality time of the frontier in `r30-lean-alternating-trace-mortality-implies-pt2`.

**4. The complexity of the response decides less than addendum 4 read into it (measured).** `h0_factors` on 2,000,000
samples of the empty seed's response (density 0.214248) and `h0_factor_counts.py` on its output
(`logs/h0_factors_2M.log`, `logs/h0_factor_counts_2M.log`): `p(n) = 351, 986, 2,684, 8,587, 25,149, 66,769, 157,151` at
`n = 48, 64, 80, 100, 120, 140, 160`, then 325,031, 589,307, 928,667, 1,280,201 at `n = 180, 200, 220, 240` and
1,950,859 of 1,999,681 windows at `n = 320`. The 400,000-sample counts of addendum 4 (324, 836 at `n = 48, 64`) and the
counts of addendum 3 at `n = 100, 120` (6,558, 17,757) were undersampled by 8, 15, 24 and 29 percent, and the counts
above `n = 160` here are undersampled in turn (589,307 distinct among 1,999,801 windows at `n = 200`). On the reliable
range the increment of `log2 p(n)` per sample is 0.093, 0.090, 0.084, 0.078, 0.070, 0.062 over the intervals from 48 to
160. A polynomial `n^d` has increment `d / (n ln 2)`, so these are local degrees 3.6, 4.5, 5.2, 5.9, 6.4, 6.4, rising; a
fixed exponential rate has constant increments, and these fall. The union language has the same signature: its ratios
0.351, 0.309, 0.275, 0.252, 0.178, 0.167, 0.151 at `n = 14, 18, 20, 23, 35, 40, 48` are local degrees 3.3, 3.8, 3.7, 3.9,
4.3, 4.6, 5.0, and 5.1, 5.2, 5.3, 5.5 at `n = 52, 56, 60, 64` from the
language to 64 (ratios 0.1425, 0.1357, 0.1295, 0.1243). Both objects grow faster than every fixed polynomial with a rate that is still falling, which is
also what the fit of addendum 4 recorded (exponent 4.42 over `n = 24 .. 48` with the rate still falling at the last
level). So the entropy of `H` is undecided by the data; the sentence "the data are those of a language of zero entropy" of
addendum 4 is withdrawn, and the certified bound `h_H <= 0.1217` (`l = 64`) is what stands. Deciding it needs the single
orbit unsaturated to `n` about 300, roughly 20,000,000 samples (40,000,000 steps of the empty-seed cone, about four
processor-hours with `h0_factors.c`). By section 2 the answer bears on the structure of the right half only, not on (II).

**5. The completion has no algebraic structure to use (measured).** `completion_anf.py 10 20`
(`logs/completion_anf_k20.log`) gives the algebraic normal form of `L_g(k)` over GF(2) in the free bits `g(s) = x_(-1)(2s)`
of the left-only setting of addendum 2: 1, 2, 1, 4, 3, 4, 5, 8, 9, 14, 13, 28, 29, 50, 49, 98, 81, 166, 181, 354 monomials
at `k = 1 .. 20`, degree `floor(k/2)` for `k = 2 .. 18` and 20 (1 at `k = 1`, 8 at `k = 19`), permutive in the newest
variable exactly at odd `k` (section 1: the variable then occurs in its linear monomial only, while at even `k` it also
occurs in products), and constant term `(k + 1) mod 2` (the all-zero `g` is the alternating row). The support roughly doubles every two positions
and the degree grows with `k`: an independence argument over GF(2) for the left-only statement has nothing to use at this
size, and by addendum 3 the influence of every bit is 1/2 at every distance.

**6. Where the proof stands.** (PT2), that no nonzero finite row has centre column `t mod 2` or `(t + 1) mod 2` for all
`t >= 0`, follows from S4 (`0ed76db6a943d6d6`), which follows from the left-only statement that no finite left row keeps
the odd-time pin under the alternating boundary (`r30-lean-alternating-trace-mortality-implies-pt2`, kernel-checked). Jen's
theorem that no two adjacent columns of a nonzero finite orbit are both eventually periodic (Jen 1986 Thm. 2b, 1990 Prop. 3;
Kopra 2023 Thm. 3.5 for left-finite rows) excludes the constant centre and the 4 percent of seeds whose response is
eventually periodic, and nothing else here: under the alternating centre the pin fixes column `-1` at the odd times only.
Of the shapes examined, the finite-window shape fails at every width by the tori (`d57c6d3f98f82011`) and the window
theorem of addendum 2; the counting shape fails by section 2; the algebraic shape fails by section 5 and addendum 3; the
left-only statement has a linear fair-coin overhang (`K_L` about `W`, addendum 2) against the two-sided `4.4 log2 W`.
What is verified is S4 to left width 114 and the counting law out of sample at the 32 and 29 new exact widths (82 to 113, 86 to 114) further widths (addendum 4,
section 2). What remains is an argument that carries the edge regularity (`r30-ldf-left-diagonal-reset-law`: every
left-edge diagonal eventually periodic with a power-of-two period) across the irregular region to the pins, which is the
aperiodicity-type theorem the decision named.

**7. Rule 120 as the control for the counting law (pre-registered, then measured).** Rule 120 (`g = c AND r`) is the
other drifting rule of the family (addendum 4, section 4), with the pin `x_(-1) = 1` at the times `c = 0` and the
coupling `x_(-1) = x_1` at the times `c = 1`, so at phase 0 its response is read at the odd times. If the counting law
`K = log2 |P_(n_K)| - c` is a generic consequence of one bit lost per check over the response language, it holds for
Rule 120 with its own language and a constant of the same size and spread; if it is a Rule 30 identity, Rule 120 breaks
it. Readings fixed before the Rule 120 language reached `n = 48`: (A) the oracle agrees with the SAT sweep
(`rule120_sustain_f{0,1}.json`, exact to `W = 115`) at every width it decides and `c_120` has a mean within one bit of
Rule 30's 2.6 to 3.0 with standard deviation below 2: generic; (B) a mean more than two bits away, a standard deviation
above 2.5, or a drift of `c_120` with `W`: rule-specific. The rule-general scripts `response_language_rule.py`,
`prefix_overhang_rule.py`, `zero_run_envelope_rule.py` and `completion_influence_rule.py` reproduce the Rule 30 results
exactly (the `n = 18` language, the overhang at `W = 12 .. 40`, the empty seed's records 5, 7, 10 at `W = 1, 163, 863`).

*Language.* `response_language_rule.py 120 24 f` and `response_language_sat_split.py 48 24 i 5 f rule=120` (five
workers per phase, 2,440 to 3,210 s each; `logs/response_language_sat_r120_n24_f{0,1}.log`,
`logs/response_language_sat_r120_n48_f{0,1}_part{0..4}of5.log`, `logs/response_language_sat_r120_n48_f{0,1}_merge.log`,
`logs/response_language_sat_r120_n48_f{0,1}.json.gz`; the single-process runs `logs/response_language_sat_r120_n48_f{0,1}.log`,
stopped at levels 43 and 42, agree with the merge at every level). Phase 0: `|P_n| = 2,262, 8,025, 21,209, 47,091` at
`n = 24, 32, 40, 48`, ratios 0.268, 0.200, 0.158, 0.138, fits over `n = 24 .. 48` `n^4.36` (rms 0.0036) and
`2^(0.179 n)` (rms 0.085), SFT bounds 0.3956, 0.2943, 0.2242, 0.1775, 0.1530 at `l = 16, 24, 32, 40, 48`, follower-set
counts 3, 13, 42, 97, 169, 266, 375, 499, 637, 755, 881, 1,002 at `n = 24` for `k = 1 .. 12`, minimal forbidden words
`101`, `0111`, `1001`, `01000011`, `01100011`, ... , 5,170 to length 48 (`logs/response_language_analysis_r120_n48_f0.log`);
phase 1: 2,702 at `n = 24`, 58,956 at `n = 48`, 6,042 forbidden words. A larger language than Rule 30's with a smaller
overhang.

*Oracle.* `prefix_overhang_rule.py 120 48 f 12 94` (`logs/prefix_overhang_r120_n48_f{0,1}_W12_94.log`) agrees with the
SAT sweep at all 83 widths `12 .. 94` at each phase, with no disagreement, and is exact to `W = 89` (phase 0) and 86
(phase 1); the oracle is validated on a second rule.

*Counting law.* `counting_law.py 48 f ... lang=` (`logs/counting_law_r120_n48_f{0,1}.log`): `c_120 = 6.58` (phase 0, 60
widths `30 .. 89`, standard deviation 1.61, range 3.3 to 9.5) and 6.85 (phase 1, 57 widths, 1.76, 4.0 to 10.0); and it
drifts: 5.26 (standard deviation 0.83) over `W = 30 .. 59` against 7.91 (0.98) over `60 .. 89` at phase 0, 5.36 against
8.50 at phase 1, where Rule 30 gives 2.64 against 3.50 (phase 0), 2.10 against 3.20 (phase 1) and 2.59 at `80 .. 113`.
Reading (B): the constant is rule-specific and not a constant. The overhang grows more slowly than the logarithm of the
Rule 120 language.

*Mechanism.* `completion_influence_rule.py rule 0 10 60 2000` (`logs/completion_influence_r30_r120.log`): flipping
`h(10)` changes `L(k)` with frequency 0.44 to 0.54 at every offset to 78 for Rule 30 (addendum 3), and for Rule 120 with
frequency 0.52, 0.43, 0.56, 0.45, 0.43, 0.44, 0.42, 0.43, 0.40, 0.39 at even offsets 2 to 20, 0.32 at 32, 0.20 at 44,
0.16 at 52, 0.09 at 64 and 0.05 at 76 (odd offsets alike; phase 1 alike): the Rule 120 completion forgets a response
bit, halving its influence about every 25 positions, and the Rule 30 completion never does. A forgotten bit cannot help a
survivor, so the count that governs extinction is the number of distinct recent tails of the language rather than
`|P_(n_K)|`, and `c` drifts upward as the language grows. The algebra of the pinned pair shows where the memory goes:
`x_(-2)(2s) = h(s)`, `x_(-2)(2s+1) = NOT h(s)`, `x_(-3)(2s) = 1`, so `L(1) = L(3) = 1` are forced and
`L(5) = NOT h(0) OR h(1)`; forced and nearly forced ones at odd positions, the mechanism of the bounded rules in weakened
form, are what the forgetting leaves behind.

*Envelope.* `zero_run_envelope_rule.py 120 10 3000` (`logs/zero_run_envelope_r120_w10_D3000.log`), records `(W, K >=)`
from seeds of width `<= 10`: phase 0 `(22, 6) (44, 7) (95, 8) (126, 10) (173, 12) (353, 15)`, phase 1
`(45, 7) (112, 9) (156, 11) (181, 12) (353, 14) (1134, 15) (1136, 17)`, against Rule 30's `(20, 14) (123, 15) (314, 18)
(378, 19) (1238, 25)` from width `<= 12` (addendum 2). The SAT plateau at 10 from `W = 58` to 115 is a lull: Rule 120's
overhang is unbounded as far as the data go, several bits behind Rule 30 at equal width. The empty seed's Rule 120
completion has no zero run longer than 1 to depth 200,000 at either phase (`logs/zero_run_envelope_r120_empty_D200000.log`),
against the fair coin of Rule 30's (addendum 2): Rule 120's records come from rare seeds, Rule 30's from every seed.

*What the control gives the proof.* The law `K = log2 |P_(n_K)| - c` with a constant `c` is a Rule 30 identity, resting on
the full mixing of its completion (influence 1/2 at every distance). The unbounded drift is shared by the two
pass-through rules and is governed by the zero-run statistics of the left completion over realisable responses: a fair coin
for Rule 30, a biased sequence with forced odd positions for Rule 120. The one Rule 30 property that enters the counting
picture is that its completion never forgets, which is the statement that `L(k)` is a permutive function of the newest bit
and a balanced function of every earlier one; a proof of (PT2) along these lines would have to turn that balance into
extinction, which section 2 shows no counting argument can do.

CONCLUSION: SURVIVOR COUNT NON-INCREASING (theorem) - extinction at a width is S4 at that left width, verified to
W = 113 (phase 0) and 114 (phase 1); the entropy of H is irrelevant to (II) and undecided by the data; (PT2) OPEN,
DECISION STANDS
