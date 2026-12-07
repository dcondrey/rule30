# Pre-registration: survivor mass of index 15 at layers 17 and 18

Date: 2026-09-19, written before the script exists and before any census past
a < 2^11, b < 2^16 has run. Script (to be written): `cap18_mass_census.py`.
Artifact: `cap18-mass-census.json`. It imports `sweep` from
`cap18_lifetime_census.py` unmodified and keeps one lifetime histogram per box
instead of the census's full lifetime array.

## 1. Known before writing

- `RESULTS-guarded-two-block-lift.md` section 9: the survivor-mass lemma (proved),
  and mu_n from the lift, equal to the committed census at every n = 4..16, with
  mu_16 = 2513/2^27.
- First-star schedule: layers 17 and 18 have z-pair entries, layer 19 guard-line
  entries; P_16 = 2^11, P_17 = 2^12, P_18 = 2^13, P_19 = 2^14.
- The longest body2 orbit carrying survivors has length 2^13, 2^14, 2^15, 2^16 at
  depths 13, 14, 15, 16 (`cap18-survivor-mass.json`). Nothing past depth 16 has
  been computed by either program.

## 2. Boxes

Index 15, a < 2^13, with two nested b ranges: box A is b < 2^18 and box B is
b < 2^19. One sweep per a over b < 2^19 gives both, since every sweep member
below the sweep count is exact. The step cap stays 96. A box measures mu_n
exactly when it covers P_n and every survivor-carrying orbit at depth n has
length dividing its b range. Both boxes cover P_n for n <= 18.

## 3. Validation, required before any outcome is read

1. No member reaches the step cap.
2. In both boxes the fraction surviving n guards equals the committed mu_n for
   every n = 1..16. Both boxes cover P_n and every orbit through depth 16, so a
   failure here is a pipeline error, not an outcome.

## 4. Predictions, from the proved lemma

mu_17 = 2513/2^28 and mu_18 = 2513/2^29: the mass halves exactly at each z-pair
layer. In box A (2^31 pairs) that is 20104 pairs surviving 17 guards and 10052
surviving 18; in box B (2^32 pairs) 40208 and 20104.

- Saturated at depth n: boxes A and B give the same fraction at n.
- (K) Kill: at n = 17 or 18 the boxes agree and their common fraction differs
  from the prediction. The lemma, or its application at that layer, is then
  wrong.
- (I) Inconclusive at n: the boxes disagree, so some survivor-carrying orbit at
  depth n is longer than 2^18. No verdict for that n.
- (Y) Confirmed at n: the boxes agree and equal the prediction.

Two unsaturated boxes could agree by coincidence. That is possible but not
expected, and the verdict (Y) or (K) would then rest on it. Expected: (Y) at 17,
and (Y) or (I) at 18. At 18 the depth-16 orbit lengths allow up to 2^20 if a
rotation lifts again.

## 5. Exploratory, reported whatever the verdict

The fractions for n >= 19 in both boxes. They are not exact, since P_19 = 2^14
exceeds the a range, and they are not predicted. The record lifetime and its
least pair in each box.
