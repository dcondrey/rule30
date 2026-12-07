# The period-three signature map: no descent measure, one control theorem, a shared target

Date 2026-09-29. Scope `SCOPE.md`; maps and dual cross-check `integer_map.py`
(`integer-map-certificate.json`); exhaustive census `census.py` (`census-24.json`);
local forcing classifier `pin_cascade.py` (`pin-cascade.json`); SAT extension
`sat_bound.py` (`sat-bound.jsonl`, stopped at `n = 25`); independent verifier `verify.py`
(`verification.json`). Outcome class: **negative result for the Rule 30 escape mechanism,
with one proved control theorem and one proved quantitative lemma.** Nothing here closes
period three for Rule 30, P1, P2 or P3.

## 1. The integer maps (proved, computed)

**The period-three core dynamics of both schedules is the pinned wall map `H_c`, and the
zero-tail duals count exactly its accepted phase-zero macros.** With bit `j` of `x` the
cell at distance `j+1` left of the centre, `H_c(x) = (x>>1) XOR (x OR (x<<1)) XOR
c(1-low(x))` with pin `c_t = 1 => low(x_t) = 1 - c_(t+1)` reproduces
`period3_signature.signature_driven_step` on every `x < 2^16`, both schedules, all phases.
For every word `u` over `{0,1,2}` of length at most 12 (531,441 words per schedule) the
number of accepted three-step macros from `I(u) = S(J(u))` under `(001)` equals the
lifetime of the four-branch `001` dual, and likewise for `(011)` with the two-branch dual;
the longest are 16 macros (`001`) and 6 macros (`011`), matching
`r30-tp3-001-residual-lifetime-census`. The Rule 210 map is
`H'_c(x) = (x>>1) XOR (NOT x AND (x<<1)) XOR c(1-low(x))` with pin
`c_t = 1 => low(x_t) = c_(t+1)`; the `x OR (x<<1)` term is the OR of the admissibility
test, so the definition of the map is where (A)-(C) enter, and nothing downstream of it in
this report uses them except section 4.

## 2. Exhaustive census below `2^24` (computed)

**Every start `x < 2^24` dies under both schedules and every phase, for both rules, and the
maximum lifetime `L(n)` over `x < 2^n` grows linearly with slope well above one for Rule
30.** The maxima at `n = 24` are: Rule 30 `001`: 86, 85, 87 (phases 0, 1, 2); Rule 30
`011`: 37, 33, 35; Rule 210 `001`: 35, 37, 36; Rule 210 `011`: 25, 24, 26. For Rule 30
`001` the sequence `L(n)` (phase 0) is 14 at `n = 4..7`, 17, 23, 29 at `n = 8..10`, 41 at
`n = 13..17`, 56 at `n = 18..22`, 86 at `n = 23, 24`; the ratio `L(n)/n` reaches 3.7. For
Rule 30 `011` it is about `1.5 n`. The `001` lifetimes are exactly the first-zero times of
the parity of `H_0^t(x)` along the residue class `t = 2 - phase (mod 3)`, since accepted
`001` dynamics is autonomous `H_0` (appendix (A1) of `RESULTS-CORE-DUALITY.md`); the census
therefore extends the AP-zero check of `r30-tamc-apzero-transfer-routes-fail` from
`x < 2^14` to `x < 2^24` for `p = 3`. A SAT unrolling reproduces the census values at
`n = 17` for all twelve series; at `n = 25` the `001` unsatisfiability proofs for
`T = 87, 86` exceeded 150 s each and the extension was stopped there.

**Every candidate descent measure increases on some accepted transition, most of them at
time zero from a one-digit start.** Bit length rises by exactly one per step (signature-wall
audit (9)). On the 2^24 census the counts of accepted transitions on which the measure
increases are, for Rule 30 `001` phase 0: popcount 42,842,126; number of one-blocks
33,604,307; `v_2(x)` 25,160,780; `v_2(x+1)` 29,355,272; `v_2(x XOR (x>>1))` 20,967,589; with
first counterexamples `x = 1, 6, 3, 1, 1` respectively. No listed measure is a rank for
either schedule or rule.

**After signature entry each Rule 30 pin removes about half of the survivors, the Bernoulli
null.** Before time `n` the survivor count over `x < 2^24` halves exactly at each pin (the
triangular trace bijection). After entry, the measured survival ratios across the pins are
0.486, 0.517, 0.522, 0.505 (`001`, phase 0, times 26-35) and 0.531, 0.500, 0.471, 0.688,
0.455 (`011`, phase 0, times 25-31, small counts). No pin after entry is close to
deterministic for Rule 30; this is a measurement, and it is the reason the local argument
of section 4 cannot be the mechanism.

## 3. The all-ones parity run is bounded by bit length (proved)

