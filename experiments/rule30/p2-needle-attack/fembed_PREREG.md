# PREREG — the 2-row forcing embedding of live states, level n into level n+1

Status at write time: the central identity below was observed **interactively
only**, in a prior session, with no script and no results doc. This document
pre-registers the confirmation run and, more importantly, the sub-questions
that were *not* checked interactively and whose answers are genuinely unknown
when this file is written.

Honest labelling: part A is **formalization of an already-seen observation**,
not a discovery. Parts B–E are open.

## Objects

Level `n` (tail `c`, arm `A`) is the leaf set of `enumerate_leaves(n, A)`
(`estate_family_census.py:149`): pad with `n` zero-fed symbols, then branch `n`
real symbols over `{1,2}` (arm `hardcore` additionally forbids `1` after `1`),
dedup the frontier by the **live state** `edge[:-1]`. A level-`n` live state has
length `2n-1`.

Forcing (`krow_analysis.force_live`) is deterministic given the tail symbol `c`
and advances a live state by one cell per row. Survival is
`hc_run(BOUNDARY[live[0]], cont)`, and `max_survival(n,c) = m(n,c)`,
`gamma(n,c) = (n+2) - m(n,c)`.

## A. The identity (formalization)

For every live state `L` at level `n` with survival `s >= 2`, let
`L2 = force_live(L, c, 3)[1][2]` be the state after two forced rows. Claim:

1. `len(L2) == 2(n+1) - 1`, and `L2` is a **realizable** level-`(n+1)` live
   state, i.e. `L2 in enumerate_leaves(n+1, A)`;
2. `survival(L2) == s - 2`, recomputed independently from `L2` (not read off
   the parent's continuation).

Claim 2 is expected to be a **theorem, not data**: `append_live` sets
`out[0] = BOUNDARY[v]` and `BOUNDARY` is an involution, so the invariant
`prev == BOUNDARY[live[0]]` is preserved by forcing, and `hc_run` restarted at
`L2` reads the parent's continuation shifted by two with the correct `prev`.
The run asserts it anyway; if it ever fails, the invariant reasoning is wrong.
Claim 1 is **not** a theorem and is the real content.

**Kill condition (A):** a single `(n, c, A, L)` with `s >= 2` and
`L2 not in leaves(n+1, A)` kills the "100%" statement. Report the first witness
verbatim (live state, representative word, survival) rather than a rate.

Consequence if A holds: `m(n+1, c) >= m(n, c) - 2`, hence
`gamma(n+1, c) <= gamma(n, c) + 3`.

## B. Does the same hold two rows further? (open)

`L4 = states[4]` should land at level `n+2` with survival `s - 4`, for
`s >= 4`. Interactively seen to hold at 100%; re-checked here on the same
footing. Kill: any counterexample.

## C. Is the map injective? (open, not checked interactively)

Two distinct level-`n` live states can force to the same level-`(n+1)` state.
Report the collision histogram. This decides whether the embedding transports
*counts* (fiber sizes) or only *existence*.

## D. What fraction of level `n+1` is covered? (open)

`|image| / |leaves(n+1, A)|`. If coverage were 1 the level structure would be
an eventual bijection and the whole hierarchy would collapse into one orbit;
it is almost certainly < 1, and the interesting number is whether it shrinks,
grows or stabilizes in `n`.

## E. Do the extremal states embed extremally? (open)

Does an `s = m(n,c)` state map to a state of survival `m(n+1,c) - ?`, i.e. is
`m(n+1,c) - (m(n,c) - 2)` zero (bound tight) or positive (bound slack)? Report
the slack per cell. **This is the number that decides whether the lemma is
useful at all**, and it is a lower bound: `gamma >= 1` needs an upper bound, so
a priori this lemma cannot prove the target. Recording the slack says how far
from tight it is.

## Relation to `RESULTS-GAMMA-PROOF-ATTEMPT.md` §2

That section rules out extending the best **word** at `n` to a word at `n+2`,
because the zero-padding prefix has length `n` tied to the same `n`, so the
level-`(n+1)` problem starts at a different absolute offset. The present lemma
does **not** contradict it: it claims nothing about words. It claims the
forced *state* coincides with a state realized at the next level by some
**different** word. Part F records that word explicitly, so the distinction is
not left as an assertion.

## F. Exhibit the witness word (open)

For at least one extremal `L` per cell, print the level-`n` representative word
and the level-`(n+1)` representative word of `L2`. If the two are unrelated
(not a prefix/extension pair), §2 and this lemma are compatible and the
WORDS-vs-STATES reading is confirmed in evidence rather than in prose.

## Scope

`c in (2,3)`; arm `all` for `n = 10..17`, arm `hardcore` for `n = 10..20`
(cheaper). Every claim recomputed from the live state; nothing read from
`estate_census.json`. Deterministic, no seeds needed.

## Deviation, logged after the first run

The hard-core arm was extended to `n = 26` mid-session, after the `n <= 20`
cells had already returned. Reason: part E as written could not test
`krow_RESULTS.md` §4's tightness claim at all, because the spike pairs it names
(`n = 23, 26, 28`) lie outside `n <= 20`. Extending is the only way part E
answers the question it was written to answer.

This is a post-hoc scope change and is flagged as one. Two things limit what it
could have bought: A and B are pass/fail with kill conditions that had already
NOT fired on 38 cells, so extending could only add failures, not manufacture a
pass; and the tight-`n` set on the new range was already determined by
`krow_hc_extend.json`'s `m(n)` column before the extension ran, so §E.1's table
was not free to move. `n = 27..29` were not run (cost), and §E.1 sources those
rows from `krow_hc_extend.json` explicitly rather than silently dropping them.
