# Translations of the dual-map word evolution into alternative domains

Dated 2026-10-08. Exploration log for recastings of the driven right half-line
(the "dual map" `G_c` on right rows under a periodic drive `c`) that use neither
linear reductions, finite quotients, nor local conservation laws. Each entry
records the translation, its exactness check, what it says about the response
`x_1` on the drive's zero set, and whether it is already in the catalog
(`data/research-metadata/rule30_research_db.jsonl`, searched for the entry's own
terms before writing).

## 1. Rule 30 as a boundary-marker map (exact, 2026-10-08)

**Translation.** Call a maximal block of ones a *run* and a maximal set of ones
whose consecutive members are at distance at most 2 a *cluster* (runs separated
by a single zero belong to one cluster). Then, for every row,

```text
x_i(t+1) = 1   iff   i is a run start            (x_i = 1, x_(i-1) = 0)
                 or  i+1 is a cluster start      (x_(i-1) = x_i = 0, x_(i+1) = 1)
                 or  i-1 is a cluster end        (x_(i-1) = 1, x_i = x_(i+1) = 0).
```

Equivalently the ones of `x(t+1)` are, for each cluster `[A, B]` of `x(t)`, the
cells `A-1` and `B+1` together with the start of every run inside the cluster;
everything else is zero. The three cases are disjoint, so every one of `x(t+1)`
carries a type: `L` (left of a cluster), `S` (run start), `R` (right of a
cluster). Checked on all eight neighbourhoods and, as a global step, against
the bitwise rule on 2,000 random finite rows for 12 steps (`marker_form.py`).
This is the same identity as `x' = S x XOR D x`, with `S` the right shift and
`D` the left dilation `x OR S^(-1) x`, read off run by run: dilation turns
clusters into intervals `[A-1, B]`, the shift turns runs into `[a+1, b+1]`, and
the symmetric difference leaves `A-1`, `A`, every later run start, and `B+1`.

**Counting identity.** `ones(t+1) = runs(t) + 2 clusters(t)` for every finite
row (exact; checked alongside). On the singleton orbit at `t = 40`: 47 ones,
17 runs, 12 clusters. Not a conservation law: it is a one-step identity between
three different statistics, and it is what the degree theorem's "run doubling"
looks like at the level of counts.

**Catalog check.** No record uses "cluster start/end", "marker form" or
"boundary marker"; `1865dc0d5f154c70` (run-length expansion of a solid run) and
`e5eef1914f504e71` (one-run wedges, alternating-interval tags) describe runs and
tagged alternating intervals, not the cluster decomposition, and
`ad5862e804eb1c1f` refutes a *bounded* gap-digit summary, which this is not (the
marker form is lossless).

**What it says about the dual map.** With the drive at cell 0, the response is
```text
x_1(t+1) = [c_t = 0 and x_1(t) = 1]  (S)   or
           [c_t = 0 and x_1(t) = 0 and x_2(t) = 1]  (L: cluster starts at 2)   or
           [c_t = 1 and x_1(t) = 0 and x_2(t) = 0]  (R: the wall's cluster ends at 0).
```
So on a centre-zero step the response is "cell 1 or 2 occupied" and on a
centre-one step it is "cells 1 and 2 empty": the zero-set response is the OR of
the first two cells, and a one-time forces the pair `00` into a one. This is
the rule itself in different words; the translation earns nothing by itself.

**Where it could go (next ticks).** (a) Inverse dynamics as a typing problem:
a preimage of `y` is a consistent assignment of types `L/S/R` to the ones of
`y` plus the gaps between them; counting finite preimages becomes counting
consistent typings, a transfer-matrix count over the gap word of `y` (Voorhees
1988 counts preimages by other means; the catalog's preimage records should be
checked before claiming novelty). (b) Cluster genealogy: a cluster at time `t`
produces, at `t+1`, ones at `A-1, A, a_2, ..., a_k, B+1`; which of these stay in
one cluster depends only on the internal gaps, so the cluster-level dynamics is
a context-dependent substitution on gap words. The question for the dual map is
whether the gap word of the cluster touching the wall has a closed description
under a periodic drive; this is not a finite quotient as long as the whole gap
word is retained. (c) The window statistics under the six open short drives
show no drift in ones, runs or clusters over 2,000 steps in a 60-cell window
(`marker_form.py` output), consistent with the Bernoulli-like null the catalog
records for these drives; no new separator here.

