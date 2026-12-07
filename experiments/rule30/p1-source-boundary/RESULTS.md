# General-period right-trace exclusions and source-boundary dynamics

Date 2026-09-29. Pre-registration `SCOPE.md`; scripts `trace_exclusions.py`,
`source_boundary.py`, `driven_source.py`; independent checker `verify.py` with receipt
`verification.json`. Nothing here changes the status of P1, P2 or P3. Attack 1 (exact
exclusion languages) is complete through period 8 for the full column-1 trace and through
period 6 for the zero-set samples at `N = 24`; attack 2 is complete at `T = 2^16`; the
`p = 7, 8` sample extension was still running when this document was written (section 5).

## 1. Exact exclusion languages (computed)

**Every nonconstant centre word of period 2 to 8 excludes some column-1 word of length at
most five, under Rule 30 and under Rule 210, while Rule 90 excludes nothing.** For each of
the 77 nonconstant necklaces `w` of length `p = 2..8`, each phase, and each rule, all `2^N`
initial right rows of width `N = 2p + 4` were evolved `N` steps under the prescribed centre
drive (`trace_exclusions.py`, wall 155 s, artifact `trace_exclusions.json`). The row at the
onset time is arbitrary (surjectivity plus a free left half-plane), so the recorded set is the
exact language of column-1 words starting at that phase, and the phase-free factor language
of each length is the union of the phase prefixes. The minimal forbidden factors `E_R(w)`
through length `N`:

| p | words | Rule 30 total / min length distribution | Rule 210 total / min length distribution | Rule 90 |
|---|---|---|---|---|
| 2 | 1 | 7 / {3: 1} | 9 / {3: 1} | 0 |
| 3 | 2 | 26 / {3: 1, 4: 1} | 25 / {3: 1, 4: 1} | 0 |
| 4 | 4 | 72 / {3: 2, 4: 2} | 58 / {3: 2, 4: 2} | 0 |
| 5 | 6 | 196 / {3: 2, 4: 4} | 160 / {3: 2, 4: 4} | 0 |
| 6 | 12 | 446 / {3: 4, 4: 7, 5: 1} | 279 / {3: 4, 4: 8} | 0 |
| 7 | 18 | 1064 / {3: 4, 4: 10, 5: 4} | 801 / {3: 4, 4: 12, 5: 2} | 0 |
| 8 | 34 | 2400 / {3: 7, 4: 19, 5: 8} | 1223 / {3: 7, 4: 23, 5: 4} | 0 |

No word has an empty `E_30(w)`; the pre-registered "all-period filter" outcome holds, and the
minimal excluded length never exceeds five. `E_30(w)` and `E_210(w)` differ for every word
(including the constants); of the 4238 minimal Rule 30 exclusions across all words only 151
are also minimal Rule 210 exclusions. Rule 90 realises every word of every length at every
phase, as each step reads a fresh initial cell with coefficient one.

**The constant-zero centre excludes `10` under Rule 30 and the family `1 0^(2k) 1` under
Rule 210; realisability of a centre does not empty its exclusion set.** `E_30(0^p) = {10}`
for every `p` (a one in column 1 is absorbed for ever, the eventual-zero-centre prune), while
`E_210(0^p) = {11, 1001, 100001, ...}` through length `N`: a one in column 1 is followed by
zero (`rho_(t+1) = c_t = 0`) and the ones are separated by odd gaps, as on the Rule 210
singleton whose column 1 is one exactly at `t = 2^k - 1`. The task brief's expectation that
`E_210(0^p)` be empty is refuted. For the constant-one centre `E_30(1^p) = {11, 001,
0101010101}` and `E_210(1^p) = {10, 000}`.

