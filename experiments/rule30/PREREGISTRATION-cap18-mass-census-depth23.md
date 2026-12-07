# Pre-registration: survivor mass of index 15 at layers 22 and 23

Date: 2026-09-20, written before any box past a < 2^16, b < 2^22 has run and
before layers 22 and 23 have been computed by anything. Program:
`cap18_mass_census_grid.py`, **unmodified**. Artifact:
`cap18-mass-census-23.json`, beside the committed `cap18-mass-census-20.json`
and `cap18-mass-census-21.json`.

    uv run --offline --no-project --with numpy python cap18_mass_census_grid.py \
      --a-exps 16,17 --b-exps 23,24 --band-depths 19,20,21,22,23 --workers 6 \
      --output cap18-mass-census-23.json

Amended 2026-09-20 at 08:22 PDT, four minutes after launch and before the run
produced any output: `cap18-mass-census-23.log` was 0 bytes and
`cap18-mass-census-23.json` did not exist. Three numbers were wrong and none
was a prediction. The saturation law's instances span four a ranges, not three.
P5's band is rounded outward by less than 0.01, not 0.001, and its two nearest
values sit within 0.007 of the edges, not 0.005. The predictions, bands and
floors are unchanged.

Cost, measured rather than extrapolated. A contended probe of 36 random rows
at count 2^24 through a six-worker pool ran at 2.52 rows/s with a peak worker
RSS of 1356 MB, so 2^17 rows is about 14.4 hours and about 8.1 GB across six
workers. Extrapolating the 2^38 run's 6564 s by pair count alone predicts 14.6
hours, and an earlier probe over eight hand-picked rows predicted 26, because
rows at structured a (2^14, 2^17 - 1, 5 * 2^14) carry longer lifetimes than a
random row and take nearly twice as long. The random-row figure is the one this
registration stands on.

`--band-depths` is load-bearing and its default is `19,20`. The chain
19 -> 20 -> 21 -> 22 -> 23 is serial: each layer's kept fraction divides by the
previous layer's mass, and a layer enters `measured` only if it is itself a
band depth. All five have to be named.

The program is not edited, so six of the eight predictions below are read by
hand from the artifact's numbers rather than from its verdict fields; section 5
says which field each one comes from. `build_research_atlas.py:54` verifies the
live sha256 of every file named in a cited artifact's `source_sha256`, and both
committed census artifacts name `cap18_mass_census_grid.py`; editing the program
to move `RECORD_FLOOR`, `BAND` or the hardcoded `preregistration` string would
raise `Stale proof artifact dependency` on the records already citing them.

## 1. Known before writing

Every number here was recomputed from the artifacts for this registration, not
copied from the depth-21 registration or from the results document.

Exact masses, from `cap18-survivor-mass.json` (n <= 16), the halving lemma
(17, 18) and the two committed grid censuses (19, 20, 21):

| n | type | P_n | k_n | 2^n mu_n |
|---|---|---|---|---|
| 13 | guard_line | 2^9 | 0.5236 | 1.3008 |
| 14 | guard_line | 2^10 | 0.4955 | 1.2891 |
| 15 | guard_line | 2^11 | 0.4947 | 1.2754 |
| 16 | point | 2^11 | 0.4810 | 1.2271 |
| 17 | z_pair | 2^12 | 0.5000 | 1.2271 |
| 18 | z_pair | 2^13 | 0.5000 | 1.2271 |
| 19 | guard_line | 2^14 | 0.5042 | 1.2374 |
| 20 | guard_line | 2^15 | 0.4991 | 1.2353 |
| 21 | guard_line | 2^16 | 0.5054 | 1.2486 |

mu_19 = 10137/2^32, mu_20 = 20239/2^34, mu_21 = 20457/2^35. Layer 20 carries a
pre-registered verdict since the depth-21 run and is no longer post hoc.

Kept fractions grouped by layer type over every layer computed so far:

- z-pair and fibre, n = 2, 3, 8, 12, 17, 18: exactly 0.5000 at all six, as the
  survivor-mass lemma forces.
- guard line, n = 4, 5, 13, 14, 15, 19, 20, 21: 0.4375 to 0.5236. Layer 4 at
  0.4375 is the only one outside [0.44, 0.54], and the six past depth 12 span
  only [0.4947, 0.5236].
