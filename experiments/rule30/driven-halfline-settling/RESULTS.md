# Settling of the right driven half-line on the centre's zero set: a per-word exclusion at general period, a phase lemma, and the failure of the density-and-latch mechanism

Date 2026-09-30. Pre-registration `SCOPE.md`, written before any number below was read, with a
dated deviations section appended after the runs. Harness `halfline.py`; controls `controls.py`;
computations `census_settling.py` (C1), `census_forgetting.py` (C2), `census_settling_seeded.py`
(C2b), `density_and_latch.py` (C3, C4), `shield_certificate.py` (C5),
`recheck_witnesses.py`; tables `tables.py`; independent checker `verify.py` with receipt
`verification.json`. Records `census-*.json`, `density-latch.json`, `shield-certificate-j*.json`,
`recheck-witnesses.json`, logs alongside. Nothing here changes the status of P1, P2 or P3.

**`[U]` Per-word exclusion at general period. Let `c` be eventually periodic with period
`p >= 2`. If for every finite `R` the trace `rho_R(c)` restricted to `Z(c)` is eventually
periodic, then no nonzero finite Rule 30 row has `c` as its eventual centre column.** This is a
corollary of three catalogued proved records (`c4526cb8dfb7eb13`,
`r30-gap-pin-biconditional-eventually-periodic`, and Jen/Kopra's two-adjacent-columns theorem as
used there); it generalises the period-two form `r30-rsm-eventually-periodic-traces-safe` to
arbitrary period and states the obligation per word.

**`[U]` Phase lemma. Whether every finite `R` gives a settling trace depends only on the
necklace of the drive, not on its phase, and an empty-seed non-settling run at one phase
exhibits a finite non-settling seed at every other phase.** So a necklace survives the
obligation only if all `p` of its phases settle from the empty seed.

**`[U]` Shift lemma and a cone certificate. If `x_1(T)` has one value over every infinite right
row at some depth `T` under a periodic drive, it has that value at `T + kp` for every `k`, so a
single exact cone at one depth is an all-time certificate. At the necklace `01111111` the cone
certifies `x_1 = 0` at every zero phase from depth 12, and with the per-word exclusion no nonzero
finite row has it as its eventual centre column, the first of the 168 residual words `1^a 0^b`
closed. The capture constant nine of the reset-mask families is sharp. At `0111` the onset grows
with the width, 404, 460 and 520 at widths 13, 14 and 15 exhaustively, with solver-found seeds
disagreeing at every depth tried to 408, so no such certificate exists below depth 524.** Section
14, dated 2026-10-01.

**`[C]` Census. From the empty seed at `T = 2^16`, Rule 30's trace settles on `Z(c)` for 79 of
the 470 (word, phase) pairs of period `2..8`; by the phase lemma the surviving necklaces are
`001`, the three period-four necklaces `0001`, `0011`, `0111`, and 8 of the 30 period-eight
necklaces. Requiring every seed of width at most 12 to settle in its own right removes `001`
alone and leaves the eleven others, the three period-four necklaces with no failing seed at all
and the eight period-eight necklaces with 19 failing seeds between them, every one of which
settles once the horizon is raised from `8192` to `2^16`. For each of `0001`, `0011` and `0111`
every one of the `2^16` seeds of width at most 16 settles, with periods on `Z(c)` in `{1,3}`,
`{1,2}` and `{1}`. Period two survives nothing: 3,936 of the 4,096 seeds of width at most 12
show no period at most `q_eff` under the alternating drive at either horizon, and 160 settle
with period 2 or 7.**

**`[C]` The mechanism proposed for the seed-free-to-uniform step is wrong in both of its steps,
and wrong comparatively. The latch is an exact 8-entry local fact shared by Rules 30 and 210
and absent for Rule 90, so blocking is not an OR property; column-1 density under a drive of
period at least two has the same range `0.125` to `0.875` for all three rules, so density
separates nothing; and Rule 210 forgets and settles strictly more than Rule 30, not less.** The
sparse Rule 210 half-line cited as the locating control arises from an eventually constant
drive, which the obligation excludes by hypothesis.

**`[C]` A robust shield certificate proves uniform settling for the control and not for Rule 30.
With the cell beyond a window of `j` cells chosen adversarially at every step, the reachable set
of windows is eventually periodic with cycle exactly `p`; for Rule 210 at `0011` and `0111` it
collapses to two or three windows and forces column 1 at every `j` in `{10, 14, 16, 18}`, which
proves settling for every infinite right row, while for Rule 30 at the same words it stabilises
at 2.4 to 10 percent of `2^j` and never forces column 1 through `j = 20`.** Rule 90's reachable
set never contracts at all.

## 0. Objects

Rule 30 is `x' = p XOR (q OR r)`, that is `x_i(t+1) = x_(i-1)(t) XOR (x_i(t) OR x_(i+1)(t))`.
For a finite row write `c_t = s(t,0)`, `r_t = s(t,1)` and `Z(c) = {t : c_t = 0}`. The right
driven half-line `RHP(R, c)` is the dynamics on `x >= 1` with the boundary column `x_0(t) = c_t`
imposed and initial data `R` on `x >= 1`; the half-line needs only `x_0` as its left neighbour,
so `RHP(R, c)` is a deterministic function of `(R, c)` with no free boundary. Its column-1 trace
is `rho_R(c)`. *Settling* means `rho_R(c)` restricted to `Z(c)`, read in increasing time order,
is eventually periodic. *Forgetting* means `rho_R(c)` and `rho_empty(c)` agree from some time on.

The controls are Rule 30's three quiescent, speed-one, left-permutive siblings as fixed by
`r30-control-rule-family`: Rule 210 (`p XOR (NOT q AND r)`), Rule 90 (`p XOR r`) and Rule 150.
Rules 210 and 90 are run here; Rule 150 is not, since its singleton centre is constant `1` and
the zero set of a period-`p` drive is the object under test, not the singleton.

Every negative verdict below has the form *no period at most `q_eff` with preperiod at most
`0.2 T`*, where `q_eff = min(Qmax, floor(0.8 n / 10))` for a tested sequence of length `n`: the
acceptance rule requires the tail to span ten full repetitions, which stops the search well
below `Qmax`. `q_eff` is tabulated per row. No verdict here is a claim of aperiodicity, and
`12196b62c8d5d083` withdrew exactly that inference for this family of computations.

## 1. What is already catalogued, and the direction the chain does not give

Verified in `data/research-metadata/rule30_research_db.jsonl` before this arm was run.

* `c4526cb8dfb7eb13` (proved): for finite-support `y` and eventually periodic `c` satisfying the
  nondegeneracy hypothesis (`y` nonzero below `-1`, or some `c_t = 1`), the driven left
  half-plane's column `-1` is not eventually periodic. Its scope records that it holds equally
  for Rule 90, so it is a limitation theorem and not a P1 route by itself.
* `r30-gap-pin-biconditional-eventually-periodic` (proved): for an eventually periodic centre,
  `l_t = c_(t+1) XOR (c_t OR r_t)` gives column `-1` eventually periodic if and only if `r`
  restricted to `Z(c)` is, at general period.
* `73a5bb062873a7de` and `23894e5200c348d9` (both proved): the zero-set settling statement at
  the actual singleton centre is logically *equivalent* to P1, not a reduction of it. The second
  record's own note: under that statement's hypothesis its conclusion is false, so the zero-set
  obligation can only be contradicted, not discharged, by any property of the centre or the
  right half-plane alone. `r30-gap-proposition-a-lone-seed-zero-set` says the same from inside.
* `974154e19d50eaf0` (conjectured): the general settling assertion for the zero-initialised
  half-line under a periodic drive. Its scope already records that the 2026-09-07 arm
  `experiments/rule30/lock-driven-halfline/` measured 58 of 69 periodic drives without a
  detected lock of the *unrestricted* column-1 trace, that this is not an all-time refutation,
  and that zero initialisation, arbitrary finite initialisation and actual singleton
  compatibility must be distinguished.
* `r30-reset-mask-periodic-word-families` and `r30-constant-wall-uniform-checkerboard-invasion`
  (both proved): uniform response over *arbitrary infinite* right rows for four families of
  periodic words and for constant walls. Every family needs a one-run of length at least nine, or
  zero-runs of length at least nineteen, or isolated pulses separated by at least 22 zeros, so
  none of them contains a word of period at most 8 and none of them overlaps the words below.

