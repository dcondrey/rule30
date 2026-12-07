# The period-two drive 01: trigger identity, bounded returns, and a reduction of response periodicity to one closed window component that the data do not support

Dated 2026-10-07. Setting as in `../right-response-target/RIGHT_RESPONSE_TARGET.md` and
`../bare-wall-return/RESULTS.md`, transferred from the drive 0111 to the drive 01. Nothing here
changes the status of P1 or of the period-two rung (PT2). No proof of response periodicity (RP) at
01 is claimed, and no refutation: a finite horizon cannot show that a sequence is not eventually
periodic.

## 0. Pre-registration

The questions and criteria were fixed from the research question, and coded into the scripts, before
any census number was read. They are written into this file afterwards.

* Q1. Derive the zero-phase sample law for `G2 = U_1 o U_0`, the trigger set `H2`, the width law and
  the first-return structure; check on every `y < 2^20`.
* Q2. Is the eventual visible response zero, or periodic and nonzero, or neither within the horizon?
  Census of every seed of width at most 22 and of sampled wider seeds. Criterion: the least
  `p <= 64` with `rho_k = rho_(k+p)` for every `k` in `[K/2, K-p)`; with `K = 8192` blocks
  (16,384 time steps) the periodic tail spans at least 64 periods. A seed with no such `p` is
  "undetermined at this horizon", is reported as a candidate counterexample to RP at period two,
  and, if such seeds are typical, the route is declared unsupported for the drive 01.
* Q3. Width law, return widening, and the greatest pattern-safe window sets (analogue of `S20`);
  entry test for every seed of width at most 22.
* Q4. Exact logical relation of RP at 01 to PT2, SEP, mortality and BWH+, with proofs or named gaps.

## 1. Prior art

A catalogue search (`data/research-metadata/rule30_research_db.jsonl`, all problems; terms
half-line, right seed, zero phase, PT2, period-two, 0101, (01), alternating, SEP, mortality, BWH,
trigger, response, settling, driven, first return, strongly connected, window graph, 00001, 10000)
returns the following records, which already settle most of Q2 and part of Q1.

* With the centre pinned to `t mod 2`, the visible response is `h(2k) = rho_k = s(2k,1)`, and
  `rho` is hard-core (`r30-hcad-left-half-plane-determined-by-rho`); five consecutive zeros are
  impossible (`42631811e7474f41`); the seven frozen forbidden factors and their gap form are in
  `r30-tpsn-gap-reformulation-of-frozen-factors`.
* An eventually periodic `rho(y)` admits no finite left partner keeping the pin
  (`r30-rsm-eventually-periodic-traces-safe`), so RP at 01 for every finite `y` implies PT2; the
  general-period form is `r30-dhs-per-word-exclusion-general-period`.
* PT2 is exactly "the reconstructed left row `xhat(y)` has infinite support for every finite `y`"
  (`r30-rsm-prefix-lemma`).
* Data against RP at 01: the zero seed shows no period through `k = 65,536`; at width 16 only
  1,905 of 65,536 seeds are decided, by shields or traps (`r30-rsm-width16-decided-seeds`); the
  robust shields all carry the trace `(01)^omega` (`r30-rsm-robust-shield-classification`); at
  width 12, 3,936 of 4,096 seeds do not settle, and period two "survives nothing" in the per-word
  route (`experiments/rule30/driven-halfline-settling/RESULTS.md`, section 1 and section 11).
* The cyclic-component certificate used in section 4 below was applied at the period-four words
  and fails for Rule 30 there (`r30-dhs-settling-certificate-rule210-only`).
* Every actual alternating-centre `rho` tail is a path in a factor-avoidance graph with exactly one
  recurrent component of 811 states (`r30-close-cumulative-necessary-factor-graph`); that is a
  factor-language cousin of the window component `A20` below.
* The traces of width-16 seeds spend about 97 percent of their time in the word `(00001)` with
  single displaced ones, and some settle late with period 18 for a while
  (`RESULTS-RIGHT-SEED-MARGIN.md` sections 6 and 7). Section 2.3 below is a sharpening of that
  description: in the catalogue's zero-count units, gaps of 3 and 5 are zero-runs of 2 and 4, and
  `m = 3` below is the period-18 word.

Sections 2.1, 2.2 and 3 are re-derivation and validation of known material, extended to width 22
and to `2^20` blocks. What section 4 adds is the window-component reduction at 01: the closed
component `A20`, the exact correspondence between final component and census verdict, and the
`{3, 5}` gap law inside `A20`. A search in zero-count units (`2^omega`, `4^omega`, `(42)`, `{2,4}`,
displaced, period-5 regime) found no record of these.