- point, n = 6, 7, 9, 10, 11, 16: 0.4810 to 0.5862. Two of the six, layer 7 at
  0.5862 and layer 10 at 0.5672, are **above** 0.54. The only point layer past
  depth 12 is layer 16 at 0.4810.

This type split matters and was not stated in the earlier registrations: layer
22 is a guard line and layer 23 is a point layer, so the band that has judged
every open layer so far has a base rate of 6/6 at the depth of the one and 4/6
at the depth of the other.

First-star schedule (`cap18-survivor-mass.json`): P_22 = 2^17 guard line,
P_23 = 2^17 point with ratio 1, P_24 = 2^18 z-pair, P_25 = 2^19 guard line.
Depth 23 is the first point layer past 16 and sits at the same period as 22, so
one a range reaches both.

**b saturation is a measured law, not an assumption.** Comparing each b range
against the largest in the same a range, over both committed grid censuses:
b < 2^19 agrees through depth 19 and first disagrees at 20; b < 2^20 agrees
through 20 and first disagrees at 21; b < 2^21 agrees through 21 and first
disagrees at 22. Eight instances across three thresholds (2^19, 2^20, 2^21)
and four a ranges (a < 2^13, 2^14, 2^15, 2^16), with no exception. So b < 2^e measures depth n exactly for n <= e and
undersamples at n = e + 1, and b < 2^23 is the smallest range that can saturate
depth 23.

Record lifetimes, recomputed over the dyadic maxima of every box measured
(2^0 to 2^27 in the lifetime census, 2^32 to 2^38 in the two grid censuses;
2^28 to 2^31 unmeasured): 33 single doublings, of which 18 add nothing. The
longest plateau is three consecutive zero-gain doublings, that is one record
held across four box sizes, at max_ell 19 from 2^15 through 2^18 and at 34 from
2^32 through 2^35. Average slope 0.91 steps per doubling from 2^27 to 2^38 and
0.92 from 2^0. Over the six single doublings from 2^32 to 2^38 the record rose
3, a rate of 0.5 per doubling. Current record: further lifetime 37 at the least
pair (21781, 2338078) in a < 2^16, b < 2^22.

s_n, the share of the depth-n mass on z and rotation columns and the only
quantity in the lemma's floor mu_(n+1) >= s_n mu_n / 2, is unavailable past
depth 15 and this run does not change that; see section 6.

## 2. Boxes

Index 15, a nested grid a < 2^16, 2^17 against b < 2^23, 2^24. Four boxes,
2^41 pairs in the largest. The step cap stays 96, against a current record of
37.

A box measures mu_n exactly when 2^i covers P_n and every survivor-carrying
orbit at depth n divides its b range. `covering()` tests the a range against
the period only; b saturation is tested by agreement between b ranges and by
nothing else. Resolved for this grid:

| depth | type | covering a ranges | boxes compared |
|---|---|---|---|
| 19 | guard_line | a < 2^16, a < 2^17 | 4 |
| 20 | guard_line | a < 2^16, a < 2^17 | 4 |
| 21 | guard_line | a < 2^16, a < 2^17 | 4 |
| 22 | guard_line | a < 2^17 only | 2 |
| 23 | point | a < 2^17 only | 2 |

b < 2^22 is deliberately **not** among the b ranges. By the saturation law it
undersamples depth 23, and `values` at a depth is taken over every b range
paired with every covering a range, so including it would force depth 23 to (I)
by construction and cost 14 hours for a layer that could never resolve.

The consequence, registered here rather than discovered later: at depths 22 and
23 only one a range covers the period, and both b ranges exceed the depth-22
threshold. **Depth 22 therefore has no live cross-check of any kind** — its two
boxes are guaranteed to agree in advance, and the agreement tests neither the a
range nor b saturation. Its content is the value and the band, nothing more.
Depth 23 is the only layer in this run where anything is live, b < 2^23 being
the smallest range that can saturate it. At depths 19, 20 and 21 the agreement
of the four boxes is a genuine out-of-sample test of the **a** range, since
a < 2^17 has never been run, and of nothing else.

## 3. Validation, required before any outcome is read

1. No member reaches the step cap (`censored == 0`).
2. All four boxes give the committed mu_n for every n = 1..18. Every box covers
   P_18 = 2^13 and every orbit through depth 18, so a failure here is a pipeline
   error and not an outcome.
