# No distinguisher at 10^9 bits, from four techniques, with controls that could fail

Status: **a distinguisher-absence measurement at the full depth of the cached
column, superseding the a18 arm's numbers rather than independently confirming
them. Obstruction H applies to every number below: a finite prefix bounds a
test's power at that depth and can never establish randomness, absence of
structure, or nonperiodicity as an infinite statement.**

Pre-registered in `experiments/rule30/PREREGISTRATION-billion-scale-battery.md`,
including six DEVIATIONS, four of which record defects in that registration
found after freezing and left standing with corrections beneath them.

Nothing here regenerates the centre column. The cached Wolfram Data Repository
billion-bit file is used throughout; generation would be ~48 days on this
machine and is unnecessary.

## 1. Cache validation, before any statistic

`experiments/attack-series/frontier_attack/a20_deep_simulation/ref/wdr_billion.bin`,
sha256 `15858d84f4902cc61d9d99bff1ce32047ba17fea0422dc421df34cfad4229612`,
125,000,345 bytes, payload at offset 239, MSB-first, 1,000,000,848 bits.

Three independently produced caches agree:

* the payload's first 29 bits are the known witness `11011100110001011001001110101`;
* bit-reversed per byte it is **byte-identical over its whole 1,048,576-byte
  length** to `experiments/rule30-subword-extended/rule30_center_8388608.bin`,
  written by a different generator;
* it matches `a18_cryptanalysis/seq/rule30.npy` over 2^18 bits.

Statistics are taken on the first `10^9` bits, which is the depth the public
prize claim is stated at; the extra 848 bits are left out so the two numbers
describe the same object.

## 2. Verdicts

| test | depth | vs a18 | verdict |
|---|---|---|---|
| A autocorrelation, every lag to N/2 | `N = 10^9`, `5x10^8` lags | 119x lags and 119x length | **NO DISTINGUISHER** |
| B Berlekamp-Massey profile | `n = 2^25` | 128x | **NO DISTINGUISHER** at that depth |
| D correlation-attack `eps(k, Delta)` | `10^9`, 240 hypotheses | 954x length | **INCONCLUSIVE** |
| E NIST SP 800-22, block protocol | `10^9`, `K = 100,000` | 1000x blocks | **NO DISTINGUISHER** |

Each test carries its own verdict, per DEVIATIONS D1: the tests share a ledger,
because multiplicity is a property of the family, but they do not share a
failure mode.

Test C, the subword measurement, is a deterministic computation carrying zero
hypotheses and is reported separately in `RESULTS-subword-complexity-billion.md`.

Global ledger `N = 500,000,283`; Bonferroni at family-wise `alpha = 0.05` gives
`|z| >= 6.46695`. Worth stating once: the autocorrelation sweep contributes
`5x10^8` of those hypotheses and everything else contributes 283, so **adding
the other three tests moves the threshold by under `10^-5`**. At this scale the
lag sweep sets the correction and the rest of the battery is free.

## 3. Test A — exact integer autocorrelation at every lag

`C(h) = sum_t x_t x_(t+h)`, `x = 1 - 2c`, for `h = 1 .. 5x10^8`;
`z(h) = C(h)/sqrt(N-h)`.

```text
stream          max z      min z    over    max|z|          KS   parity
rule30         6.0286    -6.1456       0    6.1456   4.015e-05        0
ac_iid_00      5.9538    -6.3997       0    6.3997   2.880e-05        0
ac_iid_01      5.5814    -5.8987       0    5.8987   3.095e-05        0
ac_iid_02      6.0462    -5.9262       0    6.0462   4.264e-05        0
ac_boundary    9.2426    -5.7879       1    9.2426   3.828e-05        0
```

Bonferroni threshold `6.4670`; Gumbel location `sqrt(2 ln 2L) = 6.4379`. The two
agree to 0.5%, so **a maximum near 6.4 is the sample size and not a finding.**
Rule 30's `max|z| = 6.1456` sits inside the three-seed null band
`[5.8987, 6.3997]`, below two of the three seeds.

Tail fractions against their exact expectations:
`|z| > 1.96` in `0.049989` of lags against `0.050000`;
`|z| > 2.58` in `0.009884` against `0.009880`.
KS against `N(0,1)` is `4.015e-05` with a critical value of `6.082e-05` at
`alpha = 0.05` and `5x10^8` samples, so normality is not rejected.