Write (S) for *every finite `R` and every eventually periodic `c` of period at least two give a
settling `rho_R(c)`*. The chain gives **(S) implies P1**. It does not give the converse: for the
converse each periodic word would have to be *realisable* as the eventual centre of some finite
seed, that is a finite left part whose driven left half-plane's column `-1` is consistent with
the pin. No record supplies that, `lock-driven-halfline/PREREG.md` recorded the caveat in advance
on 2026-09-07, and that document's section 5 concludes that (Lock) cannot be obtained from a
general statement about periodically driven half-lines. Accordingly nothing below infers the
existence of a finite seed from a non-settling drive.

## 2. The per-word exclusion, at general period

**Per-word exclusion at general period.** Let `c` be eventually periodic with period `p >= 2`.
Suppose that for every finite `R` the trace `rho_R(c)` restricted to `Z(c)` is eventually
periodic. Then no nonzero finite Rule 30 row has `c` as its eventual centre column.

*Proof.* Suppose `x` is a nonzero finite row whose centre column is eventually `c`. Choose `t_0`
beyond both transients, so that `c` is exactly `p`-periodic from `t_0` and the row `x_(t_0)` is
finite (Rule 30 preserves finite support). Write `y` for its part on `x <= -1` and `R` for its
part on `x >= 1`. The half-line `x >= 1` sees only `x_0(t) = c_t` as its left neighbour, so the
right half-plane from `t_0` is exactly `RHP(R, c)` and `r = rho_R(c)`. By hypothesis `r|Z(c)` is
eventually periodic, so by the pin biconditional column `-1` is eventually periodic. The left
half-plane from `t_0` is the driven left half-plane `LHP_y(c)`, and `p >= 2` forces the drive to
be nonconstant, so some `c_t = 1` and the nondegeneracy hypothesis of `c4526cb8dfb7eb13` holds.
That theorem gives column `-1` not eventually periodic. Contradiction. QED

Two remarks fix the strength. First, the quantifier is over *all* finite `R`, of unbounded
width: even when the original seed is narrow, the right part at the time the drive becomes
exactly periodic is as wide as that time. A census over widths at most `W` therefore supports the
hypothesis and never discharges it. Second, the corollary is Rule 210-shared, and the
admissibility test of `docs/rule30/REFERENCE/ATTACK-REFORMULATION.md` section 1 does not
disqualify it on that account: `r30-family-period-census-w13` records that the period-at-least-two
exclusion holds, as far as measured, for every speed-one rule of the family, and Rule 210's P1
fails at period *one*, which for Rule 30 is closed independently by `72eeb498d347f11a`. The
separating work in this decomposition is all at period one and already done.

## 3. Settling for every seed is a property of the necklace, not the phase

**Phase lemma.** Fix a primitive word `w` of length `p` and a rule of the family. If some phase
`ph'` of `w` and some finite `R'` give a trace that does not settle, then every phase `ph` of
`w` has a finite `R''` whose trace does not settle.

*Proof.* Let `c'` be the drive at phase `ph'` and take `k >= 0` with `k` congruent to
`ph - ph'` modulo `p`. Run `RHP(R', c')` for `k` steps and let `R''` be the resulting row on
`x >= 1`; it has finite support, since one step of the rule extends the support of a finite row
by at most one cell on each side and the boundary injects at most one cell. For `s >= 0` the
drive seen from time `k` is `c'(k+s) = w[(k + ph' + s) mod p] = w[(ph + s) mod p]`, the drive at
phase `ph`. Hence `rho_(R'')(c)` is `rho_(R')(c')` shifted by `k`, and `Z(c)` is `Z(c')` shifted
by `k`, so one restriction is eventually periodic if and only if the other is. QED

The consequence used below: each phase's *empty-seed* run is, at every other phase, one
particular finite seed. A necklace can satisfy the hypothesis of section 2 only if all `p` of its
phases settle from the empty seed, and the empty-seed census is therefore already a per-necklace
filter and not merely a per-phase one.

## 4. C1: the empty-seed settling census

All 470 (word, phase) pairs of primitive nonconstant necklaces of period `2..8`, empty right
seed, `T = 2^16`, for Rules 30, 210 and 90. Full table from `tables.py`; the counts are:

| p | pairs | rule 30 settles | rule 210 settles | rule 90 settles | rule 30 necklaces with every phase settling |
|---|---|---|---|---|---|
| 2 | 2 | 0 | 0 | 0 | 0/1 |
| 3 | 6 | 3 | 6 | 0 | 1/2 (`001`) |
| 4 | 12 | 12 | 8 | 0 | 3/3 (`0001`, `0011`, `0111`) |
| 5 | 30 | 0 | 30 | 0 | 0/6 |
| 6 | 54 | 0 | 42 | 0 | 0/9 |
| 7 | 126 | 0 | 126 | 0 | 0/18 |
| 8 | 240 | 64 | 216 | 0 | 8/30 |

Rule 30 settles for 79 of 470, Rule 210 for 458 of 470, Rule 90 for 0 of 470. The eight
period-eight survivors are `00000001`, `00000011`, `00000101`, `00011101`, `00011111`,
`00111101`, `00111111`, `01111111`. The periods found on `Z(c)` are small: `{14}` at `p = 3`,
`{1,2,3}` at `p = 4`, `{1,2,3,4,6,7}` at `p = 8`. `q_eff` ranges from 655 to 4,096 across the
census, so a negative verdict rejects every period up to at least 655 with preperiod at most
`0.2 T`.

Eight of the 79 Rule 30 settling pairs settle on `Z(c)` while the *unrestricted* column-1 trace
shows no period at most `q_eff`; restriction to the zero set is therefore not cosmetic, and the
2026-09-07 arm's unrestricted verdicts do not transfer.

## 5. C2b: every seed in its own right, and what survives

Settling of `rho_R(c)|Z(c)` for each finite `R` separately, exhaustively over all `2^12` seeds of
width at most 12, `T = 8192`, on one phase of each necklace that survived section 4, plus all
phases of period `2..4` for both Rule 30 and Rule 210.

**Seeded settling census.** For Rule 30 the three period-four necklaces `0001`, `0011`, `0111`
and the five period-eight necklaces `00000001`, `00000011`, `00011111`, `00111111`, `01111111`
have no seed of width at most 12 whose trace fails to settle at `T = 8192`, with periods on
`Z(c)` in `{1,2,3}` at period four and `{1,2,3,7}` at period eight; the remaining three
period-eight necklaces have 2, 14 and 3 failing seeds of the 4,096, and all 19 settle when
re-run alone at `T = 2^16`, with periods 6, 4 and `{1,9}`, so all eight period-eight necklaces
survive the width-12 test; the period-three necklace `001` has 3,708 failing seeds of 4,096 and
five of them, chosen before the horizon was raised, still show no period at most `q_eff` at
`T = 2^16`, so `001` is the only necklace this census removes; under the period-two drive 3,936
of 4,096 seeds fail, five of them still at `T = 2^16`, and the 160 that settle have period 2
or 7.

Two cross-checks. The 160 settling seeds of width 12 under the alternating drive are the same
phenomenon as `r30-rsm-width16-decided-seeds`, which certifies 1,905 of the 65,536 width-16
right seeds as having eventually periodic traces with periods 2 and 7; the proportions, 3.9
percent here against 2.9 percent there, agree in order and in the period set. And for each of the
three period-four necklaces the census extends to all `2^16` seeds of width at most 16 with no
failure, with periods on `Z(c)` in `{1,3}` for `0001`, `{1,2}` for `0011` and `{1}` for `0111`.

Every seed recorded as failing to settle at `T = 8192` was re-run alone at `T = 2^16` before its
necklace was removed, so that a slow settler is not mistaken for a non-settler: 79 of the 99
rechecked seeds still show no period at most `q_eff` at the longer horizon, and the 20 that
settle are the 19 seeds of `00000101`, `00011101` and `00111101` — whose failing seeds were
therefore recorded in full rather than sampled — together with one seed of `100`.
`recheck-witnesses.json` holds the row-by-row verdicts.

