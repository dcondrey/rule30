# Pre-registration: NIST SP 800-22 battery and balance statistics on the 10^9-bit centre column

Dated 2026-10-04, written before any statistic of the Rule 30 data was read
(the only numbers seen beforehand were the first 64 bits, used to fix the
byte order, and a timing run of one block whose p-values were not retained).

## Object

The first 10^9 bits of the lone-seed Rule 30 centre column, read from the
Wolfram Data Repository deposit `wdr_billion.bin` (sha256
`15858d84f4902cc61d9d99bff1ce32047ba17fea0422dc421df34cfad4229612`, payload at
byte offset 239, most significant bit of each byte first, 1,000,000,848 bits
of which the first 10^9 are used). The deposit is accepted only if its sha256
matches and its first 256 bits equal the column computed locally from the rule
`s_{t+1}(j) = s_t(j-1) XOR (s_t(j) OR s_t(j+1))` on the lone seed.

## Questions

Q1 (distinguisher). Does any SP 800-22 test, on the whole sequence or on the
block protocol, reject the i.i.d. fair-coin null?

Q2 (balance, P2-type). How far does `#ones(n) - n/2` wander, measured against
`sqrt(n)`, and do block densities at scales 2^10..2^20 follow the binomial?

Neither question bears on P1 (non-periodicity) or P3 (computational
irreducibility); see the scope paragraph of RESULTS.md.

## Tests and parameters

Whole-sequence (n = 10^9): monobit; block frequency at M = 128 and M = 10^4;
runs; longest run of ones (M = 10^4, K = 6; N = 10^5 sub-blocks); cumulative
sums forward and backward; random excursions (states +-1..+-4) and random
excursions variant (states +-1..+-9); serial m = 2..8 (both p-values);
approximate entropy m = 2..10; Maurer's universal with L = 15, Q = 327,680.
Aggregated across the 1000 blocks from per-block category counts (so the
discarded remainder is per block rather than per sequence): binary matrix rank
32x32 (976 matrices per block), overlapping template 1^9 (M = 1032, K = 5, 968
per block), non-overlapping template for eight aperiodic length-9 templates
(N = 8 sub-blocks of 125,000 per block, 8000 in all), linear complexity at
M = 500 (2000 per block) and M = 5000 (200 per block).

Block protocol (K = 1000 disjoint blocks of 10^6 bits): every test above with
per-block parameters: longest run N = 100; Maurer L = 7, Q = 1280; DFT
spectral on the full 10^6-bit block (Rev. 1a formula with the /4 variance);
random excursions and variant only on blocks whose cycle count J >= 500
(the SP 800-22 applicability condition), with the number of inapplicable
blocks reported.

Every test uses the Rev. 1a (2010) formulas and constant tables. DFT is run
only per block; the whole-sequence linear complexity is the aggregate of the
block categories, not a Berlekamp-Massey run over 10^9 bits.

## Decision rules

Whole-sequence: a test "rejects" at p < 10^-3. The number of whole-sequence
p-values is about 85 (counting each serial p-value, each approximate-entropy m,
each random-excursion state), so under the null the expected number of
rejections at 10^-3 is below 0.1.

Block protocol: NIST section 4.2. Pass proportion (p >= 0.01) must lie in
`0.99 +- 3 sqrt(0.0099/K)` = [0.98056, 0.99944] at K = 1000, and the
ten-bin uniformity chi-square must give P_T >= 10^-4. A stream fails a test
if either condition fails. With about 85 streams, the expected number of
proportion failures under the null is about 85 x 0.0027 = 0.23 and of
uniformity failures about 0.01.

Lattice caveat: catalog record `r30-nist-uniformity-metatest-rejects-fair-coin`
shows the uniformity meta-test rejects a fair coin for K > 8632 at a 10^4-bit
block. At a 10^6-bit block the lattice spacing of each statistic is 100x finer
and K = 1000, so the expected inflation of the uniformity chi-square is below
10^-2 and the caveat does not apply; the i.i.d. control below measures it
directly.

Any rejection on the Rule 30 data is reported as a candidate only. It is not
reported as a distinguisher unless (a) the same test passes on the i.i.d.
control at the same length and (b) the rejection is reproduced by an
independent implementation of the test.

## Controls (run before the Rule 30 data is scored)

iid: 10^9 bits from numpy's PCG64 (`default_rng(20261004)`), scored by the
identical code at the identical K = 1000. Pass criterion for the battery:
no whole-sequence p < 10^-3 and no block stream failing the proportion or
uniformity rule, allowing at most one proportion failure (expected 0.23).
A test that fails on iid is marked uncalibrated and its Rule 30 result is
reported but not scored.

period1000: a random 1000-bit word repeated to 2x10^8 bits. Must be rejected
(whole-sequence p < 10^-3 or block proportion out of interval) by at least:
serial at m >= 4, approximate entropy at m >= 4, linear complexity at
M = 5000, DFT spectral, Maurer L = 7. Other tests have no registered power
against periodicity and their outcome on this stream is recorded, not scored.

bern51: Bernoulli(0.51) to 2x10^8 bits. Must be rejected by monobit, both
cumulative sums, block frequency at both M, and runs.

If a registered power requirement fails, that test is reported as "power
unverified", not as a passing null.

## Balance (Q2) measurements, no decision rule

Ones count at every 2^k, k = 0..29, and at 10^6, 10^7, 10^8, 10^9; the
running ratio `|#ones(n) - n/2| / sqrt(n)` with its maximum and argmax over
n <= 10^9; block-density chi-square at block sizes 2^10..2^20 with the
normal-approximation z; autocorrelation C(h) at lags 1..10^4 on the first
2^28 bits by overlap-add FFT, rounded to the exact integer and parity-checked,
compared with the Gumbel null `sqrt(2 ln(2 x 10^4))` = 4.45 and with catalog
record `r30-billion-autocorrelation-null-1e9`.

The 10^6 count is compared with the two published figures (500,768 in the
prize essay and NKS p. 871; 501,066 in the 2017 million-bit deposit) to
resolve which this file gives.
