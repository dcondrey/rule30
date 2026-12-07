# Right-half-line walls at periods three and four: 001, 011, 0011, 0001

Dated 2026-10-07.

## 0. Pre-registration (written before any census below was run)

**Question.** For each primitive centre word `w` in `{001, 011, 0011, 0001}` (all cyclic phases), give the exact
right-half-line obligation whose proof for every finite right seed would exclude `w` through the per-word exclusion
(`r30-dhs-per-word-exclusion-general-period`), and measure how far that obligation holds.

**Known before this work (catalog, read 2026-10-06).** `r30-dhs-settling-census-p2-8`: `011` fails settling from the
empty seed; `001` has 3,708 of 4,096 width-12 seeds without a detected period at `T = 8192`, five still unsettled at
`2^16`. `r30-si-0011-0001-settling-proved-width-26`: every seed of width at most 26 enters a cap family at `0011` and
`0001`. `r30-bc-0001-three-state-invariant`, `r30-ob-k-union-d-invariance`: a four-cell invariant union at `0001`.
`r30-rr-0011-seed-memory-periodic-response`: at `0011` the eventual response depends on the seed. Before this
pre-registration a prototype was run on period three only: empty-seed responses at all six phases (`001` period 14
on the zero set, `011` none detected) and seeds 0 to 63 under `001` (seed 2 still slipping at sample 17,800). Its
period detector was defective (it accepted period 1 on ten trailing zeros) and none of its verdicts is reused.

**Encoding.** Row `y`, cell `j` in bit `j - 1`; `U_b(y) = ((y << 1) | b) ^ (y | (y >> 1))`; drive `x_0(t) = w(t mod p)`;
one block `G_w = U_(w_(p-1)) o ... o U_(w_0)`; visible samples `x_1(kp + i)` at the zero phases `i` (`w_i = 0`). The
convention is checked by reproducing `G(y) mod 2 = 1_H(y)` at `0111`.

**Definitions fixed in advance.**
- *Trigger*: a visible sample equal to 1. *Slip*: index `k` (in visible samples) with `s(k + Q) != s(k)`, for a
  fixed reference lag `Q` per word, chosen as the least common multiple of the eventual periods observed at width at
  most 12, times the number of zero phases if needed. For words whose eventual responses are nonzero (expected at
  `0011`) only slips, not triggers, count as non-periodic events.
- *Resolved*: the visible sample sequence `s` of length `n` has a period `q <= q_eff = min(Qmax, floor(n / 10))`
  with preperiod at most `0.2 n` and a tail covering at least ten periods; least `q`, then least preperiod.
  Unresolved seeds are re-run alone at four times the horizon before being reported as unresolved.
- *B(r)*: maximum, over resolved seeds of width at most `r`, of the number of triggers (and separately slips) in the
  preperiod.
- *Safe set at window `L`*: the greatest set `D_L` of `L`-prefixes at a fixed phase such that the whole future
  visible sample sequence is the same for every exterior. It is computed by partition refinement over the `2^p`
  exteriors and is closed under every continuation; its samples are eventually periodic because its quotient is
  a finite deterministic graph. Entry of a seed into `D_L` proves that seed's settling.

**Pre-registered outcomes.**
- Exclusion theorem for a word (strong outcome): the window graph on `L`-prefixes outside `D_L` under all
  exteriors is acyclic for some `L`; then every row, finite or not, enters `D_L` and the word is excluded.
- Kill for that route at a word: nontrivial strongly connected components outside `D_L` at every tested `L`, or a
  seed unresolved at four times the horizon. Expected: SCCs at `0011`, `0001` (pumped families), unresolved seeds at
  `001`, `011`.

**Deviations, recorded after the runs.** (a) Four-cell closed sets that fix every zero-phase sample but one were
found after the pre-registration (`partial_safe.py`) and became the main reduction (section 2); the single-depth
cone test (`cone.py`) was added to check one of them independently. (b) The pre-registered trigger count is not the
right event count at `0001`, where the eventual response is nonzero; the number of ones at each zero phase inside the
preperiod, and the number of free-bit ones from the entry into the reduced set on (`AFREE`), were added to
`census.c` afterwards; the latter is reported as `B(r)` at `0001`, next to the pre-registered count. (c) At `001` the
re-run at four times the horizon left 40,600 seeds unresolved, which fires the pre-registered kill. A follow-up that
was not pre-registered then ran a seeded uniform sample of 300 of those seeds and the five catalogued `001`
witnesses to `2^18` and `2^20` steps (section 3.2). (d) Censuses at `001` and `011` were run at the phase as written
only; the phase lemma makes all-seed settling a property of the necklace.