## 2. A topological necessary condition: shielding prefixes (2026-10-08)

**Translation.** Fix a nonconstant periodic drive `c` and read the response of
an infinite right row `R` on the zero set only, `Phi(R) = (x_1(tau_k))_k`,
`tau_0 < tau_1 < ...` the zero times. `Phi` is continuous from Cantor space to
`{0,1}^N` (each coordinate reads finitely many cells). The hypothesis of the
exclusion criterion (every infinite right row settles) says the image of `Phi`
lies in the countable set of eventually periodic sequences. Then Cantor space
is a countable union of the closed fibres `Phi^(-1)(rho)`, and by the Baire
category theorem some fibre has nonempty interior: there is a cylinder `[u]`
on which the zero-set response is the same for every tail. Call such `u` a
*zero-set shield*. Applying the same argument inside every cylinder `[v]`:

> **Necessary condition.** If every infinite right row settles under `c`, then
> every finite prefix `v` extends to a zero-set shield `u`.

Shielding is finitely testable prefix by prefix, so this is a per-word test
that the all-rows hypothesis must pass. It says nothing about finite rows: the
per-word exclusion for finite configurations quantifies over finite `R` only,
a countable set, where Baire does not apply. Hence a word with no shield in
some cylinder is a word for which the uniform (all-infinite-rows) route is
impossible and any exclusion must use the finiteness of the seed. Catalog
search: no record mentions Baire, countable image, or tail-independence of
the response in this sense (`shield` occurs only in other senses).

**A false lemma, recorded.** Let `D(t)` be the length of the longest prefix of
cells `1..D` that is tail-independent at time `t`. Cell `D` stays determined at
`t+1` iff `x_D(t) = 1`, and cell `D` loses determinacy iff `x_D(t) = 0`
(`x_(D+1)(t)` takes both values). It is tempting to conclude `D(t+1) <= D(t)`,
and then that an all-time shield forces a frozen checkerboard and a constant
drive. The step is wrong: cells beyond `D` are not jointly free, and
`x_(D+1) OR x_(D+2)` can be forced to 1 across all tails while each cell
varies (the capture lemma does exactly this), so `D` can increase. The
drive `1^9 0` shows it: the pair `01` is lost during the one-run and
recaptured by its ninth input. No all-time shielding lemma is claimed.

**Measurements** (`shielding_zero_set.py`, `shield_candidates.py`,
`influence_map.py`; bit-sliced over all tails of `FREE` cells, exact within
the horizon `n + FREE - 1`).
- Horizon artefact. With 18 free cells, prefixes of length 5 to 10 with "no
  undetermined zero time" appear under every open drive (`01`: 5 at length 7;
  `001`: `10101` at length 5; `011`: `10101`; `0111`: five at length 5). With
  25 free cells every one of the re-tested candidates breaches, except
  `10101` under `0111` (no undetermined zero time through `t = 29`):
  `01`/`0101010` at 30; `01`/`0001010` at 26, 28, 30; `001`/`10101` at 28
  (residue 1; residue 0 stays determined, matching the all-rows forcing of
  residue 0 at `001`); `011`/`10101` at 24. The earlier "no breach" was the
  tail not yet reaching cell 1. Any shield claim needs a horizon well beyond
  the prefix length plus the free width, which the shrinking cone cannot give.
- Sporadic breaches inside a cylinder. For `01`/`0101010` with 26 free cells,
  the zero times 8 to 28 and 32 are determined and `t = 30` depends on the
  near cells 8 to 23 (not on 24 to 33). For `001`/`10101`, `t = 28` depends on
  cells 6 to 21. The dependence is on a block of the nearest free cells, at an
  isolated zero time, after a long determined stretch.
- Maximal sensitivity from the empty prefix. With all cells free under `01`,
  `x_1(t)` depends on every cell `1..t+1` at every zero time `t` from 14 to
  24; the same holds for the zero times tested under `001`. Over all rows the
  zero-set response is sensitive to the entire row, and only a prefix can
  create determined stretches.