### 3.1 The statistic is exact, not approximate

`C(h) = (N-h) - 2 M(h)` with `M(h)` the mismatch count, so `C(h)` and `N-h`
share a parity. The blocked float64 error is ~`10^-6`, six orders below the 0.5
that rounding needs, so each accumulated value rounds to the **exact** integer
correlation. The parity identity then checks **all 5x10^8 lags** rather than the
24 probe lags the `2^23` sweep could afford. Observed: `C(0) = N` exactly, zero
parity violations on every stream above, and zero disagreement against an
independent direct mismatch count at 48 spread lags.

`p1_full_lag_period_exclusion.py` is reproduced exactly by the blocked code at
`N = 2^23`: `max z = 5.5216` at lag 1,656,153, `min z = -5.2703` at lag 661,856.

A real FFT at `2^31` needs 17 GB for its input alone. Blocking with
`B = 2^25` keeps `floor(Hmax/B) + 2 = 16` spectra live, about `8N` bytes
independent of `B`, so `B` is then chosen as large as the transient arrays allow
to minimise the inverse-FFT count. float32 would have fit in memory and produced
an error near 600, destroying the rounding; the memory is bought by blocking,
never by precision.

### 3.2 The period corollary is dominated and must not be cited

`RESULTS-p1-autocorrelation-period-exclusion.md` §2 establishes that the band
`z(p) < thr => q > (N - p - thr sqrt(N-p))/2` is strictly dominated by the
subword bound `r + q >= N - L`, which caps no period at all. At `N = 10^9` the
autocorrelation band's boundary sum tops out near `7.5x10^8` while
`RESULTS-subword-complexity-billion.md` forces `r + q >= 999,999,943`. This has
been rediscovered twice before. What is citable here is the null itself.

## 4. Test B — Berlekamp-Massey profile at 2^25

The honest baseline is `n = 2^18 = 262,144`, which is what the a18 arm reached,
not the `n = 16,384` of register row 14.

At `n = 2^25 = 33,554,432`, **128x** that baseline:

```text
stream                      L       L/(n/2)         J      Hbar   Sdef
rule30               16777216   1.000000000   8386513  2.000500      0
bm_iid_00            16777217   1.000000060   8390190  1.999623      0
bm_iid_01            16777216   1.000000000   8386540  2.000493      0
bm_iid_02            16777216   1.000000000   8389317  1.999831      0
bm_iid_03            16777216   1.000000000   8385376  2.000771      0
bm_iid_04            16777216   1.000000000   8386796  2.000432      0
bm_boundary_2p25     16777211   0.999999702   8385761  2.000678     30
```

Ledger, three hypotheses at the harvested depth: **all three inside the
five-seed null band.**

| | rule30 | null band |
|---|---|---|
| `L` | 16,777,216 | `[16,777,216, 16,777,217]` |
| `J` | 8,386,513 | `[8,385,376, 8,390,190]` |
| `Hbar` | 2.000499612 | `[1.999623012, 2.000770866]` |

At the shallower `2^24` harvest, `L = 8,388,606` sat **one unit below** the null
minimum. It does not persist: at twice the depth `L` is at the null minimum and
inside the band. The non-parametric reading was the right one at `2^24` (an
exchangeable draw falls below the minimum of five with probability `1/6`, so
`p ~ 0.17`), and doubling the depth retired it.

The `z` computed from a five-seed standard deviation was `-2.63` at `2^24` and
is `-0.45` here. It is recorded in the artifact as explicitly **not operative**,
because a standard deviation estimated from five samples is itself noisy. That
conflation is how a18's test 1 produced a `|z| = 5.42` on `D(65536)` that its
own §5 then had to audit away as a normal approximation applied to a
lattice-valued statistic, and a marginal `z` that evaporates on doubling the
depth is what the conflation looks like from the inside.

### 4.1 `D(n)` is an integer indicator divided by `n`

For even `n`, `sum_(m<=n) (ceil(m/2) - m/2) = n/4`, so

