# Proof attempt, tick 3. Target: bound the cone's last event in terms of the strip's period.

Date 2026-10-08. Drive c_t = 1 iff t = 3 (mod 4). Event at block k: cells 1..4 at time 4k read 0111. Strip of a
right row: A(t) = x_(t+1)(t), B(t) = x_(t+2)(t). Cone: cells 1..t at time t, a function of the drive and of the
strip only (Lemma S (i), /tmp/lemma_S.md). A strip pair has period P when A and B are P-periodic from t = 0.

Definition. g(P) is the largest block at which the cone fed by some P-periodic strip pair has the event, the
maximum over all 2^(2P) pairs of P-periodic 0/1 sequences, realised by a row or not. It is finite exactly when
every P-periodic pair produces finitely many events. For a finite seed of width w, Lemma S (ii) gives a strip of
period dividing 2^(w-1), so f(w) <= g(2^(w-1)) whenever the right side is finite.

Verification: /tmp/verify.py (log /tmp/verify_run.log; per-strip data /tmp/verify_period8.npz; exact census
/tmp/exact_fw.py, /tmp/exact_fw.json; SAT script /tmp/sat_strip8.py with logs /tmp/sat_strip8_block{60,162,163}.log;
sub-periods /tmp/subperiods.py, /tmp/subperiods.log). Every number below is from those runs unless marked catalog.

## 1. The certificate that turns a finite computation into a proof for one strip

**Lemma F (closed 0111-free families at 0001; the catalog's `D^m Z`, `0 D^m Z`, re-verified).** Write words with
x_1 leftmost, D = 0010000, Z = {0u : u in the cap X of caps.json} (15 words of length 15). A set F of L-prefixes is
closed if for every member and every value of the four cells L+1..L+4 the four-step driven image of cells 1..L is
again a member. Verified: Z (pattern 001), D^m Z for m = 0..14 (pattern 001) and 0 D^m Z for m = 0..14 (pattern
000) are closed, and no member begins 0111 (every member begins 00 or 001). The stack lemma behind the all-m
families also holds: D under the right-neighbour column (0,0,1,r) returns to D after one block for both r, with its
last cell running the drive column (0,0,0,1). The theorem below uses m <= 2 only, inside the verified range.

**Lemma E (entry proves no later event, for an arbitrary strip).** Feed the cone with any strip pair (A, B),
periodic or not. If at a block time 4k_0 the first L cells of the cone lie in a member of a family of Lemma F and
L + 4 <= 4k_0 + 2, then at every block k >= k_0 the first L cells lie in that family, and the event occurs at no
block k >= k_0.

Proof. At time t the model holds cells 1..t+2 (cone and strip), and for 1 <= i <= t+1 the cell x_i(t+1) is the rule
applied to x_(i-1)(t), x_i(t), x_(i+1)(t), all model cells (cell 0 is the drive). So cells 1..L at time 4k+4 are the
standard four-step image of cells 1..L+4 at time 4k as soon as every intermediate cell used is rule-computed: at time
4k+s+1 (s = 0..3) cells up to L+3-s are needed and cells up to 4k+s+1 are rule-computed, which holds when
L + 3 <= 4k + 1, i.e. L + 4 <= 4k + 2. Lemma F covers every value of cells L+1..L+4, so membership at 4k gives
membership at 4k+4; induction from k_0 (the window condition only improves as k grows). No member begins 0111. QED.

The window condition is what an arbitrary strip costs: for a strip realised by an actual row the model cells beyond
the strip are the row's own cells and the condition is unnecessary (this is the form the catalog's census uses).

Consequence. For a strip whose cone enters a family at block k_0, its last event is exactly the last event observed
before k_0, and the pair (entry block, member) is a complete certificate for that strip.

## 2. Theorem (period 8, exact)

