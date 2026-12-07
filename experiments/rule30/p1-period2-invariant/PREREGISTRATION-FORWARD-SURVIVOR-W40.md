# Pre-registration: forward survivor census to width 40 and the plateau words

Date: 2026-09-16, written before the run. Script: `forward-boundary/forward_survivor_plateau.py`
(extends `forward_survivor_census.py`; the original and its width-30 log are untouched).

## Objects

Left half-line `i <= -1`, Rule 30, boundary column `s(t, 0) = t mod 2`. Condition `(L1)` at
even step `k`: `s(2k, -2) != s(2k, -1)`. Level `L` (even): partial seeds on `-L..-1`
satisfying `(L1)` at steps `0 .. L/2 - 1`. Width-`w` words: level-`L` seeds with leftmost 1
at `-w`, `L = w` rounded up to even, run on as finite seeds. `M(w)`: maximum number of even
steps survived counting from time 0; `k(w) = ceil(w/2) - 1` is the last controllable step;
`free(w) = M(w) - k(w)` is the free phase.

## Statements under test

(H1) Halving: `|level L| = 2 |level L-2|` at every even `L <= 40`. This is asserted in the
script, and is proved in `RESULTS-FORWARD-HALVING-LEMMA.md` (left-permutivity along the
diagonal); the run is a check of the proof's coordinate bookkeeping, not evidence for it.

(H2) Bounded free phase: `free(w) <= 11` for all `w <= 40`. Measured so far `free(12) = 8`,
`free(30) = 11`, growing about one step per six widths.

(H3) The right half-plane's condition matters at the extremal words. `(PT2)` needs, besides
`(L1)`, that the even-time column `-1` word has no two consecutive zeros
(`rho` hard-core: `r_(2k) = 1 - l_(2k)`, no `r_(2k) = r_(2k+2) = 1`). Let `M_hc(w)` and
`free_hc(w)` be the same statistics with both conditions imposed at every even step.
Hypothesis: `free_hc(w) <= free(w) - 2` at every `w >= 20`.

## Kill

(H1) fails at some level: the lemma's bookkeeping is wrong, stop and report.
(H2) fails, i.e. `free(w) >= 12` for some `w <= 40`: the free phase is not bounded on this
range, which is the expected outcome and is consistent with the archive's `D_n(c)` growing
about `0.3 n`. Either way nothing here bears on `(PT2)`.
(H3) fails, i.e. `free_hc(w) = free(w)` at some `w >= 20`: the plateau words are already
hard-core and the right half-plane adds nothing at the extremal words on this range.

## Expected outputs

Per `w = 30..40`: survivors past the controllable phase, `M(w)`, `free(w)`, the free-phase
profile, and every word alive at each of the last three free levels (the plateau words),
written to `forward-boundary/plateau_words_w30-40.json`. A structural summary of the
plateau words (suffix patterns, whether they end in an alternating block, whether they are
right-extensions of smaller widths' plateau words) is data, not a claim.

## Cost

Level 40 is `2^20` seeds; numpy simulation over 40 cells and 40 steps, about 5 to 10 min.
