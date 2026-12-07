# Pre-registration: the self-sufficient share `s_n` past depth 15, with index 5 as a known-answer control

Date: 2026-09-21. Written and committed before the analysis script exists.

## 0. Why this quantity

`RESULTS-guarded-two-block-lift.md` section 9 proves the survivor-mass floor

```text
mu_(n+1) >= s_n * mu_n / 2,
```

where `s_n` is the share of the depth-`n` survivor mass carried by columns whose
cycle monodromy is the central translation `z` or a four-cycle ("rotation"), the
two classes that keep exactly half their mass at every layer type. Route
`p1-cap18` states the consequence: index 15 is uniformly mortal only if `s_n = 0`
at some layer, and any positive uniform lower bound on `s_n` gives unbounded
lifetimes and closes the common-depth form of the route negatively.

`s_n` is measured only for `n = 4..15`. Classifying the depth-`n` cycles needs
the first-return permutation of `G_n`, which is the *layer `n+1`* route table, and
the route says layer 17 "hit the transport-cache cap", so `s_16` was unavailable.
The route's own `next_action` records this as the blocking gap: "the instrument
that would [decide the route] is `s_n` past depth 15, which the census cannot
measure."

## 1. What has already run, before this document

- `two_block_guarded_lift.cpp`, unmodified, rebuilt here, completed **depth 17**
  from the exhaustive depth-12 base with `--max-states 40000000`: 6,158,336 route
  records, 21.0 s, 918 MB peak RSS, `stop_reason depth_cap`, `G_17` = 946
  survivors. Layers 13, 14, 15 reproduce the committed
  `capacity18-guarded-15.*` cover and entry sidecars **byte-identically**, and
  layer 16 reproduces the committed 673. So the earlier "cache cap" was a cap
  setting, not a wall: depth 17 costs 2.11x depth 16, not the ~3x the document
  estimated.
- `cap18_entry_supply.py`, unmodified, on that run: every validation passes,
  `lift_lemma_violations` 0, `no_death_on_z_or_rotation_cycles` true, layer 17
  (a z-pair layer) has zero deaths as the schedule requires.
- A depth-19 run is in flight at the time of writing.

**Nothing past depth 15 has had a mass or a monodromy-class share computed.**
No value of `s_16`, `s_17`, `s_18`, and no per-class mass fraction at any depth
above 15, has been looked at before this registration. The predictions below are
made blind to all of them.

## 2. Objects

`s_n(F)` for family `F` in {index 15, index 5}, computed by a companion to
`cap18_survivor_mass.py` that imports that script's `load`, `column_masses` and
`layer_record` unchanged, so the mass arithmetic, the survivor-mass-lemma
assertions and the class labels are the cited program's, not a reimplementation.
The companion exists to (a) accept a manifest whose first-star period exceeds the
`a < 2^11` census box, and (b) apply the census cross-check only on the layers
where that box provably covers. The cited script and its artifact are not edited,
so no recorded `source_sha256` moves.

Index 5, `21213(13)^a031(31)^b303`, is the control: it has a complete uniform
mortality certificate, closed at depth 24 with zero survivors and first failed
further guard 23. By the survivor-mass lemma, `mu_n = 0` for `n >= 23` forces
`s_n = 0` at some `n <= 22`. So the control's *answer* is known; what is not known
is its *profile*.

## 3. Predictions, in order of how much they risk

**P1 (index 15, the new measurement).** `s_16`, `s_17` and `s_18` are each
`>= 0.10`. Registered band from the measured range `s_4..s_15 = [0.207, 0.500]`
excluding `s_7 = 0.1765`, which is the observed minimum; 0.10 is a little over
half of it.
*Kill:* any of the three below 0.05, or exactly 0. A zero puts a common-depth
certificate for index 15 back in play and reverses route `p1-cap18`'s target
field, exactly as that field says.

**P2 (index 15, kept fraction).** The kept fraction at each newly computed
guard-line or point layer lies in `[0.44, 0.56]`, the band the route's own census
pre-registrations used. Layers 17 and 24 are z-pair layers and 18 is a z-pair
layer too, so they are forced to 1/2 and are a check on the code, not a test.
*Kill:* a kept fraction outside `[0.40, 0.60]` at a guard-line or point layer.

**P3 (the control's profile — the sharpest claim here).** Index 5's `s_n` decays
*gradually*: there are at least two consecutive layers `n` with
`0 < s_n < 0.10` before the first layer where `s_n = 0`.
*Kill:* `s_n` is at or above 0.10 at every layer and then drops to 0 in a single
step. **If the kill fires, index 15's flat `s_n` is worth nothing as evidence for
unbounded lifetimes**, because the control shows a uniformly mortal family of the
same shape keeps `s_n` high right up to the layer that kills it. That is a
negative result about the route's own instrument and gets recorded as one.

**P4 (the control reproduces its certificate).** The guarded lift on index 5 from
its exhaustive depth-12 base reaches a layer with zero survivors at depth
`<= 24`, and every `cap18_entry_supply.py` validation passes on it.
*Kill:* it does not. Then the lift machinery is not faithful on a family whose
answer is known, and no index-15 number from it is usable. This kill stops the
whole line.

## 4. Analysis, fixed now

- `s_n` is `self_sufficient_mass_fraction` in `cap18_survivor_mass.py`'s
  `layer_record`, which is the depth-`n` mass share on `class in ("center",
  "rotation")`, read off the layer record of depth `n+1`. No other definition is
  admitted after the fact.
- The kept fraction is that record's `kept_fraction`.
- Index 5 layers are reported for every depth the lift completes; no layer is
  dropped for being inconvenient, and an incomplete run is reported as incomplete
  rather than truncated silently.
- Layers 13-15 of any index-15 run must stay byte-identical to the committed
  `capacity18-guarded-15` sidecars, and layer 16 must reproduce 673 survivors, or
  the run is discarded.
- Every reported number carries the manifest sha256 it came from.

## 5. What this cannot do

None of P1-P4 is a mortality proof or a refutation of one. A positive `s_n` at
finitely many layers is a finite observation; the route needs a uniform lower
bound, which is a structural statement this measurement does not supply. P3 is
the only prediction here that can change what the existing evidence is worth, and
it changes it downward if it fires.
