# Review of the regenerative white-run session (2026-11-29 to 2026-11-30)

Dated 2026-11-30. An external ChatGPT session of 2026-11-29 to 2026-11-30 attacked Problem 1
through the white runs of the center column ("white triangles", "chutes and ladders",
"regenerative cycles") and stated 127 numbered definitions, lemmas and theorems (1.1 to 53.3),
plus earlier unnumbered claims. The transcript is kept outside this tree. This document
classifies the statements, reproduces every falsifiable one that can be checked cheaply, and
records novelty against three sources: the Rule30PrizeKit catalog at the verifier commit
`5fb591588cfa869bfdc47946799b5ddd70a903d1`, the portal list `submissions.json` (491 entries,
updated 2026-12-01T02:27Z), and this catalog (2734 records).

Coordinates: `X_t(i)` is the singleton pattern, `c_t = X_t(0)`, `B_t(j) = X_t(t-j)` reads a row
from its right edge (the kit's `R j t`), `A_t(j) = X_t(j-t)` from its left edge (the kit's `D j t`).

## Verdict

**No solution.** The session's own closing statements agree: Problem 1 is reduced to an
unproved statement ("origin-compatible regenerative amplification", Conjecture 2, restated as
35.2 and as the growth test 47.2), and no Lean was run. The final theorem of section 10 of its
first report ("the singleton center column is not eventually periodic") is conditional on the
same unproved step.

**One new unconditional theorem.** Every context-free language whose words are singleton rows
is finite (38.1 to 38.3). It is not in the kit, the portal list or this catalog. Its proof is
short and correct. `lean/Rule30Submission.lean` proves it against the kit; `lean/verify.py`
replays the verifier's `Check.lean` on it (receipt `lean/verification.json`: verdict pass,
standard axioms only).

Everything else is elementary, already known, conditional, or about configurations other than
the singleton.

## Classification

| Statements | Content | Status here | Known as |
|---|---|---|---|
| 1.1 to 2.2, 4.2, 18.1, 18.2, 20.1 to 21.2 | white-interval contraction, ladder lifetime, exact white-run duration from one row, birth operator | correct and elementary; 18.2 reproduced | white-run bounds in kit `Rule30FiniteWhiteRuns`, `Rule30CenterRuns`; portal R30-20261024-03b551 |
| 3.2, 3.3, 14.1, 19.1, 22.1 to 23.4, 26.1 to 30.2, 44.1 | left permutivity, reconstruction of the left half from the trace, finite-predecessor scanner, singleton recognition | correct; 14.1 and 26.3 reproduced | kit `Preimages`, `FiniteConfigs`; portal R30-20261030-803bc4; this catalog `d2c0be80d25daa2f`, `24a4e137587e0b1e` |
| 6.3 to 6.6 | cylinder measure of random left extensions | not audited; concerns random ancestry, not the singleton | |
| 4.4, 4.5, 16.1, 16.2, 32.1, 32.2, 33, 34.1, 34.2 | constructions: configurations sharing the regenerative data that grow, or avoid growth for any horizon | correct as constructions; they show local data does not force growth | same shape as "cut data insufficient" |
| 8.1, 15.1, 24, 48.1 | finite facts about the singleton to generation 47 | reproduced; 15.1's "37 zero residuals" holds because the word is the singleton's own center column | |
| 10.1, Conjecture 1, Conjecture 2, 35.2, 47.2 | reductions of Problem 1 | conditional; the premise is open | |
| 37.1, 37.2, 39.1, 40.1 to 40.3, 51.2 | edge diagonals are periodic with power-of-two periods; first right-edge disagreement of rows t and t+P is independent of t | correct; reproduced to T = 4096 | kit `Rule30Diagonals.R_periodic`, `D_periodic`, `Rule30RightPeriods` |
| 39.2, 39.3 | a left-edge period doubling at depth j makes diagonal j+1 eventually black; the dyadic left-edge limit has infinite support | consistent to depth 59 at T = 4096 | kit `Rule30LeftReset`, `Rule30LeftUnbounded` (eventually white diagonals) |
| 41.2 to 41.5 | whole-row nested regeneration needs super-doubling time separation | correct consequences of 40.1 | |
| 46.1, 46.2, 52.1 to 53.3 | inverse seam synchronization; a backward defect particle moving out four cells per inverse step | 46.2 and 52.1 reproduced exhaustively | |
| 38.1 to 38.3 | no infinite context-free family of singleton rows | proved; Lean, verifier replay passes | new |

