# Billion-scale distinguisher battery: pre-registration

**Frozen 2026-09-24, before any 10^9-bit statistic was read.** Deviations are
recorded as an explicit `DEVIATIONS` section appended at the bottom, never by
rewriting the text above.

## 0. Why this arm exists

Four sharp statistics about the Rule 30 centre column have each been measured on
a prefix that is a small fraction of the data already sitting in this
repository. The published billion-bit column
(`experiments/attack-series/frontier_attack/a20_deep_simulation/ref/wdr_billion.bin`,
sha256 `15858d84...4229612`, 125,000,345 bytes, payload at offset 239, MSB-first,
1,000,000,848 bits) has been cached and checksum-verified since 2026-08-30.
Nothing here regenerates the column; generation is ~48 days on this machine and
is pointless when the data is present.

This arm extends the statistics to the full cache and, where the earlier
registration was defective, re-registers rather than inheriting.

**Cache validation, performed before any statistic.** The payload's first 29
bits equal the known witness `11011100110001011001001110101`; the payload with
each byte bit-reversed is byte-identical, over its whole 1,048,576-byte length,
to `experiments/rule30-subword-extended/rule30_center_8388608.bin`, which was
produced by a different generator; and it likewise matches
`a18_cryptanalysis/seq/rule30.npy` over 2^18 bits. Three independently produced
caches agree. Every tool below reads the bit-reversed payload, so the on-disk
format is the one the existing verified tools already consume.

## 1. What the a18 registration got wrong, and what is repaired here

`RESULTS-p1-autocorrelation-period-exclusion.md` §3 already records, against its
own arm, that both autocorrelation power controls are defective:

* `rule90` at lag 1 is a hand-constructed delta array whose `z(1) = (T-3)/sqrt(T-1)`
  is pure arithmetic. Nothing in the analysis path can make it fail.
* `period_1048573` has mismatch count `D = 0` by construction, likewise a constant.
* Both sit 475x and 508x past the `z ~ 5.7` decision boundary.
* A Sturmian word was registered as a NEGATIVE control and fires at 260,436 of
  524,288 lags, correctly, because it is highly structured.

A control that cannot fail measures nothing, and the a18 arm's own decision rule
therefore reads **INCONCLUSIVE**, not "no bias". Re-running the same controls at
10^9 would reproduce the defect at greater expense.

**Repair.** Every power control below is placed at ~1.2x its decision threshold,
is generated as data, and is pushed through the byte-identical analysis path as
the object. Each can fail.

A second, quieter defect is repaired. The a18 ledger counts `3 statistics x 6
prefix lengths = 18` hypotheses for the Berlekamp-Massey test. Those six prefixes
are **nested**: `L(2^10)` is determined by a prefix of the data that determines
`L(2^18)`, and `D(n)` at one length is a sub-sum of `D` at the next. They are not
18 independent hypotheses, and inflating `N` makes a Bonferroni threshold more
conservative in exactly the direction that flatters a null. Here the profile is
reported at every checkpoint but **only the terminal depth enters the ledger**.

A third is repaired by restatement rather than by measurement. The a18 statistic
`D(n) = (1/n) sum_{m<=n} (L(m) - m/2)` satisfies, identically for even `n`,

```
sum_{m<=n} (ceil(m/2) - m/2) = n/4      =>      D(n) = 1/4 - Sdef(n)/n
```

with `Sdef(n) = sum_{m<=n} (ceil(m/2) - L(m))` a non-negative integer. So
`D = 0.25` says only that the profile is the exact staircase `L(m) = ceil(m/2)`;
it is an integer indicator divided by `n`, not a statistic with a spread. The
a18 output confirms this: `D = 0.250000` at every checkpoint for `rule30`,
`bern51`, `lag1000`, `copy1000` and all twenty i.i.d. seeds, departing only where
`Sdef > 0` (`rule30` at `n = 65536`, `Sdef = 6`). `Sdef` is registered in its
place. This is a reporting repair, not a new hypothesis.

## 2. Object and streams

`c = (c_t)`, the lone-seed Rule 30 centre column, OEIS A051023.