```
D(n) = (1/n) sum_(m<=n) (L(m) - m/2) = 1/4 - Sdef(n)/n,
Sdef(n) = sum_(m<=n) (ceil(m/2) - L(m)).
```

`D = 0.25` therefore says only that the profile is the exact staircase
`L(m) = ceil(m/2)`. The a18 output confirms this directly: `D = 0.250000` at
every checkpoint for `rule30`, `bern51`, `lag1000`, `copy1000` and all twenty
i.i.d. seeds, departing only where `Sdef > 0`. `Sdef` is reported in its place
and is **not tested**; it is a reporting repair, not a hypothesis.

The registered terminal depth is `2^26`, **not reached**. Per D1 that is
reported at the depth reached and does not drag Tests A and E to INCONCLUSIVE.
The cost is `Theta(n^2)` with a measured ~4.8x per doubling, so `2^25` is about
3 h and `2^26` about 14 h from a cold start on this machine.

Going deeper means **re-running the profile from scratch**, not re-harvesting.
`billion_bm_profile.c` flushes a row at every power of two and
`billion_bm_harvest.py` will pick up a deeper checkpoint unchanged, but the
in-flight runs and their partial JSON live in the session scratchpad, which
`hooks/session-end-reap-scratchpad.sh` reaps at session end. What survives is
`experiments/rule30/billion-bm/bm_harvest.json` at `2^25`. A deeper run also
needs a boundary stream built for exactly that depth (`n = 2k + 10`, D2);
`billion_make_controls.py` emits one per depth.

## 4a. Test D — INCONCLUSIVE, because its registered control failed to fire

`eps(k, Delta) = (1/2) sum_w |Pr[w, y=1] - Pr[w, y=0]|`, the maximum over all
Boolean `g` of `Pr[g(w) = y] - 1/2`, evaluated along the orbit at `N = 10^9`,
954x a18's `T = 2^20`. 240 registered hypotheses: `k in {1,2,3,4,6,8}`,
`Delta in {k..32} union {64,128,256,512,1000,1024,2048,4096,65536,2^20,2^24}`.
a18's framing guard is inherited unchanged: only `Delta >= k` is admissible,
since a shorter lag lets the output window overlap the target and returns
`eps = 1/2` by construction.

The implementation is gated bit-exact against a18's `eps_for` over 228
`(k, Delta)` pairs at `2^20`, maximum difference `0.0` exactly.

**The verdict is INCONCLUSIVE and it is the registered rule firing against this
arm.** §5 reads "INCONCLUSIVE — anything else, including any power control
failing to fire", and the registered control did not fire:

```text
target eps (D5's rule, 1.2x the per-cell null max)   3.777e-05
realised control eps(k=1, Delta=1024)                3.133e-05
per-cell null threshold                              3.147e-05   not cleared
family-wide k=1 null threshold                       4.604e-05   not cleared
control's own k=1 argmax                             Delta = 32, not the planted 1024
```

DEVIATIONS D6 predicted this **from the null files, before the object was run**:
the three seeds at that single cell span a factor of 5.3, so a control placed
`1.2x` above the maximum of three draws that scattered is inside the noise of
its own calibration. The realised control landed 0.4 s.d. below target, which
was enough. The defect is in the word "cell": `eps` is a maximum statistic, so
the operative threshold at window length `k` is the maximum over the whole `k`
row, and at `k = 1` that is `4.604e-05`, ABOVE the `3.777e-05` the registered
rule targets. The registered control was calibrated to land below the bar it had
to clear.

This is the situation a18 met with `lag1000`. a18 substituted a corrected
control and reported **NO BIAS FOUND**; this arm reports **INCONCLUSIVE** and
keeps both, which D6 committed to in advance. A corrected control shows the
method has power; it does not retroactively repair a registration.

**The object's numbers, reported as a measurement and not as a verdict.**

| `k` | rule30 max `eps` | 3-seed null max | ratio |
|---|---|---|---|
| 1 | 3.517800e-05 | 4.603950e-05 | 0.764 |
| 2 | 5.025100e-05 | 4.896450e-05 | 1.026 |
| 3 | 6.061600e-05 | 5.975850e-05 | 1.014 |
| 4 | 8.032700e-05 | 7.589600e-05 | 1.058 |
| 6 | 1.212785e-04 | 1.314026e-04 | 0.923 |
| 8 | 2.138220e-04 | 2.297911e-04 | 0.931 |