## 2. Exact objects at the drive 01 (Q1)

Encoding: cell `j` in bit `j-1` of `y`, `U_b(y) = ((y << 1) | b) ^ (y | (y >> 1))`, boundary `b = 0`
at even and `1` at odd times, `G2 = U_1 o U_0`, `rho_k(y) = G2^k(y) & 1`. This is the convention of
`RESULTS-RIGHT-SEED-MARGIN.md` (`s(t,0) = t mod 2`). The drive `10` gives nothing new: its
response from `y` is the drive-01 response from `U_1(y)`, and the drive-01 response from `y` is the
drive-10 response from `U_0(y)`, so RP for all finite seeds holds at one phase iff it holds at the
other.

### 2.1 Trigger identity

**`G2(y) & 1 = 1` exactly when `y mod 8 = 0`, that is, when cells 1, 2, 3 are all zero.** After
`U_0`, cell 1 is `x1 | x2` and cell 2 is `x1 ^ (x2 | x3)`; after `U_1`, cell 1 is
`1 ^ ((x1 | x2) | (x1 ^ (x2 | x3)))`, which is `0` if `x1 = 1` and `1 ^ (x2 | x3)` if `x1 = 0`.
So `H2 = 8Z` (the zero row included, `G2(0) = 1`), against `H = {y mod 32 in {8,16,24}}` at 0111.
Checked for every `y < 2^20` with the packed update and for every `y < 2^14` with a cell-list update
read from the eight-entry table, whole rows equal (`trigger_01.py`).

Consequences, each for every row, finite or infinite, and every time:

* `rho_k = 1` makes `G2^k(y)` odd, hence not in `H2`, so `rho` has no factor `11` (the known
  hard-core law, here in one line).
* The sample language over all rows is exact by enumeration, because `rho_0 .. rho_(L-1)` read only
  cells `1 .. 2L-1`: word counts 2, 3, 5, 8, 12, 17, 25, 36, 50, 68, 91, 119 for `L = 1 .. 12` (the
  first eight equal gate G1 of `RESULTS-RIGHT-SEED-MARGIN.md`); minimal forbidden words through
  length 12 are `11`, `00000`, `101001`, `0100101`, `010010001`, `0101010000`, `0101000101`, and five
  of lengths 11 and 12 (`trigger_01.json`). The first seven are the frozen factors of
  `r30-tpsn-gap-reformulation-of-frozen-factors`.

### 2.2 Width law and bounded first returns

**Each block adds exactly two cells, and every first return to `H2` takes between two and five
blocks.** `bitlen(U_b(y)) = bitlen(y) + 1` for `y > 0` (the top bit of `y << 1` cannot cancel; checked
for `y < 2^20`, both `b`), so `bitlen(G2^k(y)) = bitlen(y) + 2k`. A return `h -> h'` has
`tau >= 2` (no `11`) and `tau <= 5` (no `00000`), so it widens the row by `2 tau`, between 4 and 10
cells. Over the 8,192 rows of `H2` below `2^16` the gaps 2, 3, 4, 5 occur 1,536, 1,536, 2,560 and
2,560 times.

The 0111 target (finitely many trigger visits, equivalently no infinite first-return chain) has no
analogue here: every row visits `H2` at least once in every five blocks, so eventual zero response
is impossible for every row, finite or infinite. The visible response is the return-gap word over
`{2, 3, 4, 5}`, and **RP at 01 for a seed is exactly eventual periodicity of its return-gap word.**
The open question is periodicity of an infinite word over a four-letter alphabet, not termination,
so a well-founded rank on returns, the tool sought at 0111, does not apply.

### 2.3 Gaps inside the absorbing component

Section 4.2 shows that, once the 20-cell window lies in the component `A20`, no path has a sample
word containing `101` or `10001`. **From then on the gap word is over `{3, 5}`: the response is a
concatenation of `100` and `10000`.** RP for such a seed is then eventual periodicity of the sequence
`m_1, m_2, ...` of the numbers of 5-gaps between consecutive 3-gaps (with "eventually no 3-gap",
the response `(00001)^omega`, as one admissible case: the window graph allows it inside `A20`).

## 3. Eventual visible response (Q2)

`census01.c` simulates 64 seeds per word lane, exactly (support and backward light cone only), and
is checked against a Python-integer re-computation on random records of every run
(`records01.py`). Horizon `K = 8192` blocks.

**Every seed of width at most 22** (4,194,304 seeds, `census_w22_K8192.json`):

