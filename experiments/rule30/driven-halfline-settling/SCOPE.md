# Pre-registration: settling and forgetting of the right driven half-line on the centre's zero set

Dated 2026-09-30. Written before any number produced in this directory was read.
Landing directory for the boundary-driven half-line decomposition of P1.

## 0. Objects

Rule 30 is `x' = p XOR (q OR r)`, i.e. `x_i(t+1) = x_{i-1}(t) XOR (x_i(t) OR x_{i+1}(t))`.
For a finite row with support in `[-a, b]` write `c_t = s(t, 0)`, `r_t = s(t, 1)` and
`Z(c) = {t : c_t = 0}`.

The **right driven half-line** `RHP(R, c)` is the dynamics on `x >= 1` with the boundary
column `x_0(t) = c_t` imposed and initial data `R` on `x >= 1`. Its column-1 trace is
`rho_R(c)`. The half-line needs only `x_0` as its left neighbour, so `RHP(R, c)` is
determined by `(R, c)` with no free boundary.

**Settling.** `rho_R(c)` restricted to `Z(c)`, read in increasing time order, is eventually
periodic.

**Forgetting.** For finite `R`, `rho_R(c)` and `rho_empty(c)` agree from some time on.
The weaker form used here is forgetting **on `Z(c)`**: they agree on `Z(c)` from some time on.

## 1. The chain that is already catalogued, and the direction it does not give

Verified in `data/research-metadata/rule30_research_db.jsonl` before this document was written:

* `c4526cb8dfb7eb13` (proved): for finite-support `y` and eventually periodic `c` satisfying
  the nondegeneracy hypothesis, the driven left half-plane's column `-1` is not eventually
  periodic. Scope notes it holds equally for Rule 90, so it is a limitation theorem.
* `r30-gap-pin-biconditional-eventually-periodic` (proved): for an eventually periodic centre,
  column `-1` is eventually periodic **iff** `r|Z(c)` is.
* `73a5bb062873a7de`, `23894e5200c348d9` (both proved): the zero-set settling statement at the
  actual singleton centre (R1) is **logically equivalent to P1**, not a reduction of it.
  `23894e5200c348d9`'s own note: under R1's hypothesis its conclusion is false, so the zero-set
  obligation can only be contradicted, not discharged, by any property of the centre or the
  right half-plane alone.

Write (S) for the drive-universal statement *every finite `R` and every eventually periodic `c`
of period `>= 2` give a settling `rho_R(c)`*. The chain gives **(S) => P1**. It does **not** give
the converse. The converse needs each swept periodic word `c` to be *realisable* as the eventual
centre column of some finite seed, i.e. a finite left part `L` whose driven left half-plane's
column `-1` is consistent with `l_t = c_{t+1} XOR (c_t OR r_t)`. No catalogued record supplies
that, and `experiments/rule30/lock-driven-halfline/PREREG.md` recorded the same caveat in advance
on 2026-09-07. Any claim here that a non-settling drive refutes P1 is therefore out of scope, and
is pre-registered as inadmissible.

`974154e19d50eaf0` (conjectured) is the catalogue's existing record of the general settling
assertion. New records from this directory attach to it by `correction_links` rather than
duplicating it.

## 2. What the 2026-09-07 arm already measured

`experiments/rule30/lock-driven-halfline/` swept all 69 primitive nonconstant necklaces of
period `2..8` with `R = empty`, `T = 50000`, and found 58 with no eventual period `<= 4096` for
the **unrestricted** column-1 trace; Rule 90 gave 69 of 69. `deep.log` records, for `w = 01` at
`T = 100000`, no period `<= 20000` for the driven column `-1`, ones on the centre's zero set out
to `t = 99992`, and density `0.2145` of ones on that zero set.

By the pin biconditional this already indicates that `rho_empty(01)|Z(01)` does not settle at
measurement strength. Period `2` is therefore expected, before any number in this directory is
read, to be out of reach of the settling route. A census launched from this directory's harness
was started on 2026-09-30 before this document existed; it is corroboration of that expectation,
not its source.

## 3. Pre-registered computations

**C1 (settling census).** For every primitive nonconstant necklace `w` of period `p = 2..8` and
every phase of `w`, with `R = empty`, evolve to `T = 2^16` and test eventual periodicity of the
column-1 trace restricted to `Z(c)`, minimal period searched to `Qmax = max(512 p, 4096)` and
accepted only when the tail holds at least 10 full repetitions after a 20% transient. A failure
to find a period is reported as "none `<= Qmax` at `T`", never as aperiodic. Run identically for
Rule 210 and Rule 90.

**C2 (forgetting census).** For every `(w, phase)` of C1 and 2000 random finite `R` of width
`<= 12`, record the last time `rho_R` and `rho_empty` disagree on `Z(c)`, the late-window
disagreement frequency on `Z(c)` over the final quarter of `[0, T)`, and the drift of the
leftmost disagreeing column. Run identically for Rule 210.

**C3 (density).** Lower density of ones in each of columns `1..8` of `RHP(empty, c)` for the
words of C1, Rule 30 against Rule 210.

**C4 (blocking).** Exhaustive search over half-lines of width `<= 10` for a leftward path of
`q = 0` sites carrying a difference to column 1, Rule 30 against Rule 210.

## 4. Controls, asserted before any number is read

* **V1.** Driving the Rule 30 half-line with the true singleton centre column must reproduce the
  true singleton columns `1, 2, 3` bit for bit. Failure invalidates the harness.
* **V2.** The same for Rule 210 and Rule 90 with their own singleton centres. The Rule 210 and
  Rule 90 singleton centre columns must be eventually constant, and the Rule 210 half-line from
  the empty seed under `c = 1 0^inf` must reproduce `rho = [t = 2^k - 1]`.
