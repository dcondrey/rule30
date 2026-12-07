# Period four, pushed further: settling exhaustive to width 27, the 0111 onset and certificate depth, no periodic orbit with a zero-time 1, and the left half as a random-looking source

Dated 2026-10-02. Computations in this directory: `census_bitsliced.py`, `census_part.py`,
`merge_parts.py`, `run_parts_0111.sh` (exhaustive settling census), `min_width_witness.py`
(narrowest late witnesses), `periodic_orbits.py` (space-time-periodic orbits),
`translate_onset.py`, `lhp_complexity.py`; independent check `verify.py`, receipt
`verification.json`. Two-sided sustain enumerations for other periods are in
`../finite-row-sustain/generated/other_periods/`, and the Lean formalization of four steps of
the chain is in `../formal-barriers/`. Statements are exact finite computations replayed by the
verifier unless marked as a reading.

## 1. Settling at period four, exhaustive to width 27 at 0111 and 24 at 0011 and 0001

**Every right seed tested settles.** The open lemma at each period-four word is that every
finite right seed of the driven half-line `RHP(R, c)` gives a column 1 eventually periodic on
the zero set of `c`. `census_bitsliced.py` runs every seed `R` of width at most `W` at once,
64 to a machine word, to horizon 3000, keeping only the backward cone of column 1, and records
for each seed the last time `t` with `x_1(t) != x_1(t+8)` and the eventual period of column 1.
Before any width above 14 ran it reproduced the catalogued census exactly (at 0111, width 14:
period 2 on 414 seeds, 8 on 15,970) and the exhaustive onsets 404, 460 and 520 at widths 13 to
15 from seeds 2125, 9042 and 30442. Splitting a width across processes reproduces the serial
run exactly at width 16.

| Word | widths | seeds at the largest width | column-1 periods | unsettled |
|---|---|---:|---|---:|
| `0111` | 14 to 27 | 134,217,728 | 2 and 8 only | 0 |
| `0011` | 14 to 24 | 16,777,216 | 4 only | 0 |
| `0001` | 14 to 24 | 16,777,216 | 4 only | 0 |

This extends `r30-dhs-period-four-adjacent-column-periodicity`, exhaustive to width 14, by
thirteen cells at 0111 and ten at the other two words. It is a census and not a proof; it is
also the first place a counterexample to settling would have appeared, and none did. The latest
column-1 settling time at 0011 rose to 2,556 at width 24 against the horizon of 3000, so wider
runs there need a longer horizon.

## 2. The onset at 0111 grows slowly and in steps

**Maximum onset against seed width.** At 0111 the finite seeds have a single attractor, so the
last zero time at which column 1 differs from the empty seed's is a well-defined onset:

| W | 13 | 14 | 15-16 | 17 | 18-19 | 20 | 21-23 | 24-25 | 26-27 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| max onset | 404 | 460 | 520 | 684 | 732 | 780 | 908 | 960 | 972 |
| seed | 2125 | 9042 | 30442 | 118623 | 159466 | 653900 | 1201155 | 9105893 | 35464913 |

Every maximiser is re-simulated by the verifier on a plain list. The onset grows by plateaus
and jumps, about 570 over 13 widths, far below the linear growth that the light cone would
allow. Whether it is bounded is not decided: a bounded onset would give a uniform cone
certificate and exclude 0111 outright, while the measured growth has not stopped.

**No uniform certificate at 0111 exists at depth 700 or less.** `min_width_witness.py` finds
the narrowest seed with `x_1(T) = 1` at a zero time `T`, from a CNF over the cone with the
width bounded by assumptions. Narrowest widths: 3, 4, 7, 7, 8, 4, 7, 6 at `T` = 20 to 160 in
steps of 20; 11 at 200 and 300; 14 at 400; 15 at 520; 20 at 600 and 700. Each witness is
replayed by simulation; the minimality, that no narrower seed works, rests on CaDiCaL UNSAT
answers and is not replayed. Since the empty seed has `x_1 = 0` at those times, a single-depth
certificate for that residue lies deeper than 700, which sharpens the 524 of
`r30-dhs-0111-certificate-depth-lower-bound`; this bound rests only on the replayed witness. The
witness widths are consistent with the census, whose width-20 seeds disagree as late as 780.

## 3. No space-time-periodic orbit carries a zero-time 1 at 0111

