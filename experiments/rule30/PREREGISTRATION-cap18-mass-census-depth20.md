# Pre-registration: survivor mass of index 15 at layers 19 and 20

Date: 2026-09-19, written before the deeper census exists and before any box
past a < 2^13, b < 2^19 has run. Program: `cap18_mass_census.py`, to be
generalised from one a range and two b ranges to a nested grid of both; no
change to `cap18_lifetime_census.sweep`. Artifact:
`cap18-mass-census-20.json`, beside the committed `cap18-mass-census.json`.

Layers 19 and 20 are the first two layers past 16 whose survivor mass the
proved lemma does **not** determine. Layers 17 and 18 carry z-pair entries, so
the mass halves exactly there and the prediction mu_17 = 2513/2^28,
mu_18 = 2513/2^29 was confirmed out of sample. Layers 19, 20, 21 and 22 carry
guard-line entries, where the lemma gives no lower bound at all.

## 1. Known before writing

- `RESULTS-guarded-two-block-lift.md` section 9: the survivor-mass lemma
  (proved), mu_n for n = 1..16 from the lift and the census agreeing as exact
  rationals, and mu_17, mu_18 confirmed by `cap18-mass-census.json`.
  mu_18 = 2513/2^29.
- First-star schedule (`cap18-first-star-schedule.txt`): P_19 = 2^14,
  P_20 = 2^15, P_21 = 2^16; entry types guard-line at 19, 20, 21, 22.
- The longest body2 orbit carrying survivors has length 2^13, 2^14, 2^15, 2^16
  at depths 13, 14, 15, 16, and b < 2^18 already saturated depths 17 and 18.
- Every kept fraction computed so far at a guard-line layer: 0.5000 (layer 5),
  0.5236 (13), 0.4955 (14), 0.4947 (15). Including point layers the range over
  layers 5-16 is 0.4810 to 0.5862.
- The two a < 2^13 boxes cover half the depth-19 phase classes each, since
  P_19 = 2^14. Their ratios of successive tails are
  k_19 = 4932/10052 = 0.4907 (b < 2^18) and 9838/20104 = 0.4894 (b < 2^19);
  k_20 = 2447/4932 = 0.4962 and 4852/9838 = 0.4932. These are half-samples of
  the phase space, not the mass.
- Record lifetime 34 at (742, 109338) in a 2^32 box, against 27 in the 2^27
  box `cap18-lifetime-census.json` measured.

## 2. Boxes

Index 15, a nested grid: a < 2^13, 2^14, 2^15 against b < 2^19, 2^20, 2^21.
One sweep per a to b < 2^21 gives every b range, since each sweep member below
the sweep count is exact; separate accumulators per a range give every a range.
Nine boxes, 2^36 pairs in the largest, about 30 minutes on six workers. The
step cap stays 96; the record in the largest box must stay under it.

A box measures mu_n exactly when 2^i covers P_n and every survivor-carrying
orbit at depth n divides its b range. So a < 2^14 and a < 2^15 both cover
depth 19, only a < 2^15 covers depth 20, and no box here covers depth 21.

## 3. Validation, required before any outcome is read

1. No member reaches the step cap.
2. Every one of the nine boxes gives the committed mu_n for all n = 1..18.
   Every box covers P_18 = 2^13 and every orbit through depth 18, so a failure
   here is a pipeline error, not an outcome.
3. Saturation at depth n: all boxes that cover P_n agree at n. A disagreement
   between the a < 2^14 and a < 2^15 boxes at 19, or between b ranges, makes
   that depth (I) inconclusive and no verdict is read from it.

## 4. Predictions

The kept fraction at a layer is k_n = mu_n / mu_(n-1).

**P1.** k_19 lies in [0.44, 0.54].
**P2.** k_20 lies in [0.44, 0.54].

The band is the four computed guard-line kept fractions (0.4947 to 0.5236) and
the two half-sample estimates (0.4894 to 0.4907) with room on both sides; it
excludes the 0.5862 that layer 7, a point layer, reached, so it can fire on a
plausible negative.

- (Y) Confirmed at n: the covering boxes agree and k_n is inside the band.
- (K) Kill at n: the covering boxes agree and k_n is outside the band. Below,
  the kept fraction is falling away from one half and uniform mortality gains
  its first quantitative support past depth 16. Above, the deviation from one
  half is growing, and the claim that the mass stays near 2^-n is wrong in the
  direction of survival.
- (I) Inconclusive at n: the covering boxes disagree.

**Extreme case.** k_19 = 0 or k_20 = 0 is uniform mortality for index 15 at
that layer, closing route p1-cap18 for this seam. Nothing in the data makes it
expected; it is stated so the kill is complete.

**P3, the half-sample's predictive value.** The exact k_19 agrees with the
a < 2^13 half-sample estimates (0.4894, 0.4907) to within 0.01. A failure means
the exploratory fractions that `cap18-mass-census.json` reports for depths
19-27, which the results document quotes as 1.18 to 1.75 times 2^-n, are not a
guide to the mass and must be labelled as such.

**P4, the record.** The largest box's record lifetime is at least 35, against
34 in the 2^32 box. A record still 34 after 16 times the pairs would be the
first stall in a sequence that has risen at every doubling since 2^13, and
would weaken the evidence for unbounded lifetimes.

## 5. Exploratory, reported whatever the verdict

Fractions past depth 20 in every box, marked not-the-mass where P_n exceeds the
a range. The dyadic maxima table over the grid, for the record growth law. The
record's least pair in each box. Nothing here is a claim.

## 6. What this cannot test

The census has no column classes, so it says nothing about the fraction of the
mass on z or rotation cycles, which is the quantity the survivor-mass lemma
bounds below at one half. A kept fraction near one half is consistent with that
fraction being anything positive. Deciding uniform mortality needs the lift's
classes, not the census.