| id | stream | role |
|---|---|---|
| `rule30` | the cached centre column | the object |
| `ac_iid_00..02` | i.i.d. Bernoulli(1/2), 10^9 bits, seeds 31415926+s | autocorrelation null band |
| `ac_boundary` | period 499,999,993 corrupted i.i.d. at `delta` | autocorrelation power control |
| `bm_iid_00..04` | i.i.d. Bernoulli(1/2), 2^26 bits, seeds 20260923+s | BM null band |
| `bm_boundary` | purely periodic, period `N/2 - 5`, odd-weight first period | BM power control |
| `lfsr32` | degree-32 m-sequence | BM saturation control |

**Null seed counts, fixed here.** Three i.i.d. seeds for the autocorrelation
sweep and five for the Berlekamp-Massey profile, not the twenty the a18 arm used.
A full-length autocorrelation sweep costs the same as the object's, so twenty is
twenty times the arm. At `L = 5x10^8` lags the Gumbel location `sqrt(2 ln 2L) =
6.33` is a far tighter prediction than at the 4x10^6 lags where the seed band was
the operative threshold, so the analytic maximum is the headline and the three
seeds are a check on it. This is a deliberate reduction and is stated as one; the
seed band is reported as a three-seed band, never as though it were twenty.

## 3. The tests

### Test A — autocorrelation at every lag to N/2, exactly

`C(h) = sum_t x_t x_{t+h}` with `x = 1 - 2c`, for `h = 1 .. 5x10^8`;
`z(h) = C(h) / sqrt(N-h)`.

`C(h) = (N-h) - 2 M(h)` with `M(h)` the mismatch count, so `C(h)` and `N-h` share
a parity. The blocked float64 error is ~10^-6, so rounding each accumulated value
to the nearest integer recovers the **exact** integer correlation, and the parity
identity then checks all 5x10^8 lags rather than a probe sample. Registered gates,
all three of which abort the run on failure:

1. `C(0) = N` exactly;
2. zero parity violations across all lags;
3. exact agreement with an independent direct mismatch count at 48 spread lags.

Hypotheses: **500,000,000**.

**Registered power requirement.** `ac_boundary` must produce `z(499999993) >= thr`.
Its corruption rate is solved, not guessed, from `z(p) = (1-2 delta)^2 sqrt(N-p)`
at a target `z` of 7.8, about 1.2x the threshold. If the blocking or the rounding
loses power this control fails, and the arm reports INCONCLUSIVE.

### Test B — Berlekamp-Massey linear-complexity profile

`L(n)`, `J(n)` (jump count), `Hbar(n)` (mean jump height), `Sdef(n)`.

**The honest baseline is `n = 2^18 = 262,144`**, which is what the a18 arm
reached, not the `n = 16384` of row 14. The target registered here is
`n = 2^26 = 67,108,864`, a factor of 256; the recurrence is `Theta(n^2)`, so if
that does not complete in budget the arm reports the largest checkpoint actually
reached under criterion (c) below and does not silently cap. Checkpoints are
emitted at every power of two and flushed, so a truncated run is still readable.

Only the terminal depth enters the ledger: `L`, `J`, `Hbar` = **3** hypotheses.
`Sdef` is reported, not tested, for the reason in §1.

**Registered power requirements.**
* `lfsr32`: `L(n)` must equal exactly 32.
* `bm_boundary`: `L(n)` must fall at least 3 below the MINIMUM `L(n)` over the
  five i.i.d. seeds at the same `n`. Construction gives
  `L = k - deg(gcd(S(x), x^k + 1)) <= k = n/2 - 5`; the correction is 0 at
  `n = 2048, 8192` and 2 at `n = 65536`, so an equality requirement would be
  false and the requirement is comparative. The null's own spread in `L(n) - n/2`
  is `O(1)`, so a deficit of 5 is the boundary.

### Test C — subword complexity, a measurement and not a test

`p(n)` for `n = 1..64` and the longest repeated factor `L(N)`, on the dyadic
ladder `N = 2^23 .. 2^29` and at `N = 10^9`. This is an exact deterministic
computation with no null and no threshold, so it contributes **0** hypotheses and
no p-value. It is registered here only so that the exclusion it yields,
`r + q <= max_n p(n) - 1 = N - L(N) - 1`, is not later reported as though a test
had been passed.

Three i.i.d. seeds are run through the identical tool at five ladder points to
give an empirical band for `L(N)`, which is the one comparative statement the
track makes.