## 1. Results in brief

**At `001` the phase-zero sample is forced: for every right row, finite or infinite, `x_1(3k) = 0` for all
`k >= 8`, and 8 is the least such block.** Hence, for every row, the visible response from block 8 on is
`(0, e_k)` with `e_k = x_2(3k)`, a single bit per block. The proof is a complete case analysis (section 2.2),
checked by three independent computations. This does not exclude `001`: settling still needs `e_k` to be eventually
periodic for every finite seed.

**At `0011` the visible response is exactly `(x_1(4k), 1)` from the first block with `x_1 OR x_2 = 1`, and `(0, 0)` at
every block before it.** The set `{x_1 OR x_2 = 1}` is closed under every continuation, so the obligation reduces,
with no entry condition, to eventual periodicity of the single bit `x_1(4k)`.

**At `0001` the catalogued invariant union `K u {0001}` reduces the response to one bit, `e_k = x_2(4k)`, which is 1
exactly at the block times the row begins `0111`; every seed of width at most 28 enters the union, by block 120, and
in every one of them `e_k` is eventually 0** (proved by safe-set entry for all but 389,564 seeds, observed for those).

**At `011` there is one zero phase, so the response is already one bit, `x_1(3k)`. No seed of width at most 16
settles within `49,152` steps, and in the window model no prefix of at most 20 cells has a response independent of
the exterior.**

**No word is excluded.** For `0011` and `0001` the window graph outside the greatest determined safe set has
nontrivial strongly connected components at every window tested (14 to 20) and every node outside reaches one, so no
fixed-window case analysis closes either word. Every seed of width at most 28 settles at both words: 268,093,493 of
the 268,435,456 at `0011` and 268,045,892 at `0001` by entry into a window-24 safe set (a proof per seed), the rest
by the detector (an observation).

**At `001` the census removal of the word rests on a horizon, not on a non-settling seed.** All five witnesses the
catalog recheck kept as unsettled at `2^16` steps settle onto the empty seed's 14-sample cycle, at sample indices
14,479 to 33,355, beyond the 0.2-horizon preperiod cap of that census (8,738). In a seeded sample of 300 of the
40,600 width-16 seeds unresolved at `49,152` steps, all 300 reach that same cycle, the last by sample 90,531. The
fraction still unsettled decays at a constant rate, about `7 x 10^-5` per visible sample, independently of the
seed width. This is measurement, not proof.

## 2. Exact identities and reductions

### 2.1 The next same-phase sample as a function of a bounded prefix

For each zero phase `i` of each word, read the row at time `kp + i` and apply one block of the rotated word. The
sample `x_1(kp + i + p)` depends only on cells `1..p+1` and equals `1_H(y)` for a set `H` of residues. Cubes are written
`x_1` first, `-` free. Every identity is checked on all `y < 2^20` and on 2,000 random 200-cell rows against the
unbounded update (`identities.py`, `identities.json`); the same script reproduces `H = {8, 16, 24} mod 32` at `0111`.

| word | zero phase (rotation) | cells read | `|H|` | `x_1` one block later is 1 iff |
|---|---|---:|---:|---|
| `001` | 0 (`001`) | 1-4 | 1/16 | `0000` |
| `001` | 1 (`010`) | 1-4 | 7/16 | `00--` or `11-1` or `111-` |
| `011` | 0 (`011`) | 1-4 | 9/16 | `10--` or `01--` or `1-00` |
| `0011` | 0 (`0011`) | 1-5 | 20/32 | `--1-1`, `1-1--`, `11---`, `--11-`, `-01--` or `1--00` |
| `0011` | 1 (`0110`) | 1-5 | 29/32 | every row except `y mod 32 in {8, 16, 24}` |
| `0001` | 0 (`0001`) | 1-5 | 1/32 | `00000` |
| `0001` | 1 (`0010`) | 1-5 | 12/32 | `0-0--`, `-00-1`, `-001-` or `01-00` |
| `0001` | 2 (`0100`) | 1-5 | 24/32 | `--1-1`, `--11-`, `-01--`, `00---`, `1-1--`, `11---` or `-0-00` |