**Under the alternating centre, the Rule 210 zero-set sample language is full while the Rule
30 one is exactly the seven known factors.** At `N = 20` (`sample_extension_p2_N20.json`) the
minimal forbidden sample words of Rule 30 for `w = 01` are `11, 00000, 101001, 0100101,
010010001, 0101000101, 0101010000`, reproducing `c227f1a19f95bfdf`, `42631811e7474f41` and
the factor list of `r30-rlz-extremal-sources-mostly-unrealizable`; every one of the 1024
sample words of length 10 is realisable under Rule 210. The same holds for `0101`, `010101`
and `01010101` (Rule 210 sample exclusions 0 in `trace_exclusions.json`). The period-two
sample filter is therefore a Rule 30 statement in the strongest sense, but the full-trace
exclusions `E_210(01)` (nine words, `111`, `0011`, `1001`, ...) show that the latch alone
already constrains the unsampled column.

**Most exact sample exclusions at periods 3 to 8 are cone-only, that is, invisible to the
latch relaxation.** For each word the exact zero-set sample exclusions were split into
*latch-only* (containing a word forbidden under the `col_2`-free relaxation of
`alt-trace-frontier/sample_filter.py`, the (A)-type OR saturation shared with Rule 210 up to
the complemented absorbed value) and *cone-only* (needing (B)/(C) through the light cone). At
`N = 2p + 4` every relaxed forbidden word is forbidden exactly (77 of 77 words,
`relaxed_all_exact_forbidden`), and the cone-only share is 5 of 9 for `001`, 10 of 18 for
`0001`, 24 of 45 for `000001`, 46 of 61 for `0001001`, 54 of 72 for `00001001`, 39 of 42 for
`00110101`; for `01111` and `0111111` (single zero, three samples reached) no sample exclusion
was reached at all. The exact sample languages at `N = 24` through period 6
(`sample_extension.log`, artifact pending, section 5) reach 20 samples for `000001`, 16 for
`001`, `000011`, `000101`, `001001`, 12 for `0011`, `0101`, `000111`, `001011`, `001101`,
`010101`, and 4 to 8 for the words with one or two zeros.

## 2. Source-boundary dynamics on the orbit (computed, `T = 2^16`)

**On the singleton orbit the `10`-boundary and `11`-pair densities are 1/4 at every distance
from the centre, indistinguishable from the Bernoulli reference.** Over `t <= 65536`
(`source_boundary.json`, wall 572 s; the `T = 2048` pilot is `source_boundary_T2048.json`),
binned by distance `d` from the centre with exposure `T + 1 - d` rows per cell, the source
density (`10`) is 0.2500 at `d = 0` and between 0.2495 and 0.2505 in every dyadic band up to
`32768..65535`; the `11` density is 0.2517 at `d = 0` and between 0.2499 and 0.2503 elsewhere.
In a window of radius 16 about the centre the mean number of `10` boundaries per row is 8.247,
8.275, 8.249, 8.244 over the four quarters of the run (8.25 expected at density 1/4), and of
`11` pairs 8.246, 8.242, 8.250, 8.268. The uniform random reference (`W = 131073`, periodic,
seed 20260929) gives 0.2500 and 0.2500. Nothing in the support of the source distinguishes the
orbit from the stationary measure at this resolution.

**A maximal block of ones `1^L` (`L >= 2`) at `[a, b]` survives to the next row exactly when
the cell two to its left is zero, and its successor then ends at `a`** (proved: exhaustive
over all 384 local windows in `verify.py`, V3; by hand, `x'(a-1) = x(a-2) XOR 1`,
`x'(a) = 1`, `x'(i) = 0` for `a < i <= b`, `x'(b+1) = 1` so the new block to the right starts
at `b + 1` and never overlaps). A `11`-block is thus a left-moving object at speed one or two,
which dies at the first row where the cell it is about to read is one; its interior dies in
one step by (B) and no block is ever born from a `1001` gap on the orbit (0 of 268,754,623
births; 18,464 of 536,908,213 on the random reference): every orbit birth is a `010 -> 111`
event, (C).