3. Saturation and coverage at each band depth: all boxes covering P_n agree at
   n. A disagreement makes that depth (I) and no verdict is read from it.
4. The chain is serial and its failure mode is registered here. Depth n's kept
   fraction divides by `measured[n-1]`, which this same run sets for
   n = 20..23. An (I) at any depth therefore costs every deeper layer, which
   report (I) with the reason "depth n-1 has no exact mass to divide by". An (I)
   at 19 or 20 costs the whole run.

## 4. Predictions

k_n = mu_n / mu_(n-1).

**P1, layer 19 reproduces under a new a and b range.** mu_19 = 10137/2^32 in
all four boxes. a < 2^17, b < 2^23 and b < 2^24 are all new.

**P2, layer 20 reproduces.** mu_20 = 20239/2^34 in all four boxes.

**P3, layer 21 reproduces.** mu_21 = 20457/2^35 in all four boxes. This is the
first out-of-sample test of layer 21, which was measured only at a < 2^16
against b < 2^21 and 2^22. A disagreement at P1, P2 or P3 means the committed
mass depended on its box, and the three catalog records applied at 6eb3b50
(`r30-cap18-index15-mass-census-layers-19-20`,
`r30-cap18-index15-mass-census-layer-21`) state a wrong mass and must be
amended.

**P4, primary band at layer 22.** k_22 lies in [0.44, 0.54]. This is the band
layers 19, 20 and 21 were judged by, kept unchanged so that every open
guard-line layer is judged by one criterion chosen before any of them was
computed. All six guard-line layers past depth 12 fall in [0.4947, 0.5236], so
the base rate for this band at a guard line is 6/6 measured, 7/8 including
layer 4. The program computes this verdict from its own `BAND`.

**P5, tight band at layer 22.** k_22 lies in [0.49, 0.53], the span of the six
guard-line kept fractions past depth 12 rounded outward by less than 0.01 at
each end. Materially riskier than P4: layer 15 at 0.4947 and layer 13 at 0.5236
sit within 0.007 of its edges, by 0.0047 and 0.0064. P5 failing while P4 holds is the informative
middle case and says the guard-line kept fraction is not as tightly pinned to
one half as layers 13 to 21 suggested.

**P6, point-layer band at layer 23.** k_23 lies in [0.48, 0.59], the measured
point-layer range [0.4810, 0.5862] rounded outward. This is the prediction the
layer's own type licenses, and it is registered as primary for layer 23 in
place of P4's band.

**P7, the program's band at layer 23, registered as expected to fail.** The
artifact will print a `verdict` of Y or K at depth 23 against `BAND`, that is
against [0.44, 0.54]. Two of the six measured point layers sit above 0.54, so a
K at depth 23 is a 2/6 base-rate event at a point layer and is **not** a kill of
the route, of P6, or of anything else. It is recorded here in advance precisely
so that the artifact's own verdict field at depth 23 cannot be read as one. If
k_23 lands in [0.44, 0.54] as well, P6 and P7 both hold and layer 23 behaves
like a guard line despite its type.

**P8, the saturation law extends.** b < 2^23 and b < 2^24 agree at every depth
through 23 and first disagree at 24, in both a ranges. This is the law from
section 1 tested one threshold further out. Its failure at or below depth 23
makes that depth (I) and costs P6 and P7 with it; a disagreement first
appearing past 24 would mean the threshold is not 2^n and that every earlier
box was wider than it needed to be.

**P9, the record.** The largest box's record lifetime is at least 38, against
37 at 2^38. Three doublings at the 0.5 per doubling measured from 2^32 to 2^38
predicts 38 or 39; the lifetime average of 0.92 predicts 40, which is not what
the last six doublings are doing and is not registered. A record still 37 would
be a four-doubling plateau, longer than any of the 33 measured single doublings
has produced, and would be the first real evidence against unbounded lifetimes
rather than a routine stall. A record of 38 or more raises the common-depth
certificate floor for index 15 from 38 to at least 39.

- (Y) Confirmed at n: the covering boxes agree and the value is as predicted.
- (K) Kill at n: the covering boxes agree and the value is not.
- (I) Inconclusive at n: the covering boxes disagree.