**Status.** Necessary condition stated with proof; no word is shown to fail
it and none to satisfy it beyond the horizon, except that `10101` under
`0111` is consistent with it to depth 29 (the 0111 safe-set results of the
catalog predict a shield there). The target for the next tick is a sound deep
test: the free-exterior window automaton (reachable width-`W` windows with a
free exterior bit, an over-approximation that is sound for determinacy) run
from `[u]` to depths in the thousands, for `0101010` under `01` and `10101`
under `001`, `011`, `0111`. A proof that some cylinder under `01` contains no
shield would show that the all-rows route cannot exclude period two.

## 3. Deep tests of shielding: window automaton and far-one witnesses (2026-10-08)

**Diagonal form of the necessary condition.** The Baire statement of section 2
has a constructive converse. If every cylinder `[v]` contains an undetermined
zero time (two tails extending `v` giving different `x_1` there), then an
infinite right row with a non-settling zero-set response exists: enumerate the
eventually periodic sequences `s_1, s_2, ...`; at stage `k`, inside the current
cylinder, either the already fixed response differs from `s_k` or an
undetermined zero time can be fixed to differ from it; the limit row's response
differs from every `s_k`. So, for a drive `w`:

```text
some cylinder contains no shielding sub-cylinder
   =>  some infinite right row does not settle
   <=> the all-infinite-rows hypothesis of the exclusion criterion fails for w.
```

(Corrected 2026-10-08, see section 12: the first arrow is one-way. The
converse is false in general: a map with `Phi(0a) = 0^inf` and
`Phi(1a) = a` has non-settling rows and a shielding cylinder `[0]`.)

**Window automaton** (`window_automaton.py`). Reachable width-`W` windows with
a free exterior bit, started from `[u]`: a sound over-approximation (a zero
time at which it shows one value is truly determined). From `0101010` under
`01` it reports possibly-undetermined zero times `30, 34, 36, 40, 42, ...` and
then nearly every zero time, identically for `W = 16` and `W = 22`, and it
agrees with the exact cone at `28` (determined), `30` (undetermined) and `32`
(determined). The width-independence suggests the automaton is exact once the
exterior influence has arrived, in which case the response inside
`[0101010]` is tail-dependent at about 98 percent of zero times after `t = 34`.
The same holds from `10101` under `001`, `011` and `0111`. The automaton
therefore proves no shield; it is only evidence that these cylinders are not
shields, which the exact cone had already settled at one time each.

**Far-one witnesses** (`far_one_witness.py`). For a prefix `u` of length `n`
and `m > n`, compare the zero-set responses of `u 0^inf` and
`u 0^(m-n-1) 1 0^inf` (exact finite rows, through time `3m + 60`); a difference
at a zero time shows `[u]` is not a shield. With `m <= n + 40`:
- `01`: every prefix of length 1 to 10 has a witness (0 of 1,024 unwitnessed at
  length 10; with the shorter span `n + 24` and horizon `2m + 40`, 4 of 1,024
  lacked one, so the delays are long: the largest first-witness delay `t - m`
  reaches the horizon in every run).
- `001`, `011`: every prefix of length 1 to 10 has a witness already at span
  `n + 24`.
- `0111`: unwitnessed prefixes persist and multiply with length: `1010101` at
  7; eleven at 8 (`00000101`, `00100101`, `01010101`, `01110001`, `01111001`,
  `10101010`, `10101011`, `10101100`, ...); at span `n + 24`, 140 of 1,024 at
  length 10. These are the shield candidates one expects from the catalog's
  0111 settling results (safe set `S20`, pumped family), and they separate
  period four from periods two and three in this test.