**The `11`-block lifetime is geometric with ratio 1/2: exact to four digits on the uniform
reference, and on the orbit through lifetime 11, after which the orbit histogram carries a
bump at 13 and 14 and a thin tail to 28.** Reference (536,891,922 completed blocks): counts
268,452,084, 134,228,972, 67,109,646, 33,550,835, 16,780,908, 8,380,720, 4,195,863,
2,096,083, 1,050,220, 523,605, 261,150, 131,045, 65,346, 32,672, 16,362, 8,162 for lifetimes
1 to 16, each within 0.4 percent of `total * 2^-k`; survival ratios 0.4991 to 0.5008 for
`k = 1..14`; mean 1.99991, maximum 32. Orbit (268,738,171 blocks): 134,466,309, 67,022,635,
33,794,087, 16,838,061, 8,278,301, 4,163,977, 2,071,336, 1,051,158, 513,924, 269,583, 129,171,
59,098, 48,096, 20,457, 6,762, 2,600; ratios to `2^-k` within 3 percent through `k = 11`,
then 0.90, 1.47, 1.25, 0.82, 0.63; mean 1.99854, maximum 28. Both histograms pass the
pre-registered tail criterion (`verify.py` V4: ratio spread under 0.05 over `k = 1..8`, mean
ratio 0.5017 orbit, 0.4999 reference), so the tail is exponential with rate `log 2` on both,
but the chi-square against `2^-k` over the classes with expectation at least five is 25.6 on
25 degrees of freedom for the reference (consistent with an exactly geometric law) and 14,728
on 24 for the orbit, so the orbit law is measurably not geometric; the visible Rule 30-orbit
signature is the excess of about 25,000 blocks at lifetimes 13 and
14 (a factor 1.47 and 1.25 over `2^-k`), which is not resolved further here. Full histograms,
including blocks born within 32 cells of the centre, are in `source_boundary.json`.
Conjectured: on the uniform measure the survival coin is fair and independent at each step by
left permutivity (the read cell lies left of everything the block's history depends on at that
row); this is not proved here.

## 3. The reformulated R1 on driven half-planes (proved)

**The Rule 90 split source at column `-1` restricted to the zero set of a periodic centre is
`c_(t+1) XOR rho_t`, so it is eventually periodic exactly as often as `rho` is, under Rule 30
and under Rule 210 alike.** By left permutivity `x(t,-1) = c_(t+1) XOR (c_t OR rho_t)`, and
`s_t(-1) = x(t,-1)(1 - c_t)` vanishes on the ones of `c` and equals `c_(t+1) XOR rho_t` on its
zeros; the same expression arises under Rule 210 from `x(t,-1) = c_(t+1) XOR ((NOT c_t) AND
rho_t)`. Checked on simulated diagrams with the centre forced through `x(t,-1)` (`verify.py`
V5, 63 words of period at most 6, 20 random left rows each, 30 steps, 0 violations). Since the
XOR of a sequence with a periodic one preserves eventual periodicity, the reformulated R1
obligation ("a periodic centre forces the source column at `-1` to be eventually periodic on
`Z(c)`") is the pin biconditional `r30-gap-pin-biconditional-eventually-periodic` relabelled,
uses only (A), holds verbatim for Rule 210, and is support, not a closing step. The exhaustive
period-count comparison of `driven_source.py` (period at most `Q` on the zero set for every
`rho` word of length 20) was not run (section 5); its outcome is fixed by the identity: the
counts agree for "eventually periodic", and can differ only in the exact period through the
XOR with the periodic sequence `c_(t+1)|Z`.

## 4. Admissibility

Section 1 uses the exact cone, so (A), (B) and (C) together; its Rule 210 outcome is a
different, nonempty exclusion set for every word, and Rule 90 is empty. The latch-only /
cone-only split localises which exclusions need more than (A). Section 2's block lemma uses
(B) and (C) directly and is false for Rule 210, where `11` never forms on the orbit. Section 3
uses (A) only and is Rule 210-shared. No statement here is a closing step; the finite instances
settled are the exclusion sets themselves.

## 5. Unfinished runs

- `uv run --no-project python trace_exclusions.py --extend --pmax 8 --N 24` (writes
  `sample_extension.json`; periods 2 to 6 complete in `sample_extension.log`, 7 and 8 running).
- `uv run --no-project python driven_source.py` (writes `driven_source.json`, about 2 minutes).