**Extreme case.** k_22 = 0 or k_23 = 0 is uniform mortality for index 15 at
that layer, closing route p1-cap18 for this seam. Nothing in the data makes it
expected; it is stated so the kill is complete. The route was re-scoped at
revision 7 to target individual mortality through a uniform bound on D, and a
kept fraction materially below one half, or an s_n falling toward 0, is the
stated condition for reversing that by the `target` field alone.

## 5. Which field each prediction is read from, and three traps in the artifact

Only P4 and the depth-23 half of P7 are the program's own verdicts. Everything
else is read by hand.

- P1, P2, P3: the `mu` field of `P1_P2_kept_fraction_band["19"]`, `["20"]` and
  `["21"]`. Never the `verdict`, which tests `BAND` and not the value: a kept
  fraction inside the band sitting on a wrong mu prints Y while P1, P2 or P3 is
  killed.
- P4: `P1_P2_kept_fraction_band["22"].verdict`.
- P5: `P1_P2_kept_fraction_band["22"].kept_fraction_exact`.
- P6: `P1_P2_kept_fraction_band["23"].kept_fraction_exact`.
- P7: `P1_P2_kept_fraction_band["23"].verdict`.
- P8: `exploratory_fraction`, comparing the two b ranges within each a range.
- P9: `P4_record.max_ell`.

Three fields of the artifact will be wrong or misleading for this run, all
because the program is deliberately not edited:

1. `preregistration` is the hardcoded string
   `PREREGISTRATION-cap18-mass-census-depth20.md`. **This run is governed by
   this file**, not that one.
2. `P4_record.floor` and `P4_record.verdict` carry `RECORD_FLOOR = 35` and will
   report a trivial pass. P9's floor is 38 and is checked by hand.
3. `P4_record` is named for the depth-20 registration's fourth prediction and is
   this registration's P9.

Also refiring: `P3_half_sample_predicts_k19` recomputes a kill already settled
by the depth-20 census. It is not a fresh prediction and no verdict is read
from it. And `scope` says "beyond depth 20 no box here covers P_n", which was
true of the depth-20 grid and is false here.

## 6. What this cannot test

Layer 24 is not measured and cannot be: `covering()` needs a < 2^18 for
P_24 = 2^18, and the program refuses a z-pair layer as a band depth outright.
It follows instead from the survivor-mass lemma, whose statement is
"mu_(n+1) = mu_n/2 at every z-pair and fibre layer" and whose mechanism has
been confirmed out of sample at layers 17 and 18. So a Y at layer 23 delivers
mu_24 = mu_23/2 and k_24 = 1/2 by the lemma, at the cost of one inherited
dependency: that depth 24 is a z-pair layer is read from the first-star
schedule record, not recomputed here.

Layer 25 is the next open layer and this program does not reach it. It is a
guard line at P_25 = 2^19, so it needs a < 2^19 and, by the saturation law,
b < 2^25: 2^44 pairs, eight times this run, about 4.8 days at the measured rate
and about 16 GB across six workers, since per-worker RSS doubles with the
count. This run is therefore the last layer of index 15 the grid census reaches
at practical cost, and the frontier after it belongs to an instrument that does
not exist yet.

The census carries no column classes, so it says nothing about s_n, which is
the whole content of the lemma's lower bound. A kept fraction near one half at
22 or 23 is consistent with s_n being anything positive, and with s_n = 0 at
any layer past 15, which is where every available instrument stops: classifying
the depth-n columns needs the cycles saved in layer n+1, whose `old` set they
are, so s_16 needs layer 17, the continuation that hit the transport-cache cap.
Layer 16 itself completed with 673 survivors, so the bound is 15 and not 16.
Neither uniform nor individual mortality is decided by any outcome above.

Nothing here is independently reproduced. It is one program's arithmetic agreed
across boxes, and at depths 22 and 23 across two boxes that section 2 registers
as guaranteed to agree at 22. The record pair will not be replayed by this run.

## 7. Exploratory, reported whatever the verdict

Fractions past depth 23 in every box, marked not-the-mass where P_n exceeds the
a range. The dyadic maxima table over the four boxes and the least record pair
in each, which adds the total exponents 39, 40 and 41 to the record series and
gives 40 twice, from a < 2^16 with b < 2^24 and from a < 2^17 with b < 2^23, as
a consistency check on the series itself. Nothing in this section is a claim.
