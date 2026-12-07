# Non-affine reads along the singleton query path

Date 2026-09-29. Scope and pre-registration: `SCOPE.md`. Scripts: `nonaffine_reads.py` (steps 1
and 3), `composite_transducer.py` and `visited_states.py` (step 2), `verify.py` (independent
checks, receipt `verification.json`). Artifacts: `reads_<tag>.json`, `columns_<tag>.npz`,
`composite_states.json`, `visited_states.json`. Target: section 4 of
`docs/rule30/REFERENCE/ATTACK-REFORMULATION.md`. Nothing here changes the status of P3.

Conventions are those of `SCOPE.md` section 1: the query for `c_n`, `n = 2h+e`, is `L = h+1+e`
passes of the output-driven Mealy machine `K_B` over digit positions `j = 0..h-1`; the machine
state at `(l, j)` is `B` at `j = 0` and `psi(digit_(j-1)(B^l(0)))` otherwise; a C read is a
position in the non-affine state `C`. All figures below are for `n = 2^16` (`h = 32768`,
`L = 32769`, path size `L*h = 1,073,774,592`) unless stated.

## 1. Computed: where the C reads are

**The state at `(l, j)` is a two-cell read of the singleton diagram in the left light-cone frame.**
With `a(t, u) = s(t, u-t)`, `u = 2l-3` and `t = l+j-1`: the state is `C` iff `a(t, u) = 1`, else
`B` iff `a(t, u+1) = 1`, else `A`. This follows from `B^l(0) = sigma^2 G^l(1)` and
`H(x) = G(x) >> 2` with `G` commuting with the shift, and `verify.py` check 1 confirms it against
the literal machine (`p3_control_mealy.run_mealy` on the actual itinerary of `B^(l-1)(0)`) at
every one of the `L*h = 1056` positions for `n = 64`, and the digit-cell identity at 1600
`(l, j)` pairs. Consequently a pass is a column of the left frame at odd distance `u = 2l-3`
from the left edge, read downward in time, and the C reads of the whole query are the ones of
the singleton diagram on the odd left-frame columns inside the light cone of `c_n`. For Rules 90
and 210 the odd columns are identically zero (their orbit lives on `t+i` even), so their paths
contain no C read at all; the C reads of Rule 30 are exactly the cells its nonlinearity creates
there, by (C).

**Thirty percent of the query path lies in the left-frame ordered region and is periodic with
period at most 16; the remaining seventy percent is Bernoulli-null at every statistic
measured.** Of the 32,768 odd columns `u <= 2h-1`, 24,308 have entered an eventual period by
`T = 65,535` (periods 1: 5 columns, 2: 8, 4: 21, 8: 268, 16: 24,006; none of 32 or 64), the
deepest being `u = 48,615`; the onset time is `1.34 u` at the median and the onsets at
`u = 1024, 4096, 16384` (1315, 5408, 21934) reproduce the relative preperiods 275, 1296, 5534 of
`0cd427e4095fa230` to within the one-period slack of the detector. In pass coordinates the
ordered part of pass `l` starts at `j ~ 1.68 l` (`j = 27,608` at `l = 16,384`), and it covers
319,781,890 of the 1,073,774,592 positions (fraction 0.2978). Its state counts are
`A 80,151,687, B 79,653,394, C 159,976,809` (C density 0.50027): the periodic tails carry ones at
half density, consistent with the ordered region being ordered in time and random-looking in
space (`e186a5b52c7a2597`).