Rule 30 exceeds a three-seed maximum at `k = 2, 3, 4` by 2.6%, 1.4% and 5.8%,
and falls below it at `k = 1, 6, 8`. **This is not a statement.** Exceeding the
maximum of three exchangeable draws has probability `1/4` per family; the six
rows are not independent, being the same sequence through overlapping windows;
and every ratio is within 6% of 1 in both directions. The largest single value
is `k = 8, Delta = 16`, which is admissible under the framing guard.

### 4a.1 The method has power; the calibration rule did not

Two controls failed, so a third was run to separate a mis-calibrated control
from a powerless method — a distinction this arm would otherwise leave open.

```text
control          q           target eps   realised eps   realised/target   clears
corr_boundary    7.554e-05   3.777e-05    3.133e-05          0.830           no
corr_boundary2   1.105e-04   5.525e-05    4.309e-05          0.780           no
corr_boundary3   2.323e-04   9.347e-05    1.0638e-04         1.138           YES
```

`corr_boundary3` clears the family-wide `k = 1` threshold by **3.82 s.d.** and
its `k = 1` argmax is at **exactly** the planted `Delta = 1024`. **The `eps`
pipeline detects a planted correlation at this depth.**

The first two failed because a fixed multiplier is the wrong shape of rule for
this statistic, at any factor. At `k = 1`,
`sd(eps) ~ (1/2) sqrt(2) sqrt(0.5/N) = 1.581e-05` at `N = 10^9`, which is **34%
of the `4.604e-05` threshold it must clear**; a control at `1.2x` such a
threshold has roughly a coin's chance. D5 set the multiplier against a per-cell
threshold and D6 corrected the threshold while keeping the multiplier, so the
form survived its own repair. `corr_boundary3` is placed at
`threshold + 3 sd(eps)`, derived before the run.

**This does not change the verdict.** §5 keys INCONCLUSIVE to the REGISTERED
control, which failed; D6 committed to that reading before the object was read.
What the third control buys is the knowledge that Test D's INCONCLUSIVE is a
statement about this arm's calibration and not about the method.

Closing Test D properly needs a variance-calibrated control and a null band wide
enough to place `eps` — twenty seeds rather than three. Neither is a reason to
read the object table above as evidence.

## 5. Test E — NIST, and a defect in the meta-test

`K = 100,000` disjoint blocks of `10^4` bits, against a18's `K = 100`. The
subtests and the meta-scoring are imported from `a18_cryptanalysis/test3_nist.py`
unchanged and gated at `K = 100` on the first `10^6` bits, where all ten streams
match a18's published output on all four scored fields.

The power NIST's pass proportion gains is real and comes from `K` alone:
the interval `1 - alpha +/- 3 sqrt(alpha(1-alpha)/K)` tightens from a18's
`[0.9602, 1.0198]` to **`[0.989056, 0.990944]`**, 22x narrower.

**The uniformity meta-test does not survive the same move.** Rule 30 fails it on
six of ten streams, and so does every i.i.d. seed, on exactly the same six:

| stream | rule30 | iid_00 | iid_01 | iid_02 | r30 inside null range |
|---|---|---|---|---|---|
| monobit | 292.4 | 264.8 | 309.7 | 276.5 | yes |
| runs | 42.1 | 56.4 | 41.0 | 56.9 | yes |
| longest_run | 44.9 | 74.9 | 41.1 | 37.8 | yes |
| cusum_fwd | 122.3 | 88.9 | 125.9 | 118.8 | yes |
| cusum_rev | 144.8 | 147.1 | 107.7 | 139.9 | yes |
| dft_spectral | 5186.1 | 4832.8 | 4886.2 | 4897.6 | no, 6% above |

The mechanism is arithmetic, not empirical. A subtest p-value on a `10^4`-bit
block is a deterministic function of a **lattice-valued** statistic. For monobit,
`ones ~ Binomial(n, 1/2)`, so `S = 2*ones - n` is an even integer and
`p = erfc(|S|/sqrt(2n))` takes finitely many values with unequal weights. Binned
into ten equal bins those weights `q_i` are fixed by the block size alone, so