| eventual response | seeds | preperiod median / p90 / p99 / max (blocks) | longest transient |
|---|---|---|---|
| `(01)` | 120,568 | 3 / 15 / 43 / 120 | `0x937ca` |
| `(0000101)` (gaps 5, 2) | 31,440 | 1 / 17 / 42 / 753 | `0x84d8d` |
| `(00001)` | 199 | 0 / 7 / 9 / 9 | `0xf6953` |
| no period `<= 64` | **4,042,097 (96.4 percent)** | | |

No seed has eventual response zero, as section 2.2 requires. No periodic class other than these
three occurs; the terminal gap words named in `r30-tpsn-gap-reformulation-of-frozen-factors` are
`(01)`, `(001)`, `(00001)` and `(0000101)`, and `(001)` never occurs. Cross-checks against the
archive: among seeds below `2^12`, 160 settle (118 of period 2, 42 of period 7), the 160 of
`driven-halfline-settling/RESULTS.md`; below `2^16`, 1,913 of period 2, 577 of period 7 and 5 of
period 5, the counts of `RESULTS-RIGHT-SEED-MARGIN.md` section 7, and the five period-5 seeds are
its `20dc`, `60dc`, `99cb`, `9b6a`, `a0dc` (its 4,170 late period-5 and 140
period-18 settlers at `k = 2048` do not survive this horizon, as its spot check already found).

**The undetermined seeds are the candidate counterexamples to RP at period two, and they are the
typical case.** For every one of the 4,042,097 the last disagreement `rho_k != rho_(k+5)` lies in
the final quarter of the horizon (minimum index 7,846 of 8,192; median 8,175); the number of such
disagreements is 476 to 1,073 (median 593); the density of ones is 0.2115 to 0.2336 (median
0.2145), between the `(00001)` value 0.2 and the `(0000101)` value 0.286.

**Sampled wider seeds** (65,536 per width with highest cell exactly `W`, `census_sampled_K8192.json`):
undetermined 63,121, 63,063, 63,239, 63,177, 63,177 at `W = 24, 28, 32, 48, 64`; the periodic classes
are the same three, in the same proportions, with longest transients 174, 173, 276, 131, 94 blocks.

**Long horizon** (`long_runs_K1048576.json`, `K = 2^20` blocks, period search `p <= 4096`, tail
`2^19`): seeds `0, 1, 2, 3, 5, 7, 0x1d3e775` (the deep-margin seed of `RESULTS-RIGHT-SEED-MARGIN.md`)
and the right half of the singleton row at time 63 (`0x7fff4c48f48b74fa`, an unrelated control
whose centre is not pinned) show no period. Seeds 0, 1, 3, 5 coincide after a short transient. For
seed 0: 37,216 gaps of 3 and 187,376 of 5 over `2^20` blocks, the last gap of 2 or 4 at block 145,
the last gap of 3 at block 1,048,374; the numbers `m` of 5-gaps between consecutive 3-gaps take the
values 0, 1, 3 to 33, 35, 37, 39 and 41, never 2, with 3 the most common (61 percent), then 5, 9, 7,
10. The window graph allows `m = 2` inside `A20`, so its absence is not explained at `D = 20`. The control seed
`0x20` keeps `(01)` throughout.

Answer to Q2: the stronger target "eventual zero response" is false for every row (section 2.2).
Seeds do settle into nonzero periodic responses, `(01)`, `(0000101)` or `(00001)`, but only 3.6
percent of them within `2^14` time steps, and none of the eight non-settling seeds run to `2^21`
time steps (five distinct traces after short transients) settles with period at most 4,096. RP at 01 is unsupported by every measurement.

## 4. Window graph: safe sets and a one-component reduction (Q3)

Windows are cells `1 .. D` at zero-phase times; after one block cells `1 .. D` read cells
`1 .. D+2`, so each window has four successors and every row, finite or infinite, follows a path.

### 4.1 Pattern-safe sets

`S_a` is the greatest set of (phase mod `q`, window) states with cell 1 equal to `a_i` and every
successor in `S_a`; a row entering it has response `a` forever, whatever its tail (`safe01.py`, every
primitive necklace avoiding `11` and `00000`, `q <= 10`, 23 patterns). The zero pattern,
the analogue of `S20` at 0111, is excluded by the five-zero law.

| `D` | 8 to 18 | 20 | 22 | 24 |
|---|---|---|---|---|
| `S_(01)` (phase 0 + phase 1) | 0 | 1,127 + 2,477 | 5,773 + 13,169 | 27,332 + 62,580 |
| every other pattern | 0 | 0 | 0 | 0 |

