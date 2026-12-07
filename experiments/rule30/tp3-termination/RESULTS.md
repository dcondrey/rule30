# Termination of the zero-tail dual on the residual language: rank search, lifetimes, Rule 210 control

Date 2026-09-29. Pre-registration `SCOPE.md`. Scripts `tp3_dual.py` (rule-parametrised
chain frontier -> core -> quotient -> signature -> macro -> dual, with self-checks),
`rule210_control.py` (`rule210-control.json`), `ca_period_census.py`
(`ca-period-census.json`), `census.py` (`census-exhaustive.json`), `rank_search.py`
(`rank-<schedule>-k<k>-m<m>-<class>.json`), `nonlinear_probe.py` (`nonlinear-probe.json`),
`verify.py` (`verification.json`). Nothing here changes the status of TP3-011 or TP3-001:
termination of the dual remains open.

Outcome class: **class obstruction plus a control finding.** No stage-dependent
lexicographic rank over pattern counts ranks the residual; every class tried stalls
with the residual essentially intact, and for pattern length 3 the stall carries an exact
certificate. Lifetimes on the residual language grow with length (24 accepted
transitions at length 18 for `001`) with no immortal word found. The Rule 210 dual is a
well-defined object of the same shape and shows no immortal word either, and no finite
row of Rule 210 (nor of Rules 90, 150, 30) realises a period-three centre through the
census window; the period-three theorem is therefore not a statement that separates
Rule 30 from Rule 210, and the admissibility test does not apply to it.

## 1. Proved (exact, all-length statements)

**The dual is the (A)-instance of a rule-parametrised construction.** Writing the left
reconstruction as `l_t = c_(t+1) XOR g(c_t, r_t)`, the whole chain of
`RESULTS-period3-active-core.md` goes through for any `g` with `g(0,0) = 0` and
`g(1,0) = g(1,1)` (a latch): the quotient symbol `s` carries `(toggle(s), a(s))` with
`toggle = (0, g(0,1), g(1,*))`, the carry scan toggles on `toggle(s)`, a centre-one phase
pins the parity to `c_(t+1) XOR g(1,*)`, and the inverse generators are
`root_xor = toggle`, `section[s][x'] = 2 if x' XOR toggle(s) else a(s)`. For `g = OR`
(Rule 30) this is `root_xor = (0,1,1)`, `section = ((0,2),(2,0),(2,1))`, blocks and
prefixes `0/7, 200/202` (`011`) and `4,6,3,5 / 222,212,221,212` (`001`), reproduced from
the existing modules symbol for symbol (`tp3_dual.selfcheck`, which also checks the
frontier against literal left reconstruction of the automaton, the quotient/signature
conjugacies on all cores through length 7, and the multi-macro dual digits against the
forward integer dynamics on 4,500 signatures, up to 11 macros). The only place the
absorbed value enters is `g(1,*)`: the pin parity and the toggle on symbol `2`. The
dual's definition uses (A) and none of (B), (C), (D). Rules 90 and 150 have no latch and
no dual of this form.

**Rule 210 dual.** For `g = NOT q AND r` the constants are `root_xor = (0,1,0)`,
`section = ((0,2),(2,0),(1,2))`, blocks/prefixes `2,3 / 111,111` (`011`) and
`0,2,5,3 / 100,111,102,111` (`001`); verified by the same self-check chain
(`rule210-control.json`).

**Stall theorem for pattern-count ranks, length 3 (exact).** Let the feature vector of a
word be the counts of every pattern of length at most 3 in the boundary-padded word
`33w33`. On the exact product graph of transitions `u -> D(u)` with `u` in `L_P` and
`D(u), D^2(u)` accepted (`k = 2`, and for `011` also `k = 3` in both classes), the greedy lexicographic
reduction under convention B (each component need only be nonincreasing on the still
unranked transitions and bounded below on their sources) proceeds as follows for both
schedules and both classes (nonnegative weights; signed weights with lower-bound rows):
stage 1 removes the accepted paths whose successor's terminal factor differs (`x23`,
`13`, ...), stage 2 the `103` endings, and stage 3 is a stall: the LP optimum is 0 and an
exact rational weak-duality certificate (`exact_dual_bound_zero: true`, rounded from the
HiGHS marginals and re-verified in exact arithmetic) proves that no linear functional of
these features is strictly decreasing on any remaining accepted path while nonincreasing
on all of them. The surviving residual keeps every edge (4124 of 4124 for `011, k=2`;
16544 of 16544 for `001, k=2`; 65592 of 65592 for `011, k=3`) and 4, 16 and 8 terminal
classes respectively. Since the class at each stage is the full feature space, this
covers every stage-dependent choice of sub-class, so the direction left open by
`r30-lex-closure-fixed-class` (weight class changing between stages) is closed for
pattern counts of length at most 3: **no lexicographic vector of length-3 pattern-count
functionals, in any order and with any per-stage class, ranks the residual**. Ordinal
ranks `omega*a + b` with `a, b` linear in these features are the two-component case and
are excluded with them. Files `rank-011-k2-m3-*.json`, `rank-001-k2-m3-*.json`,
`rank-011-k3-m3-*.json`.

## 2. Computed (finite or solver-level, not all-length)