**Stated in advance:** `r + q <= ~10^9` is **already public via the prize
announcement** and this track REPRODUCES it. The new content is the exact value
of `L(10^9)` and the shape of `L(N)` across seven octaves against the `2 log2 N`
heuristic, not the exclusion.

## 4. Global correction

```
N = 500,000,000 (test A) + 3 (test B) + 0 (test C) = 500,000,003
```

* **Bonferroni**, family-wise `alpha = 0.05`: per-hypothesis `1.0e-10`, i.e.
  `|z| >= 6.4694`. Headline threshold.
* The Gumbel location for the maximum of `2 x 5x10^8` i.i.d. normals,
  `sqrt(2 ln 2L) = 6.3318`, is reported beside it. The two agree to within 2%, so
  **a maximum near 6.4 is the sample size and not a finding**, and the report must
  say so next to the number.
* Benjamini-Hochberg at `q = 0.05` reported alongside.

## 5. Decision rule

* **NO DISTINGUISHER FOUND** — no hypothesis survives Bonferroni, BH-FDR rejects
  nothing, and BOTH power controls (`ac_boundary`, `bm_boundary`) and the
  saturation control (`lfsr32`) fire as registered.
* **DISTINGUISHER FOUND: <what>** — a hypothesis survives Bonferroni AND survives
  the artifact audit: re-derivation at a different `N`, an off-by-one re-framing
  check, and confirmation that the three i.i.d. seeds produce nothing comparable.
* **INCONCLUSIVE** — anything else, including any power control failing to fire
  or a test not reaching its registered depth.

## 6. Scope limits, stated in advance

**Obstruction H.** Every result here is a statement about a finite prefix. A
finite prefix, however deep, bounds a test's power at that depth and can never
establish randomness, absence of structure, or nonperiodicity as an infinite
statement. This sentence is repeated next to every headline number in the report.

**The period corollary of test A is dominated and must not be cited.**
`RESULTS-p1-autocorrelation-period-exclusion.md` §2 establishes that the band
`z(p) < thr => q > (N - p - thr sqrt(N-p))/2` is strictly dominated by the
subword bound `r + q >= N - L`, which caps no period at all. At `N = 10^9` the
autocorrelation band's boundary sum tops out near `7.5x10^8` while test C forces
`r + q >= 10^9 - L`. The autocorrelation sweep is registered as a distinguisher
measurement only. This has now been rediscovered and re-reported twice; it is
written here so it is not a third time.

**Single-column gate (PATH.md 0.1).** Every statistic here is a functional of
column 0 alone, so overwriting column 0 replaces the input entirely and each
moves by 100%, not `O(1/W)`. The gate passes trivially because these statistics
ARE the column.

**What a clean null buys.** That three standard techniques, at this depth, with
these thresholds and with power controls that could have fired, found no
distinguisher. It does not say the column is random, does not bear on P1 or P2,
and is not independent of the earlier, shallower measurements it supersedes.

## DEVIATIONS

**D1 — the arm's verdict is per-test, not global. Written 2026-09-24 before any
2^25 Berlekamp-Massey row was read.**

§5 as frozen reads "INCONCLUSIVE — anything else, including ... a test not
reaching its registered depth", which taken literally makes a wall-clock
shortfall in Test B drag Tests A and C to INCONCLUSIVE as well. That is the
defect class this arm exists to repair, arriving through a different door: a
verdict determined by something other than the evidence for the claim.

Resolved as follows. **Each test carries its own verdict.** Tests A, B and C
share a ledger, because multiplicity is a property of the family, but they do not
share a failure mode: Test A's power control has nothing to do with whether Test
B reached its depth. A short Test B is reported at the depth actually reached,
with that depth named in every sentence that quotes it, and does not alter the
verdicts of A or C. The arm-level line is the conjunction of the three, stated as
three.

This is written before the numbers are read, which is the only condition under
which resolving it is legitimate.

**D2 — the Berlekamp-Massey boundary control was regenerated at the harvest
depth. Written 2026-09-24, same moment as D1.**

`bm_boundary` was built with period `k = N/2 - 5` for `N = 2^26`, i.e.
`k = 33,554,427`, tiled to `2^26`. The construction's validated property,
`L = k - deg(gcd(S, x^k+1))`, was gated at `n = 2k + 10` — **two full periods** —
and holds only there. At the `2^25` checkpoint `n = 33,554,432 = k + 5`: one
period plus five bits, which cannot pin a degree-`k` recurrence, so `L` would
read `~n/2` and the control would fail by construction rather than by any
property of the analysis. A stream whose period is tied to the terminal depth is
not a control at any shallower checkpoint.