The `0110` set is the complement of the `0111` trigger set because the two rotations differ only in the drive bit
of the last update, which enters `x_1` by XOR. Within a block the first update has drive 0 at every word here, so
`x_1(kp + 1) = x_1(kp) OR x_2(kp)` whenever phase 1 is a zero phase.

### 2.2 Closed sets that fix all zero-phase samples but one

`partial_safe.py` computes, for each zero phase and value, the greatest set of `L`-prefixes on which that sample has
that value and which one block maps into itself under every exterior. At `001` and `0011` the greatest such set is a
four-cell condition (its size is exactly `|A| 2^(L-4)` for every `L` to 16); at `0001` the greatest set at `L = 4`
is `K u {0001}`, and larger windows add members. `reduced.py` checks each on all `4 + p` cells and derives
the law of the remaining bit; all statements below hold for every row, finite or infinite.

| word | set `A` (first four cells, `x_1` first) | fixed samples on `A` | free bit `e_k` | `e_(k+1)` on `A` |
|---|---|---|---|---|
| `001` | `x_1 = 0`, `x_2 x_3 x_4 != 000` (7 of 16) | phase 0: 0 | `x_2(3k)` (phase-1 sample) | `x_3 = 0` or (`x_2 = 1`, `x_4 = x_5 = 0`) |
| `0011` | `x_1 OR x_2 = 1` (12 of 16) | phase 1: 1 | `x_1(4k)` (phase-0 sample) | `x_2 = 0, x_4 = x_5 = 0`; `x_1 = 1, x_4 = x_5 = 0`; `x_1 = x_2 = 1`; `x_3 = x_4 = 1`; or `x_3 = x_5 = 1` |
| `0001` | `K = {0010, 0011, 0111}` | phase 0: 0, phase 2: 1 | `x_2(4k)` (phase-1 sample) = `[prefix 0111]` | prefix `0011` and `x_5 OR x_6` |

The `0001` set is `r30-bc-0001-three-state-invariant`, reproduced here in this encoding; `K u {0001}` is also closed
(`r30-ob-k-union-d-invariance`), and on `0001` all three samples are 0. Each law in the last column is checked on
every `y < 2^20` in `lift(A)` (`reduced.json`). At `0001`, `e_k = 1` forces `e_(k+1) = 0`.

**Theorem (001 phase-zero forcing).** Under the drive `x_0(t) = (001)(t mod 3)`, every right row `x` (any values on
cells `1, 2, ...`) has `x_1(3k) = 0` for every `k >= 8`, and `x_1(3k + 1) = x_2(3k)` for every `k >= 8`. The bound is
sharp: some row has `x_1(21) = 1`.

*Proof.* `x_1(24)` depends only on cells `1..25` at time 0. All `2^25` assignments give `x_1(24) = 0`, and some
assignment gives `x_1(21) = 1` (exhaustive). For `k >= 8` write `k = 8 + j`. The row at time `3j` is again a right
row, and the drive seen from time `3j` is again `001` from phase 0, so `x_1(3k)` of `x` equals `x_1(24)` of that row,
which is 0. The first update of each block has drive bit 0, so `x_1(3k + 1) = 0 XOR (x_1(3k) OR x_2(3k)) = x_2(3k)`.
QED.

Independently, the window graph on 10-cell prefixes outside `lift(A)`, with an edge for each of the eight
exteriors, is acyclic, and from 12 cells on its longest path has 8 nodes (`entry_graph.py`): every row is in `A` from
block 8 on, and `A` is closed. A third check, `verify_001.py`, evolves per-cell Boolean arrays with the eight-entry
Rule 30 table and no integer encoding; it confirms `x_1(24) = 0` on all `2^25` rows, `x_1(21)` taking both values,
the closure of `A`, both sample identities, and the law of `e`.

**Consequence for a full diagram.** If a nonzero finite row had centre column eventually `(001)^infinity` in this
phase, the pin `c(t+1) = x_(-1)(t) XOR (c(t) OR x_1(t))` would give, from block 8 after the onset, column `-1` equal to
`0` at phase 0, `1 XOR e_k` at phase 1 and `1` at phase 2. The TP3-001 dual (`r30-tp3-001-four-branch-zero-tail-dual`)
treats both zero phases as free; whether its phase-0 parity `d0` is this forced value was not checked here.

