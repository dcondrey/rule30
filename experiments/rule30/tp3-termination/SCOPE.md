# Scope: termination of the zero-tail dual on the residual language (TP3)

Date 2026-09-29. Directory `experiments/rule30/tp3-termination/`.

## Question

Let `L` be the words over `{0,1,2}` avoiding `01`, `11`, `220`. For the two
nonconstant period-three centre words, the zero-tail dual is the partial map
`D(u) = P_d (u|B_d)`, where `d` is the unique branch whose block `B_d` the
inverse-carry-generator word `u` sends to `0`, `(u|B_d)` is the section word,
and the admissible prefixes are `200/202` (schedule `011`, blocks `0/7`) and
`222/212/221/212` (schedule `001`, blocks `4/6/3/5`). Sources:
`experiments/rule30/period3_011_zero_tail_dual.py`,
`experiments/rule30/tp3-001-dual/tp3_001_dual.py`, records
`1afc245729e6eb60`, `r30-tp3-unconditional-residual-absorption`,
`r30-tp3-001-four-branch-zero-tail-dual`,
`r30-tp3-001-unconditional-residual-absorption`.

Does `D` terminate on every word of `L` with an admissible prefix? An
immortal finite period-three core yields an infinite `D`-orbit, so
termination proves TP3-011 and TP3-001.

## Pre-registered outcomes

1. **Rank found.** A stage-dependent lexicographic rank (weight class chosen
   per stage from: factor counts up to length 5, run-length counts, restricted
   to the words with at least `k` further accepted transitions for `k <= 4`)
   or an ordinal rank `omega*a(u)+b(u)` that is strictly decreasing on every
   accepted transition of the residual and bounded below. Success criterion:
   a certificate re-checked by `verify.py` on every path of the exact product
   graph (all-length) plus a direct finite census through length 12.
2. **Class obstruction.** For each class tried, an exact Farkas witness or a
   tight-edge stall showing the class cannot rank the residual. This is a
   negative result about the class, not about termination.
3. **Obstruction to termination.** An explicit family of words in `L` with
   admissible prefix whose lifetime grows without bound, certified either by
   an infinite orbit (a pumping certificate `(d, p, u)` with
   `D(p^m u) = p^(m+1) u`) or by an exact automaton computation of the minimal
   length `m_k` of a word with lifetime at least `k`. An infinite orbit
   refutes the dual route; a growing `m_k` is consistent with termination and
   bounds the lifetime-length relation.

Kill criterion for the rank search: after the residual is restricted to
`R_k` (words with `k` further accepted transitions) for `k = 2, 3, 4` and
every listed class returns an all-tight residual with a Farkas witness, the
stage-dependent lexicographic attack over those classes is dead.

## Rule 210 control

The dual is built from the left reconstruction `l_t = c_(t+1) XOR g(c_t, r_t)`
with `g = OR`. The Rule 210 analogue has `g(q, r) = NOT q AND r`: the carry
toggles on quotient symbol `1` only (not on `1` and `2`), and a centre-one
phase pins the parity to `c_(t+1)` instead of `1 XOR c_(t+1)`. The dual's
definition therefore uses (A), the absorbed value, and nothing else from
(B)-(D).

Required control outcome. First, decide by brute force over finite rows
whether Rule 210 admits a finite configuration with an eventually period-three
nonconstant centre. If it does, the Rule 210 dual must not terminate (an
immortal word must exist), and a Rule 210 dual that terminates would mean the
dual is not the object that carries the period-three obstruction. If Rule 210
also excludes period-three centres, the admissibility test does not apply to
TP3 as a closing step, and the result is recorded as support for either rule.

## Budget

Total under three hours; at most two processes; every run under a timeout;
runs over ten minutes go to the background with a log in this directory.