By the phase lemma and section 2, the surviving necklaces are exactly the words for which the
per-word exclusion would apply once the hypothesis is proved for all widths, and they are the
concrete proof targets this arm leaves behind. Nothing here excludes any period: the hypothesis
quantifies over widths this census does not reach.

## 6. C2: forgetting fails for Rule 30, and the control forgets more

Last time in `Z(c)` at which column 1 of `RHP(R, c)` differs from column 1 of `RHP(empty, c)`,
over all `2^12` seeds of width at most 12 for period `2..5` and 256 seeds drawn uniformly (seed
20260930) for period `6..8`, `T = 2048`. A pair is counted as *late-disagreeing* when it still
differs on `Z(c)` after `0.75 T`. The full half-line states never coincide, because the right
front of a difference advances at speed one for all time, so forgetting is necessarily a
statement about column 1 alone.

**Forgetting census.** Rule 30 has late disagreements on `Z(c)` for every (word, phase) of
period 2, 3 and 5 and for 8 of the 12 of period 4; the 8 are the four phases of `0001` and the
four of `0011`, while all four phases of `0111` forget completely, their last disagreement on
`Z(c)` falling at `t <= 523` over every seed. Rule 210, whose prize statements are false, forgets
more often than Rule 30 at every period tested.

So the two-step route *dense implies non-transmitting implies forgetting* fails at its
conclusion, and fails in the direction that matters: the rule with the OR transmits a difference
back to column 1 at late times more often than the control that lacks it. The seeded census of
section 5 is the repair, and it is not a detour: settling of each `rho_R(c)|Z(c)` in its own
right is (S) itself, while forgetting was only one sufficient route to it, and it is the weaker
of the two claims that fails here.

## 7. C3: density separates nothing at period at least two

Density of ones in columns 1 to 8 of `RHP(empty, c)` over the second half of `T = 2^14`, all 470
(word, phase) pairs, three rules.

| rule | column-1 density, min | max | mean | pairs with density 0 |
|---|---|---|---|---|
| 30 | 0.1250 | 0.8750 | 0.5023 | 0 |
| 210 | 0.1249 | 0.8750 | 0.5000 | 0 |
| 90 | 0.1249 | 0.8750 | 0.5000 | 0 |

**Density gives no separation.** Under every periodic drive of period 2 to 8 the column-1 density
of the driven half-line from the empty seed is bounded below by 0.1249 for each of Rules 30, 210
and 90, and Rule 30's value exceeds Rule 210's for 257 of the 470 pairs and falls below it for
211, so no density statement true for Rule 30 and false for Rule 210 exists at these words.

The Rule 210 half-line that is genuinely sparse, `rho = [t = 2^k - 1]` for `k >= 1` under the
drive `1 0^inf` (`controls.py`, control V2), is driven by an eventually *constant* word. The
obligation's hypothesis is period at least two, which excludes it. The mechanism's locating
control was a period-one object.

## 8. C4 and C5: the latch is shared, and the shield forces only for the control

**The latch is an exact local fact shared by Rules 30 and 210.** Over all eight neighbourhoods,
a one in the middle input makes the output independent of the right input for Rule 30 and for
Rule 210, and does not for Rule 90; a zero in the middle input leaves the output dependent on
the right input for all three. Hence a difference at site `i+1` cannot reach site `i` in one
step when both trajectories have `x_i = 1`, for Rule 30 and Rule 210 alike, and any blocking
argument built on it is Rule 210-shared support and not a separating step, exactly as
`docs/rule30/REFERENCE/ATTACK-REFORMULATION.md` section 1 requires. This 8-entry table decides
at every width the question the pre-registered width-at-most-10 path search was to answer.

The uniform-response question the latch was meant to settle is answered instead by an
adversarial reachability computation. Track the first `j` cells of the half-line and let the cell
beyond them be chosen adversarially at every step; the true dynamics of any infinite right row is
one branch of the resulting nondeterministic automaton, so a property holding on every reachable
window holds for every right row. Starting from all `2^j` windows the reachable set is eventually
periodic in the subset lattice.

**Shield certificate.** Under the drives `0011` and `0111` the Rule 210 reachable set collapses
to two or three windows and column 1 is forced at every offset, for `j` in `{10, 14, 16, 18}`,
which *proves* that Rule 210's trace settles on `Z(c)` for every infinite right row at those
words; under `001` and `011` the same holds for Rule 210 at `j = 10`. For Rule 30 at the same
words the reachable set stabilises with cycle exactly `p` and never reaches forcing: at the drive
`0001` its sizes are 241 of `2^10`, 1,709 of `2^14`, 4,288 of `2^16`, 10,397 of `2^18` and
25,013 of `2^20`, a falling fraction (23.5, 10.4, 6.5, 4.0 and 2.4 percent), and `0011` and
`0111` behave the same way, with counts within a quarter of those. For Rule 90 the reachable set is all of
`2^j` from the first step at every `j` tested.

Forcing is the wrong target for Rule 30, and section 9 replaces it. Forcing asserts *uniform
response*, one eventual behaviour for every right row, which is strictly stronger than settling
and is false for Rule 30 at these words: under `0011`, of the `2^12` seeds of width at most 12,
2,479 give an eventually constant `Z`-trace equal to 1, 18 give one equal to 0 and 1,599 give a
non-constant one, so at least three distinct eventual behaviours occur among finite seeds alone.
Every one of them is a genuine Rule 30 orbit and the abstraction over-approximates all of them,
so windows carrying different `Z`-outputs necessarily sit in the same reachable set and no
certificate of this shape can exist at any `j`. The strength of the adversary was never the
reason it failed.

## 9. The settling certificate, and where the difficulty actually sits

Forcing having been the wrong target, the correct question for the window abstraction is whether
every infinite path has an eventually periodic `Z`-output. Two facts make that decidable.

**The macro-step label is a function of the window alone.** Group `p` consecutive steps into one
macro-step and label it with the `x_1` bits at the zero times of the drive, which is exactly that
period's contribution to `rho|Z(c)`. Over all 470 (word, phase) pairs at every `j` run, and for
each of Rules 30, 210 and 90, no window carries two distinct labels: the adversarial cell needs
`j` steps to reach column 1 and `j >= p`, so it cannot affect the current period's label. The
`Z`-output of a right row is therefore the label sequence `L(b_0) L(b_1) ...` along its path.

Since the component quotient of a finite graph is acyclic, every infinite path eventually stays
inside one strongly connected component. So if every SCC containing a cycle has all of its
windows carrying one label, the `Z`-output of **every** infinite right row is eventually that one
label word repeated, and the trace settles with period dividing the number of zeros per drive
period. That is a settling certificate, uniform in the right row, and with section 2 it excludes
the word.

**Settling certificate.** The certificate holds for Rule 210 at `0011` and `0111`, whose cyclic
SCCs have 3 and 2 windows and one label each, and fails for Rule 210 at `0001`, matching the
seeded census where every Rule 30-width seed under that drive fails to settle. For Rule 30 it
fails at all three period-four words at every window size run, `j = 10, 12, 14, 16, 18, 20`: the
number of cyclic SCCs grows with `j` (1, 1, 2, 3, 2, 4 at `0111`) but at least one of them always
carries both labels, and `0011` holds at exactly one mixed component from `j = 16` through
`j = 20`. A mixed cyclic component is not a counterexample to settling; it is a path of the
abstraction whose label sequence can be made aperiodic, so the abstraction does not decide the
word.

Component counts here are from a Kosaraju pass. The iterative Tarjan written first merged
components, reporting one cyclic component at `0001`, `j = 10`, where a mutual-reachability
grouping finds seven with five mixed; the two agreed from `j = 16` upward and never disagreed on
the certificate itself, since a merged component is mixed whenever any of its parts is.
`verify.py` recomputes the mixed-component count independently and compares it, not only the
verdict.

