# What a proof at period four has to supply: the pinned left half is structureless, and the right half's column-1 language grows exponentially

Dated 2026-10-01. Computations `forced_phases.py`, `left_only_sustain.py`, `extend_left_only.py`,
`late_trace_sets.py`; independent check `verify.py`, receipt `verification.json`. Artifacts in
this directory: `left_only_sustain.json`, `left_only_small_0011_0001.json`,
`extend_<word>.json`, `late_trace_counts_<word>.json`. No proof of P1 at any period-four word is
given here. What follows is the proved chain, the open statement it leaves at each word, and
four candidate routes tested and found unable to supply it.

## 1. The proved chain and the open statement

For a periodic word `c` and a nonzero finite row whose centre column is eventually `c`, the
following are proved and catalogued:

* the rule at the centre gives `l_t = c_(t+1) XOR (c_t OR r_t)` for the columns `l = x_(-1)`,
  `r = x_1`, so at a one-time of `c` the value of `l_t` is forced to `1 XOR c_(t+1)` whatever
  `r` is (the pin), and at a zero-time `l_t = c_(t+1) XOR r_t`
  (`r30-gap-pin-biconditional-eventually-periodic`);
* `l` is not eventually periodic for any finite left part and nonconstant periodic drive
  (`c4526cb8dfb7eb13`, proved from left permutivity and the speed-one left edge alone);
* hence `r` restricted to the zero set of `c` is not eventually periodic, and the word is
  excluded as soon as every finite right half `R` gives `r|Z` eventually periodic in the driven
  right half-line `RHP(R, c)` (`r30-dhs-per-word-exclusion-general-period`); a stronger
  sufficient condition is that column 1 itself is eventually periodic
  (`r30-dhs-period-four-adjacent-column-periodicity`);
* by the dichotomy of section 5 (b3) of
  `../p1-period2-invariant/uc/r1-r1zero-prove-driven-lhp-column-minus-one-aperiodic-direct/PROOF.md`,
  the word is also excluded if no finite left part keeps the left half-plane consistent with the
  pin for ever, a statement about the left half alone;
* the two-sided sustain time `T_c(W)` is `W` plus the longest zero run of the left completion
  past the support (`r30-frs-sustain-time-left-completion-reduction`), and the word is excluded
  exactly when `T_c(W)` is finite for every `W`.

So at each of `0001`, `0011` and `0111` the open statement can be attacked from the left (the
pin is never satisfiable for ever) or from the right (every finite right half settles on the
zero set). The census evidence for settling is complete through seed width 14 and sampled to
32 at all three words. Sections 2 to 4 test what each side can carry.

## 2. The left half with the pin carries no structure beyond its count

**Beyond the support the free bits are forced.** With the centre fixed to `c`, the left
completion `L(k) = x_(-k)(0)` satisfies `L(k) = l(k-1) XOR G_k(l(0), ..., l(k-2))`, because the
anti-diagonals `a_k[t] = s(t, -(k-t))` obey `a_k[k-1] = l(k-1)` and
`a_k[t] = a_k[t+1] XOR (a_(k-1)[t] OR a_(k-2)[t])`. For the left half alone, `l` is pinned at
one-times and free at zero-times. Past the support (`k > W`) a zero-time bit is therefore forced
by `L(k) = 0`, and at a one-time `L(k)` is fixed and must vanish. The only freedom is the
zero-time bits before `W`, about `2^(W z / p)` seeds for a word with `z` zeros, and each seed's
continuation is deterministic. `extend_left_only.py` uses this. Its maxima equal those of a full
enumeration of the free bits (`left_only_sustain.py`) at all 198 widths and phases with `W <= 50`
that are below the latter's cap, and `verify.py` re-derives 91 of them by forward simulation of
the left half-plane from every left half `y`. The pin screen of
`../p1-period2-invariant/uc/r1-r1zero-screen-pin-pi-no-periodic/` measured the same quantity
through `W = 24` with rows that include the centre cell; its excess 5 to 9 at `0111` is this
section's overhang shifted by one.

