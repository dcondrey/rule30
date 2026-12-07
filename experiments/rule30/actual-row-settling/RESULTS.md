# Actual lone-seed right halves as seeds of the driven half-line: no settling advantage at periods two and three, universal settling at period four

Dated 2026-10-08. Question: the per-word exclusion criterion (driven left
half-plane theorem plus pin identity) excludes a centre word `w` for the lone
seed as soon as the right half-line driven by `w` has an eventually periodic
response on `w`'s zero set for every right seed that can occur. Every
catalogued route quantifies over arbitrary finite seeds. The lone seed's
right half at a hypothetical onset `t0` is not arbitrary: it is the actual
row `x^(t0)` restricted to cells `1..t0`, with the regular right-edge region
and the ancestry property. This directory asks the plain question whether
those actual rows settle where generic seeds do not. Catalog check before
running: no record drives actual lone-seed rows by a hypothetical periodic
centre; `r1_zero_set` and `trace_left_edge` name an "actual-orbit entry
restriction" as a desired theorem.

**Method** (`actual_rows_01.py`, `actual_rows_word.py`). The lone-seed orbit
is computed to time 3,072; for `t0` in {64, 128, 256, 384, 512, 768, 1024,
1536, 2048, 3072} (period two) or {64, 256, 512, 1024, 2048, 3072} (other
words) the actual right half of width `t0` is driven by the word at every
phase for 8,192 zero times. Settling is judged by the catalog's criterion
(`wall-01-response/summarize01.py`): the least `p <= 64` with
`rho_k = rho_(k+p)` on the second half of the zero-time response;
undetermined otherwise, with the set of gaps between ones reported. Controls
are random rows of the same width and the same number of ones. The onset
phase matching the actual centre value `x_0(t0)` is among the phases run.

**Period two (`01`).** All 20 actual cases (ten onsets, two phases) are
undetermined with the A20 gap law `{3, 5}`; 19 of 20 random controls are
the same, one settles to the period-7 word `0100001`. The actual rows are
indistinguishable from generic seeds through 16,384 steps.

**Period three.** `001`: of 18 actual cases, 6 settle to the period-14 word
of the catalog's settled class and 12 are undetermined with gaps
`{2, 8, 10, 12}`; the six random controls split 1 to 5 the same way. `011`:
all 18 actual cases and all controls undetermined with gaps `{1, 2}`.

**Period four.** `0001`: all 24 actual cases settle to a rotation of `010`
(one phase at `t0 = 256` to constant 0), as do all controls. `0011`: all 24
settle to period 1 or 2. `0111`: all 24 settle to constant 0 (the safe-set
regime), as do all controls. Widths up to 3,072 are far beyond the
catalog's exhaustive settling (width 27 at `0111`, 24 to 26 at `0011` and
`0001`), and no seed of either kind fails to settle within the horizon.

**Reading.** At periods two and three the ancestry of the lone seed is
invisible at the response level: actual rows behave exactly like random
rows of the same width and density, so the singleton cannot be exploited
through a settling hypothesis at these periods, and an exclusion of periods
two and three for the lone seed must use its structure elsewhere than in the
right response (the catalog's left-side formulations S3, SEP, mortality,
BWH+). At period four every seed tested settles, actual or random, up to
width 3,072, which supports the catalog's open settling lemmas at `0111`,
`0011` and `0001` and makes the all-seed settling proof at period four the
nearest unconditional extension of the excluded-periods theorem: it would
exclude all three period-four words for every left-finite configuration,
the lone seed included. Scope: finite horizon of 16,384 steps; settling
observed is settling within the horizon, non-settling observed is absence
of a period at most 64 on the second half.

Reproduction:

```sh
uv run --no-project python actual_rows_01.py 8192
for w in 001 011 0001 0011 0111; do uv run --no-project python actual_rows_word.py $w 8192 64 256 512 1024 2048 3072; done
```

## 2. Period four: settling time is width-independent for random seeds, and a far one re-triggers settled seeds (2026-10-08)

**Where the catalog stands at `0001`.** `K u {0001}` is closed with all zero-phase
samples fixed except `e_k = x_2(4k) = [prefix 0111]`, with the exact law
`e_(k+1) = [prefix 0011 and (x_5 OR x_6)]` (`r30-w4-0011-0001-one-bit-reductions`);
every seed of width at most 28 enters the union by block 120 and has `e`
eventually 0; the cap families `D^m Z`, `0 D^m Z` prove settling seed by seed
to width 26; no bounded-width prefix invariant certifies the lock to width 22
(`r30-wc-no-prefix-closure-through-width-22`), and at `0111` the window
abstraction provably cannot carry the finiteness of the seed
(`r30-dhs-finiteness-is-the-missing-hypothesis`). The open lemma is that a
finite seed, once in `K`, begins `0111` at only finitely many block times; the
entry-descent work at `0111` shows worst-case event counts near twice the
width and that no rank bounded by width or by ones exists.

**Settling time does not grow with width** (`settle_time_vs_width.py`, 40
random seeds per width, `0001`): mean settling time 77, 57, 82, 64, 101 steps
and maximum 297, 189, 321, 253, 377 at widths 16, 32, 64, 128, 256. The
exhaustive maxima (1,260 at width 26 for family entry; preperiod 1,103
samples at width 28) are rare extremal seeds; a typical seed of any width
settles within a few hundred steps. The mechanism that settles a seed is
therefore local to the wall and insensitive to the width of a random tail.

**A single far one re-triggers settled seeds** (`retrigger.py`, 120 random
seeds of width 24, far one at every `m` from 25 to 84, 400 blocks). After a
seed's last event block `k0`, placing one additional one at cell `m` produces
a later event in 11.9 percent of `(seed, m)` pairs at `0001` (856 of 7,200)
and for 93 of the 120 seeds at some `m`, with the latest re-trigger 583
steps after `m`; at `0111` the rates are 3.3 percent (235 of 7,200), 43 of
120 seeds, latest 435 steps after `m`.

**Reading.** Finiteness is necessary at both period-four words in the
concrete sense that an isolated tail cell, arbitrarily far out, revives the
events a settled seed had stopped producing; an infinite tail with such
cells placed where they re-trigger will produce events forever, so the
all-infinite-rows hypothesis of the exclusion criterion fails at period four
and no cone or free-exterior window certificate can exclude these words.
What a finite seed has and an infinite tail lacks is not width (random tails
of width 3,072 settle as fast as width 16) but the absence of fresh ones
beyond its support: every re-trigger here is caused by a one that the seed
itself did not contain. The period-four exclusion for the lone seed is thus
exactly the catalog's open lemma, a finiteness argument charging the seed's
own ones, and nothing measured here shortens it; the re-trigger rates
quantify how far the words are from any uniform certificate.