**The discarded hypothesis is finiteness of the seed.** The window abstraction keeps no record of
where the configuration becomes zero, and for a finite seed that distance grows without bound, so
no finite-state certificate on windows can carry it. The drive `0111` is the minimal witness that
this is exactly what is missing rather than a slack to be tightened: every one of the `2^12` seeds
of width at most 12 gives a `Z`-trace eventually constant **0**, a single attractor with no
seed-dependent selection to explain, and all `2^16` seeds of width at most 16 settle with period
1; yet the abstraction's mixed component contains label-1 windows at every `j` through 20. One
word, one output bit, period four: the gap between those two statements is the whole of what a
proof must supply. For `0011` and `0001` the selection is also not a bounded function of the
seed, neither a proper low-bit nor a proper high-bit window of the 12 determining it.

## 10. Period four at `0111`: what the obligation reduces to, and three families closed

Section 9 localises the difficulty to finiteness of the seed. This section takes the one word
where the measured behaviour is cleanest and reduces the obligation to a single statement, closing
three families of attempt on the way. Artifacts `capture-onset.json`, `spatial-certificate.json`,
`invasion-front.json`, `factor-complexity.json`, `boundary-language.json`,
`anchored-language.json`.

**Forgetting at the drive `0111` has an onset that grows with the seed width.** The last time in
`Z(c)` at which column 1 of `RHP(R, c)` differs from column 1 of `RHP(empty, c)`, maximised over
seeds, is 288 at each of `W = 4, 6, 8, 10`, 404 at `W = 12` and `W = 13`, 460 at `W = 14` and 520
at `W = 15`, all exhaustive (section 14). The values 356, 396, 412, 380 at `W = 14, 16, 18, 20`
over 4,096 sampled seeds each lie below the exhaustive maxima at 14 and 15, which a sample of
4,096 misses; the mean is flat at about 48 throughout. The first version of this paragraph, dated
2026-09-30, read the sampled values as evidence that the onset does not grow with the width; the
exhaustive runs at 14 and 15 and the solver-found seeds of section 14, which disagree at every
depth asked for up to 408, refute that reading. The information that fixes the late `Z`-trace is
therefore not carried by an object of bounded size, and a certificate at a single depth, if one
exists, lies above depth 520.

**Spatial consistency of the exterior adds nothing.** The free-exterior automaton lets the cell
beyond the window take either value with no regard for whether a row realises it. Constraining it
to be the top cell of an admissible window one position to the right, and that window to be
admissible in turn, is a genuine extra condition satisfied by every row. It is also vacuous here:
the interior window set never drops below `2^j`, 64 of 64 at `j = 6` and 256 of 256 at `j = 8`,
so every word is a factor of some admissible row and the exterior is free again. The boundary set
does shrink, to 36 of 64 and 98 of 256, and is still not single-labelled. This closes the family
of finite-window certificates built on spatial consistency, for a stated reason rather than for
want of trying.

**A nonconstant periodic wall has no invasion front.** The determined prefix, the largest `k` with
cells `1..k` equal across every seed of width at most 10, advances under the constant wall `1111`
to 194 cells by `T = 600` at fitted speed `+0.329`, reproducing the lower speed `2/9` of
`r30-constant-wall-uniform-checkerboard-invasion`. Under `0111`, `0011`, `0001` and `01` it never
exceeds 2 and its fitted speed is at most `0.0013`. Prefix capture is therefore false for every nonconstant
periodic wall tested, and the invasion mechanism does not extend across wall phases, exactly as
that theorem's scope records. This closes the second family.

**Factor complexity saturates from column nine.** The number of distinct width-`k` factors in a
band of eight columns, over every seed of width at most 10 and every late zero-phase time, is
14/16, 45/64, 135/256 and 413/1024 for `k = 4, 6, 8, 10` in columns 1 to 8, and the full `2^k` at
every one of those `k` in columns 9 to 16, 33 to 40 and 129 to 136. The row carries full spatial
complexity away from the boundary, so no argument anchored at a band beyond column 8 can help, and
whatever constrains the trace is a strict boundary effect confined to the first eight columns.
This closes the third family.

**The anchored boundary language at `0111` does not depend on the seed width.** The window
anchored at column 1 is then the only constrained object. The sets below are read at times beyond
the capture onset, from 500 to 1000; sampled earlier they are much larger, since before the onset
the orbit is still in its transient, and an independent recomputation that warmed up for only 200
steps found ten zero-phase windows rather than three. For `0111` the set of windows occurring
after the onset is identical over seeds of width at most 12 and over seeds of width at
most 14, at every width `k` run, with zero-phase sizes 2, 2, 3, 3, 3, 3, 3, 7, 17, 44, 119 for
`k = 2, 3, 4, 5, 6, 7, 8, 10, 12, 14, 16`. At `k = 4` the sets are, as `(x_1 x_2 x_3 x_4)`,
`{0010, 0100, 0101}` at the zero-drive phase and `{0111, 1101, 1111}`, `{0000, 0001, 0100}`,
`{0110, 1000, 1011}` at the three one-drive phases that follow. Every window at the zero-drive
phase has `x_1 = 0`, at every `k` run and both widths. Growth is exponential with ratio about 1.64
per cell, so the language is not finite, but its entropy is about 0.71 bits per cell rather
than 1. For `0011` and `0001` the same sets are *not* width-stable, 522 against 909 and 61
against 149 at `k = 16`, so this finding is specific to `0111`.

**Period four at `0111` reduces to a two-cell exclusion.** At the boundary
`x_1(t+1) = c_t XOR (x_1(t) OR x_2(t))`, so at the phase whose drive bit is 1 and whose successor
is the zero, `x_1` at the zero time is 0 exactly when `x_1 OR x_2 = 1` one step earlier. The
obligation of section 2 at `0111` is therefore precisely: the pair `(x_1, x_2)` is eventually never
`(0, 0)` at the phase before the zero. No anchored window at that phase has `(x_1, x_2) = (0, 0)`,
at any `k <= 16` and either width, while the free-exterior set contains three such windows, which
is the whole of the discrepancy. What remains is one uniformity claim: that the anchored language
is the same for every seed width, not only for 12 and 14. With it, `0111` is excluded as an
eventual centre column, and period four needs the same for `0011` and `0001`, whose anchored
languages have not yet stabilised.

## 11. Period four: adjacent columns of the driven half-line are eventually periodic

Sections 9 and 10 reach the obligation through the zero set and the pin. Dropping both gives a
shorter route and a stronger measured statement. Artifacts `adjacent-periodicity.json`,
`adjacent-periodicity-exhaustive.json`.

If columns 1 and 2 of `RHP(R, c)` are eventually periodic for every finite `R`, then a nonzero
finite row with `c` as its eventual centre column would have two *adjacent* eventually periodic
columns, namely its own columns 1 and 2, which Jen 1990 and Kopra 2023 Thm 3.5 forbid. The pin,
the zero set and the settling notion are not needed: adjacent-column periodicity excludes the word
on its own.

**Adjacent-column periodicity at period four.** For each of the three period-four necklaces
`0001`, `0011`, `0111`, every finite right seed tested gives a column-1 trace that is eventually
periodic with period dividing 8, and the window of columns 1 to 6 is eventually periodic with the
same period, the period not growing with the number of columns. Exhaustively over all `2^12` and
all `2^14` seeds: `0111` gives period 2 on 414 seeds and 8 on 15,970 at width 14 for one column,
4 and 8 for two; `0001` gives period 4 on all 16,384 at both column counts; `0011` gives 4 on all
16,384 for one column and 4 on 6,614 with 8 on 9,769 for two, after one seed, 9311, which showed no
period at most 64 at horizon 1600 and has period 4 at four times that horizon. The sweep re-runs
any seed without a period at four times the horizon before reporting it, and records the outcome in
`slow_settlers_resolved`, so a slow settler is never counted as an aperiodic witness; `verify.py`
rejects an artifact with an unresolved one. Over 2,048 sampled seeds at widths 16, 20, 24
and 32 there is no exception at any column count. With the two-adjacent-columns theorem this
excludes all three period-four necklaces as eventual centre columns, and so excludes period four
for every finite seed, conditional only on the measurement extending to every width.