**Scope.** The shield certificate of `r30-dhs-shield-certificate-rule210-only` reports no forced offset for Rule 30
at `001` at `j = 10`. That model lets the cell beyond the window take any value at every step. The real cell does
not: if `x_(j+1)(t) = 1` then `x_(j+1)(t+1) = 1 XOR x_j(t)`. The cone and the window graph here use only real
exteriors, so the two results are consistent. The reduction also says nothing about the free bit. The residual-word sieve of
`../driven-halfline-settling/` (`residual-word-sieve.json`, word `1^1 0^2`, a rotation of `001`) records seeds of width at
most 10 that disagree on every period-21 residue of phase 1 and agree, at 0, on every residue of phase 0. So no
cone can certify phase 1.

**The `0011` reduction needs no entry.** Phase 1 reads `x_1 OR x_2` at the block boundary. A row that is never in
`A` has `x_1 = x_2 = 0` at every block boundary, so both samples are 0 forever. A row that enters `A` stays in it,
with phase-1 sample 1. So for every finite seed, settling at `0011` is equivalent to eventual periodicity of
`x_1(4k)` along the blocks spent in `A`.

## 3. Censuses

`census.c` simulates every seed of bit length at most `W` with the unbounded row inside the light cone. At period
four it stops a seed when its 24-cell prefix at a block boundary enters `D_24` (section 4). From there the sample
sequence is the class-graph sequence for every continuation, so the eventual period, the exact preperiod and every
count are proved. Seeds that do not enter by the horizon go to the pre-registered detector. Status `P` = proved by
`D_24` entry, `O` = period found by the detector, `U` = unresolved. `check_census.py` replays sampled rows with plain
Python integers (4,096 rows at `0011` width 12, 1,500 at width 20, 600 at `001`; no mismatch).

### 3.1 Period four, every seed of width at most 28, horizon 8,192 steps

| `0011`, width `<= r` | 16 | 20 | 24 | 28 |
|---|---:|---:|---:|---:|
| seeds | 65,536 | 1,048,576 | 16,777,216 | 268,435,456 |
| proved (`D_24` entry) | 65,481 | 1,047,348 | 16,756,246 | 268,093,493 |
| observed (detector) | 55 | 1,228 | 20,970 | 341,963 |
| unresolved | 0 | 0 | 0 | 0 |
| latest `D_24` entry, block (seed) | 397 (19452) | 481 (973366) | 632 (15290234) | 632 (15290234) |
| never in `A` (response `(0,0)`) | 275 | 4,486 | 71,998 | 1,151,623 |
| latest entry into `A`, block | 29 | 40 | 62 | 74 (seed 64952112) |
| response `(0,1)` / `(1,1)` | 25,322 / 39,939 | 405,653 / 638,437 | 6,500,298 / 10,204,920 | 104,037,142 / 163,246,691 |
| max slips at lag 2 samples, proved seeds | 68 | 97 | 125 | 125 |
| max ones in the preperiod (pre-registered trigger count), proved seeds | 498 | 635 | 830 | 847 |
| max preperiod (samples), proved seeds | 791 | 975 | 1,279 | 1,279 |

| `0001`, width `<= r` | 16 | 20 | 24 | 28 |
|---|---:|---:|---:|---:|
| seeds | 65,536 | 1,048,576 | 16,777,216 | 268,435,456 |
| proved (`D_24` entry) | 65,450 | 1,046,973 | 16,752,617 | 268,045,892 |
| observed (detector) | 86 | 1,603 | 24,599 | 389,564 |
| unresolved | 0 | 0 | 0 | 0 |
| latest `D_24` entry, block (seed) | 173 (7985) | 248 (993448) | 272 (15111904) | 356 (131357110) |
| never in `K u {0001}` | 0 | 0 | 0 | 0 |
| latest entry into `K u {0001}`, block (seed) | 39 (1030) | 73 (491751) | 73 (491751) | 120 (39382602) |
| response `(0,0,1)` / `(0,0,0)` | 64,396 / 1,140 | 1,030,200 / 18,376 | 16,483,404 / 293,812 | 263,733,470 / 4,701,986 |
| max slips at lag 3 samples, proved seeds | 83 | 152 | 152 | 263 |
| max ones in the preperiod (pre-registered trigger count), proved seeds | 215 | 286 | 335 | 426 |
| max preperiod (samples), proved seeds | 545 | 770 | 851 | 1,103 |