**Length-4 pattern stall (LP-level).** With patterns of length at most 4 (111 to 114
features), `k = 2`, both schedules and both classes, the same three-stage picture
appears and the LP optimum at stage 3 is 0 to solver precision, but the rounded dual
certificate does not verify exactly (15 to 82 sign violations). The length-4 stall is
a floating-point LP result. Files `rank-*-k2-m4-*.json`. Runs at `m = 5`, `k = 4`, and `001, k = 3` were not completed (sweep stopped at the
budget; see `sweep.log`).

**Nonlinear run-structure statistics.** On all transitions `u -> D(u)` with two accepted
steps and `|u| <= 13` (792 for `011`, 4414 for `001`), every one of eighteen run-structure
statistics (longest zero run, longest run of twos, numbers of runs, count of ones, largest
gap between ones, run-length square sums, first and last position of a one, and others)
increases on some transition except the length of the trailing run of twos, which is
nonincreasing but tight on half of the transitions, and the trailing run of zeros, which
strictly increases on every transition (the successor always ends in more zeros). No pair
`(a, b)` among them is a lexicographic rank. File `nonlinear-probe.json`.

**Lifetime census on the residual language.** Exhaustive over `L_P` through length 18
(413,269 words for `011`, 560,763 for `001`), lifetime = accepted transitions, no cap
reached:

```text
length:    9  10  11  12  13  14  15  16  17  18
011 max:   3   5   5   5   5   5   7   7   7   9
001 max:   7   7   7  16  10  15  15  15  15  24
```

For `011` the maximum stays 9 through length 23 (`sweep`-independent run, log
`census-exhaustive.log`, 23.7 million words at length 23). The minimal length `m_k` of a
word with lifetime at least `k`: for `011`, `m_3 = 9, m_5 = 10, m_6 = 16, m_7 = 15,
m_8 = m_9 = 18`; for `001`, `m_8 = m_9 = m_10 = 12, m_11 = 14, m_15 = 14, m_16 = 12,
m_24 = 18` (word `212021221202021021`). Lifetime is not monotone in length and the `001`
dual is markedly longer-lived than `011`, as in the earlier census. No word of length at
most 18 (23 for `011`) is immortal, so no infinite orbit and no pumping certificate
exists at these lengths. This is a bounded measurement; it neither proves termination
nor exhibits an unbounded family.

**Rule 210 dual lifetimes.** On all words through length 9, cap 400: maxima 3 (`011`) and
8 (`001`), no capped word, no pumping certificate `(d, p, u)` with
`D(p^m u) = p^(m+1) u` (`rule210-control.json`). The Rule 210 dual behaves like the
Rule 30 dual, with shorter lifetimes.

**Centre periods of finite rows.** Every row supported in `-W..W`, `W <= 8` (131,071
rows), run 300 steps under each of Rules 30, 210, 90, 150; the last 150 centre bits were
tested for periods 1 to 8. Rule 30: only the zero row is periodic (period 1). Rules 210
and 90: 512 rows reach an eventually zero centre, none has period 2 to 8. Rule 150: 256
rows eventually zero, 256 eventually one, none of period 2 to 8. Within this window no
finite row of any of the four rules has a period-three centre. File
`ca-period-census.json`.

## 3. Refuted

**The control premise.** The task premise that the Rule 210 dual must fail to terminate
because Rule 210's singleton centre is constant is refuted: the period-three theorem
concerns all finite rows, not the singleton, and the census finds no period-three centre
for Rule 210 through width 8, while the Rule 210 dual has no immortal word through
length 9. The Rule 210 dual is the right object for the Rule 210 period-three question,
and that question appears to have the same answer as for Rule 30. A termination proof
for the Rule 30 dual that does not use the specific constants would prove the Rule 210
statement too; TP3 is therefore support, not a closing step, in the sense of
`ATTACK-REFORMULATION.md` section 1, and it cannot be the Rule 30-specific prize-adjacent
statement that section 2 names it as.

## 4. Conjectured

None.

## 5. Not established

- Termination of `D` on `L_P` for either schedule.
- Whether a rank outside pattern counts (stack or ancestry intervals, the length of
  the trailing-zero suffix combined with a nonlinear second component, automata with
  more than the three-bit action state) exists.
- The exact stall certificate at pattern length 4, and any result at length 5 or depth
  `k >= 4`.
- Whether Rule 210 admits a period-three centre from a wider row or a longer transient
  than the census window.

## 6. Reproduction

```sh
cd experiments/rule30/tp3-termination
PYTHONDONTWRITEBYTECODE=1 uv run --no-project python tp3_dual.py
PYTHONDONTWRITEBYTECODE=1 uv run --no-project python rule210_control.py
PYTHONDONTWRITEBYTECODE=1 uv run --no-project python ca_period_census.py 8      # about 5 min
PYTHONDONTWRITEBYTECODE=1 uv run --no-project python census.py exhaustive 18    # about 15 s
PYTHONDONTWRITEBYTECODE=1 uv run --no-project python rank_search.py 011 2 3 nonneg
PYTHONDONTWRITEBYTECODE=1 uv run --no-project python nonlinear_probe.py 13
PYTHONDONTWRITEBYTECODE=1 uv run --no-project python verify.py
```