**The left-only overhang tracks a structureless null at all three words.** If each pinned bit
behaved as a fair coin, the best of `2^(W z / p)` seeds would survive about `(W z / p)` pinned
bits, an overhang of about `W z / (p - z)`: `W / 3` for `0111`, `W` for `0011` and `3W` for
`0001`. Left-only overhang `K_L(W) = T_L(W) - W`, maximised over phases, against that null and
against the two-sided overhang `K(W)` of `../finite-row-sustain/`:

| Word | W | 48 | 56 | 64 | 72 | 76 | 80 | 84 | 88 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `0111` | `K_L` | 15 | 19 | 22 | 24 | 27 | 24 | 30 | 26 |
| | null `W/3` | 16 | 19 | 21 | 24 | 25 | 27 | 28 | 29 |
| | two-sided `K` | 12 | 10 | 14 | 9 | 17 | 13 | 10 | 13 |

| Word | W | 16 | 24 | 32 | 40 | | Word | W | 8 | 12 | 16 | 20 | 24 |
|---|---|---:|---:|---:|---:|---|---|---|---:|---:|---:|---:|---:|
| `0011` | `K_L` | 17 | 25 | 30 | 39 | | `0001` | `K_L` | 23 | 27 | 57 | 53 | 61 |
| | null `W` | 16 | 24 | 32 | 40 | | | null `3W` | 24 | 36 | 48 | 60 | 72 |
| | two-sided `K` | 6 | 7 | 9 | 9 | | | two-sided `K` | 5 | 7 | 7 | 7 | 11 |

The comparison was pre-registered before the extension ran: a left-only overhang of 22 or more at
some `W >= 72` at `0111`, with the two-sided overhang at most 18, rules out the left half as the
carrier of the constraint. It fired at `W = 72`, 76, 80, 84 and 88, where the two-sided overhang is
9 to 17. Below `W = 46` the left-only and two-sided values at `0111` are equal at 15 widths and
differ by at most 10, which is where the null itself is small; the agreement there is not
evidence of structure. The reading is that the pin restricts
the left half by its count of forced bits and by nothing else visible at these widths. Whether
the pin is satisfiable for ever (PIN-Pi for these tails) is not decided by this, but an argument
for it would have to find structure that the left half, measured this way, does not show. The
constraint that keeps the two-sided overhang near 10 comes from the right half.

**Single-cell forcing ends at column 10.** With `u` the free bits, each cell `s(t, -k)` is a
Boolean function of `u`. A cell equal to 1 for every `u` at a column `-k` with `k` larger than the
support plus a period would contradict the zeros ahead of the speed-one left edge, as in the
proof of `c4526cb8dfb7eb13`. At every rotation of `0111`, the forced cells of columns `-1` to
`-40` all lie in columns `-1` to `-10`; for the rotation `0111` they are
`.001 .10. .1.. 0.00 .1.. ..0. .1.. .... .... ..0.` (columns `-1` to `-10`, phases 0 to 3, `.`
free), and no cell of columns `-11` to `-40` is forced. `verify.py` confirms columns `-1` to
`-16` by explicit enumeration of all 128 assignments. That direct contradiction is therefore not
available, and any left-side argument has to use the joint constraint.

## 3. The right half's late column-1 language grows exponentially in the seed width

**A finite, width-independent set of late traces would give settling, and there is none.** Let
`Λ(W, J)` be the set of windows `(x_1(W), ..., x_1(W+J-1))` of `RHP(R, c)` over all right halves
`R` of width `W`. If the late traces formed one finite set of infinite sequences, independent of
`W` and mapped into itself by a shift of one period, every trace would be eventually periodic.
Counts at phase 0:

| Word | W | `J` = 20 | 40 | 80 | 160 | 320 | 640 |
|---|---|---:|---:|---:|---:|---:|---:|
| `0111` | 12 | 48 | 153 | 428 | 576 | 583 | 583 |
| | 16 | 47 | 209 | 1,213 | 3,236 | 3,570 | 3,571 |
| | 20 | 46 | 213 | 1,940 | 11,991 | 18,355 | 18,470 |
| `0011` | 12 | 24 | 77 | 348 | 757 | 795 | 795 |
| | 16 | 24 | 92 | 728 | 4,977 | 7,251 | 7,289 |
| | 20 | 24 | 96 | 974 | 17,465 | 60,430 | 63,162 |
| `0001` | 12 | 43 | 148 | 535 | 831 | 857 | 857 |
| | 16 | 47 | 197 | 1,491 | 5,070 | 6,270 | 6,277 |
| | 20 | 47 | 207 | 2,230 | 19,987 | 40,507 | 41,227 |

At each `W` the count stops growing once the window covers the seeds' transients, and the
saturated count grows by a factor of 5 to 9 per four widths, about 1.5 to 1.75 per width. The
pre-registered kill had two parts. Growth with `J` at fixed `W` without saturation did not fire,
and cannot, since a fixed width has finitely many seeds. Inequality of the sets at consecutive
widths fired at every `J`, but that comparison sets traces from time 12 against traces from
time 16 and is not the inclusion the route needs. The decisive evidence is the growth of the
saturated count with `W`, which was not the pre-registered criterion: a set that grows without
bound in `W` cannot be one finite set of traces. The short-window counts that looked width-independent, about 46 at `J = 20` and about 210
at `J = 40` for `0111`, measure only the first few dozen steps after time `W`, before the
transients have resolved. That corrects section 4 of `../finite-row-sustain/RESULTS.md`, which
read the 40-step count as the late trace set stopping growth with `W`. `verify.py` re-derives the
`W = 12`, `J = 160` counts by a plain-list simulator.

## 4. What remains

At each of the three words the open statement is the right-half one: every finite right half
`R` gives a column-1 trace of `RHP(R, c)` that is eventually periodic on the zero set of `c`.
Together with the proved chain of section 1 it excludes the word as an eventual centre column.
The routes tested so far, and why each cannot supply it:

* **uniform cone certificates** (`../driven-halfline-settling/` sections 14 to 16): impossible
  at `0001` and `0011`, where finite seeds settle to different values, and at `0111` none exists
  below depth 524, because the forgetting onset grows with the seed width;
* **window automata with a free exterior** (`r30-dhs-settling-certificate-rule210-only`): a mixed
  cyclic component at every window size through 20, since the abstraction cannot see where the
  seed ends;
* **the pinned left half** (section 2): its overhang is the structureless null at all three
  words, and no cell beyond column 10 is forced;
* **a finite width-independent late-trace set** (section 3): the late language grows by 1.5 to
  1.7 per width.

What the four have in common is that each replaces the finite seed by a bounded object: a fixed
depth, a fixed window, a count of forced bits, or a fixed set of traces. The measured onsets
(404 to 520 at `0111` for widths 13 to 15, 12,941 for a width-8 seed at `1^6 0^7`) and the
exponential late language say the seed's influence on column 1 is not bounded in any of these
ways. An argument for settling at these words therefore has to be non-uniform in the seed and
use its finiteness through a quantity that shrinks over time for each seed separately, a
potential tied to the seed's right edge or to the region where it still differs from the empty
seed. None is proposed here; the data constrain its form but do not suggest one.

## Reproduction

```sh
cd experiments/rule30/left-pin-forcing
for w in 0111 1110 1101 1011; do uv run python forced_phases.py $w 40; done
uv run python left_only_sustain.py 0111 50                  # writes left_only_sustain.json
uv run python extend_left_only.py 0111 48,52,56,60,64,68,72,76,80,84,88
uv run python extend_left_only.py 0011 16,24,32,40
uv run python extend_left_only.py 0001 8,12,16,20,24
for w in 0111 0011 0001; do uv run python late_trace_sets.py $w 12,16,20 640; done
uv run python verify.py                                     # writes verification.json
```

`left_only_small_0011_0001.json` holds the full-enumeration values for `0011` (`T` cap 46) and
`0001` (cap 31) at even `W <= 14`, produced by `left_only_sustain.left_only` with those caps and
used by `verify.py`. The two-sided overhangs quoted in section 2 are the phase maxima of
`../finite-row-sustain/generated/summary.json`.