```
E[chi2] = K * sum_i (q_i - 0.1)^2 / 0.1  +  9
```

grows **linearly in `K`** against a threshold that does not move.
`billion_nist_uniformity_null.py` computes the slope exactly from the binomial
pmf as `2.863645e-03` with a threshold of `33.72`, giving a crossover at

> **`K = 8,632`: above this, NIST's uniformity meta-test rejects a perfect coin.**

```text
K = 100     (a18)   E[chi2] =   9.3   not rejected
K = 100,000 (here)  E[chi2] = 295.4   rejected
```

Rule 30's observed monobit `chi2` is `292.4`, **below** the `295.4` a perfect
coin predicts. a18 saw nothing here because `K = 100` sits 86x under the
crossover. The same mechanism orders the other failures: the DFT statistic
counts integers with a null s.d. near 10.9, a lattice 4.6x coarser than
monobit's in s.d. units, and its simulated slope `0.048` matches the `0.060` that
spacing predicts.

**Two non-findings, recorded so they are not rediscovered.**

* `block_frequency` is the only place Rule 30 differs from every null: pass
  proportion `0.99096` against an upper bound of `0.990944`, over by `1.6e-5`,
  about 1.6 blocks in 100,000 on a band `0.0019` wide. All three nulls are
  inside. At three sigma over ten streams and five sequences a miss this size is
  expected.
* `dft_spectral`'s uniformity `chi2` is 6% above the three-null maximum, on a
  statistic where a perfect coin scores ~4900 against a threshold of 33.7. Its
  pass proportion fails for Rule 30, all three nulls and `bern51` alike, with
  Rule 30 the least-failing at `0.98902`.

## 6. Controls, which is the point

`RESULTS-p1-autocorrelation-period-exclusion.md` §3 records, against its own arm,
that both a18 autocorrelation controls are arithmetic constants independent of
the data — `rule90` at lag 1 saturates, `period_1048573` has `D = 0` by
construction — sitting 475x and 508x past a `z ~ 5.7` decision boundary, so their
kill clause is dead code. A control that cannot fail measures nothing.

Every control here is generated as data and pushed through the identical
analysis path as the object.

| control | requirement | result | fires |
|---|---|---|---|
| `ac_boundary` | `z` at planted period `499,999,993` above threshold | `z = 9.2426` at **exactly** that lag, the only one of `5x10^8` at or over `6.4670` | yes |
| `lfsr32` | `L = 32` exactly | `L = 32` at all 13 checkpoints to `2^22` | yes |
| `bm_boundary_2p25` | `L` at least 3 below the five-seed minimum | `L = 16,777,211`, exactly `k = n/2 - 5` with gcd correction 0, **5 below** | yes |
| `bern51` | rejected by monobit and cusum | pass proportions `0.71481`, `0.73328`, `0.73315` | yes |

`ac_boundary` was designed for `z = 7.8` by solving
`z(p) = (1-2 delta)^2 sqrt(N-p)` for `delta`, not by guessing; `z` has unit s.d.
about its mean, so `9.2426` is `+1.4` s.d. and ordinary.

`bm_boundary`'s period is tied to its depth, `n = 2k + 10` (two full periods),
so the `2^26` stream is **not** a control at `2^24` or `2^25`; D2 regenerates one
per harvestable depth. At `2^25` the original would have seen one period plus
five bits and failed by construction rather than by any property of the analysis.

## 7. What a clean null buys, and what it does not

Three standard techniques, at this depth, with these thresholds, and with power
controls that could have fired, found no distinguisher from an i.i.d.
Bernoulli(1/2) keystream. It does not say the column is random, does not bear on
P1 or P2, and is not independent of the shallower measurements it supersedes.
Obstruction H is the binding constraint and no amount of depth relaxes it.

```sh
uv run python experiments/rule30/billion_autocorrelation.py <bits.bin> 1000000000 <label> <outdir>
uv run python experiments/rule30/billion_nist_block.py     <bits.bin> 1000000000 <label> <outdir>
uv run python experiments/rule30/billion_nist_uniformity_null.py
uv run python experiments/rule30/billion_bm_harvest.py     <bm_out> <outdir>
```
