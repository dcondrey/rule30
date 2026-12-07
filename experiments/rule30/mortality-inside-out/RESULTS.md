# Left-only mortality turned inside out: exact formulation, the bridges, and three adversarial measurements

Dated 2026-10-15. Scripts in this directory run as `uv run --offline --no-project --with numpy python <script>`;
`selftest.py` gates the primitives against `../left-diagonal-family/pin_halving.json` (all 63 count sequences
agree) and against Lemma E. Nothing here is a proof of mortality. The document fixes the exact statement, the
logical relations among the three statements in circulation (mortality, the counting law, a balance lemma),
the point at which the fresh-bit argument ends, and then reports three measurements designed to refute
specific proof shapes. No record is attached.

## 1. The exact objects

**Setting.** `LHP(L, w)`: cells `x_j(t)`, `j <= -1`, `t >= 0`; column 0 is the drive `x_0(t) = w(t)`, `w`
periodic of period `p` with `s >= 1` ones per period (density `d = s/p`); Rule 30
`x_j(t+1) = x_(j-1)(t) XOR (x_j(t) OR x_(j+1)(t))`. The initial row `L` is supported in `[-W, -1]` with
`x_(-W)(0) = 1`; `W` is its width and the `W - 1` cells `x_(-W+1..-1)(0)` are free. Time is cellular-automaton
steps. A one-time is a `t` with `w(t) = 1`; the check at a one-time `t` is
`x_(-1)(t) = 1 XOR w(t+1)` (the pin). Checks are indexed by one-times, so `n` checks span about `n/d` steps.
A row survives `n` checks if its first `n` pins hold; `S(W, n)` is the set of width-`W` rows surviving `n`
checks, nested by definition.

**Mortality at `w` (left-only).** Every finite `L`, of every width, fails some check. Negation: some width `W`
and some row of width `W` pass every check for ever (an immortal finite seed). For a fixed `W` mortality is a
finite computation (enumerate `2^(W-1)` rows); the theorem is the quantifier over `W`.

**Why it is the obstruction.** If a nonzero finite row has centre column eventually `w` from time `t_0`, its
left part at time `t_0` is a finite left row whose `LHP` under drive `w` passes every check (the rule at the
centre with `x_0 = 1` masks the right neighbour). So left-only mortality at every `w` with a one gives strong P1
for nonconstant tails; the dichotomy (b3) of
`../p1-period2-invariant/uc/r1-r1zero-prove-driven-lhp-column-minus-one-aperiodic-direct/PROOF.md` is that if
it fails, a proof of P1 must use the right half.

**Trace coordinates (known: addendum 5 section 1 of `../proof-sprint-20261009/track-a/PERIOD2_DECISION.md`,
section 2 of `../left-pin-forcing/RESULTS.md`).** With `l(t) = x_(-1)(t)`, left permutivity gives
`x_(-k)(0) = l(k-1) XOR G_k(l(0..k-2), w)`. So the row is in triangular bijection with `l(0..W-1)`, the free
cells with `l(0..W-2)`, and `l(t)` for `t >= W` is determined by the row. The pinned configurations with column
0 equal to `w` and column `-1` pinned at one-times are in bijection with `{0,1}^Z`, `Z` the zero-times (every
column `-1` gives a valid `LHP`, (b1) of the same document); time translation by `p` acts on them as the shift
by `p - s` symbols. The pinned half-plane therefore carries no dynamical constraint at all; the whole content
of mortality is the interaction of this full shift with the condition `x_(-k)(0) = 0` for `k > W`, which in
trace coordinates reads: `l(t) = G_(t+1)(l(0..t-1))` at every zero-time `t >= W`, and
`G_(t+1)(l(0..t-1)) = 1 XOR w(t+1)` at every one-time `t >= W`.

**Where the fresh-bit argument ends.** The check at a one-time `t` is permutive in `x_(-(t+1))(0)`. For
`t <= W - 2` that cell is free, so each such check halves `S` exactly (verified in `pin_halving.json` at every
word and width). The check at `t = W - 1` is permutive in the fixed cell `x_(-W)(0) = 1` and the checks at
`t >= W` in cells outside the support; from `t = W - 1` on every check is a condition on already-determined
bits and nothing forces its pass fraction. After the fresh phase exactly `2^((W-1) - #{one-times <= W-2})`
rows remain, about `2^((1-d)W)`.

