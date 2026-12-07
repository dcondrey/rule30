# How long a finite row can hold a period-four centre column: the overhang past the light cone, and the few left tails that set it

Dated 2026-10-01. Computations `sustain_sat.py` (exact sustain time by SAT), `extremal_rows.py`
(every extremal row by enumeration of the right half), `tail_count.py` (distinct left-completion
tails), `analyze.py` (summary); independent check `verify.py`, receipt `verification.json`.
Artifacts under `generated/`: `sustain_state.json`, `controls_rules_90_210.json`,
`extremal/<word>-f<phase>.json`, `tail_count_<word>.json`, `summary.json`.

## 1. The object

**The sustain time.** For a periodic word `c` of period `p`, a phase `f` and a half-width `W`,
let `T_c(W, f)` be the largest `T` such that some Rule 30 row supported in `[-W, W]`, zero
outside, has centre column `x_0(t) = c[(t + f) mod p]` for every `t` in `[0, T]`, and let
`T_c(W)` be its maximum over phases. The per-word exclusion of
`../driven-halfline-settling/RESULTS.md` section 2, that no nonzero finite row has `c` as its
eventual centre column, is equivalent to `T_c(W) < infinity` for every `W`: an eventual centre
column `c` from time `t_0` on a seed of half-width `W_0` is a row of half-width `W_0 + t_0` that
holds `c` from time 0 for ever, and conversely a row of half-width `W` holding `c` for ever is
such a seed. So `T_c(W)` is the exact finite-width content of P1 at the word `c`, and nothing in
the catalog measured it. `r30-family-period-census-w13` records that no seed of width at most 13
has an eventually periodic centre of period 2 to 16, which is existence and not duration, and the
half-line onsets of the driven-halfline-settling sections 10 and 14 are forgetting times of the
right half under a drive imposed for ever, a different quantity.

**`T_c(W) >= W` for every word.** `x_0(t)` depends on the initial row only through the cells in
`[-t, t]`, and by the unique left completion of `r30-dac-unique-left-completion` the left cells
can be chosen to give any centre column for any right half. For `t <= W` every cell the
completion needs is inside the support. The content of `T_c(W)` is therefore the overhang
`K(W) = T_c(W) - W`, the number of steps the column survives after the zero exterior has first
come into the centre's light cone.

The words studied are the three period-four necklaces `0001`, `0011` and `0111`, each at all four
phases. They are the members of the residual family that the exact-cone certificates of the
driven-halfline-settling sections 14 to 16 do not reach: `0001` and `0011` are multi-attractor,
and `0111` has no uniform certificate below depth 524.

## 2. Reduction to the left completion

**The overhang is a zero run in the left completion.** Rule 30 is left-permutive,
`x_{-1}(t) = x_0(t+1) XOR (x_0(t) OR x_1(t))`, so once the centre column is fixed to `c`, every
cell left of the centre is determined by column 1, and column 1 is the driven right half-line
`RHP(R, c)` of the right half `R = (x_1(0), ..., x_W(0))`. Write `L_R(k) = x_{-k}(0)` for the
completed left half. A row supported in `[-W, W]` holds `c` through time `T` exactly when
`L_R(k) = 0` for every `W < k <= T`; the cells `x_{-k}(0)` with `k <= W` lie inside the support
and are free. Hence

    T_c(W, f) = W + max over R in {0,1}^W of Z_R(W),

where `Z_R(W)` is the length of the run of zeros of `L_R` starting at position `W + 1`. If
`L_R(T + 1) = 1` the row with that cell set to zero fails at exactly time `T + 1`, because left
permutivity makes `x_0(T + 1)` flip with `x_{-(T+1)}(0)`. The search over `2^(2W+1)` rows is
therefore a search over `2^W` right halves, and every extremal row is one right half together
with its forced left half.

`extremal_rows.py` evaluates this on all `2^W` right halves at once in 64-bit words. Its gates: 300
random right halves at widths 1 to 8, each assembled into a full row and simulated two-sidedly,
hold `c` exactly to `W + Z_R(W)` and fail at the next step; and its maxima equal the SAT sweep's at
all 312 `(word, phase, W)` triples with `W <= 26`, every one the two cover in common.

## 3. The exact sustain time to widths 112 to 130

**`T_c(W)` is computed exactly to widths 112 to 130.** `sustain_sat.py` encodes the rows
supported in `[-W, W]` as CNF over one variable per space-time cell, with clauses generated from
the eight-row truth table of the rule, and asks CaDiCaL whether some row holds `c` through `T`.
SAT returns a witness row; UNSAT at `T + 1` bounds `T_c(W, f)` above. The answer is monotone in
`T` and in `W`, so each width starts from the previous one. Before any word ran, the encoder
matched exhaustive simulation of every row at `W <= 3` for Rules 30 and 90 and all phases of
`0001`, `0011`, `0111` and `01` (56 agreements), a Rule 90 encoder disagreed with the Rule 30
simulation in 39 of those cases (so agreement is not vacuous), Rule 60 with word `01` stayed
satisfiable through `T = 400` at `W = 1` (the row `101` has a period-two centre for ever under Rule
60), and a phase-shifted query followed the phase it was given.