**Nine necklaces, across two periods, excluded if the census holds at every width.** The criterion is strictly stronger than zero-set
settling, since eventual periodicity of column 1 implies eventual periodicity of its restriction to
`Z(c)` but not conversely, so it can exclude individual words at periods the route cannot close.
Applied to the eight period-eight necklaces that survive the empty-seed census and to the
period-three necklace `001`, over every seed of width at most 12: `00000001`, `00000101`,
`00011101`, `00011111`, `00111101` and `00111111` give every seed eventually periodic, with period
8 throughout and 24 on 24 of the 4,096 seeds at `00111101`; `00000011` and `01111111` give no
periodic seed at all, and `001` gives none for 1,701 of 4,096. So `00000011` settles on `Z(c)` for
every seed and still has no eventually periodic column 1, which is exactly the gap between the two
criteria. Nine necklaces are therefore excluded as eventual centre columns on the same measured
footing: the three of period four and six of period eight. Artifact
`adjacent-periodicity-other-periods.json`.

**A targeted search for a counterexample.** Uniform sampling cannot disconfirm any of this: at
seed width 32 a sample of 2,048 covers about `5e-7` of the space, and a non-periodic seed, if one
exists, would be structured rather than random. Four targeted routes were run instead, at width 48
with horizon 2,400. First, the sharpest cheap test: a seed with `x_1 = 1` at a zero-phase time after
the warmup is an immediate counterexample to the eventual-constant claim at `0111`, and there is
none among the first 4,096 seeds; the same scan finds one within the first eight seeds for `0011`
and for `0001`, which have several attractors, so the test does fire when it can. Second, 275 to 283
structured seeds per word, one-blocks and checkerboards and `(011)^m` blocks to length 48, isolated
and paired ones at every separation to 32, and rows lifted from the drive's own empty-seed orbit at
times 17, 101, 257 and 1009: every one is periodic, with periods only 4 and 8. Third, hill-climbing
on single-bit flips with the minimal period as the objective to maximise, 400 steps: it plateaus at
exactly the periods already observed, 8 at `0111` and `0011` and 4 at `0001`, so a search built to
break the bound does not exceed it. Fourth, 20,000 uniform seeds per word at width 48: no
exception. Artifact `adversarial-seed-search.json`.

This is the first period beyond one for which the exclusion has an unconditional-looking form.
Period one is closed outright by `72eeb498d347f11a`. Period two is not reachable: 3,936 of the
4,096 seeds of width at most 12 fail to settle under the alternating drive. Periods three, five,
six and seven have no word whose empty-seed trace settles at all, 0 of 54 at period six, and of
the 30 period-eight necklaces 22 still show no period at most `q_eff` at horizon `2^18`. Period
four is therefore the only period in `2..8` this route reaches, and it reaches it.

The remaining gap is the quantifier over widths. Exhaustive to width 14, sampled to width 32, with
the one slow settler resolved; the periods seen are 2, 4 and 8 throughout, and no seed at any width
produced a longer one. What a proof needs is that bound on the period, uniform in the seed.

## 12. What the recheck found, and what is refuted

Each seed recorded in section 5 as failing to settle at `T = 8192` was re-run alone at
`T = 2^16`, with `q_eff` recomputed at that length: 79 of 99 still show no period at most
`q_eff`. The recheck changed the census. Three period-eight necklaces had been removed on the
strength of 19 seeds that all settle at the longer horizon, so they are restored, and the only
necklace the seeded census removes is `001`. No removal now rests on a seed that settled at
`T = 2^16`.

Refuted, as written statements:

* the mechanism hypothesis *the OR keeps the Rule 30 driven half-line dense in ones, so leftward
  transmission to column 1 is cut off, while Rule 210's half-line is sparse and transmits* — both
  clauses fail (sections 6, 7, 8);
* the claim that a non-settling drive, from the empty seed or from any finite seed, bears on the
  existence of a finite row with a periodic centre — the chain has one direction only (section 1);
* the drive-universal form (S) as a route to P1 at period two or at period eight. Excluding a
  period needs **every** primitive necklace of that period to satisfy the hypothesis of section
  2. Period four is the only period in `2..8` where that is even possible: all three of its
  necklaces survive. Of the 30 period-eight necklaces only 8 survive the empty-seed census, and
  the other 22 still show no period at most `q_eff` when one non-settling phase of each is
  re-run at `T = 2^18` (`recheck-p8-nonsurvivors.json`), so the route reaches none of them.
  Period two survives nothing. A proof of (S) restricted to the surviving words would therefore
  close period four and no other period.

Not refuted, and not established: `974154e19d50eaf0` remains open. Nothing here is an
aperiodicity claim.

## 13. Honest scope

**Asymmetries in how this was measured.** Three, stated so a reader can discount accordingly.
Effort was allocated by expected outcome: the three period-four words received exhaustive sweeps to
width 14, sampled sweeps to width 32, six column counts, a targeted counterexample search and an
independent recomputation, while the words that failed, `00000011`, `01111111` and `001`, received
horizon 1600 with one fourfold recheck and nothing further; that direction makes the exclusion list
shorter than it may be, not longer, but the asymmetry is real. A positive verdict is the easier one
to obtain: it accepts any period whose tail spans ten repetitions, whereas a negative is the
falsifiable "no period at most `q_eff`". And the width evidence is exhaustive only to width 14;
everything above it is sampling or targeted search, so a counterexample at large width that is
neither structured nor reachable by single-bit flips from a random start would not have been found
here.