At both words every eventual response is constant per phase: the free bit is eventually constant in every seed
measured, 0 or 1 at `0011` and always 0 at `0001`. The response classes are the three patterns of the catalogued cap
families at `0011` (`r30-si-0011-0001-cap-families`: `X`, `Y` and `000 A^m X`) and at `0001` the `D^m Z` pattern
`001` and the all-zero pattern. The never-in-`A` count equals the `(0,0)` count at every width, as section 2.2 requires. Settling of every seed of width at most 26 was already proved by family entry
(`r30-si-0011-0001-settling-proved-width-26`). Here the seeds of width 27 and 28 are added: about 99.9 percent by
`D_24` entry, the rest observed only (not proved here).

**B(r) for the free bit at `0001`.** Since `e_k` is eventually 0 in every seed measured, the number of its ones from
the entry into `K u {0001}` on, which is the number of block times at which the row begins `0111`, is finite. It is the
event count analogous to the trigger count at `0111` (`AFREE=1` in `census.c`). Its maximum over proved seeds of
width at most `r` is:

| `r` | 12 | 16 | 20 | 24 | 26 | 28 |
|---|---:|---:|---:|---:|---:|---:|
| `B(r)` (seed) | 20 (557) | 31 (7985) | 40 (119915) | 53 (15111904) | 53 | 58 (131357110) |

Over the observed seeds it is at most 33. It grows with the width, slowly, and these data suggest no
width-independent bound. Counting phase-1 ones over the whole run, including blocks before entry, gives 29, 33,
53, 54, 92 and 92. At `0011` the free bit is
eventually 0 or 1, so the slip count above is the event count; the most phase-0 ones before the onset is 259 (proved,
`r = 28`).

### 3.2 Period three, every seed of width at most 16

Horizon 12,288 steps (8,192 samples at `001`, 4,096 at `011`, `Q_max = 800`). Unresolved seeds were re-run at 49,152
steps (`Q_max = 3,200`). No safe set exists to stop early (section 4), so every result is observed, none proved. Width 16 is where this
stops, short of the 24 asked for, because without an early exit the cost per seed grows as the square of the
horizon. One extra run covers `001` at width at most 20 and 12,288 steps (end of this section).

| | `001` | `011` |
|---|---:|---:|
| settled at 12,288 steps | 8,520 | 0 |
| settled at 49,152 steps, among the rest | 16,416 | 0 |
| unresolved at 49,152 steps | 40,600 | 65,536 |
| eventual sample words found | `00000000000101` only (period 14 samples = 7 blocks) | none |
| largest preperiod found (samples) | 6,552 (cap 6,553) | none |
| max slips at lag 14 among settled | 614 | none |

**Every unresolved seed is reported in full:** `census_001_W16_T49152_recheck.csv` and
`census_011_W16_T49152_recheck.csv` list each seed with its status. At `011` that is every seed of width at most 16,
the empty seed included. The `001` empty seed settles at sample 200.

**At `001` unresolved means slow, as far as measured.** The settled seeds have preperiods spread evenly up to the
cap (about 3,300 per 1,000-sample bin between 2,000 and 6,000). The unsettled fraction `S(t)` of all `2^16` seeds
satisfies `-ln S(t)` close to linear, slope `6.9 x 10^-5` per sample between 2,000 and 6,553, and `S(6,553)` is
0.62 at every width from 8 to 16. A seeded uniform sample of 300 of the 40,600 unresolved seeds, run to `2^18`
steps (174,763 samples, `long_001_sample.json`), gives:
- 263 resolved by the pre-registered detector;
- all 300 ending in a rotation of the same 14-sample word, with the last lag-14 slip between samples 6,709 and
  90,531 (median 16,089);
- a conditional survival beyond 6,553 with constant hazard 0.068 to 0.080 per 1,000 samples.