**A safe set exists only for the response `(01)`, from window 20, matching the archive's robust
shields; through `D = 24` no pattern of period 5, 7, 8 or any other `q <= 10` has a safe set.** Entry (window at checkpoint blocks 0, 32, 128, 512, 4096, 8160): 117,824 seeds of width
at most 22 enter `S_(01)` at `D = 20`, all by block 128, and the same 117,824 at `D = 22`; every
entered seed has census response `(01)` (no inconsistency). Of the 152,207 settled seeds, 34,383 do
not enter: 2,744 of period 2, all of period 7 and all of period 5. `verify01.py` re-checks closure
of `S_(01)` at `D = 20` with a separate cell-by-cell successor and rejects a corrupted copy.

### 4.2 The recurrent structure at D = 20

Every infinite path of a finite graph stays eventually in one nontrivial strongly connected
component. At `D = 20` the window graph has exactly six (`scc01.py`, `scc01_D20.json`), 12,152 of
1,048,576 windows:

| component | windows | graph period | cell 1 on cyclic classes | reaches |
|---|---|---|---|---|
| `A20` | 5,221 | 1 | mixed | none (closed) |
| `B20` | 3,716 | 1 | mixed | `A20`, `P5` |
| `C20` | 3,106 | 1 | mixed | `A20`, `B20`, `S`, `P5` |
| `S` (recurrent part of `S_(01)`) | 88 | 4 | `1010` | none |
| `P5` | 12 | 5 | `00001` | `A20` |
| `P8` | 9 | 8 | `00100010` | all others |