The only all-time statements in this document are the per-word exclusion of section 2, the phase
lemma of section 3, the latch table of section 8, the Rule 210 shield certificates of
section 8, and the shift lemma, the sharp capture constant and the cone certificate for
`01111111` of section 14; each is a written proof or an exhaustive finite check whose
quantifiers are stated with it. The 2026-09-30 reading of the `0111` onset as bounded is
withdrawn in section 10. Everything else is a census: periods 2 to 8, widths at most 12 (16 for `0001` and for the
alternating drive's cross-check), horizons `2^16` for the empty seed, `8192` for seeded runs with
every recorded failure re-run at `2^16`, and `2048` for the forgetting runs, with `q_eff` as
tabulated. A clean census row says that no seed in its range fails,
not that none exists; the hypothesis of section 2 quantifies over all finite widths and no
computation here reaches them. The three period-four words and the eight period-eight
words of section 5 are proof targets, not results, and the shield certificate shows that
the technique which discharges them for Rule 210 does not discharge them for Rule 30.

## 14. Run length three to nine: the capture constant is sharp, one period-eight word closes, and the onset at `0111` grows

Dated 2026-10-01. Artifact `cone-certificate.json`, computation `cone_certificate.py`. The
reset-mask families of `r30-reset-mask-periodic-word-families` prove a uniform response over
arbitrary infinite right rows for every word with a one-run of length at least nine, by the
constant-one capture lemma of `r30-constant-wall-uniform-checkerboard-invasion`. The word `0111`
has one-runs of length three. Whether nine is essential or an artifact of the no-five-zero
argument that proves it is decided here by exact computation over all infinite right rows, and
the same computation closes one word that no catalogued family contains.

**The exact cone.** The value `x_1(t)` of `RHP(R, c)` depends on `R` only through its first
`t + 1` cells. The set of values `x_1(t)` takes over every infinite right row is therefore
computed exactly by a cone: start from every prefix of width `K`, apply the driven update, and
read the set of reachable prefixes, one cell narrower per step, through time `K - 2`. Nothing
beyond the cone is consulted and no exterior bit is guessed; this is the free-exterior automaton
of section 9 with the exterior replaced by the actual cells, and it is exact where the automaton
over-approximates. The set at time `t` is the set of width-`(K - t)` windows realised at time `t`
by some infinite right row.

**The capture constant nine is sharp.** Under the all-ones drive the reachable pair set
`(x_1, x_2)` over all rows is all four pairs through `t = 6`, `{00, 01, 10}` at `t = 7`,
`{01, 10}` at `t = 8` and `{01}` from `t = 9` on. The row `1100100000`, cells 1 to 10 and zero
beyond, still has pair `10` after eight ones. So the nine of the capture lemma cannot be lowered,
and the threshold of the reset-mask families is the exact capture time of the pair, not slack in
the no-five-zero argument.

**Shift lemma.** Let `c` be periodic with period `p` from time 0, and suppose that for some `T`
the value `x_1(T)` of `RHP(R, c)` is the same `v` for every infinite right row `R`. Then
`x_1(T + kp) = v` for every `R` and every `k >= 0`. *Proof.* The row `R'` of `RHP(R, c)` at
time `kp` is an infinite right row, finite if `R` is, and the drive seen from time `kp` is `c`
again, so `x_1(T + kp)` of `RHP(R, c)` is `x_1(T)` of `RHP(R', c)`, which is `v`. QED. A single
cone at one depth is therefore an all-time certificate: if each zero phase `t` in `[T, T + p)`
has a single value over all rows, the trace restricted to `Z(c)` is eventually constant on each
phase for every row, so every finite `R` settles at this phase, by the phase lemma every phase
of the necklace settles for every finite `R`, and the per-word exclusion of section 2 applies.
The certificate is checked at the one depth and nothing is extrapolated from it.

**Run lengths three to nine.** For the words `1^L 0`, zero last, at cone width 24 (horizon 22),
both values of `x_1` are reachable at every zero phase for `L = 3, 4, 5, 6` and `8` (for `L = 8`
also at `t = 26`, width 28); `L = 7` has both values at `t = 7` and only `0` at `t = 15`; `L = 9`
has only `0` at `t = 9` and `t = 19`, as the reset-mask lemma says. The words with
`L = 4, 5, 6, 8` are not settling words at all, their empty-seed trace taking both values on the
zero set, so the run-length check reaches exactly two certificates, at seven and at nine, and the
one at seven is new. Capture in this sense is not monotone in the run length: it completes at
seven, not at three through six, and not at eight within the horizon. At seven the pair is never
captured, the zero-phase pairs at `t = 15` being `{00, 01}`; the cone settles the one-column
question without the pair-level induction, whose nine is sharp for the pair.

**The necklace `01111111` is excluded as an eventual centre column.** Over its eight phases the
certified depth is 12 to 19, least at the phase `11110111`, whose zero phases are
`t = 4, 12, 20`: `x_1(4)` takes both values and `x_1(12)` is `0` for every infinite right row.
By the shift lemma `x_1(12 + 8k) = 0` for all `k`, so for every finite seed the trace on `Z(c)`
is eventually `0`; by the phase lemma every phase settles for every finite seed, and the per-word
exclusion of section 2 gives: no nonzero finite Rule 30 row has `01111111`, at any phase or
onset, as its eventual centre column. The word has one-run 7 and zero-run 1, so it lies in none
of the four reset-mask families (one-runs at least nine; zero-runs at least nineteen or
twenty-two; `1^L v` with `2 floor(L/9) >= |v|`); it is one of the 168 residual words `1^a 0^b`
of `r30-reset-mask-periodic-word-families`, and the first of them closed. It is also one of the
two period-eight words at which column 1 itself is not eventually periodic for most seeds
(section 11), so the zero-set route closes a word the adjacent-column route cannot, and the two
criteria are complementary rather than nested. Controls: Rule 90 at the same phase has both
values at every zero phase through the horizon and certifies nothing; Rule 210 certifies at
depth 4 with value `1`, its first zero phase, and the shared conclusion is admissible for a
period-eight word by the loosening recorded in section 2; the wrong target `x_1 = 1` fails. The
other non-survivor `00000011` is not closed: at the phase `00000011` the zero phases `t = 1..5`
of each period are certified `1` from depth 17, but at the phase after the one-run both values
remain reachable at `t = 16` and `t = 24`, and the rows with `x_1 = 0` at `t = 16` reach both
values at `t = 24`, so neither a constant nor a period-eight certificate exists within horizon 26.

**At `0111` the onset grows with the width, and any single-depth certificate lies above depth
520.** The onset of section 10, the last zero-phase time at which column 1 differs from the empty
seed's, maximised exhaustively, is 404 at widths 12 and 13 (seed 2125), 460 at width 14 (seed
9042) and 520 at width 15 (seed 30442). A cone certificate for `0111` at depth `T` is a statement
about every row of width `T + 1`, so the width-15 seed with `x_1 = 1` at zero-phase time 520 puts
any such certificate at depth 524 or more. Encoding the cone as CNF, one variable per cell and
the eight-entry truth table per update, with target `x_1(T) = 1` and CaDiCaL as the solver, finds
a row with `x_1(T) = 1` at every depth tried, `T = 100, 200, 300, 408`, in 0.2, 11, 600 and 636
seconds; the witnesses have widths 98, 116, 302 and 410, are verified by direct simulation, and
the last of them disagrees with the empty seed through zero-phase time 420. The growth is not a
light-cone effect: a lone cell at column `d` produces two zero-phase disagreements at `d = 12`
and at `d = 20` and none at all at `d = 40, 80, ..., 1280`, and random seeds of widths 25 to 800
have median onset 12 to 48 and maximum 244, so a wide seed is absorbed as fast as a narrow one
and the late onsets come from rare structured seeds, which the solver finds at every depth asked.
Whether the onset is bounded at all is open; the evidence is against. What a proof of the period
bound at `0111` needs is therefore one of two things: a bound on the onset uniform in the seed,
in which case one cone of that depth closes the word by the shift lemma; or an argument that uses
the seed's finiteness and tolerates an onset growing with its width. The free-exterior
abstraction of section 9 can supply neither, since it over-approximates at every window size.

## 15. The residual words `1^a 0^b`: twenty-two closed, and the cone's reach is the uniform-response subfamily

Dated 2026-10-01. Computations `residual_word_sieve.py`, `run_night_sieve.py` and
`verify_night_closures.py`; artifacts `residual-word-sieve.json`,
`generated/sieve_night_state.json`, `verify-night-closures.json`,
`residual-word-sieve-1x6-0x7.json` and `residual-word-sieve-1x6-0x7-seed36.json`.

`r30-reset-mask-periodic-word-families` reduces the single cyclic one-run/zero-run family to
the 168 words `1^a 0^b` with `1 <= a <= 8` and `1 <= b <= 21`, of period `p = a + b` at most
29. Section 14 closed one of them, `1^7 0^1 = 01111111`. Twenty-two are closed here. The three
period-four necklaces are members of the family, `1^1 0^3 = 0001`, `1^2 0^2 = 0011` and
`1^3 0^1 = 0111`, and none of them is among the twenty-two; nothing below bears on period four.

**The closure criterion needs a multiple of the drive period.** Section 2's per-word exclusion
asks only that every finite `R` have its trace on `Z(c)` eventually periodic, with no period
fixed in advance. Two consequences shape the sieve. First, a word with `b` zero residues needs
all `b` of them certified, not one: a single single-valued zero phase closes a word only when
`b = 1`, which is why `single_depth` in `cone_certificate.py` sufficed at `1^L 0` and does not
in general. Second, the right modulus is a multiple `P = k p`, not `p`. The shift lemma holds at
`P` because `c` is `P`-periodic, and the census already records the need: at `001` the
`Z`-sequence has `period_Z = 14`, that is period `21 = 7p` in `t`, under a period-three drive.
A word can therefore satisfy section 2 at `P = k p` with no residue mod `p` constant at all.
This corrects a sentence of section 14. That section records `L = 4, 5, 6, 8` of `1^L 0^1` as
not settling words at all. For `L = 5, 6, 8` no `P <= 24` makes the empty seed's `Z`
residue-constant, but for `L = 4`, the necklace `01111` of period five, the empty seed is
residue-constant at `P = 10 = 2p`, with value 0 on residue 4 and 1 on residue 9, so `Z`
alternates on successive zero times and is eventually periodic with period `2p`. It is a
settling word in the only sense section 2 needs, and its obstruction is a different one,
recorded below.

**Twenty-two residual words are excluded as eventual centre columns.** They are `1^2 0^b` for
`b = 8..21`, `1^1 0^b` for `b = 10..15`, `1^4 0^12` and `1^8 0^16`. Each closure is a set of
exact cones over all infinite right rows, one single-valued time on every zero residue mod
`P = p`, lifted to all later times on that residue by the shift lemma, carried to every phase
by the phase lemma, and converted to an exclusion by the per-word exclusion at general period.
The certificates fall into two shapes rather than one. In the `a = 2` band every residue
certifies the value 1 at depth `p + 6`, the single exception being `1^2 0^10` at `p + 7`, with
`1^2 0^8` reached only at depth 32; the closing rotation is `0 1 1 0^(b-1)`. In the `a = 1`
band the certified values are mixed, 0 on the first few zero residues and 1 on the rest, at
depth `p + 16`. The two outliers close at depth exactly 32, the sweep's horizon, so the shape
census is not complete at `a >= 3`.