The disordered part has `A 188,492,079, B 188,550,974, C 376,949,649` over 753,992,702
positions, C density 0.499938; removing the 65,536 positions forced by convention (`j = 0`,
and pass 1) gives 0.4999815, which is 1.0 standard deviations below 1/2 under a Bernoulli(1/2)
null of the same size (sd `1.82e-5`). The A and B shares are 0.25004 and 0.25003. Run lengths
along passes (disordered part, 188,472,707 completed C runs and 188,477,932 non-C runs) follow
`2^-k` within noise at every term to `k = 12`: C runs of length 1, 2, 4, 8, 12 number
94,246,876, 47,116,274, 11,773,639, 736,068, 45,910 against expected 94,236,354, 47,118,177,
11,779,544, 736,222, 46,014 (largest deviation 1.8 sd, at `k = 4`); the longest completed runs
are 29 (C) and 30 (non-C), where the null maximum is about 28. The lag-1..8 autocorrelation of the
C indicator along passes is at most `9e-5` in modulus (null sd `3.6e-5`, largest 2.5 sd at
lag 4). The normalised index of dispersion of C counts in blocks of 32 and 256 along passes is
`1.00038 +- 0.00029` and `0.99903 +- 0.00083` (bulk `j >= 1024`: `1.00022`, `0.99897`). The C
density profile in `l` (bins of 257) and in `j` (bins of 256) is 0.500 in every bin past the
first; the only structure is at fixed small `j` near the right edge (`j = 2, 6, 10`: 0.375,
0.453, 0.461 over 32,768 passes), a right-frame effect of the first few digits.

**Rule 150 shows that these statistics do detect structure when it is there.** Its path enters
the high-digit states (affine translates for Rule 150) with density 0.0216 on the disordered
part, never in runs longer than 1, with lag-2, 4, 6, 8 autocorrelations 0.37, 0.44, 0.31, 0.41
and dispersion indices 6.2 and 27.4: the self-similar trinomial pattern. Rules 90 and 210 give C
density exactly 0 over the whole path with identical state counts (`A 1,059,425,683,
B 14,348,909`), every odd column having period 1, so the Rule 210 outcome pre-registered in
`SCOPE.md` holds. The Rule 30 random-seed control (width 20, `random.Random(20260929)`) is
reported in `reads_r30rand20.json` if that run completed; see the final section.

## 2. Computed: the composition structure

**The minimal state count `m(l)` of the composite transducer `K_B^l` is exponential for every
rule of the family, and Rule 30 has the smallest growth rate of the four.** Sequential
composition with Moore minimisation (`composite_states.json`):

| rule | `m(l)` for `l = 1, 2, ...` | ratio `m(l+1)/m(l)` at the last `l` | last `l` |
|---|---|---|---|
| 30 | 3, 8, 17, 36, 72, 142, 273, 518, 972, 1793, 3264, 5874, 10484, 18620, 32886, 57742, 100902, 175681, 304715, 526564 | 1.728 | 20 |
| 90 | `4^l` (4, 16, ..., 262144) | 4.000 | 9 |
| 150 | `4^l` | 4.000 | 9 |
| 210 | `2^(l+1) - 1` (3, 7, ..., 262143) | 2.000 | 17 |

In every case the reachable product machine is already minimal (no two reachable state tuples are
equivalent), for the linear rules as for Rule 30. `verify.py` check 3 recomputes `m(l)` for
`l <= 4` by brute-force Nerode classes and the `K_B` tables against `run_mealy`. The
pre-registered kill of `SCOPE.md` fires: the state count is column-blind. Rule 90, whose query
closes in `O(log n)` by Lucas, has the largest composite (`4^l`, the full product), so
"the composite has no bounded description" is true of every rule in the family and is not a
Rule 30 obstruction; and the bounded alternative that would have refuted the repository's P3
target does not occur for any rule. This is the transducer-side form of the finite-state
obstruction `r30-p3-itinerary-conjugacy-finite-state`, now with the controls attached.

**The states the actual query visits number `O(l)` for every rule.** The zero-input path of
the minimised `K_B^l` has transient and period `(mu, p)` equal to `(28, 8)` for Rule 30 at
`l = 20` (`(0,1), (1,1), (1,2), (1,2), (1,4), (1,4), (2,4), (3,4), (7,4), (10,4), (12,4), ...`),
and `mu = 0` with `p = 2^ceil(log2(l+1))`-type growth for the controls (Rule 90: 16 at `l = 9`;
Rule 210: 32 at `l = 17`). For Rule 30 at large `l` the cell-level bound of `visited_states.py`,
`v(l) <= max preperiod + max period` over the passes `l' <= l`, gives `v(l)/l = 1.61, 1.64, 1.68,
1.68, 1.69` at `l = 256, 1024, 4096, 8192, 16384` (`v(16384) <= 27,608`), and `verify.py` check 4
computes the exact state-tuple transient and period at `l = 64, 256, 1024` by iterating `H` on
the integers `B^l'(0)`. The linear growth is the left-frame preperiod `d(j) ~ j/3` of
`df6106beed811854` read in pass coordinates; it is the same order for the controls, so it too is
column-blind.