The 37 seeds the detector misses have settling indices above its cap of `0.2 n`. The five seeds kept unsettled by
`recheck-witnesses.json` (seeds 2, 6, 7, 8, 9 of `001`, `T = 2^16`) were run to `2^20` steps
(`long_001_catalog_witnesses.json`). Each settles onto the same word, at sample 22,927, 22,927, 16,265, 33,355 and
14,479. The catalog census uses the same encoding and phase (`halfline.py` packs `x_(j+1)` in bit `j` and drives
with `w[t mod p]` from `t = 0`; `recheck_witnesses.py` re-runs its `trace_Z` on `w = 001`). Its five witnesses are
the five smallest failing seeds there, and in this encoding seeds 0, 1, 3, 4 and 5 settle by sample 200 while 2, 6,
7, 8 and 9 do not settle within 8,192 samples, as in that census.

Width does not change this. Over all `2^20` seeds of width at most 20 at 12,288 steps
(`census_001_W20_T12288.summary.json`), 140,054 settle, every one onto the same word. The unresolved fraction at
each bit length from 12 to 20 is 0.880, 0.876, 0.874, 0.870, 0.867, 0.867, 0.867, 0.866 and 0.866.

So at `001` the measured picture is one attractor: in pairs (phase 0, phase 1), `e = 0000011` repeated, reached
after an apparently memoryless transient with mean near 14,000 samples. A constant hazard would put no bound on the
transient. Nothing here proves that every seed settles, and the census does not show that any seed fails to.

**At `011` there is no sign of settling.** The empty seed's response to `2^20` steps (349,526 samples) has density
0.817 of ones. Its zeros are isolated after the first block, and its one-runs have lengths 1, 2, 5 to 9 and 11 to 14.
In the second half, the smallest mismatch rate over lags 1 to 20,000 is 0.203 (lag 3), against 0.299 for
independent bits of that density (`lag_scan.py`). No seed of width at most 16 has a detected period at 16,384
samples.

## 4. Greatest determined safe sets and the window graph

`safe_sets.py` computes `D_L` by partition refinement. Its full closure (pattern per class, class successor under
all `2^p` exteriors) is asserted for every member inside the script. `verify_safe.py` re-checks it with a cell-list
Rule 30 table: all members at `L = 16`, 20,000 sampled members at `L = 24`, no failure.

| `L` | 14 | 16 | 18 | 20 | 22 | 24 |
|---|---:|---:|---:|---:|---:|---:|
| `0011` `|D_L|` | 1,265 | 10,636 | 63,076 | 319,469 | 1,503,615 | 6,769,516 |
| `0001` `|D_L|` | 0 | 2,818 | 23,245 | 145,190 | 776,774 | 3,942,376 |
| `001`, `011` `|D_L|` | 0 | 0 | 0 | 0 | not run | not run |

`D_L` contains the pattern-constant sets `S_v` of `../safe-invariant-multi/` (checked at `L = 16, 20`: `S` minus `D` is
empty) and is 2.2 to 7.8 times larger. Its eventual sample words are only `0`, `01`, `1` at `0011` and `0`, `001` at
`0001`. No determined set at either word carries a nonconstant eventual free bit.

**The seeds that need the widest window.** Seeds of width at most 20 that never enter `D_L` within 2,048 blocks, by
`L`:

| `L` | 16 | 18 | 20 | 22 | 24 |
|---|---:|---:|---:|---:|---:|
| `0011` | 34,577 | 30,263 | 19,467 | 1,394 | 1,228 |
| `0001` | 57,780 | 57,780 | 57,780 | 2,117 | 1,603 |

The jump at `0001` between 20 and 22 is consistent with the stackable block `D` of the `D^m Z` family: `Z` has
window 15 and each `D` adds 7, so `m = 1` needs 22. The residue at `L = 24` was identified seed by seed
(`widest_window.py`, which runs the family matcher of `../safe-invariant-multi/` read-only). Every one of the 1,228
seeds at `0011` and 1,603 at `0001` that never enter `D_24` enters a family member with `m >= 2`, so each is
certified there and none needs a new certificate:

| word | family member at entry (window) | seeds | examples |
|---|---|---:|---|
| `0011` | `B^2 Y` (27) | 209 | 8398, 9021, 16319 |
| `0011` | `A^2 X` (28) | 995 | 11506, 12212, 15048 |
| `0011` | `000 A^2 X` (31) | 6 | 264208, 464688, 482384 |
| `0011` | `B^3 Y` (34) | 13 | 69454, 125284, 190820 |
| `0011` | `A^3 X` (35) | 5 | 467686, 533560, 565805 |
| `0001` | `D^2 Z` (29) | 1,546 | 4306, 8390, 8571 |
| `0001` | `0 D^2 Z` (30) | 16 | 132104, 157282, 232344 |
| `0001` | `D^3 Z` (36) | 40 | 64049, 73066, 96817 |
| `0001` | `D^4 Z` (43) | 1 | 992203 |