**Verification, and what rests on one implementation.** Every one of the twenty-two
certificates was replayed by direct simulation of the driven half-line over all 2^10 seeds plus
wide and structured seeds, for thirty periods past the certified depth, with no mismatch; that
is a necessary condition over the seeds tried and the test on which a wrong residue, a wrong
value or an off-by-one in the shift lemma would fail. Ten of them, `1^2 0^b` for `b = 9..18`,
were additionally re-derived from scratch by the unoptimised cone of `cone_certificate.py`,
which quantifies over every infinite right row within its horizon; those ten carry two
independent exact computations. The remaining twelve have certified depth above 26 and so lie
beyond the 2^28 ceiling of that cone, and rest on the memory-optimised engine of
`run_night_sieve.py` together with the simulation replay. The distinction is recorded rather
than smoothed over: the twelve are not independently reproduced.

**The reach of the cone is the uniform-response subfamily.** A cone certificate asserts that
`x_1(t)` takes one value across every infinite right row. Section 2 needs strictly less, that
each finite `R` settle, with no period or value shared between different `R`. The gap is not
slack but the exact boundary of the technique: a word whose finite seeds settle to different
values on some residue admits no cone certificate at any depth, while remaining a candidate for
exclusion by section 2 through some other argument. Seven words of the family are in that
state, with two seeds of width at most 10 disagreeing on a residue class: `1^1 0^2`, `1^1 0^3`,
`1^2 0^2`, `1^3 0^11`, `1^4 0^1`, `1^6 0^13` and `1^7 0^3`. Among them are two of the three
period-four necklaces, which is the recorded several-attractors fact at `0001` and `0011`
recovered independently, and `1^4 0^1`, whose obstruction is this rather than the failure to
settle that section 14 ascribed to it. For these seven no deeper cone can help. A word left
undecided by horizon is in a different position and is not a survivor: at `0111` every seed of
width at most 12 has a `Z`-trace eventually constant 0 and all 2^16 seeds of width at most 16
settle with period 1, yet no single-depth certificate exists below depth 524.

**At `1^6 0^7` a width-eight seed forgets only at time 12941.** Under this period-13 drive the
empty seed's `Z` is residue-constant at `P = 13` with every residue 1, reproduced at horizons
8192, 16384 and 65536 though not at 4096. The seed 36 of width 8 settles to those same values,
so the word has a single attractor, but its last zero-phase disagreement with the empty seed is
12941, stable across horizons 16384, 32768 and 65536. No cone certificate for this word exists
below depth 12942, which puts it beyond any runnable cone width. This is a second and much
sharper instance of what section 14 found at `0111`, where no certificate exists below depth
524: the bound here is twenty-five times larger and comes from a width-8 seed rather than a
width-15 one, under a period-13 rather than a period-4 drive. The onset is therefore not
controlled by the seed width, which is the missing-finiteness gap of section 9 with a number
attached at a word that is in every other respect well behaved.