In `S`, `P5` and `P8` cell 1 is a function of the cyclic class, so a row that ends there has an
eventually periodic response. `P8` carries the response `(0001)`, of period 4 in blocks; no seed in
any census ends there, and it is probably an over-approximation of the window graph (whose exterior
bits are free, while real exteriors are not). Hence, for every row, finite or infinite: **its response is eventually
periodic unless its 20-window ends in `A20`, `B20` or `C20`.** `A20` has no edge leaving it
(`verify01.py`: closed under all four exteriors, no safe window inside, and two closed walks through
window 106 of lengths 28 and 38 whose cell-1 words are not powers of a common word, so the graph
alone cannot force periodicity inside it). Along every path inside `A20` the length-6 sample words
number 8 and contain neither `101` nor `10001`, which is section 2.3. On real orbits: the eight
long seeds enter `A20` at blocks 157, 156, 4, 156, 156, 50, 11 and 21 (seed 0 after its last gap of
2 or 4 at block 145), and none of them, nor 1,000 randomly chosen undetermined census seeds (entry
median 15, maximum 1,220 blocks), leaves `A20` or shows `101` or `10001` after entry through 1,500
to 3,000 blocks (`verify01.py` repeats this for the long seeds and every seed below `2^12` that
ends in `A20`: 3,936 of the 4,096, the archive's count of non-settling width-12 seeds).

### 4.3 Where real seeds end

**The final 20-window of every one of the 4,194,304 seeds of width at most 22 lies in a nontrivial
component, and the component predicts the census verdict without exception:** all 4,042,097
undetermined seeds end in `A20` and none of the settled ones does; `B20` holds exactly the 31,440
period-7 seeds, `C20` exactly the 2,744 period-2 seeds outside `S_(01)`, `S` the 117,824 safe-set
entries, `P5` the 199 period-5 seeds, and `P8` none. The same holds, class by class, for all 327,680
sampled seeds of widths 24 to 64. Entry into `A20` is early: by block 32 for 75 percent of the seeds that end there,
by block 512 for 99.1 percent, and between blocks 512 and 4096 for the remaining 34,462. At `D = 22` the picture
is unchanged (`scc01_D22.json`): `A22` has 13,276 windows, is closed and holds the same 4,042,097
seeds; the period-5 component has 5 windows and the recurrent part of the safe set 261.

So at the drive 01 the open case is the stay in one closed component, as at 0111, with two
differences that make it worse: entering `A20` is the generic outcome (96.4 percent, against a
minority at 0111), and what must be shown inside it is eventual periodicity of an infinite
`{3, 5}`-gap word, not finiteness of a set of visits.

**The open lemma in this formulation is: every finite seed whose 20-window enters `A20` has an
eventually periodic sequence of 3-gap spacings.** It is necessary and sufficient for RP at 01 on
those seeds, and RP for the remaining seeds is open only on `B20` and `C20`. No seed in the census
supports it.

## 5. Logical relations (Q4)

Write RP01 for "for every finite `y`, `rho(y)` is eventually periodic".

1. **RP01 implies PT2.** Proved: `r30-rsm-eventually-periodic-traces-safe` (labelled `[U]` in its
   source, resting on the Jen and Kopra two-adjacent-columns argument as applied there); with the
   prefix lemma, an eventually periodic `rho(y)` makes `xhat(y)` infinite.
2. **PT2 does not reduce to RP01.** PT2 is "`xhat(y)` is never finite", which needs only that no
   trace of a finite right seed equals the demand of a finite left row. RP01 additionally forbids
   aperiodic traces that no finite left row matches. No converse is known, and on the data RP01
   fails to be supported while the left-only statement S3 of `RESULTS-RIGHT-SEED-MARGIN.md`
   (no finite left row keeps the pin's left half forever) holds for every seed of width at most 62.
   RP01 and S3 are the two one-sided strengthenings of PT2; the data favour the left one.
3. **SEP, mortality and BWH+ each imply PT2**, kernel-checked: `r30-lean-sep-implies-pt2`,
   `r30-lean-alternating-trace-mortality-implies-pt2`, and BWH+ with the small cases implies RW,
   which implies SEP (`r30-lean-bwh-implies-rw`). All three are statements about the left frontier
   or endpoint orbit, not about right seeds.
4. **No implication between RP01 and SEP (or mortality, or BWH+) is established in either
   direction, and no route to one is known.** The only known connection between them runs through
   PT2, and the period-two chain is proved only in the direction "a counterexample to PT2 gives a
   failure of SEP" (`PROOF-STATE-CAPSULE.md` section 1; `1923942dd4da0091` is recorded without
   independent support for exactness), so PT2 implies SEP is not available; a direct argument from
   RP01 to SEP is not excluded, only unknown. For the converse, SEP is a left-side statement and
   says nothing about right traces of seeds with no finite left partner; if RP01 is false while SEP
   is true, there is no such implication. This is a gap, not a separation.
5. **Right-response settling at 01 coincides with zero-set settling at 01**, since the zero set of
   `(01)` is the even times and `h` is `rho`; by `r30-odd-sample-exact-period-preservation` it also
   coincides with eventual periodicity of column 1, so the adjacent-column criterion adds nothing
   at this word.

## 6. Reading

The right-response formulation at 01 does give exact objects: the trigger `H2` = rows beginning
`000`, returns of two to five blocks that widen the row by four to ten cells, a five-way
classification of eventual behaviour by the 20-window component, and inside the absorbing
component a binary `{3, 5}`-gap word. It does not give a cleaner open lemma for period two. The
lemma it produces, eventual periodicity of the 3-gap spacings for every seed that enters `A20`, is
stronger than PT2, has no well-founded-rank form, and is contradicted in spirit by every
measurement: 96.4 percent of seeds of width at most 22 enter `A20` early and none of them shows a
period through 16,384 time steps, and five distinct long traces show none with period at most
4,096 through `2^21` time steps. A proof of PT2 by this route would need that lemma; the period-two rung is more
plausibly reached through the left-side formulations (SEP, mortality, BWH+, S3), which do not ask
the right trace to settle.

## Reproduction

From this directory (`S` a scratch directory; record files are 64 bytes per seed and are kept out
of the tree):

```sh
uv run --offline --no-project python trigger_01.py                                   # ~3 min
cc -O3 -o $S/census01 census01.c
for p in 0 1 2 3; do $S/census01 exh 22 8192 64 $p 4 $S/w22_K8192_p$p.bin & done; wait
for w in 24 28 32 48 64; do $S/census01 rand $w 8192 64 65536 $w $S/rand_w${w}_K8192.bin; done
$S/census01 list 64 1048576 4096 long_seeds.txt $S/long.bin $S/long.tr
uv run --offline --no-project --with numpy python records01.py $S/w22_K8192_p0.bin 8192 40
for D in 8 12 16 18 20 22; do uv run --offline --no-project --with numpy python safe01.py $D 10 $S; done
uv run --offline --no-project --with numpy python safe01.py 24 10 $S
cp safe01_D20.json safe01_D22.json $S/
for D in 20 22; do uv run --offline --no-project --with numpy --with scipy python scc01.py $D $S; cp scc01_D$D.json $S/; done
uv run --offline --no-project --with numpy python summarize01.py census_w22_K8192.json 8192 $S 20,22 $S/w22_K8192_p*.bin
uv run --offline --no-project --with numpy python long01.py $S/long.bin $S/long.tr 1048576 4096 long_runs_K1048576.json
uv run --offline --no-project --with numpy python verify01.py $S
```

`census_sampled_K8192.json` collects the five per-width outputs of `summarize01.py` on the `rand`
files.