**What a survivor set is after the fresh phase.** Write `Pi_w` for the pinned rows, the time-0 rows of the
pinned configurations (a Cantor set, `r30-ldf-pinned-cantor-set-01` at 01). A width-`W` row survives the fresh
checks exactly when it agrees with some point of `Pi_w` on `[-W, -1]` (left permutivity: the first `W - 1`
trace values can be matched by a choice of free bits, and the match fixes the row), and it survives the checks
through time `W + m` exactly when some point of `Pi_w` agrees with it on `[-W, -1]` and vanishes on
`[-W-m, -W-1]`. The survivor sets are the zero-extendable prefixes of the Cantor set, and mortality at width
`W` is the statement that the zero runs of points of `Pi_w` starting at depth `W + 1` have bounded length
(compactness gives the converse: unbounded runs at one depth yield an eventually zero point). At drive 01 the
rows surviving the fresh phase have, at even times, their four rightmost cells `(x_(-1), x_(-2), x_(-3), x_(-4))`
in `{0001, 0101, 0110, 1010}`: the pins at `2k+1` and `2k+3` read as `x_(-1) = NOT x_(-2)` and
`x_(-4) = NOT x_(-3) AND x_(-2)` at time `2k` (section 5 finds these four classes equally populated with equal
mean lifetimes). The pin at `2k + 2j + 1` is a condition on the rightmost `2j + 2` cells at time `2k`, permutive
in the leftmost; the conditions never close up into a finite-window condition because the window grows with `j`.

## 2. The three statements and their logical order

- **Counting law** (`r30-ldf-counting-law-bounded-deviation`, conjectured): `|S(W, n)| <= 2^(W - n + C)` for a
  universal `C` (about 6). It implies `S(W, n) = EMPTY` for `n > W + C`, i.e. mortality with the linear lifetime
  bound `(W + C)/d` steps. It is strictly stronger than mortality.
