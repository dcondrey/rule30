# Subword complexity at 10^9 bits: `L(10^9) = 57`, and the exclusion that follows

Status: **an exact deterministic measurement at the full depth of the cached
column. Its period exclusion REPRODUCES a bound that is already public; the new
content is the exact value of `L(N)`, its shape across seven octaves, and the
completeness statements below. Obstruction H applies here exactly as it applies
to `RESULTS-subword-complexity-extended.md`: no finite prefix can imply
aperiodicity.**

Supersedes the `N = 2^23` numbers of `RESULTS-subword-complexity-extended.md`
rather than independently confirming them; it is the same method and the same
verified tool chain at 119x the depth.

## 1. Headline

At `N = 10^9` bits of the lone-seed Rule 30 centre column:

```text
longest repeated factor        L(10^9) = 57            (exact, not a lower bound)
max_n p(n)                             = 999,999,943   = N - L, attained at n = 58
excluded                       r + q  <= 999,999,942
equivalently forced            r + q  >= 999,999,943
```

Every length-58 factor of the prefix is distinct; some length-57 factor repeats.

**This exclusion is a reproduction, not an advance.**
`RESULTS-subword-complexity-extended.md` §1 records that the `~10^9` exclusion is
already public via the prize announcement. What that public claim did not carry
is the exact constant: the bound is `N - L(N) - 1`, and `L(10^9) = 57` is what
makes it `999,999,942` rather than an order of magnitude. The measurement is
reported as validation and is labelled as validation.

## 2. The ladder

One tool, one bit-order, eight prefix lengths of one cached column.

| `N` | `L(N)` | `2 log2 N` | `L - 2 log2 N` | `argmax_n` | `max_n p(n) = N - L` | excluded `r + q <=` |
|---|---|---|---|---|---|---|
| 2^23 = 8,388,608 | 43 | 46.00 | -3.00 | 44 | 8,388,565 | 8,388,564 |
| 2^24 = 16,777,216 | 49 | 48.00 | +1.00 | 47 | 16,777,167 | 16,777,166 |
| 2^25 = 33,554,432 | 50 | 50.00 | 0.00 | 50 | 33,554,382 | 33,554,381 |
| 2^26 = 67,108,864 | 50 | 52.00 | -2.00 | 51 | 67,108,814 | 67,108,813 |
| 2^27 = 134,217,728 | 51 | 54.00 | -3.00 | 51 | 134,217,677 | 134,217,676 |
| 2^28 = 268,435,456 | 53 | 56.00 | -3.00 | 53 | 268,435,403 | 268,435,402 |
| 2^29 = 536,870,912 | 56 | 58.00 | -2.00 | 56 | 536,870,856 | 536,870,855 |
| 10^9 | 57 | 59.79 | -2.79 | 58 | 999,999,943 | 999,999,942 |

`L(N) - 2 log2 N` stays in `[-3, +1]` across seven octaves, so the
`L(N) ~ 2 log2 N` heuristic of `RESULTS-subword-complexity-extended.md` §4 holds
at 119x its previous range, with the column sitting a little under the
heuristic rather than on it.

**The lemma `max_n p(n) = N - L` is confirmed at all eight lengths with no
exception**, which is the one identity the whole exclusion rests on. Its
*location* moves as that document predicts: `argmax_n = L + 1` at five lengths
and a little lower where `p` ties across the top (`N = 2^24`, `argmax = 47` with
`L = 49`; `N = 2^26`, `argmax = 51` with `L = 50`).

`2^29` is the last dyadic rung available. The next would need `2^30 =
1,073,741,824` bits and the cache holds `1,000,000,848`.

**Why `10^9` and not the full `1,000,000,848`.** The cache carries 848 more bits
than are used. `10^9` is the depth the public prize claim is stated at, so it is
the comparison point; the extra bits are left out to keep the two numbers about
the same object, not because of any limit in the tool.

## 3. Completeness: every length-25 word occurs

`p(n) = 2^n` exactly for `n = 1..25`. **All 33,554,432 binary words of length 25
occur in the first `10^9` bits of the centre column.** This is an exact count,
not an estimate.

The first incomplete length is `n = 26`:

| `n` | words absent | `E[absent] = 2^n e^(-A/2^n)` | deviation | three i.i.d. seeds |
|---|---|---|---|---|
| 25 | 0 | 0.0 | - | 0, 0, 0 |
| 26 | 27 | 22.7 (sd 4.8) | +0.91 sd | 22, 25, 22 |
| 27 | 77,823 | 77,994.5 (sd 279.3) | -0.61 sd | 77,829; 77,761; 78,095 |

Both deviations are within one standard deviation of the random-word
expectation, in opposite directions.

## 4. `L(N)` against an i.i.d. null

Three i.i.d. Bernoulli(1/2) streams of `10^9` bits, seeds `31415926 + s`, pushed
through the identical tool at five ladder points.

| `N` | Rule 30 | seed 00 | seed 01 | seed 02 | inside the 3-seed range |
|---|---|---|---|---|---|
| 2^23 | 43 | 45 | 47 | 44 | no (below) |
| 2^25 | 50 | 49 | 49 | 48 | no (above) |
| 2^27 | 51 | 51 | 50 | 56 | yes |
| 2^29 | 56 | 54 | 57 | 57 | yes |
| 10^9 | 57 | 55 | 57 | 57 | yes |