**Reading.** For `01`, `001` and `011` no cylinder of length at most 10 shields
the zero-set response, and a single far one suffices to witness it. If this
persists for all lengths, the uniform route (every infinite right row settles)
is closed for periods two and three by the diagonal construction above, and
any exclusion of those periods must use the finiteness of the seed; the
catalog's observation that "every bounded-object substitute for finiteness
fails" would then be a theorem for this route. A proof would need, for every
`u`, a construction of two tails with different zero-set responses; the
far-one witness is the natural candidate (the far one spawns the lone-seed
pattern, whose left edge moves at speed one until it meets the prefix's cone).
Next: tabulate the minimal witnessing `m` and the first differing zero time as
functions of `u` under `01`, looking for a uniform mechanism (for instance a
witness at `m` of fixed parity with delay bounded by a linear function of `m`).

## 4. Far-one witnesses have no uniform mechanism (2026-10-08)

`witness_table.py` under `01`, prefixes of length 1 to 8, far one at the least
`m > n` that witnesses, through time `3m + 60`: the least witnessing `m` is
always within `n + 4` (`m - n = 1` for about 60 percent of prefixes, never
more than 4), but the first differing zero time `t` has a long-tailed delay
`t - m`: at length 8 the delays range from `-1` to `75` with no mode above a
few percent, and the slowest cases (`00010110` at `m = 9`, `t = 84`;
`0101010` at `m = 9`, `t = 76`) show the difference wandering for tens of
steps before reaching cell 1 at a zero time. A single far one always
witnesses, but by a different route each time; the witness is not a lemma.
The right-edge diagonal structure (each right diagonal of a finite row is an
XOR accumulator of the OR of the two previous ones, hence eventually periodic)
is already catalogued (`0c546ee4186754be`, with the periodic region only
`~2.4 log2 t` diagonals wide) and does not reach cell 1.

## 5. Measure-theoretic form and the entropy of the response (2026-10-08)

**Translation.** Under the uniform measure on tails, the countable-image
hypothesis of section 2 forces some response word to carry positive
probability (countable additivity), so a positive entropy rate of the
zero-set response process would prove that some infinite tail never settles.
The catalog bounds the entropy of the `01` wall trace over width-16 seeds by
0.124 bits per symbol; this section measures the process for random infinite
tails and for width-16 seeds side by side (`entropy_rate.py`, plug-in block
entropies `H_k` of the first `k` zero-time responses, `N = 2^17` or `2^18`
samples).

- `01`, random tails: increments `H_k - H_(k-1)` fall steadily, 1.00, 0.62,
  0.45, 0.33, 0.25, 0.19, 0.14, 0.11, 0.09 at `k = 1, 4, 8, 12, 16, 20, 24,
  32, 40`; `H_40 = 10.7` bits over 40 zero times (to `t = 78`). The width-16
  seeds give the same numbers to two decimals through `k = 20` and slightly
  lower ones after; the cells beyond 16 add almost nothing to the entropy of
  the first forty zero-time responses, even though section 3 shows they change
  individual responses.
- `001`: the residue-0 zero times contribute 0.000 bits from `k = 7` on (the
  all-rows forcing of residue 0 in the catalog, seen here as zero conditional
  entropy), and the residue-1 zero times contribute 0.76, 0.58, 0.53, 0.36,
  0.35, 0.33, 0.30 bits, also falling.

**Reading.** The zero-set response process appears to have entropy rate zero
(increments decaying roughly like `k^(-0.8)`), so the information-theoretic
route to a non-settling tail is not available, and the response is a
low-complexity process despite its sensitivity to the tail at most zero
times. A low-entropy, tail-sensitive process is what one expects of a system
whose response is determined by a slowly growing number of effective bits,
which is the regime of substitution-like or "finite rank" descriptions
(rank in the ergodic sense, not a finite quotient). The next tick measures
the complexity function of the response language directly: the number
`p(k)` of distinct zero-set response words of length `k` over all tails
(exact by bit-slicing for small `k`, sampled beyond), its growth class, and
whether it matches the entropy decay; a polynomial `p(k)` would place the
dual map's word evolution in the zero-entropy, finite-rank world where
different tools (return-word structure, Rauzy-type graphs) apply.

## 6. The response subshift: polynomial complexity, no rigid words under 01 (2026-10-08)

**Translation.** Let `X_c` be the set of zero-set responses of all infinite
tails under the drive `c` of period `p`. It is compact (continuous image of
Cantor space) and invariant under the shift by one period of zero times,
because the row after `p` steps is again an infinite tail. So `X_c` is a
one-sided subshift (in the zero-time index; under `001` it is invariant
under the shift by two symbols). The all-infinite-rows hypothesis of the
exclusion criterion is exactly "`X_c` is countable". Two consequences of
countability for a compact set: it is scattered, so isolated points are
dense (every response word extends to a word with a unique infinite
continuation, a *rigid* word), and its complexity function is
subexponential. The uniform route for `c` is therefore equivalent to the
countability of a concrete subshift, and the response's complexity function
and rigid words are its finite invariants. Catalog check: "subshift" and
"complexity function" occur in P3 and subword-complexity records about the
centre column itself (`r30-swc-*`), not about the response subshift of a
periodic drive.

**Complexity function** (`response_complexity.py`; exact over all `2^(t+1)`
prefixes through 21 cells, sampled lower bounds from `2^18` tails beyond).
Under `01`: `p(k) = 2, 3, 5, 8, 12, 17, 25, 36, 50, 68, 91` for `k = 1..11`
(exact; first differences `1, 2, 3, 4, 5, 8, 11, 14, 18, 23`), then (sampled)
119, 156, 199, 251, 316, 392, 486, 595, 718 at `k = 12..20` and 3,333 at
`k = 30` (`t = 58`). The growth is polynomial, degree about 3.5 to 3.8
between `k = 10` and `30`, matching the entropy increments of section 5
(`H_k` grows like `log p(k)`). Under `001`: 2, 3, 4, 7, 8, 13, 14, 23, 24,
37, 38, 54 (exact to `k = 14`: 77), the odd steps nearly flat because
residue 0 is forced. So the dual map's word evolution is a zero-entropy
subshift of polynomial complexity for these drives; the control `1^9 0` has
`p(k) = 1` (fully captured).

**Rigid words** (`rigid_words.py` exact to `K = 11`, `rigid_sampled.py` with
`2^20` tails to `K = 30`). Under `01` no response word of length 2 to 14 has a
unique sampled continuation to 30 zero times (`t <= 58`): every one of the
199 words of length 14 is seen with at least two continuations. Under `001`
two words of length 14 are rigid to `K = 30` in the sample, each on 1,142
tails, so they are serious candidates for isolated points; under `011` and
`0111` the few rigid candidates rest on one to eight samples. The exact
count at `K = 11` under `01` shows rigidity only for words within three
symbols of `K`, which is the trivial end effect.

**Reading.** For period two, the response subshift shows polynomial
complexity and no isolated point at any tested length, both consistent with
`X_01` being perfect (uncountable), in which case the uniform route fails
for period two and the exclusion of `01` must use the finiteness of the
seed. Nothing here proves it: a perfect subshift of polynomial complexity
and a countable one are not separated by finite data. The next tick tests
the two `001` candidates exactly with the window automaton started from the
set of windows realising each word (sound for determinacy), and, if they
hold, records them as the first proved isolated points of a response
subshift of an open word.

## 7. The 001 candidates are not isolated points (2026-10-08)

`rigid_exact.py` enumerates all `2^20` prefixes exactly, groups them by their
response word on the first 14 zero times under `001` (77 words), and runs the
free-exterior window automaton from each group with cycle detection on the
reachable set at period multiples (a cycle of single-valued sets would be an
all-time proof of rigidity). No word closes a single-valued cycle; every word
becomes two-valued in the automaton between `t = 21` and `t = 46`. The two
sampled candidates `00000001010100` and `11000001010100` (first zero time to
last, 1,088 and 1,280 of the `2^20` prefixes) are two-valued at `t = 46` in
the automaton; the exact bit-sliced continuation (`rigid_bitsliced.py`,
`2^27` tails) is `0` at every zero time 21 to 25, and sampling to 36 zero
times (`t <= 52`, `2^20` tails) shows both words with two continuations. The
automaton's prediction was correct: the sample to `t = 43` had simply not
reached the split. So under `001`, as under `01`, no response word of length
at most 14 is rigid, and the response subshift shows no isolated point at
any tested length.

**State of the translation after seven sections.** The dual map's word
evolution under a periodic drive is a one-sided subshift `X_c` of polynomial
complexity; the uniform exclusion route is its countability; the two
finite necessary conditions for countability (a shield in every tail
cylinder, an isolated point in every response cylinder) fail at every
tested length under `01`, `001` and `011`, and the information-theoretic
route to a non-settling tail is closed by the vanishing entropy rate. The
honest summary is that periods two and three look like perfect
zero-entropy subshifts on the response side, which is exactly the regime
where the finiteness of the seed, and nothing weaker, would have to carry an
exclusion. The next tick takes the exact complexity sequence of `X_01`
(`2, 3, 5, 8, 12, 17, 25, 36, 50, 68, 91`) to the literature (OEIS and the
polynomial-complexity subshift classes) and starts the inverse-typing
translation of section 1.

## 8. Exact complexity to k = 13, no OEIS match, and metastable epochs in measure (2026-10-08)

`complexity_exact_bitsliced.py` gives `p(12) = 119` and `p(13) = 156` exactly
(`2^25` tails), confirming the sampled values; the sequence
`2, 3, 5, 8, 12, 17, 25, 36, 50, 68, 91, 119, 156` and its first differences
are absent from the OEIS (searched 2026-10-08, 400,083 sequences).

**A positive-looking mass that decays.** The most probable response word
under `01` keeps about 6.3 percent of the tails through 13 zero times and
about 2 percent through 40 to 60; it is `10001` followed by the period-7
word `0100001` (period 14 in time; the catalog's dominant `00001` is a
different sampling of the same regime). `trapped_mass.py` follows the
fraction of `2^18` random tails whose response equals `10001 (0100001)^inf`
exactly: 0.0236, 0.0193, 0.0173, 0.0156, 0.0140, 0.0111, 0.0089, 0.0073,
0.0060 at `k = 20, 40, 60, 80, 100, 150, 200, 250, 300` zero times. From
`k = 100` on the decay is geometric at about 0.65 per 100 zero times, a
constant escape hazard near 1/230 per zero time, so the mass goes to zero and
no response word carries positive probability: the measure-theoretic form of
the countability hypothesis gets no support from the dominant word either.
Under `001` the dominant word is the settled empty-seed response (period 14
in zero times, 21 in time, as the catalog records) with mass 0.064, 0.038,
0.022 at `k = 30, 40, 60`, also decaying; under `011` the top mass is
0.0006 at `k = 60` with no dominant regime at all.

**Translation.** In measure, the `01` response is intermittent: a tail spends
long stretches in the period-7 regime and leaves it at a constant rate, the
exit being triggered by tail cells arriving at the wall (the far-one
witnesses of sections 3 and 4 are single such events). The response process
is therefore a renewal-like point process of regime exits superposed on a
periodic signal, which is why the block entropy grows like a logarithm and
the complexity function like a polynomial: a word of length `k` is
determined by the few exit times inside it. The exclusion question for a
finite seed becomes whether a zero tail can keep producing exits forever
from the seed's own interior; the catalog's observation that 96 percent of
width-22 seeds show no period through 16,384 steps says the interior does
keep producing them for a long time. The next tick isolates the exit event:
the local configuration at the wall at the moment the period-7 regime ends,
over many sampled exits, to see whether exits are one local pattern (a
finite "exit alphabet") or unboundedly many.

## 9. The period-7 regime is a periodic boundary layer with a three-letter exit alphabet (2026-10-08)

`exit_events.py` and `boundary_layer.py` (random tails, `2^15` to `2^16`, 300
zero times). Restricted to epochs of at least 20 zero times in the period-7
regime (3,388 of them; median length 111 zero times, 90th percentile 237,
consistent with the constant hazard of section 8):
- During the regime, cells 1 to 8 take exactly two windows per response
  phase (two interleaved cycles of the boundary layer), and the number of
  windows grows only from width 9 on (3, 4, 5, 9, 11, 18, 28, 41, ... at
  widths 9 to 16). The regime is a periodic boundary layer of depth 8 with
  two variants, fed from the right by cells that the layer tolerates.
- Every exit is one of three transitions of cells 1 to 12 between the zero
  time before and the exit zero time:
  `010110111101 -> 000111110011` (61 percent),
  `010110110001 -> 000111101010` (36 percent),
  `010110111110 -> 000111110001` (3 percent), always at the same response
  phase (after `1000010`, a `0` where the regime needs a `1`). The exit
  alphabet is finite and tiny; the hazard is the probability that the cells
  arriving at positions 9 to 12 fall into it.
- Entry happens through twelve distinct 10-cell windows, two of them
  (`1000110010`, `0111100110`) covering 74 percent.

**Catalog overlap.** The right-response route at period two already has a
window-20 closed component with a `{3, 5}` gap law
(`r30-w01-a20-closed-component-reduction`) and the verdict that response
periodicity is unsupported (`r30-w01-response-periodicity-unsupported`); the
boundary layer above is presumably a cycle of that component seen from the
measure side, and the exit alphabet is its exit set. The new content is the
measure-theoretic shape: a conditionally stable periodic layer with a
constant exit hazard, which is why the response subshift is zero-entropy
and perfect at once.

**Next.** Make the exit condition exact rather than sampled: from each of
the fourteen layer windows (two per phase, cells 1..8), enumerate all
continuations of cells 9..9+m exactly and classify which keep the regime at
the next zero time, giving the exact tolerated-input language of the layer;
then ask whether a finite seed's interior can feed the layer a tolerated
input forever, which is the period-two exclusion restricted to seeds that
enter the layer.

## 10. Exact automaton of the boundary layer (2026-10-08)

`layer_automaton.py`. Thirteen 8-cell windows occur at zero times after 21
consecutive regime responses. Two steps of the drive (`0` then `1`) send
cells 1..8 to cells 1..8 as an exact function of cells 1..10 (cells 11 and
12 verified irrelevant), so the layer is a 13-state automaton on the input
`(x_9, x_10)`:
- a main 7-cycle `10001100 -> 00010010 -> 11100000 -> 01111001 -> 00101100
  -> 01001010 -> 00000010 -> 10001100`, in which five states accept every
  input, `10001100` exits on input `00`, and `11100000` continues on `01`
  only: `00` exits, and `10` or `11` branch to `01111011`;
- a doomed branch `01111011 -> 00100110 -> 01000011 -> 00011101 -> 11101011
  -> 01011011`, each step with its own tolerated inputs, whose last state
  `01011011` leaves the layer on every input. This is the second "variant"
  of section 9 and the origin of the three exit transitions seen there.

The regime therefore survives one lap of the cycle only if cells 9 and 10
read anything but `00` at state `10001100` and exactly `01` at state
`11100000`. For independent uniform inputs that is a survival of about 0.19
per lap, while the measured hazard (section 8) gives about 0.97 per lap: the
cells arriving at positions 9 and 10 are far from independent of the layer,
because cell 8 of the layer feeds them one step earlier. The metastable
regime is thus the layer together with a self-reinforcing right
neighbourhood, breached only by defects arriving from further out. This is
an exact local description, not a quotient of the dynamics: it says nothing
about which tails stay in the regime, only what the regime is and how it
ends. For the finite-seed question it reformulates nothing; its value is
that the period-two response is now a concrete object (a 7-cycle of
wall-adjacent windows with a two-cell admission condition) rather than a
statistical regime.

## 11. The layer is the catalog's (0000101) class; the empty seed's gap word has positive entropy (2026-10-08)

**Alignment with the catalog.** The window-20 graph of
`r30-w01-a20-closed-component-reduction` partitions seeds under `01` into
the settled classes `(01)`, `(0000101)` and `(00001)` and the closed
component A20 where the response is a concatenation of `100` and `10000`
(gap law `{3, 5}`). The 7-cycle boundary layer of sections 9 and 10 is the
recurrent part of the `(0000101)` class (`0100001` is its rotation), so the
layer itself is not new; the measure-side facts (2 percent entry, constant
exit hazard, the 13-state automaton with its two-cell admission condition)
are the new description of a known object. The open object at period two is
A20, where 96.4 percent of seeds of width at most 22 end
(`r30-w01-response-periodicity-unsupported`), the empty seed among them with
no period at most 4,096 through `2^20` blocks.

**The empty seed's gap word** (`empty_seed_gaps.py`, `2^17` steps, 65,536
zero times, 14,058 ones). After 21 initial gaps of 2 the gaps are 3 or 5
(one 4), as A20 prescribes. The subword complexity of the gap word over
`{3, 5}` is `3, 7, 11, 14, 19, 25, 34, 44, 57, 73, 94, 121, 155, 199, 257,
328, 418, 527, 664, 828` for `n = 1..20`, growing by a factor of about
1.27 per symbol between `n = 10` and `20` (a sample of 14,058 gaps is not
saturated there): about 0.35 bits per gap, about 0.08 bits per zero time.
Runs of 5-gaps between consecutive 3-gaps have lengths 3 (1,427 times),
5, 7, 9, 10, 11, 13, 15 (dozens each) and up to 43, with odd lengths
dominant; nothing Sturmian or substitutive is visible.