* **V3.** Rule 210 is the admissibility control required by
  `docs/rule30/REFERENCE/ATTACK-REFORMULATION.md` section 1: it shares the latch and the
  non-injective inverse pair map with Rule 30 and has an eventually constant singleton centre.
  Any lemma offered here as a closing step must fail for Rule 210. Rule 90 is retained as the
  linear control only.
* **V4.** A corrupted-input control in `verify.py`: perturbing one bit of a recorded trace must
  make the check fail.

## 5. Gates, with the branch each failure closes

* **G1.** If some Rule 30 `(w, phase)` gives a `rho_empty|Z` with no period `<= Qmax` at
  `T = 2^16`, then (S1), and hence (S), is false at measurement strength for that word. The
  drive-universal decomposition is closed for that period and the obstruction is recorded with
  its witness. This does **not** refute P1 (section 1).
* **G2.** The per-period table is the deliverable of C1: a period `p` remains reachable by this
  route only if **every** `(word, phase)` of period `p` settles. Any word with `period_Z = None`
  removes its period.
* **G3.** (S2) is refuted for a `(w, R)` pair when the disagreement set on `Z(c)` is not finite:
  a stable positive late-window disagreement frequency counts, not only a growing one. Rule 210
  must show persistent disagreement.
* **G4.** The density lemma must fail for Rule 210 and the blocking lemma must hold for Rule 30;
  a finite Rule 30 witness of leftward transmission at width `<= 10` refutes the mechanism
  hypothesis.
* **G5.** No lemma that also holds for Rule 210 is written as a closing step, per the
  admissibility test.

## 6. Out of scope, recorded in advance

R1, LE, frame consistency, SEP, RW, cap18, masks, measures, period three; censuses beyond the
sizes stated in section 3; any inference from a non-settling drive to the existence of a finite
seed with a periodic centre; any treatment of a measurement as a proof.

## 7. Dated corrections and deviations

2026-09-30, after the runs. Recorded here rather than by rewriting the text above.

* Section 2's last sentence says the corroborating census "was started from this
  directory's harness". It was not: it was a scratchpad script importing
  `experiments/rule30/lock-driven-halfline/driven.py`. Its verdicts were superseded by
  `census_settling.py` in this directory before anything was written up, and only the latter
  is reported.
* Section 3's `Qmax` is not the bound the acceptance rule actually enforces. Requiring the
  tail to span at least 10 full repetitions stops the search at
  `q_eff = min(Qmax, floor(0.8 n / 10))` where `n` is the length of the tested sequence, so
  the honest statement of a negative is "no period `<= q_eff` with preperiod at most `0.2 T`".
  `q_eff` is reported per row and the raw `Qmax` is not used as a bound anywhere in
  `RESULTS.md`.
* C2 was run as an exhaustive sweep of all `2^12` seeds of width at most 12 for period
  `2..5` and as 256 seeds drawn uniformly at random (seed 20260930) for period `6..8`, both
  at `T = 2048`, rather than the pre-registered 2000 random seeds at an unstated horizon.
* Two computations are post hoc and were not pre-registered: **C2b**, the seeded settling
  census (does `rho_R(c)|Z(c)` settle for each finite `R` in its own right, which is (S)
  itself and does not require forgetting), and **C5**, the robust shield certificate. C2b is
  the computation the gates should have named: G2 as written tests only the empty seed.
* C4 was run as the exhaustive 8-entry local latch table for each rule in the family
  together with the C2 leftward-transmission witnesses, not as the pre-registered path
  search over half-lines of width at most 10. The local table decides the question the path
  search was to answer, and decides it for every width.
* 2026-10-01, post hoc and not pre-registered: the exact-cone computation
  `cone_certificate.py` (RESULTS.md section 14). It replaces the free-exterior automaton's
  guessed exterior by the actual cells of every prefix, so its reachable sets are exact over
  all infinite right rows within the horizon. The 2026-09-30 reading of the `0111` forgetting
  onset as bounded, drawn from 4,096 sampled seeds at widths 14 to 20, is withdrawn: the
  exhaustive maxima at widths 14 and 15 are 460 and 520, above the width-12 value 404.
* 2026-10-01, post hoc and not pre-registered: the sieve of the 168 residual words
  `1^a 0^b` (RESULTS.md section 15). `residual_word_sieve.py` carries its own
  pre-registration in its module docstring, committed before the run, including the
  three-outcome scheme and the rule that only a CLOSED verdict is a statement about a
  word. Two criteria there are generalizations of section 14 rather than repetitions
  of it: every zero residue must certify, not the first one, and the modulus is a
  multiple `P = k p` of the drive period, which section 2's hypothesis permits and the
  census at `001` requires. The section 14 sentence calling `1^4 0^1` a non-settling
  word is withdrawn; it settles at `P = 2p` and is obstructed by several attractors
  instead. Twelve of the twenty-two closures rest on one exact cone implementation
  plus a simulation replay, not on two, and are marked as not independently
  reproduced.
* 2026-10-01, post hoc and not pre-registered: the refutation engine (RESULTS.md
  section 16). `cone_sat.py` carries its pre-registration in its module docstring,
  committed before the sweep, with the encoder gate and the three controls as kill
  conditions. The section 15 reading that a deeper push needed a bit-packed or
  automaton representation of the layer sets is withdrawn: the cost was the
  quantifier, not the representation, and refutation recertified the twelve deepest
  enumeration closures in 0.9 s against 65 s and 13.6 GB each. The 58 new closures
  are solver-confirmed across four implementations and are NOT proof-checked; the
  DRUP route this tree uses elsewhere fails on these formulas and the attempt is kept
  as `cone_sat_proofcheck.py`. A push of the remaining twenty-three closable words to
  depth 400 was abandoned without completing a word and supports no claim.
