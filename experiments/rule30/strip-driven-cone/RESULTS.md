# The 0001-driven cone fed by the light-cone strip: Lemma S, the uniform lock, the exact period-8 bound, exact last events to width 18, and the exponent ladder to `E(7) = 391`

Dated 2026-10-08. Setting: the driven right half-line, cells `i >= 1`, cell 0 prescribed by the drive
`c_t = 1` iff `t = 3 (mod 4)` (the word `0001`), `x_i(t+1) = x_(i-1)(t) XOR (x_i(t) OR x_(i+1)(t))`. A right
seed is finite of width `w` if `x_i(0) = 0` for `i > w` and `x_w(0) = 1`. Row integers store `x_j` at bit
`j-1`. The event at block `k` is the prefix `0111` on cells 1..4 at time `4k`; inside the closed set `K` of
`r30-w4-0011-0001-one-bit-reductions` this is the single free zero-phase sample `e_k = x_2(4k)`, and the open
settling lemma at `0001` is that every finite seed has only finitely many events. `f(w)` is the largest last
event block over the seeds of width `w`. Scripts and data are in this directory; `verify.py` runs every check
below (log `verify_run.log`).

## 1. Lemma S: a finite seed enters the wall dynamics only through a periodic strip

Write `A(t) = x_(t+1)(t)` and `B(t) = x_(t+2)(t)`, the two cells just outside the wall's light cone (the strip),
and call cells `1..t` at time `t` the cone.

**Lemma S.** For every right seed, finite or infinite, and every drive: (i) each cell `x_i(t)` with
`1 <= i <= t` is a function of the drive values `c_0..c_(t-1)` and of `A(s), B(s)` for `s < t` only. For a
finite seed of width `w` in addition (ii) `A` is periodic from `t = 0` with a period dividing `2^(w-1)` and `B`
with a period dividing `2^(w-2)` (`w >= 2`; for `w = 1`, `A = 1` and `B = 0`), so (iii) the whole driven
half-line of a finite seed is the output of one fixed deterministic system, the cone with its drive, fed by a
periodic input of period dividing `2^(w-1)`.

Proof of (i) by induction on `t`: `x_i(t+1)` for `1 <= i <= t+1` reads cells `i-1, i, i+1` at time `t`, all of
index at most `t+2`; index 0 is the drive, indices `1..t` are covered by the hypothesis, index `t+1` is `A(t)`
and index `t+2` is `B(t)`. Proof of (ii): cells `i >= t+1` lie outside the wall's light cone, so they agree
with the free bi-infinite evolution of the seed with zeros on cells `<= 0`. In that evolution let
`d_k(t) = x_(w+t-k)(t)` be the `k`-th right diagonal. Then `d_0 = 1` and `d_(-1) = 0` for all `t` (the right
edge advances one cell per step and `f(0,0,0) = 0`), and for `k >= 1`,
`d_k(t+1) = d_k(t) XOR (d_(k-1)(t) OR d_(k-2)(t))`. If `d_(k-1)` and `d_(k-2)` are periodic with periods
`P'`, `P''` and `L = lcm(P', P'')`, then `s_k = d_(k-1) OR d_(k-2)` is `L`-periodic and
`d_k(t) = d_k(0) XOR XOR_(u<t) s_k(u)` satisfies `d_k(t+L) = d_k(t) XOR sigma` with `sigma` the parity of
`s_k` over one period, so `d_k` is `L`- or `2L`-periodic; by induction `d_k` is `2^k`-periodic from `t = 0`.
Finally `A = d_(w-1)` and `B = d_(w-2)`. (iii) is (i) and (ii) together.

The statement (ii) is checked exactly on every seed of width 1 to 12 (`verify.py`, Part A). The periodicity is
from `t = 0`, not merely eventual, and it is exactly the content of finiteness for the driven half-line: an
infinite seed can realise any strip some row realises.

## 2. The uniform lock: refuted through block 100 by designed rows, through block 243 by exact seeds

A uniform lock would be a block `T*` after which no right row has the event. `sat_event.py` asks the exact
cone (every cell that can influence cells 1..4 at time `4k`, row 0 free) whether some row has the event at
block `k`.

