# Review of the Spirograph and boundary-phase session (2026-12-05)

Dated 2026-12-05. An external session of 2026-12-05 drew the singleton orbit to generation 32,767 on
eight Spirograph-style curves, proposed a "dyadic boundary phase" lift of the right edge, mapped
centered white runs onto phase wheels. A second report replaced centered white triangles by temporal
white runs of the center and an alternating left-tail target, a third compared lag-`p` agreement
read from the two edges, a fourth assumed an eventual center period and followed the lag-`p`
disagreement field to the center, and a fifth recast nonperiodicity as a phase ambiguity surviving
every factorial refinement. This document reviews the five reports as text; the plots, widgets and
scripts they link to were not supplied and are not assessed. Every falsifiable number in the text is
reproduced by `claim_checks.py` and `edge_lag_checks.py`.

Coordinates as in `../regenerative-ancestry-review/RESULTS.md`: `X_t(x)` is the singleton orbit,
`c_t = X_t(0)`, `B_t(j) = X_t(t-j)` reads row `t` from its right edge, `A_t(j) = X_t(j-t)` from its
left edge (the third report's `R_t` and `L_t`). `Q_j` is the minimal period of the right diagonal `j -> B_t(j)` in `t`, and `P_j` the
period of the prefix `B_t(0..j)`.

## Verdict

**No solution and no new theorem.** Every number in the five reports reproduces. The mathematical
content is known: the right-edge update and its inverse, the power-of-two prefix periods, the
left-edge eventual periods, the right-edge conservation of first disagreements and the white-run
duration law are all in this catalog with their
published sources. The proposed research program, the dyadic phase lift, restates the diagonal wall
of `docs/rule30/RESULTS-other/RESULTS-diagonal-periodicity.md`: the center reads each diagonal once,
inside its first two periods. The two-edge program of the third report meets the same wall from both
sides: lag-`p` agreement read from the right edge stays at a depth independent of `t`, and read from
the left edge it stops at a settling front near `0.75 t`, short of the center at depth `t`; its
two-edge equation is an identity of the definitions. The center-gate program of the fourth report
restates cataloged results: the gate equation is the shift-defect relation of
`r30-bw-matched-halves-transport-gap`, and the arrivals of left disagreements at column -1 are the
forced mismatches of `r30-finite-origin-period-mismatch-lean`. The phase-ambiguity form of the
fifth report is equivalent to Problem 1 by elementary arguments about sequences and uses no property
of Rule 30. The alternating-tail target of the second
report is a correct sufficient
condition for Problem 1, but it is a special case of the open premise of
`r30-rar-p1-conditional-regeneration` (unbounded center white runs), stronger rather than weaker.
The reports' own closing paragraphs state that neither the periodicity nor the computations reach
the singleton's diagonal.

## Classification

| Section | Content | Status here | Known as |
|---|---|---|---|
| 1 to 4 | hypotrochoid, rotating, phase-mapped and state-driven drawings | visualization; the one number, the center density 16525/32768 = 50.4303%, reproduced | |
| 3 | spectral peak of the center against 128 random controls, 110 stronger | consistent with the fair-coin null; the statistic is not stated, and the largest periodogram ordinate gives 928 of 1000 seeded controls stronger | `r30-a18-cryptanalytic-battery-no-distinguisher-at-2e21`, `r30-full-lag-autocorrelation-null-2e23` |
| 5, 8 | right-edge update `B_{t+1}(j) = B_t(j) XOR (B_t(j-1) OR B_t(j-2))` and its prefix inverse | correct; inverse reproduced on 1024 transitions of a 64-cell prefix | kit `Rule30Diagonals.R_step`; `RESULTS-diagonal-periodicity.md` |
| 6 | `P_j` in `{P_{j-1}, 2 P_{j-1}}`; right prefix periods 1, 4, 32, 128, 256, 4096 and left eventual periods 1, 2, 2, 4, 4, 8 at prefix lengths 1, 4, 8, 16, 24, 32 | correct, all reproduced (left preperiods 0, 2, 2, 13, 25, 34) | Rowland 2006 Lemma 2 (`acd26b6e17e5e750`); Nersissian 2026 Theorem 8 (`r30-ext-nersissian-2026-diagonal-periods`); kit `Rule30RightPeriods`; Jen Theorem 4 and kit `D_periodic` for the left; `r30-rar-edge-dyadic-restatements` |
| 7 | centered white bases: records and counts against the coin | reproduced | census below |
| 9 | dyadic phase lift `c_t = f_t(t mod 2^{k_t})` and the white-base condition | restates the wall; the final display is correct as written | `9f39a8e04423632f`, wall section of `RESULTS-diagonal-periodicity.md` |
| follow-up 1 | unbounded temporal white runs suffice for Problem 1 | correct | `r30-rar-p1-conditional-regeneration` |
| follow-up 2 | left reference word that sustains a white center | correct; reproduced on every white generation below 32768 | `r30-rar-white-run-duration-law`; portal R30-20261024-03b551 |
| follow-up 3 | records of temporal white runs with the right distance `d` | reproduced | census below |
| follow-up 4 | `Phi(a) = a XOR (2a OR 4a)`, `c_t = bit_t(Phi^t(1))` | correct; the right-edge prefix map read as one integer | as sections 5 and 6 |
| follow-up 4 | `sup A(t) = infinity` over generations with `d = 2` implies Problem 1 | correct implication; a strengthening of the open premise | new record, conditional |
| third 1, 3 | `L_t`, `R_t` updates, `Psi(a) = 4a XOR (2a OR a)`, `Phi`, center bits agree, rows are reversals | correct; reproduced for `t < 2048` | as sections 5 and 6; left reset chain `df6106beed811854` |
| third 4 | `D_R(t, p) = D_R(0, p)` | correct | `r30-rar-row-language-rigidity` (the same first-disagreement depth `d(p)`) |
| third 4 | `D_L(t+1, p) >= D_L(t, p)` | correct; the left update of depth `j` reads depths `j-2..j` only | elementary from the reset chain of `df6106beed811854` |
| third 5 | `D_R(p)` 1, 3, 4, 6, 7, 9, 15, 16, 24, 25, 27 and `D_L(32768, p)` 3, 8, 29, 400, then 24465 for `p = 16..1024` | reproduced | left doubling depths 3, 8, 29, 400, 87867: `df6106beed811854`, `0cd427e4095fa230`; front below |
| third 6 | `E_L(t, t+x, p) XOR E_R(t, t-x, p) = X_{t+p}(x-p) XOR X_{t+p}(x+p)` | correct; an identity of the definitions, checked on 20000 random triples | |
| third 7, 9 | program: transport of disagreements from both edges toward the center | no claim; meets the wall | new record |
| fourth 2 | update of `e_t(x) = X_t(x) XOR X_{t+p}(x)` and the gate `e_t(-1) = (1 XOR c_t) e_t(1)` under a `p`-periodic center | correct; the update checked in all 64 local cases | `r30-bw-matched-halves-transport-gap`; `r30-lean-pin-identity`; `r30-gap-pin-biconditional-eventually-periodic` |
| fourth 3 | a right-edge prefix of period `P_j` visits `P_j / gcd(P_j, p)` phases along one center phase | correct and elementary; it constrains nothing, since the center reads no fixed depth | the wall, section 9 |
| fourth 4 | `q(t) <= -2` gives `q(t+1) = q(t) + 1`; arrivals at column -1 recur | correct under `e_t(0) = 0`; checked exhaustively for `q = -2..-5` | `r30-finite-origin-period-mismatch-lean` (Lean, with a count of forced mismatches) |
| fourth 5 | `A_p = B_p` as the contradiction target | a consequence of the assumption, not a weakening of it | `r30-bw-matched-halves-transport-gap` (Rule 90 control) |
| fifth 1 | rows `t` and `t + P_d` share edge prefixes of depth `d` and can differ at the center | correct; the center sits at depth `t > d` | the wall |
| fifth 2, 3 | factorial moduli; `B(P) != {}` for every `P` iff the center is not eventually periodic; a coherent ambiguous chain by compactness | correct and elementary | new record |
| fifth 4 | a disagreement `c_t != c_{t+M_n}` at one `t` beyond the transients for each `n` implies Problem 1 | needs infinitely many `t` for each `n`; the edge periods in `M_n` play no role | new record |
| fifth 6 | a phase-splitting operator | proposed; no claim | |

## The phase lift is the wall

**The phase lift reads each center cell in the first two periods of its diagonal.** The lift writes
`B_t(j) = f_j(t mod Q_j)` and `c_t = B_t(t) = f_t(t mod Q_t)`. Nersissian's Theorem 8 gives
`Q_j >= floor((j+1)/2) + 1` for right diagonal `j` (his `D^30_{m-1}` is the cell at position
`t + 1 - m` at time `t`, which is `B_t(m-1)`; definitions in
`docs/references/literature-2026-10-12/SWEEP.md`, section 6). For every `t` this gives `2 Q_t > t`, so
`t mod Q_t` is `t` or `t - Q_t`: the lift folds a center read at most once. On `3 <= t <= 64` it does
not fold at all, since `Q_t > t` there (`9f39a8e04423632f`); `claim_checks.py` finds `t = 2` the only
fold below 41. With no fold, `f_t(t mod Q_t)` is `B_t(t)` itself, and nothing about the center is
reduced to periodic data. The white-base condition reads diagonals `t-H+1, ..., t+H-1` at the single
time `t`, each once, and the same applies. This is the wall: the periodic regime of each diagonal lies
beyond the time at which the center reads it.

**The final display is correct as written.** The report's last reformulation asks for some `t` with
`OR_{j=-H+1}^{H-1} f_{t+j}(t mod P_{t+j}) = 0`; the operands are cell values, so the OR vanishes exactly
when every base cell is white. A version of this review dated 2026-12-05 called it a connective error,
reading the operands as predicates; that correction is withdrawn.

## The alternating-tail target

**The target is a special case of unbounded white runs.** By the duration law, a white center at
generation `t` whose nearest black cell on the right is at distance `d` stays white for exactly `m`
generations, `m` the first `k >= 1` with `X_t(-k) != a_k`, where `a_k = 0` for `k < d`, `a_d = 1` and
`a_k = k mod 2` for `k > d`. At `d = 2` the reference word reads `0, 1, 1, 0, 1, 0, ...`, and the
report's alternating tail length is `A(t) = m - 1`. Unbounded `A(t)` over generations with
`X_t(0) = X_t(1) = 0`, `X_t(2) = 1` gives unbounded center white runs, and with infinitely many black
center cells these exclude eventual periodicity. The implication is correct.

It strengthens the premise of `r30-rar-p1-conditional-regeneration` rather than weakening it. A run of
length `m > d` needs `X_t(-k) = a_k` for `d < k < m`, an alternating left tail of length `m - 1 - d`,
whatever `d` is. Unbounded runs in general need an unbounded alternating tail or an unbounded `d`;
fixing `d = 2` removes the second option and relaxes nothing. Centered white triangles of height `H`
force `d >= H`, so for `H >= 3` they and the `d = 2` target constrain disjoint sets of generations;
both imply the general premise. The report says the choice `d = 2` is its own. The largest value
below generation 32768 is `A = 18`, at generation 32198.

## The two edges at lag p

**Lag-`p` agreement from either edge stops short of the center.** Write `D_R(t, p)` and `D_L(t, p)`
for the first depth at which rows `t` and `t + p` disagree, read from the right and from the left
edge. `D_R(t, p)` does not depend on `t`, and its values at `p = 2^k`, `k <= 12`, are at most 34
(`r30-rar-row-language-rigidity`): right-edge agreement never moves inward. `D_L(t, p)` is
nondecreasing in `t` because the left reset chain closes on prefixes. Read with that monotonicity, the
value `D_L(32768, p) = 400` at `p = 8` and `24465` at `p = 16` means the left prefix of 400 cells is
8-periodic and the prefix of 24465 cells 16-periodic from generation 32768 on, with diagonal 400 of
eventual period exactly 16, matching the known doubling depths 3, 8, 29, 400, 87867. The constant
24465 for every `p` from 16 to 1024 sits inside the period-16 band, which reaches depth 87867, so it
is the depth to which the left diagonals have settled by generation 32768, not a period boundary.
Its ratio to `t` is 0.7639, 0.7517, 0.7498 and 0.7466 at `t` = 4096, 8192, 16384 and 32768, falling
over the range measured and below 1 throughout: the center sits at left depth `t`, beyond the
settled region at every measured time. The two-edge equation of the third report is the definition
of `E_L` and `E_R` with the shared cell `X_t(x)` cancelled; it relates two cells of row `t + p` and
holds for every configuration, so it cannot by itself exclude a periodic center, as the report
concedes.

## The center gate

**The fourth report's gate and arrivals are cataloged.** Under a `p`-periodic center from time `T`, the
lag-`p` disagreement field `e_t(x) = X_t(x) XOR X_{t+p}(x)` vanishes at `x = 0`, and the update of `e`
at the center gives `e_t(-1) = (1 XOR c_t) e_t(1)`. This is the relation
`Delta_(-1) = (1 - w) Delta_1` of `r30-bw-matched-halves-transport-gap`, and its Boolean core is the
kernel-checked pin identity `r30-lean-pin-identity`. The rightmost left disagreement `q(t)` moves one
cell right per generation while `q(t) <= -2`, because Rule 30 is left-permutive, so left disagreements
reach column -1 again and again; `r30-finite-origin-period-mismatch-lean` proves the quantitative form,
a column -1 mismatch in every window `[T, 2T+P-1]` and at least `2 log_2 N - O(1)` column -2 lag-`P`
mismatches, with the finite count form checked in Lean from the singleton origin. Every such arrival must meet a white center and a right
disagreement, which is the condition `A_p = B_p`. The same record's Rule 90 control keeps the center
disagreement zero forever with matched disagreements at -1 and +1, finite halves and advancing edges, so arrivals and
cancellation alone force no contradiction; a proof along this line needs a Rule 30 fact about the
right disagreements at the white center times, the open input of the pin biconditional
`r30-gap-pin-biconditional-eventually-periodic`. The right-edge phase count `P_j / gcd(P_j, p)` is the
order of `p` in a cyclic group; the center reads diagonal `t` at time `t`, not a fixed prefix, so the
count bears on no center cell.

## Nonperiodicity as phase ambiguity

**The ambiguity form restates Problem 1.** For a modulus `P` let `B(P)` be the residues `r` whose class
`r + kP` carries both colors infinitely often. If `B(P)` is empty each class is eventually constant and
`c` is eventually `P`-periodic; if `c` has eventual period `p`, then `B(p)` is empty. Ambiguous residues
project to ambiguous residues under `P | P'`, so the nonempty finite sets `B(n!)` form an inverse
system with a point in its limit, a profinite phase at which the center is never resolved. None of
this uses the rule. The fifth report's target, a disagreement `c_t != c_{t+M_n}` for one `t` beyond
the transients for each `n`, implies Problem 1 only if `t` exceeds the unknown transient of a
hypothetical center period; the equivalent form asks for infinitely many such `t` for every `n`, which
is "c is not eventually `n!`-periodic" for every `n`. Since `c_t = bit_t(Phi^t(1))` and the edge-prefix
periods in `M_n` enter nowhere else, the target is Problem 1 with the period quantifier made explicit.
Synchronized edge prefixes do not bear on it: the prefixes have depth `d` and the center has depth
`t`, which is the wall again.

## Census to generation 32767

Centered white bases: generations `t < 32768` with `X_t(x) = 0` for `|x| <= H - 1`, against
`32768 / 2^(2H-1)` for independent fair cells.

| H | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| singleton | 16243 | 3992 | 1007 | 238 | 51 | 8 | 2 | 0 |
| fair coin | 16384 | 4096 | 1024 | 256 | 64 | 16 | 4 | 1 |

Record bases (generation, height, width): (2, 1, 1), (6, 2, 3), (86, 3, 5), (156, 5, 9),
(442, 6, 11), (5808, 7, 13).

Temporal white runs of the center that end before the horizon, records (start, length, `d` at the
start): (2, 1, 2), (6, 2, 3), (10, 3, 1), (43, 4, 2), (86, 5, 3), (117, 7, 2), (292, 10, 3),
(1269, 12, 4), (11109, 14, 2), (26216, 15, 2), (32198, 19, 2). The reports list the last six. The
duration law gives the remaining white time exactly at all 16240 white generations whose run ends
before generation 32768.

These are finite facts about the singleton. They neither support nor weaken either sufficient
condition, both of which concern every horizon.

## Reproduction

`uv run python -I claim_checks.py` (default horizon 32768) and `uv run python -I edge_lag_checks.py`
regenerate `claim_checks.out` and `edge_lag_checks.out` in a few seconds. The spectral controls, the
inverse check and the identity sample use seed 20261205.