**For every `x < 2^n` the parity of `H_0^t(x)` is zero for some `t <= n + (n mod 2)`, and
this is sharp; for Rule 210 the bound is `n`, also sharp.** If the parity is one for
`t = 0, ..., m-1`, left permutivity with the zero wall forces `x_t(1) = 0`, `x_t(2) = 1`,
`x_t(3) = 0`, ... whenever `t + j <= m - 1`; hence `x_0(j) = (j+1) mod 2` for `j <= m-1`.
If `m - 1 >= e(n)`, the least even integer at least `n`, then `x_0(e(n)) = 1` with
`e(n) >= n`, contradicting `x < 2^n`; so `m <= e(n) = n + (n mod 2)`. Sharpness: the
alternating row `I = sum 4^k` is a fixed point of `H_0` with constant parity one; the
truncation `A = sum_(2k < e(n)) 4^k < 2^n` first differs from `I` at position `e(n)`, and by
speed-one left permutivity the two parities agree for `t < e(n)` and differ at `t = e(n)`.
For Rule 210 the forced row is `1^n`, the all-ones row is a fixed point, and the run is
exactly `n`. The census confirms `L(n) = n + (n mod 2)` (Rule 30, witness `0x555555`) and
`L(n) = n` (Rule 210, witness `2^24 - 1`) for all `n <= 24`. This is the constant-centre
exclusion in quantitative form, is column-blind, and is not the statement the attack
brief attributed to `r30-controlled-signature-finite-image-entry`, which proves entry into
the signature image, not a parity zero.

## 4. Pin cascade: the Rule 210 control has a forcing proof, Rule 30 has none (proved)

**Under the schedule `(011)` every finite start of the Rule 210 map dies within `n + 4`
steps, by a local pin cascade; the same cascade forces nothing beyond column one for Rule
30 under either schedule, or for Rule 210 under `(001)`.** For Rule 210 with `c = (011)`
from phase 0 the pins are `x_t(0) = 1` at `t = 1 (mod 3)` and `x_t(0) = 0` at `t = 2`.
Left permutivity `x_t(j+1) = x_(t+1)(j) XOR (1 - x_t(j)) x_t(j-1)` then forces, for all
`t + j` below the lifetime, `x_t(j) = 1, 0` at phases `1, 2` for `j = 0 (mod 3)`; `1, 0`
at phases `0, 1` for `j = 1`; `0, 1` at phases `0, 2` for `j = 2` (the mask is known
because either the pinned cell is one or the nearer cell is zero). Every column carries a
forced one at a time `t <= 2`, while `x_t(j) = 0` for `j >= n + t`; taking `j = n + 2`
gives a pin failure at a time at most `n + 4`. The census gives the exact values
`L(n) = 3 floor((n+1)/3) + 1`, `3 floor((n+2)/3)`, `3 floor(n/3) + 2` for phases 0, 1, 2,
all at most `n + 2`. The verifier confirms the forced pattern on every accepted cell of
every start below `2^14`.

The closure of forced cells is computed for every primitive centre word of period at most
10 (`pin-cascade.json`). **For Rule 210 the cascade closes exactly for the words that
contain `11` cyclically and avoid `00`; for Rule 30 it closes only for the constant word
`1`.** In particular it is open for Rule 30 `(001)` (no forced cell beyond the pins),
Rule 30 `(011)` (one forced zero in column one), Rule 210 `(001)` (one forced zero), and
Rule 210 `(01)`.

**Admissibility.** The Rule 210 outcome of the period-three target is therefore not
"false" but "true, and locally provable for `011`": Rule 210 finite-left rows cannot carry
the centre word `011`, and below `2^24` none carries `001` either. The Rule 210 proof uses
the Rule 210 pin values (the absorbed value 0, property (A) with the opposite sign) to make
the mask observable; the Rule 30 pin values make the mask `x_t(0) OR x_t(-1)` equal to one
exactly when the cell is pinned, which hides column one. Hence period-three core mortality
is a statement whose truth is shared with Rule 210, and any proof of it for Rule 30 is
support under `docs/rule30/REFERENCE/ATTACK-REFORMULATION.md` section 1, not a closing
step; and the proof cannot be local forcing, since section 2 measures the post-entry pins
as fair coins. The attack brief's expectation that the Rule 210 map lacks the escape
property is refuted in the stronger direction.

## 5. What remains (conjectured, open)

**Conjecture.** For Rule 30 and both schedules, `L(n) <= 4n + 2` for `001` and
`L(n) <= 2n + 1` for `011`; verified for `n <= 24` and not a theorem. A proof of either
bound proves the corresponding dual terminates and, with
`r30-controlled-signature-finite-image-entry` and the dual records, excludes that
period-three necklace for finite-left rows; by section 4 the argument must be global in
the initial row, not a cascade from the pins. The `2`-adic immortal point of
`r30-tamc-apzero-transfer-routes-fail` shows the proof must use finiteness, as section 3
does through the first differing position.

## 6. Verification

`verify.py` recomputes, with an explicit cell-list simulator and rule tables, the census
`L(n)` for `n <= 12` on all thirteen series, the recorded longest witnesses at `n = 24`,
the all-ones run law, the Rule 210 `011` forced pattern and `n + 4` bound below `2^14`,
the dual-lifetime agreement through word length 6, the pin-cascade classification, and the
SAT rows; a census file with one altered `L(n)` and one with an altered witness are
rejected. `verification.json` records status, control outcomes and the SHA-256 of every
document, script and artifact.

```sh
uv run --no-project python experiments/rule30/tp3-termination-signature/verify.py
```