## 3. Refuted (as a lever) and conjectured

**Refuted lever.** "Fit a transducer of bounded width to the composition of C-steps and measure
whether its minimal state count is bounded" cannot separate Rule 30 from the controls: the count
is unbounded for all four rules, exponential with the smallest base for Rule 30, and the visited
subset is linear for all four. A proof that `m_30(l)` is unbounded would therefore imply nothing
about P3; it would be admissible support only, by the admissibility test of section 1 of
`ATTACK-REFORMULATION.md`, since the same statement holds for Rule 210.

**Conjectured (finite evidence).** The C reads of the Rule 30 query path are, on the disordered
seventy percent, indistinguishable from Bernoulli(1/2) at density, run-length law, lag
autocorrelation and block dispersion, at `n = 2^16`; this is the P3-path analogue of
`r30-arm6-kernel-bounds-match-bernoulli-null` and is not a mechanism. The ordered thirty percent
is exactly the known left-frame periodic region and contributes nothing new.

## 4. What a proof of "unbounded" would and would not imply for P3

The reformulation's first attack asks whether the composition of non-affine steps between affine
stretches has a bounded description. Two facts fix what any answer can mean.

(i) Every quantity measured here is defined for the whole family, and for each one the control
outcome is either degenerate (C density 0 for Rules 90 and 210) or of the same order as Rule 30
(`m(l)` exponential, `v(l)` linear). By the admissibility test, a lemma proving any of them for
Rule 30 is support, not a closing step: the closing step must use (A)-(D), and the only one of
these the path sees is (C), through the fact that the odd left-frame columns are non-zero. A
proof that the C-read sequence is not eventually periodic, or has positive entropy, or has no
bounded-state description in the sense above, would be a statement about the columns of the
singleton diagram at odd distance from the left edge; its Rule 210 analogue is false in the
right way (those columns are zero), so such a statement is admissible in form. No such
statement is proved here; the evidence is finite.

(ii) A P3 lower bound of any `omega(log n)` form implies P1, because an eventually periodic
centre is 2-automatic (`0024705143bb96cf`) and computable in `O(log n)`. Non-automaticity alone
is not a P3 bound (`12067813fff0fe90`). So a proof that the non-affine reads have no bounded
description would at most place the centre outside the `O(log n)` class through the automaticity
route already recorded in `r30-p3-two-channel-bounded-renormalization-automaticity`, and only if
it were shown that every `o(n)` algorithm must reproduce the composite; nothing here shows that.
On the other side, a bounded description (which did not occur for any rule) would have given
an `O(log n)` query and refuted the repository's P3 target, as `SCOPE.md` pre-registered.

Steps and what they use: step 1 uses (C) only (the odd-column ones); step 2 uses nothing from
(A)-(D) and is column-blind; step 3 is the control; step 4 is logical. Rule 210 outcome: C
density 0, `m_210(l) = 2^(l+1) - 1`, `v_210(l)` linear.

## 5. Unfinished and reproduction

Wall clock: Rule 30 singleton 100 s (pass 1) + 146 s (pass 2); each control about the same;
composite counts 60 s for all rules; verifier under five minutes. The Rule 30 random-seed
control was launched last in `run_controls.log`; if `reads_r30rand20.json` is absent the run
was stopped at the session's time limit and is reproduced by

```
uv run --no-project python experiments/rule30/p3-nonaffine-reads/nonaffine_reads.py --rule 30 --n 65536 --tag r30rand20 --random-seed-width 20
```

followed by `uv run --no-project python experiments/rule30/p3-nonaffine-reads/verify.py`.


## Correction 2026-09-30

The producer originally counted pass `l = 1` as state `B` at `j = 1` and `A` at `j = 2..h-1`.
The left-edge column `a(t, 0)` is `1` at every time for every rule of the family, so pass 1 is
`B` at every `j`, as the literal machine in check 1 confirms. The `A`/`B` counts above were
corrected by moving `h - 2` reads from `A` to `B` in every saved record; `C` counts, densities
of `C` reads and every other statement are unaffected.