Overhang `K` = `T_c(W) - W`, maximised over the four phases, then summarised over blocks of
twenty widths (mean / maximum):

| Word | Widths | 0-19 | 20-39 | 40-59 | 60-79 | 80-99 | 100-119 | 120-130 | Upper-half slope |
|---|---|---|---|---|---|---|---|---|---|
| `0001` | to 112-113 | 6.2 / 10 | 9.3 / 12 | 11.0 / 14 | 11.9 / 14 | 14.4 / 20 | 16.3 / 19 | | 0.12 |
| `0011` | to 120-121 | 5.5 / 11 | 9.0 / 14 | 9.8 / 12 | 11.1 / 13 | 13.1 / 18 | 15.4 / 20 | 22 / 22 | 0.12 |
| `0111` | to 128-130 | 5.3 / 8 | 8.2 / 11 | 9.6 / 14 | 12.7 / 17 | 11.4 / 14 | 13.7 / 18 | 14.6 / 16 | 0.06 |

The upper-half slope is the least-squares slope of the phase-maximal `K` against `W` over the
upper half of the widths reached. The 120-130 entry for `0011` is the single width 120. The
overhang is between 0 and 22 throughout and rises slowly: about one step per ten widths for
`0001` and `0011` and about one per sixteen for `0111`. Over this range a linear overhang with
those slopes and a logarithmic one are not separated. The run stopped on a decision, not a
budget: one UNSAT proof per width took a median of 9 to 24 s at widths 60 to 69 and 290 to 1480 s
at widths 110 to 130, doubling about every ten widths. Above `W = 26` the upper bounds rest on
CaDiCaL; `recheck_glucose.py` rebuilt the formula with Glucose 4 at `W = 30, 35, ..., 60` for
every word and phase, and all 84 recorded maxima were confirmed, satisfiable at `T` and
unsatisfiable at `T + 1`.

**Rules 90 and 210 have overhang at most 2.** Through `W = 40` at phase 0, the same computation
gives `K <= 2` for `0001` and `K <= 1` for `0011` and `0111` under both rules, against a
phase-maximal `K` of 7 to 13 for Rule 30 at the widths 20 to 40 sampled the same way. These are the like-for-like controls: same words, same
widths, same encoder. Both rules are left-permutive and both have the advancing left edge, so the
overhang of Rule 30 is not explained by those two properties alone.

## 4. Extremal rows, and the tails that set the overhang

**Extremal rows are highly degenerate.** At `W = 26` the number of right halves attaining the
maximum is between 57,920 and 2,373,888 of the 67,108,864, depending on word and phase; at
`W = 22` it reaches 1,591,120 of 4,194,304 for `0111` at phase 3. A SAT witness is one arbitrary
member of such a set, which is why consecutive SAT witnesses share almost nothing (between 1 and 5
of 55 consecutive pairs at `0001` nest as central windows of the next). No structure is to be
read from a single witness.

**The `2^W` right halves produce few distinct left tails.** `tail_count.py` counts the distinct
words `(L_R(W+1), ..., L_R(W+J))` over all `R`, with `J = 40` (39 at `W = 24`). Mean over the
four phases:

| W | 6 | 8 | 10 | 12 | 14 | 16 | 18 | 20 | 22 | 24 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `0001` | 27 | 81 | 198 | 392 | 626 | 862 | 1,066 | 1,260 | 1,450 | 1,562 |
| `0011` | 24 | 64 | 134 | 230 | 330 | 418 | 515 | 601 | 676 | 702 |
| `0111` | 21 | 47 | 80 | 120 | 155 | 188 | 219 | 238 | 271 | 283 |
| `2^W` | 64 | 256 | 1,024 | 4,096 | 16,384 | 65,536 | 262,144 | 1,048,576 | 4,194,304 | 16,777,216 |

From `W = 12` on the count grows by less than its own size per two widths and the increments
shrink: for `0111` they are 35, 33, 31, 19, 33 and 12 per two widths between 12 and 24. Over this
range the count is far closer to polynomial than to exponential in `W`, and its growth is
slowing. `verify.py` recomputes it for `0111` at `W = 8` and 10 by plain-list completion.

**Every cell of the right half matters, but jointly they carry little.** Flipping cell `j` of the
right half changes the tail for 99 to 100 percent of right halves at `j = 1`, falling to 10
to 39 percent at `j = W` (`W = 14` and 18, words `0001` and `0111`, phase 0). So the collapse to a
few hundred tails is not a matter of ignored cells: the tail depends on all of `R` through a map
with small image.