- **Balance lemma** (any statement of the form "every nonempty survivor set loses a fraction `1/2` within `b`
  checks"): it gives `|S(W, n)| <= 2^(W - 1 - n/b)`, a counting law with constant `b`, hence mortality with a
  linear bound. Applied to a singleton survivor set it says the last survivor dies within `b` checks; for a
  hypothetical immortal seed `y` the set `S(W, n)` contains `y` for every `n`, so the lemma applied there is
  mortality itself. Any statement that implies mortality and quantifies over the full survivor sets contains
  mortality for singletons, which is the theorem. Only a per-seed quantity (a well-founded measure using the
  seed's own structure) or a global non-constructive identity escapes this.
- **Mortality** is the weakest of the three and gives no lifetime bound. The survivor count alone cannot close
  it: `|S|` is non-increasing (addendum 5 section 2) and nothing prevents `|S| = 1` for ever.
- The counting law is the fair-coin null for the maximum: if the post-fresh checks were independent fair coins
  on the `2^((1-d)W)` survivors, the longest-lived would pass about `(1-d)W + O(1)` more, i.e. `W + O(1)` in
  all. The measured `M(w)` of `../p1-period2-invariant/forward-boundary/forward_survivor_plateau_w2-40.log`
  (drive 01, phase 0) sits at `w - 1 - C` with `C` between `-4` and `+2` for `w = 12..40`.

## 3. Three mechanisms that could replace the fresh bits, and what kills each

1. **Conditional bias.** After the fresh phase the next check could be biased against survivors, or
   correlated with the free bits, strongly enough to force extinction. Cheapest refutation: measure the
   per-check kill fraction and its dispersion on the survivor sets at every offset past `W`; a kill fraction
   indistinguishable from `1/2` with binomial dispersion leaves nothing to prove. Section 5.
2. **Trajectory merging.** The forward map on finite rows is at most two-to-one (`r30-fbc-two-to-one-backward-map`),
   so distinct survivors may share futures; if merging were exponential the number of independent trajectories
   after the fresh phase would be far smaller than the survivor count and a different counting object would
   govern extinction. Cheapest test: count distinct current rows among survivors and the in-degree of the step.
   Section 4.
3. **Structured long-lived families.** The counting law allows `(W + C)/d` steps while the trivial bound is `W`;
   a family of seeds using the slack `W(1-d)/d` with a provable mechanism (truncations of the pin-invariant
   infinite rows, whose column `-1` is pinned for ever and whose truncation at `W` keeps every check through
   time about `W`) would either refute the law or expose the mechanism extremal seeds use. Section 6.

Two further shapes were examined and not run. A per-row restatement of the counting law, `fut(y) + (1 + d)
anc(y) <= N + C` (future checks passed plus `1 + d` times the pin-consistent finite ancestry depth of a row of
width `N`), is the law itself and measures nothing new. The anti-diagonal identity
`l(k-1) = x_(-k)(0) XOR parity_(t <= k-2)(a_(k-1)[t] OR a_(k-2)[t])` with `a_k[t] = x_(t-k)(t)` makes every
check the parity of the union of the supports of the two preceding anti-diagonals, which is exact and
equivalent to the rule; it was not found to yield an elimination order.

## 4. Merging is real, polynomial in time, and does not change the exponential count

`indegree.py` (log `indegree.log`, data `indegree.json`) maps every width-`(N-1)` row to its image and counts
preimages. Over all rows the image holds 29, 27, 26 percent of the width-`N` rows at `N = 12, 16, 20`, and
of the image rows 71, 84, 91 percent have two finite preimages (the rest one): the step is nearly two-to-one
onto a quarter of the rows, the in-degree-one share falling by about half every four widths. With the pin at
the source time (phase with `w(0) = 1`) the in-degree is exactly one: the pin selects one of the two backward
choices. So pin-consistent ancestry is unique across a one-time and at most two-fold across a zero-time.

`trajectories.py` (log `trajectories.log`) iterates without pins: the number `D(W, t)` of distinct rows among
all `2^(W-1)` width-`W` seeds at time `t` falls to `2^(W-1)` over 7, 15, 23 at `t = W - 1` for `W = 12, 16, 18`
and continues to fall slowly (`D(18, t)`: 131072, 68994, 40414, 30061, 21481, ..., 4878 at `t = 21`, 2753 at
`t = 53`); the share of reachable rows with in-degree two at step `t` decays roughly like `1/t`
(0.90, 0.71, 0.34, 0.40, 0.17, 0.26, 0.11, 0.19, ... at `W = 18`). Among pin survivors (`class_census_*.json`),
the number of classes (distinct current rows) at the first check past `W` grows like `2^(0.42 W)` at drive 01
against `2^(0.50 W)` seeds (slopes over `W = 16..40`: 0.418 and 0.503 at phase 0, 0.413 and 0.498 at phase 1;
at 011 the slopes are 0.28 against 0.33 over the three phases). The merging factor at `W = 40` is 12.7 (phase 0)
and 8.9 (phase 1). The plateaus of the earlier censuses (`6, 6, 6`; `3, 3, 3`; the four width-30 words sharing
`rho_2..rho_25`) are merged classes: a plateau is one or two classes passing, not several rows coinciding.

Merging therefore lowers the exponent of the trajectory count by about 0.08 per width at drive 01 and leaves it
exponential. Mortality is not a statement about a small set of trajectories.

## 5. On classes, every check past the width is a fair coin at the resolution of 1,293 checks

`class_census.py <word> <phase> <Wmax>` builds the survivors by branching on the fresh bits (exact halving
asserted at every level), checks the branching against full enumeration at `W <= 16` (seed and class counts
agree after the fresh phase at every width and phase run), and records at every one-time the seeds and classes
alive before and after the check. Runs: 01 at both phases to `W = 40`, 011 at three phases to 40, 0111 at
phase 0 to 44, 001 at phase 0 to 30 (`class_census_<word>@<f>.{log,json}`, about one minute each).
`analyze_classes.py` (log `analyze_classes.log`) pools the free phase, defined as the checks at `t >= W`. The
check at `t = W - 1` is imposed by the level construction and kills nobody in the branching run; an earlier
pass that counted it as a free check reported a kill fraction of 0.45 and a dispersion index of 13 at large class
counts, both of which are that artefact (`automatic_checks.log` lists every zero-kill check: all at `t - W = -1`).

With `C` the classes before a check and `K` the classes killed, pooled over the seven drive phases and all
widths:

| `C` | checks | `K / C` | dispersion `var(K) / (C/4)` | checks killing none | checks killing all |
|---|---:|---:|---:|---:|---:|
| 2 to 3 | 310 | 0.492 | 0.87 | 58 (fair 63) | 53 (fair 63) |
| 4 to 7 | 250 | 0.477 | 0.97 | 12 (fair 9) | 3 (fair 9) |
| 8 to 15 | 211 | 0.499 | 0.95 | 0 | 0 |
| 16 to 31 | 182 | 0.500 | 0.95 | 0 | 0 |
| 32 to 63 | 137 | 0.503 | 0.84 | 0 | 0 |
| 64 to 200 | 203 | 0.501 | 0.96 | 0 | 0 |

By offset `t - W` the pooled kill fraction over checks with `C >= 8` lies between 0.48 and 0.54 at every offset
from 0 to 5 at every drive phase (9 to 20 checks each, `automatic_checks.log`), including the first post-fresh
check `t = W`, whose permutive cell is the first zero outside the support; at later offsets, where fewer than
ten checks and few classes remain, it ranges from 0.41 to 0.62. Once one class remains, the number of
further checks it passes has the tail 0.533, 0.246, 0.108, 0.067, 0.026, 0.010, 0 at `j = 1..7` against the
geometric `2^-j` (`n = 195` singleton episodes; longest 6, at 01 phase 1 width 11 and at 0111 width 30).
`window_bias.py` (log `window_bias.log`) takes, at every `t >= W` with at least 64 classes alive, the rightmost
one to four cells of the distinct surviving rows: at 01 the one-, two- and three-cell windows are uniform to
within a total-variation distance of 0.004 on 87,000 to 130,000 samples per phase, `chi^2` per degree of freedom
0.1 to 2.0; at 011, 001 and 0111 the same within 0.04 on the smaller samples.

`seed_features.py` (log `seed_features.log`) takes every seed of widths 24 to 40 that survives the fresh phase
(2,090,841 at 01 phase 0; 1,569,830 at phase 1; 32,288 at 011 phase 0) and correlates the number of further
checks it passes with eleven features of its time-0 row (density, counts of `11` and `00` pairs, longest runs,
alternations, ones in the eight rightmost and eight leftmost cells, weight parity, rightmost cell, first zero
from the edge). Every correlation is below 0.004 in absolute value at 01 and below 0.022 at 011 (where the
sample is 65 times smaller); the excess lifetime has mean 1.01, 1.00, 0.99 and standard deviation 1.43, 1.42,
1.43 against the geometric fair coin's 1 and 1.41, and its maximum (19 among 2.1 million) is what the fair coin
predicts.

What this does and does not say. The pin is unbiased on trajectories at every offset, the kills have binomial
dispersion, no check past `W - 1` is automatic, the last class dies like a fair coin, and the survivors' right
ends are uniformly distributed. A proof through a conditional bias would need one invisible at this resolution.
It does not exclude a bias at widths beyond 44, nor one visible only in higher-order statistics; and a fair coin
on classes is exactly the balance lemma of section 2, which contains mortality rather than proving it. The
measurement sharpens the "structureless" finding of `../left-pin-forcing/RESULTS.md` section 2 (which compared
the maximum lifetime to the fair-coin null) to the full per-check distribution on trajectories.

## 6. Truncations of pin-invariant infinite rows die at width plus a constant

Two infinite rows are pinned for ever under every drive with isolated ones: `x_(-j) = j mod 2`
(`x_(-1) = 1`, a fixed point of the driven half-plane since `x_(-1) = 1` masks the drive) and under 01 at phase 0
also `x_(-j) = (j+1) mod 2`, a period-two orbit. More generally the completion of any free sequence `h` is
pinned for ever. `families.py` (log `families.log`, data `families.json`) truncates these at every width to 300
where the completed row has a 1 and measures the death time under ten drive phases: both fixed points, the
completions of `h = 0, 1, 01, 001, 011, 0001, 0111, 00101` and of a random `h`. Twelve of the twenty fixed-point
truncations fail a check at `t <= 4` at every width (the pin value disagrees with the fixed point's `x_(-1)`
at that phase). For every other family and drive the least-squares slope of death time against `W` over
`W = 20..300` is 1.000 within 0.011, against the counting law's `W/d` (2W at 01, 1.5W at 011, 3W at 001, 4W at
0001). The offsets `death - W` are not constant: over the widths from 20 to 300 they range from 0 up to 11 to 26
at 01 and 011 and up to 39 at 001 and 0001, the maxima falling with the drive's density as the overhang of a
single seed maximised over about 150 widths would (its fair-coin expectation is about `log2(150)/d` steps). The
truncations behave as ordinary seeds: the zero exterior's influence reaches column `-1` at time `W` (left
permutivity moves it right at speed exactly one) and the following checks kill it at the usual rate. The
extremal seeds of the censuses, which reach `W + (1-d)W/d`, are not truncations of simple pinned points, and no
structured family using the law's slack was found.