**Correction to section 5.** The block-entropy increments of the random-tail
response (0.088 bits per zero time at the 40th zero time, falling slowly)
are consistent with convergence to a positive rate near 0.05 to 0.08
rather than to zero; the empty seed's own word has the same order of
entropy. If the rate is positive, the measure argument of section 5 gives
non-settling infinite tails outright, and the empty seed's response is
itself a positive-entropy sequence, which is the strongest form of
"the dual map's word evolution at period two does not settle". The route
through settling of the right response is then closed at period two for the
same reason P1 is hard: the empty seed's response under the `01` wall is a
positive-entropy pseudo-random sequence of the same character as the centre
column. This agrees with the catalog's direction (left-side formulations
S3, SEP, mortality, BWH+). What remains open and finite is whether the
entropy rate can be bounded below by an exact argument, for instance by
exhibiting in A20 a set of windows from which both continuations of the
next gap are realised by finite seeds at every later time.


## 12. Corrections after external review (2026-10-08)

An external reader checked the marker identity (all eight neighbourhoods,
all 4,096 rows of width 12, 8,192 driven-boundary cases) and the two slow
far-one witnesses (first differing zero times 76 and 84), and found the
following overstatements, which are withdrawn here. The measurements stand
as data; the conclusions drawn from them do not.

