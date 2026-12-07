# NIST SP 800-22 battery and balance statistics on 10^9 bits of the Rule 30 centre column

Dated 2026-10-04. Code: `column_test_battery.py`. Every p-value and count:
`column_test_battery.json` (stage files `stage_*.json` and the per-block log
`rule30.blocks.jsonl` are the same data before assembly). Pre-registration:
`PREREGISTRATION.md`, written before the Rule 30 statistics were computed.

Scope: this battery is evidence about P2-type balance and about the absence of
simple statistical distinguishers. It says nothing about P1 (non-periodicity)
or P3 (computational irreducibility). Passing is what the null predicts and is
consistent with P2; it proves neither. Failing would be reported as a candidate
only, until reproduced on an independent implementation of the same test
(none failed).

## 1. Prior art in print and in the catalog

`docs/references/literature-2026-10-04/cx-prng-attacks.md` (item 4 and "What is
still missing in print") records that the only NIST SP 800-22 results on Rule 30
in print are Gage, Laub and McGarry 2005, "Cellular Automata: Is Rule 30
Random?" (Midwest NKS Conference), for centre columns of cyclic registers of
width at most 36, and that no NIST, Diehard or TestU01 run on the lone-seed
column exists in print. Inside the catalog, a partial NIST run exists: the
block protocol of `r30-a18-cryptanalytic-battery-no-distinguisher-at-2e21` and
the Test E run of `docs/rule30/RESULTS-other/RESULTS-billion-distinguisher-battery.md`
(K = 100,000 blocks of 10^4 bits, ten p-value streams, with rank, templates,
Maurer, linear complexity and both excursion tests omitted). The present run
adds those seven omitted tests, uses 10^6-bit blocks (the NIST-recommended
size, which supports them), and adds whole-sequence versions. The lattice
defect of the uniformity meta-test (`r30-nist-uniformity-metatest-rejects-fair-coin`)
is a 10^4-bit-block, K >> 8,632 effect; here K = 1000 and the i.i.d. control
(section 4) measures it directly.

## 2. Data provenance

File `experiments/attack-series/frontier_attack/a20_deep_simulation/ref/wdr_billion.bin`,
125,000,345 bytes, sha256
`15858d84f4902cc61d9d99bff1ce32047ba17fea0422dc421df34cfad4229612`
(matches `wdr_billion.bin.sha256`; recomputed by the script before any
statistic). The Wolfram Data Repository page (`wdr_billion.html`) states: a byte
array, each byte giving 8 values, highest-order bit first. The file is a
Wolfram Language binary dump; the payload starts at byte offset 239 and holds
1,000,000,848 bits, of which the first 10^9 are used. The first 64 bits are
`1101110011000101100100111010111001110101011000011001010110101011`, and the
first 256 bits equal the centre column computed locally from the lone seed with
`s_{t+1}(j) = s_t(j-1) XOR (s_t(j) OR s_t(j+1))`.

## 3. Tests, definitions, parameters

All from NIST SP 800-22 Rev. 1a (April 2010), implemented from the section
formulas (erfc and igamc p-values); no third-party battery code. Vectorised
kernels (Berlekamp-Massey over many blocks, GF(2) rank of 32x32 matrices,
template counting, overlapping 1^9 counting, the 11-gram table, longest run,
streaming walk) were checked against scalar references on random inputs
(`stage_selftest.json`, all true).

| test | SP 800-22 section | parameters here |
|---|---|---|
| frequency (monobit) | 2.1 | n = 10^9 and per 10^6 block |
| block frequency | 2.2 | M = 128 and M = 10^4 |
| runs | 2.3 | |
| longest run of ones | 2.4 | M = 10^4, K = 6 |
| binary matrix rank | 2.5 | 32x32, 976 matrices per 10^6 block |
| DFT (spectral) | 2.6 | per 10^6 block, T = sqrt(n ln 20), variance n(0.95)(0.05)/4 |
| non-overlapping template | 2.7 | m = 9, eight aperiodic templates (000000001, 000000011, 000000111, 000001111, 000010011, 000110111, 001010111, 011111111), 8 sub-blocks per block |
| overlapping template | 2.8 | 1^9, M = 1032, K = 5, Rev. 1a pi values |
| Maurer universal | 2.9 | L = 15 (Q = 327,680) whole sequence; L = 7 (Q = 1280) per block |
| linear complexity | 2.10 | M = 500 and M = 5000, K = 6 |
| serial | 2.11 | m = 2..8, both p-values |
| approximate entropy | 2.12 | m = 2..10 |
| cumulative sums | 2.13 | forward and backward |
| random excursions | 2.14 | states +-1..+-4; applicable only if cycles J >= 500 |
| random excursions variant | 2.15 | states +-1..+-9; same applicability |

Whole-sequence versions exist for every test except DFT (per block only) and
linear complexity, rank, templates (aggregated from per-block category counts,
`aggregated_whole`). Memory is bounded: the column is held as 125 MB of packed
bytes and unpacked in chunks of at most 1.5x10^7 bits.

Linear complexity relation to P1: the M = 500 and M = 5000 tests score the
Berlekamp-Massey profile inside short windows against its random-sequence
distribution; they probe short linear recurrences. The Hankel route to P1
concerns the profile at scale (record `7a656f9e4beb60b0`; BM profile to 2^18
in `r30-a18-bm-profile-extends-ceiling-to-2e18`, and to 2^25 in the billion
battery document). A pass here is a weaker statement than those and does not
extend them.

## 4. Validation and power controls (run before scoring Rule 30)

Same code, same K, same decision rules.

* i.i.d. (numpy PCG64, seed 20261004, 10^9 bits, 1000 blocks): 0 of 70 block
  streams fail the pass proportion, 0 fail uniformity (smallest P_T 0.0049,
  threshold 1e-4), no whole-sequence p below 0.0477. Registered criterion met;
  no test marked uncalibrated.
* period 1000 (2x10^8 bits, 200 blocks): 39 proportion and 44 uniformity
  failures; every registered requirement fired (serial m = 4 and m = 8, approximate
  entropy m = 4 and m = 10, linear complexity M = 5000, DFT, Maurer L = 7, all
  rejected with p = 0 for the whole-sequence or P_T < 1e-4).
* Bernoulli(0.51) (2x10^8 bits, 200 blocks): 30 proportion and 30 uniformity
  failures; monobit, both cumulative sums, block frequency at both M, and runs
  all rejected, as registered.

All registered power requirements were met, so no test is reported with
unverified power.

## 5. Results: Rule 30, 10^9 bits

### 5.1 Whole sequence

No whole-sequence p-value is below 10^-3 (smallest of the 43 applicable
values: 0.1133, monobit). Selected values:

| test | p |
|---|---|
| monobit (ones = 500,025,038) | 0.1133 |
| block frequency M = 128 / M = 10^4 | 0.1945 / 0.1133 |
| runs | 0.9675 |
| longest run (M = 10^4, N = 10^5) | 0.2659 |
| cumulative sums forward / backward | 0.1579 / 0.2229 |
| Maurer L = 15 | 0.4742 |
| serial m = 2..8, p1 | 0.285, 0.146, 0.142, 0.279, 0.417, 0.765, 0.928 |
| serial m = 2..8, p2 | 0.968, 0.116, 0.249, 0.582, 0.583, 0.892, 0.902 |
| approx. entropy m = 2..10 | 0.146, 0.142, 0.279, 0.417, 0.765, 0.928, 0.408, 0.166, 0.174 |
| rank (aggregate of 10^6-block counts) | 0.348 |
| overlapping 1^9 (aggregate) | 0.996 |
| non-overlapping templates (aggregate, 8) | 0.265 to 0.991; none below 0.26 |
| linear complexity M = 500 / M = 5000 (aggregate) | 0.672 / 0.632 |

Random excursions and variant on the whole walk: J = 340 cycles, below the
J >= 500 applicability condition of the standard, so they are not scored; the
unscored smallest p-values are 0.262 (excursions) and 0.110 (variant).
J counts returns of the +-1 walk to zero; 340 returns in 10^9 steps is the
walk's own property (the walk stays on one side for long stretches, section 6.1),
not a test failure, and is not scored.

### 5.2 Block protocol, K = 1000 disjoint blocks of 10^6 bits

70 streams (44 non-excursion streams; 26 excursion streams with K = 605
applicable blocks, 395 blocks having J < 500). Result: no stream outside the
NIST acceptance interval (proportions 0.982 to 0.998 against
[0.9806, 0.9994] at K = 1000, [0.9779, 1.0021] at K = 605), and no stream
failing the uniformity chi-square (smallest P_T 0.0016, threshold 1e-4).
Per-block p-values below 10^-3: 63 of 59,730 (null expectation 59.7); fraction below
0.01: 0.00988; smallest p: 2.14e-5 (non-overlapping template 011111111; null
expectation of the minimum over 59,730 values is about 1.7e-5).
Linear complexity: proportions 0.994 (M = 500) and 0.985 (M = 5000);
DFT proportion 0.992 with P_T = 0.136; Maurer L = 7 P_T = 0.391.

## 6. Balance (P2-type)

### 6.1 Ones counts

| n | ones | ones - n/2 | |ones - n/2| / sqrt(n) |
|---|---|---|---|
| 2^10 | 490 | -22 | 0.688 |
| 2^14 | 8,277 | +85 | 0.664 |
| 2^18 | 131,389 | +317 | 0.619 |
| 10^6 | 500,768 | +768 | 0.768 |
| 2^20 | 524,976 | +688 | 0.672 |
| 2^24 | 8,393,734 | +5,126 | 1.251 |
| 10^7 | 5,002,220 | +2,220 | 0.702 |
| 10^8 | 50,009,976 | +9,976 | 0.998 |
| 2^29 | 268,441,081 | +5,625 | 0.243 |
| 10^9 | 500,025,038 | +25,038 | 0.792 |

(The ratio is the deviation of the ones count from n/2 divided by sqrt(n); the
standard deviation of that count is sqrt(n)/2, so the ratio equals twice the
usual z.) All powers of two 2^0..2^29 are in the JSON (`whole.ones_at`).

Maximum over every n <= 10^9 of |ones(n) - n/2| / sqrt(n): 1.5049 at
n = 20,407,697. Maximum absolute deviation: 27,775.5 ones at
n = 975,977,809. A fair-coin walk is expected to produce a maximum of this
ratio of order 1 to 2 over 9 decades; no drift is visible. This is one
trajectory and the maximum is a single sample, not a calibrated test.

### 6.2 The million-bit discrepancy

The file gives 500,768 ones in the first 10^6 bits, which equals the count in
Wolfram's prize essay and NKS p. 871. It also reproduces the essay's counts at
10^7 (5,002,220), 10^8 (50,009,976) and 10^9 (500,025,038) exactly. The
501,066 reported for the 2017 million-bit deposit is therefore not the count of
the first 10^6 bits of this sequence. It is not explained by an indexing offset:
removing or adding s bits at either end changes a count by at most s, so a 298 difference would
need an offset of 298 positions. The 2017 deposit itself was not available
offline and was not examined; the 501,066 figure is taken from the literature note
(`dy-density-measures.md`).

### 6.3 Block-density chi-square

Chi-square of block ones counts (statistic sum (2 ones_i - M)^2 / M, df = N-1,
upper-tail p; blocks tile the first floor(10^9 / 2^20) * 2^20 bits):

| M | N | chi2 | z (normal approx.) | p |
|---|---|---|---|---|
| 2^10 | 975,872 | 976,054 | 0.13 | 0.448 |
| 2^12 | 243,968 | 244,820 | 1.22 | 0.111 |
| 2^14 | 60,992 | 61,022 | 0.09 | 0.464 |
| 2^16 | 15,248 | 15,423 | 1.00 | 0.158 |
| 2^17 | 7,624 | 7,883 | 2.10 | 0.0184 |
| 2^18 | 3,812 | 3,955 | 1.64 | 0.0504 |
| 2^19 | 1,906 | 2,052 | 2.36 | 0.0098 |
| 2^20 | 953 | 1,044 | 2.09 | 0.0195 |

(2^11, 2^13, 2^15 in the JSON: p = 0.353, 0.406, 0.394.) All eleven sizes are in
`balance.block_density_chi2`. The four largest scales sit 1.6 to 2.4 sigma
above the binomial expectation, all in the same direction. These statistics are
nested on the same bits, so they are strongly correlated and not four independent
observations; the smallest p (0.0098) over eleven sizes gives a Bonferroni-adjusted
0.108 before any allowance for correlation. No decision rule was registered for
this table and none is claimed; it is recorded as a mild excess of variance of
block counts at scales 2^17..2^20, within what an eleven-size scan produces
under the null, and a candidate for extension with an independent fair-coin
control run at the same scales if the question is pursued.

### 6.4 Autocorrelation, lags 1..10^4, first 2^28 bits

C(h) = sum x_t x_{t+h}, x = 1 - 2b, by overlap-add FFT, rounded to the exact
integer (maximum rounding residual 1.2e-9), parity identity C(h) = n - h (mod 2)
holding at every lag, FFT values equal to an independent direct mismatch count at
eight lags (1, 2, 3, 7, 100, 1000, 9999, 10000). Fractions: |z| > 1.96 at 0.0485
of lags (null 0.05), |z| > 2.58 at 0.0095 (null 0.01).

Maximum |z| = 4.5735 at lag 5292 (z = -4.5735). The Gumbel null location for
10^4 lags is 4.45; the two-sided Bonferroni threshold at family-wise 0.05 over
10^4 lags is 4.5648, which this maximum exceeds by 0.009, i.e. adjusted
p of about 0.047. This was not a registered rejection rule (the registered
comparison was the Gumbel location) and one maximum at the 0.05 level is the
rate expected under the null for one run. Replication (added after seeing this
value, `autocorr_replication`; disclosed as a post-hoc check): on the disjoint
bits 2^28..10^9, z at lag 5292 is -0.093, and the maximum over lags 1..10^4 on
that segment is 4.142 at lag 3559, below the threshold; on all 10^9 bits z at lag 5292 is -2.45.
The excursion does not replicate, so it is not a distinguisher.

Catalog comparison: `r30-billion-autocorrelation-null-1e9` computes every
lag 1..5x10^8 at N = 10^9 and finds maximum |z| = 6.1456 against a Bonferroni threshold of
6.4670 over 5x10^8 hypotheses, zero lags at threshold, with three i.i.d. seeds in
[5.8987, 6.3997]. That sweep covers lags 1..10^4 at the full length, where
z at lag 5292 is -2.45, consistent with the present figure for the full
length. Related: `r30-full-lag-autocorrelation-null-2e23` (every lag at 2^23),
`r30-a18-autocorrelation-excludes-period-band` (periods to 10^5 excluded
for preperiod below 995,021). The present result adds nothing to those beyond an
independent exact-integer reimplementation on lags to 10^4 at 2^28 bits.

## 7. Cross-check against the catalog

* Ones at 10^6, 10^7, 10^8, 10^9 equal the Wolfram announcement figures
  (`cx-records-and-claims.md`, `dy-density-measures.md`: 500,768; 5,002,220;
  50,009,976; 500,025,038). The derived excess at 10^9 is 50,076 ones, 1.58 sqrt(N)
  in the literature note's normalisation; the standard-deviation scale used in
  6.1 above gives 0.792.
* NIST at 10^4-bit blocks, K = 100,000 (Test E of the billion battery) and
  a18 at K = 100 reported no distinguisher; here, with the omitted tests and
  10^6-bit blocks, none either.
* Autocorrelation: consistent with `r30-billion-autocorrelation-null-1e9`
  (section 6.4).

## 8. Deviations from the pre-registration, and what the null does and does not show

* A timing run of one block (bits 0..10^6) printed its p-values before the
  pre-registration was finalised, as did a 3x10^7-bit prefix run; all values were in
  the ordinary range (prefix monobit p = 0.0157, no other below 0.01) and none was used
  to choose a test or a threshold.
* The first launch was stopped after about 50 blocks of the i.i.d. control because numeric libraries
  oversubscribed the cores; it was restarted from the saved progress file with one thread per
  worker. No data or parameter changed.
* The autocorrelation replication stage was added after the lag-5292 value was seen (section 6.4).
* The registered count of about 85 whole-sequence p-values became 43 applicable
  values, because the whole-walk excursion tests are inapplicable (J = 340); the 10^-3 rule is
  unaffected.
* The per-block random excursion tests are scored only on the blocks meeting J >= 500,
  as registered.

What this establishes: on this single 10^9-bit stream, with controls that fire
and an i.i.d. stream that passes, no SP 800-22 test in the battery rejects at
10^-3 on the whole sequence or on 1000 disjoint 10^6-bit blocks, and the ones count
follows a fair-coin random walk of ratio at most 1.51 over n <= 10^9.
What it does not establish: the tests have power against the specific
alternatives they target (bias, short periodicity, short-window linear
structure, template frequency, entropy deficits at m <= 10, excursion
structure) and none against deterministic structure that is statistically
invisible to them, which includes eventual periodicity at periods or preperiods larger than the
windows scanned and every question of P1 and P3. The balance figures are one
trajectory consistent with a fair-coin walk; they do not bound the deviation
at larger n (P2 asks for the limit density 1/2). Any test that had
failed would first have had to be reproduced on an independent implementation
before being called a distinguisher.

## 9. Runtime

Ten-core machine, nine worker processes. Controls 1,972 s; whole-sequence pass 44 s;
1000-block battery 1,379 s wall (12,359 CPU-seconds; about 12 CPU-seconds per
block); balance
4 s; autocorrelation 11 s; replication 32 s. About 58 minutes in total.