**What the remaining verdicts do and do not say.** Of the 168, twenty-three are closed (the twenty-two and section 14's `01111111`) and eight
are closed off to this technique, the seven with no uniform certificate and `1^6 0^7`. The rest
are limited by the horizon or by the prefilter's bound, and those limits are properties of the
computation. At a prefilter bound of `P <= 24` with 2^10 seeds, 69 words have no
residue-constant period; raising the bound to 128 periods, as the sweep's own probe does,
moves words out of that class, so the number is not a fact about the family. The sweep
classifies 83 words as undecided within horizon 32, of which 25 have a width-8 seed lower bound
above 32 and are thus unreachable at any width the memory budget allows, while 58 are undecided
only by horizon. No count of negative verdicts in this section is a count of surviving words.
The sieve closes words; it reaches no period, and period four in particular is untouched.

**The undecided split, and what a deeper push needs.** The sweep ran 11,276 exact cones at
widths 14, 18, 22, 26, 30, 32, 33 and 34 (horizon `K - 2`), every rotation of every word
through `K = 26` and above that the canonical rotation and the rotation with the most certified
residues at 26, in 25,528 s of wall clock; the median run at `K = 34` took 63 s at a peak
resident size of 13.6 GB, and a single run at `K = 38` needs 192.5 GB in the dense
representation, so no wider cone was run. The 25 undecided words whose width-8 seed lower
bound exceeds 32 (last disagreement 35 to 1139) are, as a property of this horizon and not of
the words: `1^1 0^7`, `1^1 0^9`, `1^3 0^1`, `1^3 0^12`, `1^3 0^13`,
`1^3 0^14`, `1^5 0^3`, `1^5 0^8`, `1^5 0^9`, `1^5 0^10`, `1^5 0^11`, `1^5 0^13`, `1^6 0^2`,
`1^7 0^3`, `1^7 0^4`, `1^7 0^6`, `1^7 0^7`, `1^7 0^8`, `1^7 0^9`, `1^7 0^10`, `1^7 0^11`,
`1^7 0^12`, `1^7 0^13`, `1^7 0^15`, `1^8 0^3`. The other 58 have lower bounds of at most 32 and
are undecided only because the horizon ended; the best rotation of each certifies most residues
already (`1^8 0^21` has 20 of its 21 zero residues certified at `K = 34`), and among them are
`1^1 0^b` for `b = 16..21`, whose `a = 1` shape, depth `p + 16` on the rotation `0^(b-1) 1 0`,
predicts depths 33 to 38, one to six past the horizon. A wider cone is the direct next step for
this group and pointless for the first. Wider means a different representation of the
per-layer reachable sets, bit-packed or an automaton, not more memory; the `K <= 34` ladder is
complete and is not to be rerun. The docstring of `attractor_selection.py`, which said that
under `0111` the seed selects one of two attractors, was stale against section 9, the
prefilter's stage 2 and the script's own output, all of which give a single attractor with
eventual value 0; it was corrected on 2026-10-01 with the measurement unchanged.

## 16. The cone as a refutation: eighty of the 166 swept residual words closed, and the memory ceiling was never the obstacle

Dated 2026-10-01. Computations `cone_sat.py`, `cone_sat_sweep.py`,
`cone_sat_crosscheck.py` and `cone_sat_proofcheck.py`; artifacts `cone-sat-gate.json`,
`cone-sat-stage-a.json`, `cone-sat-stage-b.json` and `cone-sat-crosscheck.json`.

Section 15 closed twenty-two of the 166 residual words `1^a 0^b` and left fifty-eight
undecided only because their certified depth sat above the enumeration's horizon of 32.
`reach()` decides zero-residue constancy by enumerating the reachable set of width-`K`
prefixes, at `2^K` cost: `K = 34` needs 13.6 GB and about 65 seconds per run, and
`K = 38` would need 192 GB. The conclusion drawn there, that a deeper push needed a
bit-packed or automaton representation of the layer sets, was wrong. The representation
was never the obstacle; the quantifier was.

**Constancy is a refutation.** The value `x_1(t)` depends on the right row only through
its cells `1..t+1`, so a CNF over those cells and the driven updates, with `x_1(t) = v`
asserted, is unsatisfiable exactly when no infinite right row has `x_1(t) = v`. An UNSAT
is therefore the same universal statement the cone makes, and it is the mechanism of
Lemma (U) of `d1b46183d52efcfe`, an UNSAT free-initial-row cone yielding an exclusion,
applied here to zero-residue constancy rather than to masks. The formula has `O(t^2)`
variables, about 1,830 at `t = 60`, so the depth stops costing memory altogether. One
formula built to `T_max` answers every `t <= T_max`, because cells beyond `t + 1` cannot
influence `x_1(t)`, and one query per time suffices: the empty seed is itself a row, so
a certified value can only be the empty seed's eventual value on that residue.

**The encoder is generated, not written.** Clauses come from the eight rows of the local
rule's truth table, one clause per neighbourhood blocking the wrong output. The gate
compares the solver's reachable `x_1` value sets against `reach()` over seven words and
two rules at every time through horizon 14, with no mismatch. The gate is not vacuous:
the solver finds exactly one single-valued time for `01111111`, `t = 12` with value 0,
which is section 14's certificate, and an encoder mutated to use rule-90 clauses against
rule-30 enumeration mismatches at precisely that time.

**The twelve single-implementation closures of section 15 now carry two.** Those twelve,
at certified depths 27 to 32, were recertified by refutation at exactly the cone's depth
and value in every case, in 0.9 seconds in total against 65 seconds and 13.6 GB for each
enumeration run. The agreement is both the encoder's check in the depth band that
matters and the measurement that settles the cost question.

**Fifty-eight more residual words are excluded as eventual centre columns.** They close
at certified depths 33 to 120, each with every zero residue certified modulo `P = p`, and
the sweep goes from twenty-two excluded words to eighty of its 166, and with section 14's `01111111` the family stands at 81 of 168. By exponent the new closures are
`b = 7, 16..21` at `a = 1`; `b = 16, 18..21` at `a = 3`; `b = 7, 9..11, 13..21` at
`a = 4`; `b = 12..21` at `a = 5`; `b = 14..21` at `a = 6`; `b = 12, 13, 15..21` at
`a = 7`; and `b = 2, 17..21` at `a = 8`, with nothing new at `a = 2`, whose band
section 15 had already completed. The deepest are `1^1 0^7` at 114 and `1^5 0^12`
at 120. Depth is not monotone in either exponent and no formula covers the
set, which is the same non-monotonicity section 14 found at `b = 1` between `L = 7` and
`L = 8`, now visible across the family.

**What each closure rests on.** Four independent computations. The refutation itself, by
CaDiCaL. Direct simulation of every certificate over all 2^10 seeds plus wide and
structured seeds, for twenty periods past the certified depth, with no mismatch. The
twelve stage-A agreements with the enumeration engine. And a re-refutation of every one
of the 58 certificates by Kissat404, Glucose42 and Minisat22, codebases distinct from
CaDiCaL: 58 of 58 confirmed, with no solver returning satisfiable where CaDiCaL returned
unsatisfiable. That cross-solver agreement is evidence against an implementation bug
rather than a proof object, and the kill path was checked to fire, returning satisfiable
under all three solvers both for a deliberately flipped certificate value and for a
depth at which both values are reachable.

**The proof route this tree prefers does not work here, and that is a result about the
tooling.** An UNSAT in this repository is normally made checkable by a DRUP proof
replayed by `p1-period2-invariant/verify_drup.py`, as in `r30-m2p-cycle-length-unsat`;
`drat-trim` is not installed. Two obstacles were found. The target has to be added as a
unit clause rather than passed as an assumption, because under assumptions CaDiCaL's
final conflict carries the negated assumption instead of the empty clause. Even then,
for the certificate at `01111111` and depth 12, all 133 lemma additions in the emitted
proof check as reverse unit propagation while the concluding empty clause does not
propagate to a conflict against the retained database, so the checker rejects the proof.
The refutations here are consequently solver-confirmed across four implementations and
not proof-checked, and the attempt is kept as `cone_sat_proofcheck.py` so the next
reader does not repeat it.

**What the remaining verdicts say.** Of the 166, eighty are excluded and the rest are
bounded by the run rather than by the words. Fifty-four have no residue-constant period
at `P <= 32`, a property of that bound. Thirty-two are undecided to depth 120, and nine
of those are excluded from this technique for recorded reasons rather than by depth:
seven have finite seeds disagreeing on a residue and so admit no uniform certificate at
any depth, `0111` has none below depth 524, and `1^6 0^7` none below 12942. A push of
the remaining twenty-three to depth 400 was started and abandoned without completing a
single word, since a word that does not close early costs a full sweep of satisfiable
queries over every rotation at quadratically growing formula size; it contributes
nothing and no verdict here rests on it. As in section 15, only a closure is a statement
about a word, and the sieve still reaches no period: period four is untouched, and
`0001`, `0011` and `0111` remain members of the family that it does not close.

## Reproduction

```sh
cd experiments/rule30/driven-halfline-settling
uv run python controls.py                            # V1, V2 harness controls
uv run python census_settling.py                     # C1, ~12 min
uv run python census_forgetting.py --pmin 2 --pmax 5 -T 2048 --wbits 12
uv run python census_forgetting.py --pmin 6 --pmax 8 -T 2048 --wbits 12 --nsample 256 \
  --json census-forgetting-sampled.json
uv run python census_settling_seeded.py --pmin 2 --pmax 4 -T 8192 --wbits 12
uv run python census_settling_seeded.py --words 00000001,00000011,00000101,00011101,\
00011111,00111101,00111111,01111111 -T 8192 --wbits 12 --json census-settling-seeded-p8.json
uv run python census_settling_seeded.py --words 0001,0011,0111 -T 8192 --wbits 16 \
  --rules 30 --json census-settling-seeded-w16.json
uv run python census_settling_seeded.py --words 00000101,00011101,00111101 -T 8192 \
  --wbits 12 --rules 30 --max-examples 4096 --json census-settling-seeded-p8-slow.json
uv run python density_and_latch.py                   # C3, C4
for j in 10 14 16 18 20; do uv run python shield_certificate.py \
  --words 0001,0011,0111,01,001,011 -j $j --rules 30,210,90 \
  --json shield-certificate-j$j.json; done
uv run python recheck_witnesses.py
uv run python recheck_p8.py                          # the 22 non-surviving period-eight words
uv run python settling_certificate.py --words 0001,0011,0111 --js 10,12,14 \
  --rules 30,210,90 --json settling-certificate.json
uv run python settling_certificate.py --words 0001,0011,0111 --js 16,18,20 \
  --rules 30 --json settling-certificate-j16-20.json
uv run python shield_structure.py --js 10,12,14 --json shield-structure.json
for w in 0111 0011 0001; do uv run python attractor_selection.py --word $w \
  --wbits 12 --json attractor-selection-$w.json; done
uv run python capture_onset.py --words 0111,0011,0001 \
  --widths 4,6,8,10,12,14,16,18,20 --json capture-onset.json
uv run python spatial_certificate.py --words 0111,0011,0001 --js 6,8 \
  --rules 30,210,90 --json spatial-certificate.json
uv run python invasion_front.py --words 0111,0011,0001,1111,01 -W 10 -T 600 \
  --json invasion-front.json
uv run python factor_complexity.py --word 0111 -W 10 -T 600 --warmup 300 \
  --ks 4,6,8,10 --bands 1,9,33,129 --json factor-complexity.json
uv run python boundary_language.py --word 0111 -k 4 -W 12 --json boundary-language.json
uv run python anchored_language.py --json anchored-language.json
uv run python adjacent_periodicity.py --words 0111,0011,0001 \
  --widths 10,12,14,16,20,24,32 --ks 1,2,4,6 --json adjacent-periodicity.json
uv run python adjacent_periodicity.py --words 0111,0011,0001 --widths 12,14 \
  --ks 1,2 --sample 20000 --json adjacent-periodicity-exhaustive.json
uv run python adjacent_periodicity.py --words 00000001,00000011,00000101,00011101,\
00011111,00111101,00111111,01111111,001 --widths 10,12 --ks 1,2 --sample 4096 \
  --json adjacent-periodicity-other-periods.json
uv run python adversarial_seed_search.py -W 48 -T 2400 --warmup 1200 \
  --climb-steps 400 --wide 20000 --json adversarial-seed-search.json
uv run python cone_certificate.py -K 24 --widths 12,13,14,15 --json cone-certificate.json
uv run python tables.py
uv run python residual_word_sieve.py --T1 8192 --T2 2048 --wbits2 10 --maxP 24 \
  --Ks 20,24,26 --json residual-word-sieve.json
uv run python run_night_sieve.py                     # ~7 h, 22 GB, K <= 34; writes generated/
uv run python verify_night_closures.py               # checks the 22 closures
uv run python cone_sat.py --gate-K 16                 # encoder gate
uv run python cone_sat_sweep.py --stage a             # recertify the deep twelve
uv run python cone_sat_sweep.py --stage b --horizon 1000000 --Tmax 120 \
  --maxP 32 --json cone-sat-stage-b.json
uv run python cone_sat_crosscheck.py                  # Kissat, Glucose, Minisat
uv run python verify.py                              # writes verification.json
```