**Three seeds is a weak band and the two exits from it are not evidence.** For an
exchangeable fourth draw, the probability of landing outside the range of three
previous draws is `2/4 = 1/2`; two exits in five nested, and therefore
non-independent, prefix lengths is what that predicts. The band is reported as a
three-seed band and is never described as though it were twenty seeds.

At `N = 10^9` a twenty-seed band is available from the closure run of §6, and it
settles the question properly: `L(10^9)` over twenty i.i.d. seeds spans
`[55, 59]`, and Rule 30's `57` is the centre of that range.

## 5. Method, and the two places this differs from `analyze.c`

`experiments/rule30/billion_subword.c`, gated against the existing verified
`experiments/rule30-subword-extended/analyze.c`.

**Cache validation, before any statistic.** The payload of
`a20_deep_simulation/ref/wdr_billion.bin` (sha256 `15858d84...4229612`, 125,000,345
bytes, offset 239, MSB-first) carries the known 29-bit witness; bit-reversed
per byte it is **byte-identical over its whole 1,048,576-byte length** to
`rule30_center_8388608.bin`, produced by a different generator, and matches
`a18_cryptanalysis/seq/rule30.npy` over `2^18` bits. Three independently produced
caches agree. Nothing here regenerates the column.

**Gate.** At `N = 2^23` the tool reproduces `analyze.c` exactly:
`L = 43`, `max_n p(n) = 8,388,565`, `argmax_n = 44`, exclusion `8,388,564`.

**Difference 1, the 64-bit cap is escalated rather than reported.** `analyze.c`
sets `L_is_only_a_lower_bound` when the longest repeat reaches the 64-bit window
width, and `2 log2 10^9 = 59.8` leaves only a few bits of headroom. Widening the
key to 128 bits would take 16 GB to 32 GB and not fit. Instead a 64-bit collision
is escalated: the duplicated window values are collected, their start positions
recovered in one `O(N)` rescan, and each colliding pair extended bit by bit in
the source. Exact `L` at any length, `O(1)` extra memory.

*The Rule 30 data never triggers this path*, so it is gated separately on a
`10^6`-bit i.i.d. string carrying one planted 100-bit repeat. The tool returns
`L = 103` and 40 duplicated 64-bit window values; an independent two-sided
extension of the two planted copies in numpy gives left extension 0 and right run
103, and `40 = 103 - 63` is the exact number of full windows a length-103 repeat
produces. Escalation confirmed against code that does not share its
implementation.

**Difference 2, one pass instead of 64.** `analyze.c` takes 64 masked passes over
the sorted array. Here a single pass histograms the adjacent common-prefix
lengths `cp[i] = clz(w[i-1] XOR w[i])`; distinct top-`n`-bit values are
`1 + #{i : cp[i] < n}`, so one 65-bin histogram answers every `n` at once and its
highest occupied bin is `L`. At `10^9` the whole run is 28.1 s.

```sh
cc -O3 -march=native -o billion_subword experiments/rule30/billion_subword.c
./billion_subword <centre.bin> 1000000000 N1000000000
```

## 6. One exploratory observation, and its closure

`p(n)` for `n` in the mid-30s at the three largest prefix lengths sits below all
three i.i.d. seeds, i.e. the column shows slightly more repeated factors than the
seeds do. **This was not pre-registered** —
`PREREGISTRATION-billion-scale-battery.md` §3 registers this track as a
deterministic measurement carrying zero hypotheses — and it does not survive
being counted properly:

* `p(38)` and `p(39)` on one string share nearly all their information, so
  "consistent across `n = 35..44`" is about one observation, not ten;
* `2^27`, `2^29` and `10^9` are nested prefixes of one string, so those are not
  three observations either;
* with three seeds, the chance that an exchangeable draw exceeds the maximum of
  three is `1/4`.

A nominal `z` cannot rescue it. The Poisson model `E[D(n)] = A^2/2^(n+1)` places
all three i.i.d. seeds 4-5 sd below its own mean in the same direction at
`n = 38`, so the model carries an unknown bias and differences read against it
are not in units of anything.

**Closed.** One statistic, `D(40) = (N - 39) - p(40)` at `N = 10^9`, against
twenty i.i.d. seeds (`600000 + 7s`), criterion fixed before the run as
inside/outside the twenty-seed `[min, max]`, null probability of falling outside
`2/21 = 0.0952`:

```text
rule30 D(40)          456,329        (p(40) = 999,543,632)
20 seeds  min         451,261
          max         457,083
          mean        454,860
rule30 inside range   yes
```

**CLOSED: no effect.** The three-seed observation was the `1/4` event it looked
like. It is recorded here, with its closure, so it is not rediscovered as a
route.

The same twenty runs give a far better null band for `L` than §4's three seeds:

```text
L(10^9) over 20 i.i.d. seeds   min 55   max 59
L(10^9) for Rule 30            57, the centre of that range
```

## 7. What this cannot do

Obstruction H. The measurement is a statement about a finite prefix. `p(n) <= r+q`
for every `n` gives a lower bound on `r + q` from below-the-horizon data and can
never give the `f -> infinity` that P1 needs; `RESULTS-subword-complexity-extended.md`
§2.1 states the exact form: the column is not eventually periodic **iff**
`N - L(N) -> infinity`, and no finite prefix supplies that limit. Nothing here
touches P2.

What is citable is the exact constant `L(10^9) = 57`, the `L(N)` ladder across
seven octaves, and the length-25 completeness statement.
