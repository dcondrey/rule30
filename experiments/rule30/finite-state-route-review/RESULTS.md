# The finite-state route at arbitrary depth (2026-12-05)

Dated 2026-12-05. Two further reports of the external session reviewed in
`../spirograph-boundary-review/RESULTS.md` recast the edge phase wheels as a Turing machine. The sixth
counts distinguishable 2-kernel residuals of the center and asks for a state-splitting theorem; the
seventh builds a block transducer from `Phi(a) = a XOR (2a OR 4a)`, proves it invertible, and names
finite initial support as the missing ingredient. This document classifies both against the catalog
and tests the finite-state route against the exact recurrence, looking for a state-splitting lemma
that holds at every depth. `kernel_checks.py` reproduces every number below.

Notation: `c(t)` is the singleton center, `B_t(j)` the cell at depth `j` from the right edge at time
`t`, `Q_j = 2^(e_j)` the minimal period of right diagonal `j`, and `a(j, t) = B_t(j)` the right-edge
space-time array.

## Verdict

**No solution.** Every claim in the two reports is correct or a restatement already in this catalog,
except the seventh's reading of a measured kernel bound. A depth-uniform state-splitting lemma for the center is a proof that the center is not
2-automatic, which implies Problem 1 and is strictly stronger. The exact recurrence does give a
state-splitting lemma at every depth, but for the two-dimensional right-edge array, not for its
diagonal: the array is 2-automatic only if `Q_j = O(j)`, so its 2-kernel is infinite as soon as the
diagonal periods grow faster than linearly, which is Rowland's open growth question.

## Classification

| Report | Content | Status here | Known as |
|---|---|---|---|
| sixth 2 | four-state transducers for one step of each edge | correct | left permutivity; kit row maps |
| sixth 5, 7 | `N_k = 2^k` distinct residuals for `k <= 10` (65536 generations, `m = 32..63`) | reproduced; eight Bernoulli(1/2) sequences of the same length give the same counts | `29b767d4f735d666` (8191 residuals); `r30-arm6-kernel-bounds-match-bernoulli-null` |
| sixth 6 | infinite 2-kernel implies Problem 1; eventually periodic implies automatic | correct; non-automaticity is strictly stronger than nonperiodicity | `r30-ext-christol-1980-algebraic-automatic`, `r30-ext-cobham-automatic-complexity`, `p3_fsm` node |
| sixth 8 | consequences for Problems 1 and 3 by machine type | correct | `r30-kr-obdd-width-periodicity-and-fast-query-controls` |
| seventh 2 | `H_P(B, .)` bijective; trace of a 2-adic tape is `a_n XOR h_n(a_0..a_{n-1})` | correct; triangularity | trace reconstruction by left permutivity; `trace_left_edge`, `xhat_infinite` nodes |
| seventh 5 | for every depth a non-singleton tape agrees to that depth and has an eventually periodic trace | correct | `seed_obstruction` node; `r30-rar-local-data-does-not-force-growth` |
| seventh 6 | eventually periodic nonzero trace forces infinite tape support | the open conjecture of the `finite_all_periods` and `xhat_infinite` nodes | |
| seventh, preamble | a kit lower bound of 262,143 kernel states establishes the finite-state approach | a measured bound settles nothing; `2^18 - 1` is the Bernoulli count at depth 17 | `r30-aut-theorem-o-finite-prefix-obstruction` |

## The center: what a depth-uniform lemma would have to be

A lemma that splits kernel states at every depth would give infinitely many distinct residuals
`c(2^k m + r)`, which by Christol and Cobham means the center is not 2-automatic. That implies
Problem 1 and is strictly stronger, since Thue-Morse is automatic and not periodic. No finite count
can supply it: residual counts and GF(2) ranks of a Bernoulli sequence match the singleton's at every
measured depth (`r30-arm6-kernel-bounds-match-bernoulli-null`; the sixth report's table is the same
null), and no finite prefix of the center implies non-automaticity
(`r30-aut-theorem-o-finite-prefix-obstruction`). The exact recurrence relates `c(t)` to the three
cells above it at time `t - 1`, never to `c(t/2)`; the decimation identity that makes columns of
additive rules automatic fails for Rule 30 (`b512e4e464d50df1`, `5d391de76d189660`). The `p3_fsm`
node states the obligation that remains: an explicit infinite family with proved pairwise
distinctness, or a proof that a kernel of size `m` forces one of size `m + 1`.

## The right-edge array: a lemma at every depth

**Decimation lemma.** For `k >= 0` and `r, s < 2^k`, the 2D kernel element
`(j', t') -> a(2^k j' + r, 2^k t' + s)` has row-0 section `t' -> a(r, 2^k t' + s)`. Its period divides
`2^max(e_r - k, 0)`, and for some `s` it equals that bound: if every decimation of row `r` had period
dividing `2^(e_r - k - 1)`, row `r` would have period `2^(e_r - 1)`. Distinct row-0 periods mean
distinct kernel elements, so level `k` of the 2D 2-kernel holds at least as many elements as there are
distinct values `max(e_r - k, 0)` over `r < 2^k`.

**Consequence.** If `a` is 2-automatic, its 2-kernel is finite, the row-0 periods are bounded by some
`2^C`, and `e_r <= k + C` for every `r < 2^k`, which gives `Q_j <= 2^(C+1) j` for all `j >= 1`. With
Nersissian's `Q_j >= floor((j+1)/2) + 1` the periods would be `Theta(j)`. Contrapositively, `Q_j / j`
unbounded makes the right-edge array non-automatic. Measured `Q_j / j` is 16, 128 and 2097152 at
`j` = 16, 32 and 64; the level-`k` bound gives 1, 1, 3, 4, 8 and 21 distinct elements at
`k = 1..6`. No finite table can establish unboundedness; the open case of Rowland's growth question is
an upper bound on the doubling positions, the `n`-th below `2^n` by an unbounded factor.

**Scope.** The center is the diagonal `c(t) = a(t, t)`. An automatic array has an automatic diagonal
(Salon), so non-automaticity of the array says nothing about the center, and a finite-state phase
simulator of the sixth report's "Machine B" kind, reading `(j, t)` digit by digit, exists only if the
periods are linear. The lemma locates where the exact recurrence stops: it forces state splitting
along fixed diagonals, which the center crosses once each.

**Kernel size bounds every period.** If the 2D 2-kernel of `a` has exactly `M` elements, then
`Q_j <= 2^(M - 1 + ceil(log2(j+1)))` for every `j`, equivalently `M >= 1 + e_j - ceil(log2(j+1))`.
With `h = ceil(log2(j+1))`, the sections `m -> a(j, 2^h m + r)` are row-0 sections of kernel
elements. The row-0 sections of all kernel elements form a family of at most `M` sequences closed
under both binary decimations, and a member of least period `2^e` has a decimation of least period
`2^(e-1)`, so the family holds sequences of every least period `2^e, ..., 1` and `e <= M - 1`.
Interleaving the `2^h` sections gives the bound. The published periods give `M >= 21` (at `j = 63`
and `j = 64`), the level-6 count above. The quantitative form is due to the external session's
eighth report; its novelty has not been established.

## Reproduction

`uv run python -I kernel_checks.py` regenerates `kernel_checks.out` in a few seconds: the residual
table with eight seeded Bernoulli controls (seed 20261205), the decimation lemma checked exactly for
`k = 1..5` on rows `r < 32` from the triangular prefix system, and the level bounds from the published
periods `e_0..e_64` of `docs/rule30/RESULTS-other/RESULTS-diagonal-periodicity.md`, which the script
checks against its own recomputation through `j = 40`.