**Most of the collapse is already in column 1 of the driven half-line.** The tail `L_R` is a
function of column 0, which is fixed, and column 1 alone, so its count is at most the number of
distinct column-1 traces `x_1(0..T)` over the same right halves. Means over the four phases, at
`T = W + 40` (63 at `W = 24`):

| W | 8 | 12 | 16 | 20 | 24 |
|---|---:|---:|---:|---:|---:|
| `0001` column-1 traces / traces from `t = W` / left tails | 93 / 58 / 81 | 545 / 159 / 392 | 1,359 / 223 / 862 | 2,140 / 235 / 1,260 | 2,793 / 215 / 1,562 |
| `0011` | 74 / 36 / 64 | 310 / 82 / 230 | 649 / 100 / 418 | 1,010 / 102 / 601 | 1,276 / 89 / 702 |
| `0111` | 86 / 54 / 47 | 452 / 165 / 120 | 1,159 / 227 / 188 | 1,876 / 232 / 238 | 2,416 / 211 / 283 |

Three things follow, each at this window of about 40 steps past `W`. The driven half-line's
column-1 trace takes only a few thousand values over `2^24` right halves, so within the window the
collapse from `2^W` belongs mainly to the half-line, not to left completion. The part of the trace
from time `W` on takes about 230, 100 and 230 values for the three words at `W = 16` to 24. That
count is not a width-independent property of the half-line: with windows long enough to cover the
seeds' transients it grows by about 1.5 to 1.75 per width (583, 3,571 and 18,470 at `W = 12`, 16
and 20 for `0111` at 640 steps; `../left-pin-forcing/RESULTS.md` section 3, added 2026-10-01).
The overhang depends only on the first `K + 1` tail positions, so the window used here is the
right one for section 5's comparison, but not for any statement about the late traces as
infinite sequences. And by `W = 24` left completion compresses the
full traces a further 1.8 to 8.5 times, the most for `0111`, yet its tails still outnumber the late
traces, so they depend on the early part of column 1 as well. This is the temporal counterpart
of what `r30-dhs-0111-anchored-language-width-independent` and
`r30-dhs-factor-complexity-saturates-column-nine` record spatially for the same half-line: the
windows anchored at column 1 at late times form a small width-stable language at `0111` and a
width-unstable one at `0011` and `0001`, while from column 9 outward the spatial language is
full.

## 5. What this does and does not say

The overhang `K(W)` is the longest zero run at the start of a few hundred to a few thousand
distinct tails, not of `2^W` independent ones. If the tails behaved like that many random words,
`K(W)` would be about the base-two logarithm of their number, 10.6, 9.5 and 8.1 for `0001`,
`0011` and `0111` at `W = 24`; the measured `K(W)` there is 11, 7 and 9. That agreement is an
inference, not a measurement, and it is the mechanism that would make the slow rise of section 3
logarithmic rather than linear.

Nothing here decides P1 at any of the three words. P1 at `c` needs `T_c(W)` finite for every `W`,
which every growth rate measured here, bounded, logarithmic or linear with slope below one,
permits. What the measurements bear on is the shape of a proof. A bound of the form "the zero
exterior kills the column within a fixed delay of reaching the centre" is not supported: the
overhang rises across the whole range reached, though a bound above 22 is not excluded. The
object a proof would have to control is the column-1 language of the driven half-line over
finite right halves, read through left completion. Within the window used here its full traces
and the left tails they induce grow far more slowly than `2^W`; over windows long enough to cover
the transients its late part grows exponentially in `W`, so it is not a finite set.
Whether the number of tails is polynomial in `W` is open; if it is, and a tail's leading zero run
exceeds the base-two logarithm of that number by more than a constant only under some structural
condition, then `T_c(W) - W` is `O(log W)`, and in particular finite.

## Reproduction

```sh
cd experiments/rule30/finite-row-sustain
uv run python sustain_sat.py --Wmax 6000 --Tcap 20000 --hours 8 --per-run-hours 2 --workers 10
uv run python analyze.py                                  # writes generated/summary.json
for w in 0001 0011 0111; do for f in 0 1 2 3; do
  uv run python extremal_rows.py --Wmax 26 --words $w --phases $f \
    --out generated/extremal/$w-f$f.json; done; done
for w in 0001 0011 0111; do
  uv run python tail_count.py --Wmax 24 --words $w --out generated/tail_count_$w.json; done
uv run python controls.py                                  # Rule 90 and Rule 210 controls
uv run python recheck_glucose.py                           # second solver at W = 30..60
uv run python verify.py                                    # writes verification.json
```

`sustain_sat.py` resumes from `generated/sustain_state.json`; the run recorded here stopped by
hand at 20:05 at widths 112 to 130, about four and a half hours after it started, on the
decision that further widths could not separate the growth rates. Until about width 93 each
width searched by doubling and bisection, and from there by a single upward step from the
previous width; both are exact. The tail counts were produced twice, the second time by the
commands above, and agree at every word, phase and width; the controls likewise reproduce.