Boundary streams are therefore regenerated at each depth that may actually be
harvested, each preserving `n = 2k + 10`:

| stream | depth `n` | period `k = n/2 - 5` |
|---|---|---|
| `bm_boundary` (original) | 2^26 = 67,108,864 | 33,554,427 |
| `bm_boundary_2p25` | 2^25 = 33,554,432 | 16,777,211 |
| `bm_boundary_2p24` | 2^24 = 16,777,216 | 8,388,603 |

The registered requirement is unchanged in form: at the harvested depth, the
boundary stream's `L(n)` must fall at least 3 below the minimum `L(n)` over the
five i.i.d. null seeds at that same depth. The null seeds run to `2^26` and emit
a checkpoint at every power of two, so a null band exists at every candidate
depth without regeneration.

Measured timings that forced this: under 7-way contention the object reached
`2^23` in 450 s with a ~4.8x cost per doubling, putting `2^26` at ~14 h. The
`2^26` runs are left running; these regenerated streams exist so that a shallower
harvest still has a control that can fail.

**D3 — §1 mischaracterises the a18 arm's verdict. Correction, not a rewrite.**

§1 as frozen says "the a18 arm's own decision rule therefore reads
**INCONCLUSIVE**, not 'no bias'". That sentence was inherited from an earlier pass and
was not checked against `a18_cryptanalysis/cryptanalysis.md` before being
written. Checked now, it is unfair in a way that matters, and the frozen text is
left standing with this correction beneath it rather than edited.

What the a18 report actually records:

* Its headline is **NO BIAS FOUND**, with `min p_raw = 6.214e-6`, `0.627` after
  Bonferroni over `N = 100,838`, and BH at `q = 0.05` rejecting nothing.
* The `lag1000` control failure is **disclosed by the arm itself**, as
  `DEVIATIONS D1`, with the algebra showing why the construction is null:
  `y_t = r_t XOR r_(t-1000)` gives `y_t XOR y_(t+1000) = r_(t-1000) XOR r_(t+1000)`,
  which is uniform, so it destroys the correlation it was meant to plant.
* A corrected control `copy1000` (copy channel, lag-1000 autocorrelation exactly
  0.02) was added **before test 4 was re-scored** and fires overwhelmingly:
  `|z| = 20.74` at exactly lag 1000, adjusted `p = 1.6e-90`.
* `lag1000` is retained in every table as an instructive failure.

The defensible half of the frozen sentence is that the frozen a18 rule says
INCONCLUSIVE when "a power control fails to fire", and `lag1000`, a registered
power control, did not. Reading that rule literally does force INCONCLUSIVE.
Repairing a control that is provably null by construction, disclosing the repair,
and showing the replacement fires by 90 orders of magnitude is a defensible
scientific response to an error in a control rather than a hidden substitution,
and the frozen sentence does not say so.

**What survives unchanged**, because it is the a18 autocorrelation arm's own
self-assessment and not this inheritance: `RESULTS-p1-autocorrelation-period-exclusion.md`
§3 establishes that `rule90` at lag 1 and `period_1048573` are arithmetic
constants independent of the data, sitting 475x and 508x past the decision
boundary, so their kill clause is dead code. That is the defect this arm's
boundary controls repair, and it is a different arm and a different test from the
`lag1000` story above.