The widest window needed at width at most 20 is 35 at `0011` and 43 at `0001` (seed 992203). As at `0111`, the
least certifying window grows with the pumping depth, so no fixed `L` covers every seed.

**No fixed window closes `0011` or `0001`.** The graph on `L`-prefixes outside `D_L`, with one edge per exterior,
has nontrivial strongly connected components at every `L` tested, and every node outside reaches one
(`scc_outside_D.py`):

| `L` | 14 | 16 | 18 | 20 |
|---|---|---|---|---|
| `0011`: SCCs, largest, nodes on cycles | 5, 1,117, 1,150 | 6, 2,548, 2,594 | 7, 5,662, 5,728 | 7, 13,851, 13,925 |
| `0001`: SCCs, largest, nodes on cycles | 11, 590, 700 | 16, 1,399, 1,524 | 14, 3,464, 3,623 | 12, 8,039, 8,254 |

The same holds for the four-cell sets. Outside `lift(K u {0001})` at `0001` there are 1 to 10 nontrivial components
for `L = 4..16`. Outside `lift(A)` at `0011` there are 1 to 5, which do not matter there, since rows outside `A` have
zero response. The window graph allows exterior sequences that no tail produces, so these cycles limit the method,
not the seeds. At `001` the components outside `lift(A)` vanish from `L = 10` on, which is the theorem of section 2.2.

## 5. Prior results per word, and what remains open

**`001`.** Before this note: settles from the empty seed with period 14 on the zero set; removed by the width-12
census on five seeds unsettled at `2^16` steps; no cone at the period-21 residues (`../driven-halfline-settling/RESULTS.md` section 15);
left-side TP3 dual and residual-language work (`r30-tp3-001-*`), mortality open. Added: the phase-zero forcing theorem
and the one-bit reduction (proved); the five witnesses and a 300-seed sample all settle on one attractor (measured).
**Open lemma:** for every finite right seed, `e_k = x_2(3k)` is eventually periodic. Measured stronger form: it is
eventually `0000011` repeated. This is a single-attractor statement with unbounded transients, of the same kind as
eventual zero at `0111`.

**`011`.** Before: the empty seed does not settle within `2^16` steps; necessary column conditions for a full diagram
and the impossibility of the sampled factor `100` (`393cc1f083f6401a`, `61123c467d131a0a`); TP3-011 dual and rank
refutations. Added: the next-sample identity, no determined window to 20 cells, no settling seed among `2^16` at
49,152 steps, and no near-period in a `2^20`-step run. **Open lemma:** for every finite right seed, `x_1(3k)` is
eventually periodic. Nothing measured supports it, so the right-half-line route to exclude `011` has no evidence in
its favour. The census also does not show that any seed fails to settle; that needs a proof of aperiodicity. If one
seed fails, the per-word exclusion cannot be applied to `011`, and the word needs the left-side (TP3) route.

**`0011`.** Before: settling proved per seed to width 26 by the families `A^m X`, `000 A^m X`, `B^m Y`; seed memory
(`r30-rr-0011-seed-memory-periodic-response`); the per-seed census to width 24. Added: the unconditional one-bit
reduction; to width 28 the free bit is eventually constant in every seed, about 99.9 percent proved by `D_24` entry;
no fixed window certifies every row. **Open lemma:** for every finite right seed that enters `{x_1 OR x_2 = 1}`,
`x_1(4k)` is eventually periodic (measured: eventually constant).

**`0001`.** Before: the invariant union `K u {0001}` with its one-bit reduction (`r30-bc-0001-three-state-invariant`,
`r30-bc-0001-mismatch-reduction`, onset basins `r30-ob-*`); the families `D^m Z`, `0 D^m Z` to width 26; no
bounded-width certificate known (`r30-wc-no-bounded-width-certificate`, conjectured). Added: entry into the union for
every seed of width at most 28 (by block 120); the exact law `e_(k+1) = [prefix 0011 and (x_5 OR x_6)]`; `e`
eventually 0 in every seed to width 28. **Open lemma:** every finite seed enters `K u {0001}`, and once in `K` the
row begins `0111` at only finitely many block times. Eventual periodicity of `e` suffices; eventual zero is the
measured form. This is the exact analogue of the finite-trigger target at `0111`.