**Explicit rows with the event at blocks 60 and 100.** Block 60: SAT, 29,884 variables, 236,164 clauses,
39 s; the model's row 0 is a finite seed of width 241 (`sat_block60.log`). Block 100: SAT, 81,804 variables,
649,604 clauses, 476 s; width 404 (`sat_block100.log`). Both are replayed by direct simulation: cells 1..4 at
time 240 and 400 read `0111`. The block-200 queries (323,000 variables) did not finish within 1,500 s.
Section 6 gives finite seeds of width 13 and 17 with events at blocks 181 and 243, so any single-depth cone
certificate for the event sample at `0001` lies deeper than 243; the designed rows are the explicit
witnesses at the depths where the exact census does not reach.

## 3. Per-strip certificates: a closed family entered under a window condition ends the events

**Lemma F (closed 0111-free families, the catalog's `D^m Z` and `0 D^m Z`, re-verified).** Words have `x_1`
leftmost, `D = 0010000`, `Z = {0u : u in the cap X of ../safe-invariant-multi/caps.json}` (15 words of
length 15). A set of `L`-prefixes is closed if for every member and every value of the four cells `L+1..L+4`
the four-step driven image of cells `1..L` is again a member. `Z` (pattern 001), `D^m Z` for `m = 0..14`
(pattern 001) and `0 D^m Z` for `m = 0..14` (pattern 000) are closed, and no member begins `0111` (every
member begins `00` or `001`). The stack lemma behind the all-`m` families holds too: `D` under the
right-neighbour column `(0,0,1,r)` returns to `D` after one block for both `r`, its last cell running the
drive column `(0,0,0,1)` (`verify.py`, Part B (1)).

**Lemma E (entry proves no later event, for an arbitrary strip).** Feed the cone with any strip pair
`(A, B)`, periodic or not. If at a block time `4k_0` the first `L` cells of the cone lie in a member of a
family of Lemma F and `L + 4 <= 4k_0 + 2`, then at every block `k >= k_0` the first `L` cells lie in that
family and the event occurs at no block `k >= k_0`.

Proof. At time `t` the model holds cells `1..t+2` (cone and strip), and for `1 <= i <= t+1` the cell
`x_i(t+1)` is the rule applied to three model cells (cell 0 being the drive). Cells `1..L` at time `4k+4` are
therefore the standard four-step image of cells `1..L+4` at time `4k` provided every intermediate cell used
is rule-computed: at time `4k+s+1` (`s = 0..3`) cells up to `L+3-s` are needed and cells up to `4k+s+1` are
rule-computed, which holds when `L + 3 <= 4k + 1`. Lemma F covers every value of cells `L+1..L+4`, so
membership at `4k` gives membership at `4k+4`; induction from `k_0`, the window condition only improving as
`k` grows. No member begins `0111`.

The window condition is what an arbitrary strip costs; for a strip realised by an actual row the model
cells beyond the strip are the row's own cells and the condition is unnecessary, which is the form the
catalog's census (`r30-si-0011-0001-settling-proved-width-26`) uses. For a strip whose cone enters at block
`k_0`, its last event is exactly the last event observed before `k_0`.

## 4. Period 8, exact: every period-8 strip pair stops by block 162

Let `g(P)` be the largest block at which the cone fed by some `P`-periodic strip pair has the event, the
maximum over all `2^(2P)` pairs of `P`-periodic sequences, realised by a row or not; it is finite exactly when
every `P`-periodic pair gives finitely many events.

**Theorem (period 8).** Every one of the 65,536 strip pairs of period dividing 8 enters `D^m Z` or `0 D^m Z`
under the window condition of Lemma E, the latest at block 164 and with `m <= 2` (62,817 pairs at `m = 0`,
2,319 at `m = 1`, 400 at `m = 2`); hence `g(8) = 162`, attained by the two pairs `A = 00000001` with
`B = 10011010` and `B = 10011011` (26 events each, entry at block 164 into `Z`). Median entry is block 19,
the entry exceeds the last event by 2 to 38 blocks, and 9,235 pairs never have the event. Per-strip
certificates are in `verify_period8.npz`; the last-event column agrees strip for strip with the earlier
bit-sliced sweep `strip_cone.py` (300 blocks, no entry test, an independent implementation,
`last_event_P8.npy`).

**SAT with the sixteen strip bits free confirms the value.** `sat_strip8.py` encodes the cone restricted
to the backward cone of cells 1..4 with `A`, `B` as free period-8 words: block 60 SAT in 5.3 s (14,894
variables); block 162 SAT in 164 s (106,286 variables, 847,572 clauses) with the model `A = 00000001`,
`B = 10011011`, replayed; block 163 UNSAT in 203 s (107,594 variables). The solver returns 162 as the
largest block at which any period-8 strip has the event; the per-strip certificates supply what one UNSAT
cannot, that no event occurs at any later block either.

**Sub-periods and subsets.** By the same certificate over the 4, 16 and 256 pairs (`subperiods.py`):
`g(1) = 17`, `g(2) = 20`, `g(4) = 83`. Of the 65,536 period-8 pairs, 1,156 pass the two-diagonal
realizability conditions (`B(t) = 1` forces `A(t+1) != A(t)`, and `B(t) = B(t+1) = 0` forces
`A(t+1) = A(t)`, from `x_(t+2)(t+1) = x_(t+1)(t) XOR (x_(t+2)(t) OR x_(t+3)(t))` and its shift), with maximum
last event 119 over them. Among the seeds of width at most 14, 319 have a strip of period dividing 8, giving
35 distinct Lemma-S strips with maximum last event 49; the fifteen seeds of width at most 4 give eleven
distinct strips with maximum 27. For each such strip the seed's own driven half-line has the same last event
as the strip-fed cone, as Lemma S (i) requires. So the period-8 maximum is produced by strips no seed of
width at most 14 realises.

## 5. The strip's period cannot carry a linear bound in the width

**`g` is monotone and unbounded, at least linearly.** `P | P'` gives `g(P) <= g(P')`. A row with the event at
block `k` has a strip whose values at times `0..4k-1` determine the cone through time `4k`; periodising
those values with any period `P >= 4k` gives a `P`-periodic pair with the event at block `k`. The block-60
row of section 2 periodised with period 240 reproduces its event in the strip-fed cone (`verify.py`), so
`g(P) >= 60` for `P >= 240`, `g(P) >= 100` for `P >= 400` from the block-100 row, and `g(4096) >= 181` from
the width-13 seed by Lemma S directly. In general `g(P) >= max{ k <= P/4 : some row has the event at block k }`,
and if that holds for every `k`, as the witnesses indicate and nothing proves, `g(P) >= floor(P/4)`.

**Consequence for `f(w) <= 16w`.** The strip of a width-`w` seed has period dividing `2^(w-1)`, so the bound
this route delivers is `f(w) <= g(2^(w-1))`, which is at least `2^(w-3)` whenever some row has the event at
block `2^(w-3)`: exponential in `w` at best, above `16w` from `w = 11` on under that hypothesis, and already
`g(400) >= 100` against `16(1 + log_2 400) = 154` unconditionally. The `2^(w-1)`-periodic strips of a
width-`w` seed are `2^(w-1)` specific sequences generated by the `w` seed bits through the diagonal
recurrence of section 1, while the period alone admits `2^(2^w)` sequences, among them the periodised
witnesses; section 4 shows the same gap at period 8 (162 over all pairs, 119 over pairs passing two
realizability conditions, 49 over the strips of seeds). A linear bound must use the `w`-bit generation of
the strip, not its period. Period 16 (`2^32` pairs) is also the end of the exact route by enumeration.

## 6. Exact `f(w)` to width 18, `f(w) <= 16w` to width 26, and the line `16w - 27`

`exact_fw.py` drives every seed of width `w` to its family entry (the realised-row form of Lemma E) and
records its last event; every seed enters, so each value is a theorem for that width.

| w | seeds | f(w) | argmax seed | max entry block | 16w |
|--:|--:|--:|--:|--:|--:|
| 1 | 1 | none | | 3 | 16 |
| 2 | 2 | 17 | 2 | 20 | 32 |
| 3 | 4 | 20 | 7 | 23 | 48 |
| 4 | 8 | 27 | 9 | 30 | 64 |
| 5 | 16 | 49 | 17 | 55 | 80 |
| 6 | 32 | 49 | 49 | 55 | 96 |
| 7 | 64 | 87 | 73 | 89 | 112 |
| 8 | 128 | 87 | 201 | 89 | 128 |
| 9 | 256 | 99 | 265 | 101 | 144 |
| 10 | 512 | 133 | 1000 | 136 | 160 |
| 11 | 1024 | 133 | 1512 | 136 | 176 |
| 12 | 2048 | 133 | 3560 | 136 | 192 |
| 13 | 4096 | 181 | 7985 | 183 | 208 |
| 14 | 8192 | 181 | 12081 | 183 | 224 |
| 15 | 16384 | 181 | 28465 | 183 | 240 |
| 16 | 32768 | 181 | 44849 | 183 | 256 |
| 17 | 65536 | 243 | 119915 | 251 | 272 |
| 18 | 131072 | 243 | 185451 | 251 | 288 |

**`f(w) <= 16w` holds for every `w <= 26`.** For `w <= 18` by the table. For `19 <= w <= 26` the catalog's
`../safe-invariant-multi/family_census_0001_W{20,22,24,26}.json` records entry for every seed with latest
entries at steps 1,032 (`W = 20` and 22, a width-20 seed), 1,144 (`W = 24`) and 1,260 (`W = 26`); by Lemma E
the last event is below the entry block, so `f(w) <= 257` for `w <= 22`, `<= 285` for `w <= 24` and
`<= 314` for `w <= 26`, against `16w >= 304`.

**The maxima lie on the line `16w - 27`.** `f` rises in steps at `w = 2, 3, 4, 5, 7, 9, 10, 13, 17` (17, 20,
27, 49, 87, 99, 133, 181, 243). At the step widths 7, 10, 13 and 17 the values are `16w - 25`, `16w - 27`,
`16w - 27` and `16w - 29`: 64 steps per cell of width, with the plateau seeds being the previous maximiser
with its top cell moved outward (49 = 17 + 32, 201 = 73 + 128, 12081 = 7985 + 4096, 185451 = 119915 with the
cell at 17 moved to 18). So `16w` is the measured slope of the worst case through width 17, not a loose
bound, and the entry maxima of the census (258, 286, 315 blocks at widths 20, 24, 26) show the slope not
sustained beyond: the width-26 entry bound sits 100 blocks under `16w - 27`.

**Beyond width 26, sampling only.** Random seeds, 65,536 per width, 700 blocks: maximum last event 184, 191,
184, 214, 201, 201 at widths 27, 28, 32, 40, 48, 64, the 99th percentile 83 to 85 at every width and the
median 16; hill climbing on the last event (3,000 flips) reached 149, 110, 120 at widths 28, 32, 40. No
violation of `16w`; none of this is a proof above width 26.

**Event trains.** The maximisers' events come in trains with the gap motif 4, 7, 2, 8 (a 21-block cycle),
separated by longer gaps (15, 26 at width 13; 17, 20, 22 at width 17): 31 events for the width-13 maximiser,
40 for width 17. The near-wall structure that emits the trains and what the strip does to restart it are
the subject of the diagonal-depth analysis that continues this document.

## Reproduction

```sh
cd experiments/rule30/strip-driven-cone
uv run --no-project --with python-sat --with numpy python verify.py      # Parts A, B, B2 (SAT cached), C
uv run --no-project python exact_fw.py 18 8
uv run --no-project python subperiods.py
uv run --no-project --with python-sat python sat_strip8.py 163 8         # UNSAT, about 200 s
uv run --no-project --with python-sat python sat_event.py 60              # tick-2 designed row (writes to /tmp)
```

## 7. The worst case is governed by the strip's period exponent, not the width: exact all-width bounds for exponents up to 6

**The entry distribution is width-independent in its bulk and memoryless at hazard 0.059 per block.** `hazard.py`
records the family-entry block of every seed of width 8 to 18. The quantiles are 20, 48, 87 (median, 90th, 99th
percentile) at every width from 13 on, and the survivor count beyond block `n` doubles exactly with each added
cell: 10,330 beyond block 40 at width 17, 20,764 at width 18. The per-block hazard among survivors, measured in
10-block windows from block 40 to 130, is 0.058 to 0.066 at every width, so the bulk is a memoryless absorption
with rate `h = 0.059`, which alone would make the latest entry grow by `ln 2 / h = 11.7` blocks per cell. The
measured worst case grows 16 per cell because the far tail thins more slowly: beyond block 130 the hazard among
the last 10 to 50 survivors falls to 0.03 to 0.05 (`hazard.json`). The worst case is therefore an extreme-value
quantity over the `2^(w-1)` seeds, not a property any single seed carries, which is the shape the catalog's
budget analysis at `0111` (`../entry-descent/RESULTS.md`, section 3: no rank bounded by width or ones) already
required.

**The strips of bounded period exponent form a finite set over all widths, and it decides the worst case.**
By Lemma S the strip `A = d_(w-1)` of a width-`w` seed has period `2^e` with `e <= w-1`; call `e` the
strip's exponent. The diagonal cascade is a two-register automaton: the state `(d_k, d_(k-1))` and the next
seed bit `d_(k+1)(0)` determine `(d_(k+1), d_k)`, with the period `L` or `2L` of the parents' maximum `L`
according to the parity of `d_k OR d_(k-1)` over `L`; periods never decrease along the cascade (Lemma M,
section 8: proved when the two preceding periods differ, verified exhaustively otherwise). So the strips of
exponent at most `E`, over every seed width, are exactly the states reachable from `(1, 0)` while every
period stays at most `2^E`: a finite set `R_E`, enumerated by breadth-first search in `bfs_exponent.py`,
each state's least depth being the least width realising it. `period_exponent.py` confirms on every seed of
width at most 13 that the largest entry over seeds of exponent `e` is the same at every width (23, 30, 55,
89, 136 blocks at `e = 1..5`) and that the jumps of `f(w)` at widths 4, 5, 7, 10 are new exponents reaching
their extremal strip; the jump at 13 is exponent 6, present from width 10, reaching 181 of its 271 (section
8).

**Theorem (exponent at most 6, all widths).** `R_6` has 171,779 strips (1, 6, 4, 24, 32, 2,048 and 169,664 of
exact exponent 0 to 6; least widths up to 106). Every one of them drives the `0001` cone into `D^m Z` or `0 D^m Z`
under the window condition of Lemma E, so every finite seed of any width whose strip has period at most 64
settles, with last event at most

| exponent e | strips | E(e) = largest last event | attained at least width | entry |
|--:|--:|--:|--:|--:|
| 1 | 6 | 20 | 3 | 23 |
| 2 | 4 | 27 | 4 | 30 |
| 3 | 24 | 49 | 5 | 55 |
| 4 | 32 | 87 | 7 | 89 |
| 5 | 2,048 | 133 | 10 | 136 |
| 6 | 169,664 | 271 | 94 | 274 |

`E(1..5)` are exactly the step values `f(3), f(4), f(5), f(7), f(10)` of section 6. Restricting `R_6` to
strips of least width at most `w` gives `F_6(w)`, a lower bound on `f(w)` equal to it wherever the width
maximum has exponent at most 6: `F_6` agrees with `f` at every `w <= 16`, stays 181 through `w = 23`,
reaches 214 at `w = 24` and 271 at `w = 94`; `f(17) = 243` is therefore attained at an exponent above 6
(section 8: the unique maximizer `119915` has strip period 256, exponent 8; this sentence first said
exponent 7 and period 128). So `f(94) >= 271`, far below `16 * 94`, and the exponent-6 family alone does not
sustain the slope 16.

**Reading.** The certificate relating the entry block to the depth of the diagonal cascade is exact and finite
per exponent: `E(e)` is a finite computation over `R_e` that covers every width at once, and the all-width
settling lemma at `0001` is the statement that it succeeds for every `e`. The exact frontier moves from width
26 (section 6) to exponent 6 for the whole family; exponent 7 needs the reachable set of strips of period at
most 128, of the order of ten million states by the growth 32, 2,048, 169,664, which a compact encoding (strips
as integers, disk-backed search) can reach. Within one exponent the extremal strips occur at least widths far
beyond where the exponent first appears (94 against 10 at exponent 6), so no bound of the form `16w` is
implied or refuted by the exponent structure; the slope 16 per cell measured through width 17 is the
extreme-value law of a population with hazard near `ln 2 / 16` in its far tail.

Reproduction of section 7:

```sh
uv run --no-project python hazard.py 8 18 8
uv run --no-project python period_exponent.py 13
for E in 3 4 5 6; do uv run --no-project python bfs_exponent.py $E 8 2000; done
```

## 8. Exponent 7, all widths: `E(7) = 391`; the width maxima at 17 and 18 have exponent 8; period monotonicity

**Theorem (exponent at most 7, all widths).** `R_7` has 143,381,763 strips (143,209,984 of exact exponent 7;
least widths up to 2035, with 35,247,616 strips first realised at width 1000 or more). Every one of them
drives the `0001` cone into `D^m Z` or `0 D^m Z` under the window condition of Lemma E, so every finite seed
of any width whose cascade keeps period at most 128 (by Lemma M below, every seed whose strip has period at
most 128) settles, with last event at most 391: `E(7) = 391` is attained by a strip of least width 483
(entry 393, 62 events), and the largest entry over exponent 7 is 393. The ladder is now

| exponent e | strips | E(e) = largest last event | attained at least width | entry |
|--:|--:|--:|--:|--:|
| 1 | 6 | 20 | 3 | 23 |
| 2 | 4 | 27 | 4 | 30 |
| 3 | 24 | 49 | 5 | 55 |
| 4 | 32 | 87 | 7 | 89 |
| 5 | 2,048 | 133 | 10 | 136 |
| 6 | 169,664 | 271 | 94 | 274 |
| 7 | 143,209,984 | 391 | 483 | 393 |

`E(7) / E(6) = 1.44` against `E(6) / E(5) = 2.04`. Restricting `R_7` to least width at most `w`: `F_7(w) =
f(w)` for every `w <= 16`, `F_7` stays 181 through `w = 20`, then steps to 192, 205, 214, 231, 232, 250,
290, 323, 363, 391 at `w = 21, 23, 24, 25, 31, 42, 65, 235, 279, 483`. Over the exponent-7 strips the entry
block has quantiles 20, 49, 88 (median, 90th, 99th percentile), 2,244 strips enter after block 200, twelve
after 300 and three after 350; the per-block hazard among survivors is 0.053 to 0.056 in every 10-block
window from block 40 to 250, the same memoryless bulk as the seed populations of section 7. The enumeration
is `bfs_exponent.c` (a hash-indexed breadth-first search over 32-byte states, 22 s, and the 143 million
cones in 41 s on eight threads); it reproduces `bfs_exponent.py` exactly at exponents 5 and 6 (state counts,
maxima, extremal strips, `F` tables and the full histogram over exponent, last event and entry, checked also
against the integer-encoded `bfs_exponent_int.py`), and its `R_7` count and depth equal those of
`bfs_exponent_int.py`, whose own exponent-7 search was stopped after the breadth-first phase for memory.
`bfs_exponent_post.py` aggregates the per-strip records into `bfs_exponent_E7.json`.

**The width maxima at 17 and 18 have exponent 8, not 7.** `F_7(17) = F_7(18) = 181 < 243 = f(17) = f(18)`,
and the largest last event over the exponent-7 strips of least width at most 18 is 162. The maximizers
`119915` and `185451` are unique at their widths (`maximizer_exponents.py`, every seed of widths 13, 17 and
18; `7985` is the unique maximizer at 13) and their strips have period 256: the cascade periods of `119915`
are 2, 2, 4, 8, 8, 16, 32, 32, 32, 32, 32, 64, 128, 128, 256, 256 (`period_exponent.py` and
`cascade_monotone.py` agree). Section 7's sentence that `f(17) = 243` is attained at exponent 7, with
`119915` of strip period 128, was wrong and is corrected there. The maximizers of section 6 have exponents
1, 1, 2, 3, 3, 4, 4, 5, 5, 5, 5, 6, 6, 6, 6, 8, 8 at widths 2 to 18, skipping 7, while exponent `e` first
occurs at widths 2, 4, 5, 7, 8, 10, 13, 14, 16, 18, 20, 22, 24, 26 for `e = 1..14` (every seed to width 26).
So a width-`w` maximum uses an exponent near the largest available at that width, about `w/2`, and `E(e) =
f(w)` holds only for `e <= 5`: from exponent 6 on, the extremal strip of exponent `e` is first realised at a
width (94, 483) far beyond the width where the exponent appears (10, 13). The exponent ladder `E(e)` and the
width census `f(w)` are different quantities. Reaching `f(w)` for `w >= 17` through exponents needs `R_e`
for `e` near `w/2`, and `R_8` is of the order of `10^11` states by the growth 2,048, 169,664, 143,209,984,
so the exponent route gives all-width settling theorems and the bounds `E(e)`, not `f(w)` beyond width 16.

**Lemma M (period monotonicity along the cascade), proved when the two preceding periods differ.** Let `p_k`
be the minimal period of `d_k`. Claim: `p_(k+1) >= p_k`. Write `a = d_k`, `b = d_(k-1)`, `P = p_k = 2h`, `s
= a OR b`; `Delta d_(k+1) = s`, so `p_(k+1)` is the period `L` of `s` when `s` has even weight over `L` and
`2L` otherwise, and `b <= Delta a` pointwise because `Delta a = b OR d_(k-2)`. If `L = P` the claim holds.
Otherwise `s` is `h`-periodic. Since `a` is not, the set `D = {t : a(t) = 0, a(t+h) = 1}` is nonempty (it
has the size of `{t : a(t) = 1, a(t+h) = 0} = D + h`), and `s(t) = s(t+h) = 1` forces `b(t) = 1` on `D`,
hence `a(t+1) = 1` for `t` in `D`. Case `p_(k-1)` divides `h`: then `b(t+h) = 1` too, so `a(t+h+1) = 0`;
thus `t+1` lies in `D + h`, `t+1+h` in `D`, and repeating, `t+2` in `D`. `D` is a full parity class, `a`
alternates, `P = 2`, `b` is constant 1, `s = 1` has period `1 = h` with odd weight, and `p_(k+1) = 2 = P`.
Case `p_(k-1) = p_k`: open. Verification: `bfs_exponent.c` and `bfs_exponent_int.py` count the transitions
of `R_7` and `R_6` on which the period decreases (zero), and `cascade_monotone.py` walks every seed of width
at most 26 with uncapped periods (67,108,863 seeds, 535 s): zero decreases, and consecutive periods
`(p_(k-1), p_k)` are always `(P, P)` or `(P/2, P)`; in the equal-period case `a` is never of
complementary-halves type `a(t+h) = NOT a(t)` (every seed to width 14), which is where the open case has to
be settled. The theorems of sections 7 and 8 are unconditional for the seeds whose cascade periods stay
within `2^E`; under Lemma M that family is every seed of strip period at most `2^E`, which is how sections 7
and 8 state them.

Reproduction of section 8:

```sh
cc -O2 -o bfs_exponent bfs_exponent.c -lpthread
./bfs_exponent 7 8 2000 28 cE7 > bfs_E7.log          # 6 GB; writes cE7.bin (1.3 GB) and cE7_args.json
uv run --no-project --with numpy python bfs_exponent_post.py 7 cE7 bfs_E7.log 2000
uv run --no-project python bfs_exponent_int.py 6 8 2000   # same results as bfs_exponent.py 6, integer encoding
uv run --no-project python cascade_monotone.py 26
uv run --no-project python maximizer_exponents.py
```