**Every one of the 65536 strip pairs of period dividing 8 enters `D^m Z` or `0 D^m Z` under the window condition
of Lemma E, the latest at block 164 and with m <= 2 (62817 pairs at m = 0, 2319 at m = 1, 400 at m = 2);
therefore g(8) = 162.** The maximum is attained by two pairs, A = 00000001 with B = 10011010 and with
B = 10011011 (26 events each, entry at block 164 into Z). Median entry is block 19; the entry block exceeds the last
event by between 2 and 38 blocks; 9235 pairs never have the event. Per-strip certificates (last event, entry block,
m, event count) are in /tmp/verify_period8.npz. The last-event column agrees strip for strip with the tick-1
bit-sliced sweep (`strip_cone.py`, 300 blocks, no entry test, an independent implementation).

SAT cross-check with the 16 strip bits free (/tmp/sat_strip8.py: the cone restricted to the backward cone of cells
1..4, CaDiCaL 1.5.3): block 60 SAT in 5.3 s (14,894 variables); block 162 SAT in 164 s (106,286 variables, 847,572
clauses), with the model A = 00000001, B = 10011011, one of the two maximisers, replayed; block 163 UNSAT in 203 s
(107,594 variables). The solver thus independently returns 162 as the largest block at which any period-8 strip has
the event; the per-strip certificates supply what one UNSAT cannot, that no event occurs at any block beyond.

Sub-periods, by the same certificate (4, 16 and 256 pairs): g(1) = 17, g(2) = 20, g(4) = 83. g(8)/g(4) = 1.95 and
g(4)/g(2) = 4.15, so g is not a regular function of log P even at the start.

The maximum is over a superset of what rows produce. Two restrictions: 1156 of the 65536 pairs pass the
two-diagonal realizability conditions (B(t) = 1 forces A(t+1) != A(t); B(t) = B(t+1) = 0 forces A(t+1) = A(t), both
from x_(t+2)(t+1) = x_(t+1)(t) XOR (x_(t+2)(t) OR x_(t+3)(t)) and its shift), and over them the maximum is 119.
Among seeds of width at most 14, 319 seeds have a strip of period dividing 8, giving 35 distinct Lemma-S strips,
with maximum last event 49; the fifteen seeds of width at most 4 give eleven distinct strips with last events
-1, 17, -1, -1, -1, 17, 20, -1, 27, 2, 14 (maximum 27 = f(4)). For every such strip the seed's own driven half-line
has the same last event as the strip-fed cone (checked on two seeds per strip), as Lemma S (i) requires. So the
period-8 maximum 162 is produced by strips no finite seed of width at most 14 realises, and the strips seeds do
realise at this period stop by block 49.

## 3. The lift to larger periods: what Lemma S gives, and what it provably cannot give

**(a) Monotone.** P | P' implies g(P) <= g(P'), since a P-periodic pair is P'-periodic. So g(8k) >= 162 for every k.

**(b) Unbounded, at least linearly in P.** A row with the event at block k has a strip whose values at times
0..4k-1 determine the cone through time 4k; periodising those 4k values with any period P >= 4k gives a P-periodic
pair with the event at block k. The block-60 witness of tick 2 periodised with period 240 reproduces its event in the
strip-fed cone (verified), so g(P) >= 60 for P >= 240 and, from the block-100 witness, g(P) >= 100 for P >= 400;
from the width-13 seed with last event 181, g(4096) >= 181 by Lemma S directly. In general
g(P) >= max{ k <= P/4 : Q(k) SAT }, where Q(k) is the exact-cone query of tick 2. If Q(k) is satisfiable for every
k, which the witnesses at 60 and 100 indicate and nothing proves, then g(P) >= floor(P/4) for all P.