**Earlier unnumbered claims.** The modulo-three preimage law for spatially periodic words (a
black run of length 1 mod 3 gives one predecessor of the same period; otherwise the parity of the
number of runs of length 2 mod 3 decides between two predecessors of period p and two of period
2p) holds for all 32,474 primitive nonconstant words of period 2 to 14 (`mod3_check.py`). The
"three central returns at generations 12558, 20908 and 32944 with gcd 2" and the "Bilateral
Phase-Breaking Conjecture" are computational; the conjecture implies only that an eventual period
divides 2, so even if true it leaves the open period-two case (Q01), contrary to the session's
statement that Problem 1 would follow. The information-capacity bound 0.43092 bits per cell holds
in a relaxed model of the session's own and says nothing about the singleton.

## The new theorem

**Row-language rigidity.** For `P >= 1` and every `t`, rows `t` and `t+P` differ at some
right-edge depth `j <= 2P`. The first disagreement depth `d(P)` of `B_t` and `B_{t+P}` does not
depend on `t`: each right diagonal is updated by XOR with a function of the two diagonals before
it, so a first disagreement at depth `m` stays at depth `m`. At `t = 0` the rows `0` and `P` differ
at depth `2P`, the left edge of row `P`. Measured: `d(2^k)` for `k = 0..12` is
1, 3, 4, 6, 7, 9, 15, 16, 24, 25, 27, 29, 34, and `d(P) = d(2^{v_2(P)})` for every `P < 2048`.

**Context-free row families are finite.** Let `w_t = B_t(0) ... B_t(2t)`. If an infinite
context-free language consisted of words `w_t`, the pumping lemma would give a family
`u v^i x y^i z` of rows `t_0 + iP` with `2P = |v| + |y| >= 2`. Consecutive members share a prefix
of length at least `i` (the prefix `u v^i` when `v` is nonempty, `u x y^i` otherwise), which
contradicts rigidity once `i > 2P`. Regular families are finite as well, and so are context-free
families of rows read left to right, by closure under reversal.

Scope: this concerns the set of rows, not the center column, and gives nothing in Problem 3's
model, where the input is `n`. It is adjacent to the portal entries R30-20261126-e43eb8 and
R30-20261126-94c796 (the apex language, a language of initial rows, is not context-free), which
prove a different statement. This catalog's `r30-kr-explicit-physical-history-not-cfl` concerns
the full-history language `R_0 # R_1 # ...`, excluded by length alone.

## Corrections

**40.2 is weak.** The session derives `2^{k+1} - d(2^k) -> infinity` through the left-edge limit
of 39.3. The measured `d(2^k)` above is tiny against `2^{k+1}`, and the kit's
`Rule30RightPeriods.per_bound` already bounds the periods far more sharply.

**15.1 is tautological.** The "first singleton-preserving amplification" (a symmetric white run of
length 3 at generation 10 followed by one of length 4 at generation 43) is read off the singleton's
own center column; the zero ancestry residuals follow without any argument.

**Phase breaking stops at period two.** See the earlier claims above.

## Reproduction

`uv run python -I edge_checks.py 4096`, `claim_checks.py`, `left_diag.py 4096` and `mod3_check.py`
regenerate `*.out` in this directory. `claim_checks.py` covers 8.1, 15.1, 18.2 (4000 random finite
rows), 26.3 (all words to length 14), 14.1, 46.2 and 52.1 (43,688 cases, every incoming pair state
for every even M from 10 to 22, which covers every M because the recurrence depends on the
position only through its parity).