## 7. Status

Proved (elementary, recorded for the chain of definitions): the three statements of section 2 stand in the
order balance lemma => counting law => linear lifetime bound => mortality, each strictly stronger than the
next; the balance lemma restricted to singleton survivor sets is mortality; pin-consistent in-degree is exactly
one across a one-time.

Computationally certified within the stated widths: every width-`W` row dies under 01 (both phases) to
`W = 40`, 011 (three phases) to 40, 0111 (phase 0) to 44, 001 (phase 0) to 30, at the death times in the logs
(these extend `../left-diagonal-family/` from width 18 and agree with
`../p1-period2-invariant/forward-boundary/` at 01 phase 0 to width 40).

Measured: sections 4 to 6.

Refuted as proof shapes at this resolution: a conditional bias or over-dispersion of the pin on trajectories at
any offset past the width; an exponential collapse of trajectories by merging; a truncation family whose
death time grows faster than the width (every slope 1.000 within 0.011 against the law's `1/d`).

Where the structure is, if not on the left. The left-only statement is strictly stronger than what P1 needs:
by (b3) P1 at `w` also follows from the right half alone, and the two-sided survivor sets of addendum 5 are the
left-only ones with the free trace restricted to the response language of the driven right half-line, whose
growth is far below `2^n` (entropy at most 0.1217 at period two). The measured consequence is the gap between
the left-only overhang, linear in `W` (checks about `W - 3` at drive 01, section 5), and the two-sided one,
about `4.4 log2 W` at period two (addendum 2). Every bit of that reduction comes from the right half; the
left half, measured here from every side, supplies the count of its free bits and nothing else.

Still open: mortality at every drive, the counting law, and any per-seed well-founded quantity. What is now
known about a hypothetical immortal finite seed that was not known before: its trajectory class passes each
check with the fair-coin frequency among its peers at every offset, with binomial dispersion and uniform right
ends, so it is not marked by any first-order statistic of the survivor process; it is not the truncation of any
of the simple pin-invariant infinite rows; and its orbit shares futures with other finite rows at a rate that
decays like the reciprocal of time. None of this is a constraint a proof can use; it is a map of where no
constraint lies.

## Reproduction

```
uv run --offline --no-project --with numpy python selftest.py
uv run --offline --no-project --with numpy python indegree.py 20
uv run --offline --no-project --with numpy python trajectories.py 18
uv run --offline --no-project --with numpy python families.py 300
./run_census.sh                                   # seven class censuses in parallel, about two minutes
uv run --offline --no-project --with numpy python analyze_classes.py
uv run --offline --no-project --with numpy python automatic_checks.py
uv run --offline --no-project --with numpy python window_bias.py
uv run --offline --no-project --with numpy python seed_features.py
```