## 6. Reproduction

```
cc -O3 -march=native -pthread -o census census.c
cc -O3 -march=native -o longrun longrun.c
uv run --offline --no-project --with numpy python identities.py
uv run --offline --no-project --with numpy python partial_safe.py 001 4 5 6 8 10 12 14 16   # likewise 011 0011 0001
uv run --offline --no-project --with numpy python reduced.py
uv run --offline --no-project --with numpy python cone.py 001 27                           # also 010 100 011 101 110; 0011 0001 at 29
uv run --offline --no-project --with numpy python verify_001.py
uv run --offline --no-project --with numpy --with scipy python entry_graph.py 001 0100,0010,0110,0001,0101,0011,0111 4 6 8 10 12 14 16
uv run --offline --no-project --with numpy --with scipy python entry_graph.py 0011 1000,0100,1100,1010,0110,1110,1001,0101,1101,1011,0111,1111 4 6 8 10 12 14 16
uv run --offline --no-project --with numpy --with scipy python entry_graph.py 0001 0010,0001,0011,0111 4 6 8 10 12 14 16
uv run --offline --no-project --with numpy python safe_sets.py 0011 8 10 12 14 16 18 20 22 24  # likewise 0001; 001 and 011 to 20
uv run --offline --no-project --with numpy python verify_safe.py 0011 16; uv run --offline --no-project --with numpy python verify_safe.py 0011 24 20000
uv run --offline --no-project --with numpy --with scipy python scc_outside_D.py 0011 14 16 18 20
uv run --offline --no-project --with numpy python dump_tables.py 0011 24
ASET=4:1,2,3,5,6,7,9,10,11,13,14,15 ./census 0011 28 8192 24 800 2 4 - > census_0011_W28.out
ASET=4:4,8,12,14 ./census 0001 28 8192 24 800 3 4 - > census_0001_W28.out
./census 001 16 12288 0 800 14 3 census_001_W16_T12288.csv > census_001_W16_T12288.out    # likewise 011
./census 001 16 49152 0 3200 14 3 census_001_W16_T49152_recheck.csv unres_001_W16.txt > census_001_W16_T49152_recheck.out
./census 001 20 12288 0 800 14 4 - | tail -1 > census_001_W20_T12288.summary.json
ASET=4:4,8,12,14 AFREE=1 ./census 0001 28 8192 24 800 3 4 - > census_0001_W28_free.out
uv run --offline --no-project python summarize.py census_period4_W28.json census_0011_W28.out census_0001_W28.out
ASET=4:1,2,3,5,6,7,9,10,11,13,14,15 ./census 0011 20 8192 24 800 2 2 census_0011_W20_L24.csv > census_0011_W20_L24.out
uv run --offline --no-project python check_census.py 0011 census_0011_W20_L24.csv 1500 300
uv run --offline --no-project python widest_window.py 0011 census_0011_W20_L24.csv widest_window_0011_W20.json
ASET=4:4,8,12,14 AFREE=1 ./census 0001 20 8192 24 800 3 3 census_0001_W20_L24.csv > census_0001_W20_L24.out
uv run --offline --no-project python widest_window.py 0001 census_0001_W20_L24.csv widest_window_0001_W20.json
mkdir -p long; for y in 2 6 7 8 9; do ./longrun 001 $y 1048576 > long/001_seed${y}_T1048576.txt; done
uv run --offline --no-project python analyze_long.py long_001_catalog_witnesses.json long/001_seed*_T1048576.txt
# the 300 sampled seeds are the seed numbers in the file names of long_001_sample.json, each run as ./longrun 001 SEED 262144
./longrun 011 0 1048576 > long/011_seed0_T1048576.txt
uv run --offline --no-project --with numpy python lag_scan.py long/011_seed0_T1048576.txt 20000
```

The window-24 tables (`D_*_L24.npz`, the `.bin` dumps) and the long-run sample strings are not kept. They are
regenerated by the commands above in under fifteen minutes and a few hours respectively. The per-seed CSV files kept
are the period-three ones cited in the text and `census_0011_W12_L20.csv`; `window_entry_W20.json` holds the
window table of section 4, from `census_<word>_W20_L<L>.out`.