**(c) What this means for f(w) = 16w.** The strip of a width-w seed has period dividing 2^(w-1), so the bound the
strip-period route delivers is f(w) <= g(2^(w-1)). By (b), g(2^(w-1)) >= 2^(w-3) whenever Q(2^(w-3)) is satisfiable,
so the route's bound is exponential in w at best and exceeds 16w from w = 11 on (2^8 = 256 > 176) under that
hypothesis; unconditionally g(400) >= 100 against 16(1 + log_2 400) = 154, within a factor 1.6 of the linear law
already, with growth P/4 against 16 log_2 P beyond under the hypothesis. So a bound on the last event in terms of
the strip period alone cannot deliver f(w) = 16w, for any g: the 2^(w-1)-periodic strips of a width-w seed are
2^(w-1) specific sequences generated by w bits through the diagonal recurrence
d_k(t+1) = d_k(t) XOR (d_(k-1)(t) OR d_(k-2)(t)) with d_0 = 1, d_(-1) = 0, while the period alone admits 2^(2^w)
sequences, among which the periodised SAT witnesses sit. Section 2 shows the same gap at period 8 already: 162 over
all pairs, 119 over pairs passing two realizability conditions, 49 over the strips of seeds. Lemma S's periodicity
is the wrong invariant for the linear law; its recursive structure is the only part of it that can carry the
finiteness of the seed. That is the result of this tick on the lift: in the strip-period formulation there is none
to prove, and the exact period-8 theorem is the last exact value this route can reach (period 16 has 2^32 pairs).

**(d) The lift that does exist is the census, exact to width 18 and a proof to width 26.** /tmp/exact_fw.py
drives every seed of width w to its family entry (realised-row form of Lemma E) and records its last event:

| w | seeds | f(w) exact | argmax seed | max entry block | 16w |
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

Every seed enters (never-entered count 0 at every width), so each f(w) is a theorem for that width. f rises in
steps at w = 2, 3, 4, 5, 7, 9, 10, 13, 17 (17, 20, 27, 49, 87, 99, 133, 181, 243); the step from 13 to 17 is 62
blocks over four widths, 15.5 per width, so f(17) = 243 sits at 89 percent of 16w, the closest approach in the
exact range. For 19 <= w <= 26 the catalog's `family_census_0001_W{20,22,24,26}.json`
(`r30-si-0011-0001-settling-proved-width-26`) records entry for every seed with latest entries at steps 1032 (W = 20
and 22, a width-20 seed), 1144 (W = 24) and 1260 (W = 26), so by Lemma E f(w) <= 257 for w <= 22, <= 285 for
w <= 24 and <= 314 for w <= 26, against 16w >= 304: f(w) <= 16w is proved for every w <= 26. The entry maximum
grows by 63 blocks over widths 18 to 26, under 8 per width, so the approach at w = 17 is not sustained through 26.

**(e) Beyond width 26 (sampling, not proof).** Random seeds, 65536 per width, 700 blocks: maximum last event 184,
191, 184, 214, 201, 201 at widths 27, 28, 32, 40, 48, 64, against 16w = 432 to 1024; the 99th percentile is 83 to
85 at every width and the median 16, and no sample has an event in the last 40 blocks. Hill climbing on the last
event (3000 single and double bit flips) reached 149, 110, 120 at widths 28, 32, 40, below the random maxima. No
violation of 16w; a SAT search for one at w = 27 (event at block 433, time 1732, about 1.5 million cone variables)
is beyond the budget that already timed out at block 200.

## 4. Why no KILL

The directive's KILL, "a strip of period p with last event greater than g(p)", cannot exist for the g defined here
(a maximum) and falsifies nothing. The coherent falsifier of f(w) = 16w is a seed of width w with an event at a
block above 16w. None exists for w <= 26 (section 3(d), a proof), none was found by sampling or hill climbing
above 26, and the periodised SAT witnesses are strips of no seed of width below 240. The uniform statement
"f(w) <= 16w for all w" remains open, as does the all-width settling lemma it contains.

## 5. Verdict

Proved: g(8) = 162 exactly, with g(1), g(2), g(4) = 17, 20, 83, each strip with an explicit certificate (Lemma E,
Lemma F, the sweep) and the period-8 value confirmed by SAT/UNSAT at blocks 162/163; f(w) exact for w <= 18 and
f(w) <= 16w for every w <= 26 (Lemma E with the census); g monotone and unbounded, g(P) >= 100 for P >= 400.
Not proved, and shown not provable by this route: a bound f(w) <= g(2^(w-1)) linear in w; the strip's period is
the wrong parameter and its w-bit diagonal generation is the one to use.
Open: finiteness of g(P) for all P (settling of every periodic strip pair, which contains the open lemma), and
f(w) <= 16w for w > 26.