**D4 — §4's Gumbel number is arithmetically wrong; the formula beside it is
right.** §4 reads "the Gumbel location for the maximum of `2 x 5x10^8` i.i.d.
normals, `sqrt(2 ln 2L) = 6.3318`". With `L = 5x10^8`, `sqrt(2 ln 2L) =
sqrt(2 ln 10^9) = 6.4379`; `6.3318` is `sqrt(2 ln L)`, i.e. the stated formula
evaluated at `L` instead of `2L`. The code computes the formula, not the typed
number, and reports `6.4379`.

No decision moves. The headline threshold is the Bonferroni `6.4670`, the
observed maximum is `6.1456`, and both candidate Gumbel values sit above the
observation and below the threshold, so the sentence §4 draws from it — that a
maximum near the threshold would be the sample size and not a finding — is
unchanged. Recorded because a frozen number that is wrong stays wrong if it is
only ever quoted from the code.

**D5 — Tests D and E are added to the battery. Registered 2026-09-24, before
either was run on any stream.**

The frozen §3 covers only the autocorrelation sweep, the Berlekamp-Massey profile
and the subword measurement. That silently narrowed the arm: the a18 battery this
one supersedes has four tests, and its correlation-attack statistic (a18 test 2,
`T = 2^20`) and its NIST SP 800-22 block protocol (a18 test 3, `10^6` bits in
`K = 100` blocks) were left at their original depth with no reason given. They
are added here rather than dropped, and this entry is written before either
produces a number.

**Test D — correlation-attack statistic, output-only.** For window length `k` and
lag `Delta`,

```
eps(k, Delta) = (1/2) sum_w | Pr[w, y=1] - Pr[w, y=0] |
```

the maximum over all Boolean `g: {0,1}^k -> {0,1}` of `Pr[g(w) = y] - 1/2`,
evaluated along the orbit. a18's framing guard is inherited unchanged and is not
negotiable: `c_(t+Delta)` is determined by the row-`t` cells in `[-Delta, Delta]`,
so the output window overlaps the target whenever `Delta < k` and only
`Delta >= k` is admissible.

`k in {1,2,3,4,6,8}`, as a18, so the statistic is comparable.
`Delta in {k..32} union {64,128,256,512,1000,1024,2048,4096,65536,2^20,2^24}`.

**The `Delta` grid is REDUCED from a18's `{k..128}` and the reduction is
deliberate.** Each `(k, Delta)` is one pass over `10^9` bits; a18's grid is 780
pairs and, across the object, a power control and the null seeds, does not fit in
the wall clock this arm has. The dense band is cut at 32 instead of 128 and the
far band is extended by three decades, which trades lags where consecutive values
are nearly the same statistic for lags a decade apart that a18 never reached.
`Delta = 1000` is added because a18's own `DEVIATIONS D2` records that its grid
has a gap there, which is where its corrected control's planted correlation sat;
covering it is a repair, and it is registered here before data rather than
appended after, which is why it enters the ledger.

Ledger: `sum_k (33 - k) + 11` over `k in {1,2,3,4,6,8}` = **240**.

**Test E — NIST SP 800-22, block protocol.** Identical protocol and identical
implementation to a18 (`test3_nist.py`, reused, not reimplemented), at
`K = 100,000` disjoint blocks of `10^4` bits instead of `K = 100`. Ten p-value
streams, each scored by pass proportion at `alpha = 0.01`, chi-square uniformity
on 10 bins, and KS against `U(0,1)`, plus ten whole-sequence p-values.

The power gain is in the confidence interval, which tightens as `sqrt(K)`:
NIST's `1 - alpha +/- 3 sqrt(alpha(1-alpha)/K)` goes from a18's
`[0.9602, 1.0198]` to **`[0.98906, 0.99094]`**, a band 22x narrower.

Ledger: 10 streams x 3 meta-tests + 10 whole-sequence = **40**.

**Revised global ledger.**

```
N = 500,000,000 (A) + 3 (B) + 0 (C) + 240 (D) + 40 (E) = 500,000,283
```

Bonferroni at family-wise `alpha = 0.05` gives `|z| >= 6.46695`, against
`6.46695` for the frozen `N = 500,000,003`. **Adding 280 hypotheses to a ledger
of `5x10^8` moves the threshold by under `10^-5`**, which is worth stating
plainly: at this scale the autocorrelation sweep sets the correction and every
other test in the battery is free.

**Power controls, calibrated before the object is run.**

* Test D: a copy channel `y_t = y_(t-1024)` with probability `q`, else a fresh
  fair bit, giving a planted lag-1024 correlation of `q`. `Delta = 1024` is in
  the grid, so unlike a18's `copy1000` this control can be detected by the
  registered grid rather than only by a supplementary check outside the ledger.
  **`q` is not guessed.** `eps` is a maximum over `2^k` terms and has no closed-form
  null, so the i.i.d. seeds are run FIRST, the operative threshold is taken as
  their maximum `eps` per `(k, Delta)` scale, and `q` is then set so the control
  lands at roughly `1.2x` that threshold. The object is run only after `q` is
  fixed. Calibrating a control on the null and then reading the object is the
  correct order; calibrating it on the object would not be.
* Test E: `bern51`, i.i.d. Bernoulli(0.51), which must be rejected by monobit and
  by cumulative sums, as a18 registered it.

**Decision rule** for D and E is §5 unchanged, and by D1 each carries its own
verdict.

**D6 — D5's own control rule is too weak, and a corrected control is added.
Written 2026-09-24, from the null files, before any Test D value for the object
was read.**

D5 specifies the Test D control as `1.2x` the null maximum "per `(k, Delta)`
scale". Run as written it gives, at `k = 1, Delta = 1024`:

```
null eps per seed   2.841e-05   5.904e-06   3.147e-05
per-cell threshold  3.147e-05   ->  q  = 7.554e-05,  target eps 3.777e-05
```

The three seeds at that single cell span a factor of **5.3**. A control placed
`1.2x` above the maximum of three draws that scattered is inside the noise of
its own calibration, so whether it fires is close to a coin toss. That is the
same defect class this arm exists to repair, in the opposite direction: a18's
controls could not fail, and this one cannot reliably succeed. Either way the
control is not measuring the analysis path.

The error is in the word "cell". `eps` is a maximum statistic and the operative
threshold for a detection claim at window length `k` is the maximum over the
whole `k` row, across every registered `Delta` and every seed, not over one
cell. At `k = 1` that is `4.604e-05`, ABOVE the `3.777e-05` the registered rule
targets, so the registered control is calibrated to land below the very
threshold it would have to clear.

A second control is therefore added, `corr_boundary2`, with

```
family-wide k=1 threshold  4.604e-05  ->  q2 = 1.105e-04,  target eps 5.525e-05
```

`q2` is a function of the three null JSON files alone, computed and written to
`corr_out/calibration2.json` while the object's run was still in progress and
its output unread.

Both controls are reported. The registered `corr_boundary` stays in the tables
whatever it does, as a18 keeps its null `lag1000`: if it fails to fire, that is
a fact about the registered rule, and by §5 it makes **Test D INCONCLUSIVE**
regardless of what `corr_boundary2` does. A corrected control demonstrates the
method has power; it does not retroactively repair a registration.

**D7 — both controls failed, and a fixed multiplier is the wrong rule for `eps`
at any factor. Written after both controls returned and after the object was
read; it changes no verdict.**

```text
control       q          target eps    realised eps   realised/target   clears?
corr_boundary   7.554e-05   3.777e-05     3.133e-05        0.830          no
corr_boundary2  1.105e-04   5.525e-05     4.309e-05        0.780          no
```

Neither control misbehaved. Both landed within 0.8 s.d. of their own targets,
which is ordinary. The rule is what failed, and one number says why.

At `k = 1`, `eps = (1/2)(|d0| + |d1|)` where each `d` is a difference of two
proportions over about `N/4` counts, so `Var(d) ~ 0.5/N` and

```
sd(eps) ~ (1/2) sqrt(2) sqrt(0.5/N) = 1.581e-05   at N = 10^9
family-wide k=1 threshold                4.604e-05
sd as a fraction of the threshold             34%
```

A control placed at `1.2x` a threshold whose own sampling s.d. is 34% of it has
roughly a coin's chance of clearing, and that is true at `1.2x` for any
threshold. D5 and D6 both applied a fixed multiplier; the multiplier was never
the right shape of rule.

**The replacement rule is variance-based, not a larger guess.** A control must
be placed at `threshold + 3 sd(eps)`, i.e. `9.347e-05`, which with the two
measured `realised/target` ratios (mean `0.805`) needs `q3 = 2.323e-04`.
`corr_boundary3` is run once at that amplitude. This is a third control, not a
third attempt at the same one: the first two differ from each other only in the
threshold fed to a fixed multiplier, and this one replaces the multiplier.

**It cannot change Test D's verdict.** §5 keys INCONCLUSIVE to the REGISTERED
control, `corr_boundary`, which failed; D6 committed to that reading before the
object was read and it stands. `corr_boundary3` answers a different and
narrower question that would otherwise be unanswerable from this arm: whether
the `eps` pipeline can detect a planted correlation at all, or whether it has no
power at this depth. Distinguishing a mis-calibrated control from a powerless
method is worth one run; tuning a control until it goes green is not, and the
difference is that the amplitude here is derived from the statistic's variance
before the run rather than raised until it clears.