1. **Section 3, the biconditional.** Only the forward direction holds: if
   some cylinder contains no shielding sub-cylinder, the diagonal
   construction gives a non-settling infinite row. The converse fails (a
   response map with `Phi(0a) = 0^inf`, `Phi(1a) = a` has both a shield and
   non-settling rows). Corrected in place.
2. **Shielding is finitely refutable, not finitely decidable.** A breach has
   a finite witness; absence of a breach through a horizon proves nothing;
   proving a shield needs a closed invariant (the window automaton of
   section 3 with a single-valued cycle is one such certificate, and none
   was found). Sections 2 and 3 should be read with that distinction.
3. **Sections 5 and 8, entropy and atoms.** The block entropy of responses
   from width-16 seeds is bounded by 16 bits for every `k`, so its
   normalised decay says nothing; the plug-in estimate from `N` samples is
   bounded by `log2 N`, so the decline of increments at fixed `N` cannot by
   itself settle the entropy rate; and the geometric decay of one regime's
   mass does not show that no response word has positive probability. The
   claims "entropy rate zero", "the measure-theoretic route is unavailable"
   and "no response word carries positive probability" are withdrawn. The
   positive-entropy reading of section 11 is likewise an estimate from one
   finite sequence, not a bound.
4. **Section 6, polynomial complexity.** Exact to `k = 13` and sampled
   lower bounds beyond; no all-length growth class is established.