**The only periodic orbits settle.** A space-time pattern on columns `x >= 0`, periodic in time
with period `P` and with column 0 the drive, is an infinite path in a finite graph of
consistent pairs of `P`-periodic columns, because Rule 30 at column `i` fixes column `i + 1`
where column `i` is 0 and leaves it free where it is 1. Every such pattern is the forward
orbit of an infinite right row. At 0111 the search finds no pattern whose column 1 is 1 at a
zero time for `P` = 4, 8, 12, 16, 20, 24 and 28 (`P <= 12` at every phase, larger `P` at phase
0, which covers every phase since the phases of a period-four drive are time-shifts of one
another). For `P <= 12` the search also enumerated every periodic orbit, and the only one has
column 1 alternating `0101...`, zero at every zero time. With the constant drive
and at 0011 and 0001 the same search does find orbits with a zero-time 1, so it is not vacuous.
So no witness in the tested globally periodic class, through period 28, explains the late
disagreements of section 2, and a proof that no certificate exists at any depth cannot come
from a periodic infinite row of period at most 28. The run at `P = 32` was stopped during start
enumeration and gives no result.

**Distance from the wall absorbs a seed.** Moving a seed `s` by `d` zeros away from the wall,
for `s` in `1`, `11`, `111`, `1111`, `1101111`, `00011001`, removes every zero-time
disagreement with the empty seed for `d >= 20`, at every `d` up to 300 and horizon 2,500. The
late disagreements therefore come from structure near the wall, not from far cells.

## 4. The left half is a random-looking source on the zero set

**The pin's free bits look like fair coins.** In a finite row with eventual centre column `c`,
the rule at the centre ties the halves together at each zero time:
`x_1(t) = c(t+1) XOR l(t)`, with `l` column `-1` of the driven left half-plane. For the lone
seed and for random left parts of widths 8 and 16, `l` on the zero set after a burn-in has
3,904 to 4,096 of the 4,096 possible windows of length 12 at all three words, and the
length-16 counts are limited only by the sample length (`lhp_complexity.py`, 12,288 to 36,864
samples). The left half therefore supplies, on the zero set, a sequence with no visible
structure, while every right seed measured in section 1 settles into a period dividing 8. A
counterexample at these words would need a finite, settling right half to reproduce that
sequence for ever. This is a reading of the measurements, not a theorem. It suggests a sharper
pair of statements than the present chain: a quantitative left-half theorem, giving column
`-1` on the zero set superlinear subword complexity (by Morse and Hedlund, linear complexity is
exactly non-periodicity, which `c4526cb8dfb7eb13` already proves), and a right-half statement
weaker than settling, that the column-1 trace on the zero set has lower complexity than that.

## 5. Other periods show the same two-sided overhang

**No other word is more rigid.** The two-sided sustain overhang `K(W)` of
`r30-frs-period-four-sustain-overhang`, enumerated over all right halves to width 26 for every
phase of `01`, `001`, `011`, `00001`, `00011`, `00101`, `00111`, `01011` and `01111`, stays
between 2 and 13 at every width, as at period four. The largest values are 13 for `01` at width
22 and for `01011` at width 14. No word has an overhang that stays at 0 or decreases, so no
period offers a shortcut through rigidity.

## Reproduction

```sh
cd experiments/rule30/periodic-orbits
uv run python census_bitsliced.py 0111 --Ws 12,13,14,15 --T 3000 --out census_gate_0111_W12-15.json
uv run python census_bitsliced.py 0111 --Ws 14,15,16,17,18,19 --T 3000
./run_parts_0111.sh                       # widths 20-27 (stopped during 28), 8 processes each
uv run python census_bitsliced.py 0011 --Ws 12,14,16,17,18,19,20,21,22,23,24 --T 3000
uv run python census_bitsliced.py 0001 --Ws 12,14,16,17,18,19,20,21,22,23,24 --T 3000
uv run python min_width_witness.py 0111 20,40,60,80,100,120,140,160
uv run python min_width_witness.py 0111 200,300,400,520,600,700 28 > min_width_deep.log
uv run python periodic_orbits.py 0111 4,8,12
uv run python translate_onset.py 0111 1,11,111,1111,1101111,00011001 300 2500
uv run python lhp_complexity.py
uv run python verify.py                   # writes verification.json
```

The width-16 to 28 period-orbit searches at phase 0 were run through `periodic_orbits.search`
directly; their outputs are in `orbits_P16_28.txt`.