5. **The domain.** The exclusion criterion for the finite-seed problem
   quantifies over finitely supported right rows. Sections 2 to 10 study the
   all-infinite-tails hypothesis, which is stronger, and the external
   reader's comparison map (`Psi(a)_t = a_m` at `t = 2^m`, zero elsewhere)
   has no shield, uncountably many responses, zero entropy rate, linear
   prefix complexity and no atoms, yet every finitely supported input has an
   eventually zero output. None of the infinite-tail invariants measured
   here can therefore decide the finite-seed statement in either direction.
   What does bear on it is finite-seed data: the empty seed under `01` has
   no bits to reveal, and its gap word (section 11) and the catalog's
   `2^20`-block period search both show indefinitely generated irregularity
   within the horizons measured, which is evidence, not proof, that the
   finite-seed hypothesis fails at period two.

**Retained.** The marker form (section 1) and its exact ordered-gap
consequence supplied by the reviewer: a cluster with run lengths
`l_1, ..., l_r` contributes, in the next row, occupied cells at successive
distances `(1, l_1 + 1, l_2 + 1, ..., l_(r-1) + 1, l_r)`, and two clusters
separated by `g >= 2` zeros give nearest new markers at distance `g - 1`
(checked on the example `11101011` with run lengths `(3, 1, 2)`: new cells
at `-1, 0, 4, 6, 8`, gaps `(1, 4, 2, 2)`). A new distance of 1 joins cells
into a run, 2 joins runs into a cluster, 3 or more separates clusters, so
Rule 30 is the regrouping of an ordered gap word, and the driven half-line
is the same with cell 0 clamped to the drive and nonpositive cells dropped.
The finite-origin question for the loop from here is whether a finite
starting gap word under periodic clamping can keep generating new visible
regimes forever, which is the period-two exclusion for finite seeds in
these coordinates. Rule 22 (`f_30 = f_22 XOR (1 XOR a) b c`, differing on
the single neighbourhood `011`) is a control rule for it: its lone-seed
centre column is `1, 1, 0, 0, 0, ...`, constant from time 2, so any
argument must use the `011` flips.
