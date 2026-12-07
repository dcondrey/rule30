# Control-rule filter: route `p1-cap18`

Date: 2026-09-29. Protocol: [PROTOCOL.md](PROTOCOL.md). Target: route `p1-cap18` of
`data/research-metadata/research_routes.json` (nodes `cap18`, `cap18_idx8/15/23/34`, `cap17`,
`capacity`, `mortality`, `formal_reductions`), its 25 support records, the guarded-lift lemmas
`r30-gtb-*`, the capacity theorem, the kernel-checked `capacity -> mortality -> pt2` bridges and
the seam-34 periodic-tape and combination results. Scripts: `cap18_frontier_control.py`,
`cap18_capacity_control.py`; outputs `cap18_frontier_control.json`, `cap18_capacity_control.json`.

## 1. The frontier construction instantiated for the controls

The auxiliary Z-frontier is defined by the scan
`v' = v XOR (alpha OR b_i), u' = u XOR (v' OR a_i)`
(RESULTS-variable-length-episode-composition.md:31, Rule30SurvivalBridge.lean:49), with the guard
`u = v` and birth symbol `(1, 1 XOR v)`. Rule30AlternatingTraceBridge.lean:11-17 states where these
come from: each scan step "is Rule 30 at one cell" of the space-time diagram read along two
diagonals `a_k(n) = x(q+1+n+k, -(p+n-k))`, `b_k(n) = x(q+n+k, -(p+n-k))`, and "the `n`-th guard is
Rule 30 at the single cell `(T0 + 2n + 1, -1)` given the pinned value one". The pin is the
absorbing OR: with `c_t = 1` and `c_{t+1} = 0` the update `c_{t+1} = x(t,-1) XOR (1 OR x(t,1))`
forces `x(t,-1) = 1` without reading `x(t,1)`.

Substituting `g` for OR in the same dictionary gives, for any rule `p XOR g(q,r)` with
`g(1,0) = g(1,1) = c1`:

```text
scan:   v' = v XOR g(alpha,b),  u' = u XOR g(v',a)
guard:  b_new = v XOR g(alpha,1);  pass iff u XOR g(b_new,0) = c1;  append (c1, b_new)
```

Rule 30 (`c1 = 1`, `g(q,0) = q`): pass iff `u = v`, append `(1, 1 XOR v)`, the Lean `Z`.
Rule 210 (`c1 = 0`, `g(q,0) = 0`): pass iff `u = 0`, append `(0, v XOR NOT alpha)`.
Rules 90 and 150 have `g(1,0) != g(1,1)`; the condition `c_{t+1} = 0` given `c_t = 1` then reads
`x(t,+1)`, so no left-only guard exists and no frontier system can be built for them. The legal
origin symbols are the two parities of `d + T0`: `2` (front cell at index 0) and `2*c1 + 1` (front
cell at `b_0`, the cell to its right, `0 XOR g(1,.) = c1`, at `a_0`). For Rule 30 these are `2, 3`,
the "two initial possibilities, 2 and 3" of RESULTS-bounded-capacity-language.md; for Rule 210
they are `2, 1`.

Checks (`cap18_frontier_control.json`): the generic `Z` at `g = OR` equals
`aperiodic_mortality_audit.step` on all 21,844 words of length at most 7; on random left-finite
rows whose centre alternates from `T0 - 1`, the reading `w_{n+1}` equals `Z(w_n)` with the guard
passing on 3,430 frontier steps for Rule 30 and 2,937 for Rule 210, with 0 legality failures,
0 mismatches and 0 guard failures for either rule. Every Rule 210 onset sampled had odd parity
(origin symbol `1`; 2,120 of 2,120), Rule 30 had both (592 even, 2,048 odd).

## 2. Control replays

**Rule 210 frontier mortality is false.** The legal frontier `1` (symbol `(0,1)`) passes every
guard: its scan memory is `(0,1,0)` after the symbol, the guard `u = 0` holds, the appended symbol
`(0,0)` leaves the memory at `(0,1,0)`, so `1 0^n` is immortal with constant tape. The census of
all legal Rule 210 frontiers with origin `1` through length 8 finds 1, 3, 12, 42, 160, 590, 2232,
8336 frontiers surviving 200 updates at lengths 1-8 (of 4^(L-1)). Origin `2` frontiers are
uniformly mortal with `N <= L - 1` through length 9 (`max_N` = 0..8, `max_D` <= 4). Rule 30's
legal frontiers through length 8 all die, `max_N` = 10 at length 7, as the repository census
already records.

**Period-two exclusion itself holds for every control at the widths searched.** An exhaustive
search of all nonzero rows with support in `[-w, w]`, `w <= 9` (524,287 rows at `w = 9`), for a
nonconstant period-two centre trace from time zero finds none surviving 40 steps for Rule 30,
210, 90 or 150; the last step with a survivor is 16, 10, 10, 10 at `w = 9`. So for Rule 210 the
bridge `mortality -> pt2` has a false hypothesis and a (numerically) true conclusion: the
frontier relaxation, which "ignores right-realizability of the scalar tape"
(Rule30AlternatingTraceBridge.lean:29), is too loose for Rule 210 because its pin is the
quiescent value 0, and it is exactly the absorbing pin `1` that makes the left-only relaxation
informative for Rule 30.

**The survival inequality is false for Rule 210.** `r + N + 1 <= 2^(D+1)(r+2)` fails at the
Rule 210 original `12` (`r = 2`): six alternating scalars `010101`, `N = 6`, `D = 0`, `9 > 8`;
and at `10101002` (`r = 8`, `N = 12`, `D = 0`). The Rule 30 proof goes through `runBound`
(no-repeat run at most `a + 3`), which Rule30SurvivalBridge.lean:93 derives from the formal fields
`F d j = F (d-1) j XOR (G (d-1) j OR F (d-2) (j+1))` and the period-28 table. Rule 210's
no-repeat runs reach 12 from length 8 (`a + 3 = 11`).

**The capacity language and theorem.** The capped-count automaton restated with `g` reproduces
Rule 30 at `K = 17` exactly: 62 states, 133 edges, capacities `{1, 2, 6, 12}`
(RESULTS-capacity17-mortality.md:41). For Rule 210 at `K = 17` it has 136 states, 302 edges, 56
accepting states, and capacities `{1,2,3,4,5,6,8,9,10,12,13,15,16}`. The brute-force census of
every legal Rule 210 original of length at most 8 confirms these capacities and finds immortal
originals already at `Q_2 = 1` (`1`, `10`, `11`, `12`) and `Q_2 = 3` (`100`), so the Rule 210
analogue of the capacity-17 theorem (`Q_2 <= 17` implies `N <= 24`) and of the capacity-budget
hypothesis (`B(1)` finite) are both false. Rule 30's census through length 8 gives `N <= 7`,
`D <= 2` on `Q_2 <= 17`, inside the theorem. None of the capacity-18 two-parameter families
(`213(13)^a1213(13)^b03` and the other three) has a Rule 210 counterpart: the endpoint language
is a different regular language.

## 3. Classification table

| id | class | where the OR enters, or why it does not | control replay |
|---|---|---|---|
| frontier definition (VLEC.md:29-33; Lean `scanStep`) | HOLDS-FOR-SOME | OR is the rule's `g`; the dictionary needs only that each scan step is the rule at one cell; instantiated for 210, impossible for 90/150 (no left-only guard) | 210 dictionary exact on 2,937 steps |
| guard and birth symbol (AlternatingTraceBridge.lean:17 "given the pinned value one") | HOLDS-FOR-SOME | uses `g(1,0) = g(1,1)`; the value 1 is the OR's absorption, 210 pins 0 | 210 guard `u = 0`, append `(0, v XOR NOT alpha)` |
| r30-lean-alternating-trace-mortality-implies-pt2 | HOLDS-FOR-SOME | same dictionary; for 210 the hypothesis is false and the conclusion holds anyway | no alternating finite row for any rule, `w <= 9`, 40 steps |
| r30-lean-survival-inequality-budget-capacity-mortality (`survival`, `runBound`) | USES-OR | Rule30SurvivalBridge.lean:93 `F d j = F (d-1) j XOR (G (d-1) j OR F (d-2) (j+1))`; the period-28 table is a fold of the OR recurrence | false for 210: `12`, `r=2`, `N=6`, `D=0` |
| same record, `mortality_of_capacity_budget`, `budgetAt_iff_mortalAt` | USES-OR (through `survival`) | "for every function `Q` at once" is generic, but budget -> mortality is `survival` applied at `K = Q_2(w)`; mortality -> budget is generic finiteness | 210: `Q_2 = 1` immortal with unbounded `D` |
| r30-lean-capacity-bridge-not-pigeonhole-shape | HOLDS-VERBATIM | a statement about proof shape, no rule property | none |
| r30-cap17-mortality | FINITE-ONLY | certificate over Rule 30's `Q_2 <= 17` language | 210: immortal at `Q_2 = 1`, theorem's analogue false |
| r30-cap17-language | FINITE-ONLY | closed capped-count graph; the transition `vv = v ^ (p \| b)` is the OR (bounded_capacity_language.py:40-42) | 30: 62/133/{1,2,6,12} reproduced; 210: 136/302, 13 capacities |
| r30-six-family-mortality | FINITE-ONLY | column orbit of the block `13` under the OR scan | no 210 counterpart family |
| r30-cap18-language-frontier, r30-cap18-language-audit | FINITE-ONLY | Rule 30 grammar at `K = 18, 32` | 210 language differs at `K = 17` already |
| r30-capacity-budget-hypothesis | FINITE-ONLY (conjecture) | all-n statement about Rule 30's `Q_2` classes | false for 210 (`B(1)` does not exist) |
| r30-cap18-simple-mortality, r30-cap18-sharp-n25-witness, r30-cap18-joint-three-closed, r30-cap18-joint-four-open, r30-cap18-joint-orbit | FINITE-ONLY | closures and witnesses on Rule 30 endpoint families | no counterpart families |
| r30-cap18-seam-intertwining | FINITE-ONLY | closed vertical Mealy product on Rule 30 columns | not replayed; families absent for 210 |
| r30-closure-certificate-program | HOLDS-VERBATIM | methodological: recast rungs as finite closed objects | none |
| r30-gtb-triangular-extension-lemma (gtb.md:42-56) | HOLDS-VERBATIM (statement) | any Boolean `g(v,A)` is affine in `v` over `F_2`, so the form `g_q(a,b) = (a + t b + e, b + c)` holds for every `g`; the constants "put c=p OR B", `u = a + (1+A)b + ...` (lines 51-55) are the OR's | 210: `t = A`, `c = (1+p)B` |
| r30-gtb-guarded-lift-lemma (gtb.md:100) | HOLDS-VERBATIM | permutation-graph and first-return structure; "a failed lower guard cannot be repaired by adding a higher pair" is causality of the unitriangular scan | none |
| r30-gtb-balanced-guard-recurrence (gtb.md:128-140) | HOLDS-FOR-SOME | "u=v pulls back to either a=constant or a+b=constant" (line 140); for 210 the guard `u = 0` also pulls back to a line, two of four pairs; 90/150 have no guard | none |
| r30-gtb-order-four-monodromy-reproduction (gtb.md:161) | HOLDS-VERBATIM | orbit of an order-4 element on four pairs | none |
| r30-gtb-four-cycle-lift-translation-lemma (gtb.md:293-313) | UNCLEAR | parity sums use `t = 1+U'` and `c = U OR V'` (line 313), the OR's coefficients; for 210 `t = U'` and `c = (1+U)V'`, and the sums over an orbit must be recomputed | decided by recomputing section-1 composition with the 210 constants |
| r30-gtb-entry-supply-lemma (gtb.md:359) | HOLDS-VERBATIM | "every group element has linear part fixing (1,0)" holds in the same eight-element group for every `g` | none |
| r30-gtb-survivor-mass-lemma (gtb.md:488) | HOLDS-FOR-SOME | needs a guard whose accepted set is a line, so that adding `(1,0)` maps it to its complement; holds for 210's `u = 0`, no guard for 90/150 | none |
| r30-cap18-index15-* (guarded-lift depths 15/16/19, mass censuses 17-23, first-star schedule, class-flow, self-sufficient share, lifetime census), r30-cap18-guarded-lift-reproduces-two-closed-seam-certificates, r30-cap18-open-seams-8-and-34-guarded-lift, r30-cap18-first-star-schedule-does-not-determine-the-outcome, r30-cap18-seam23-guarded-lift-completes-the-four-open-seams, r30-cap18-safe-set-guard-independent-survival-count, r30-cap18-open-seam-lifetime-witnesses | FINITE-ONLY | exact computations on the Rule 30 families `213(13)^a1213(13)^b03` etc. | families absent for 210 |
| refuted obstacles (window-quotient, monodromy-mask, free-group, four-sheet, self-sufficient inheritance, share-not-discriminator, `s_n` band, body2 nucleus, cfol preconditions) | FINITE-ONLY | Rule 30 computations refuting Rule 30 proposals | none |
| r30-capacity-dimension-log3-k500 | FINITE-ONLY | Rule 30 grammar for `K <= 1460` | not replayed |
| r30-cap18-idx34-history-shift-identity (periodic-tapes:39) | UNCLEAR | proof inverts `A` through `(H O)_i = (U_i XOR (V_i OR U_(i-1)), ...)` (line 31); an inverse exists for every unitriangular `g`-scan, its formula differs | decided by rederiving `H` for 210 |
| r30-cap18-idx34-periodic-tape-orbit-obstruction (periodic-tapes:106) | UNCLEAR | descent uses the fold identity `inv(0,o,0)=o` (line 122) of the OR-inverse | the 210 immortal `1 0^n` has constant tape; test whether its column lies in a `V_N` under the 210 inverse |
| r30-cap18-idx34-mortality-notion-hierarchy (combination:42) | USES-OR (second implication) | "The kernel-checked survival inequality `r + N + 1 <= 2^(D+1)(r+2)` bounds its lifetime" (lines 50-52); first implication generic | survival false for 210 |
| r30-cap18-two-adic-compactness (combination:102) | HOLDS-VERBATIM | "each output bit equals its input bit XOR a function of strictly earlier input bits: the map is unitriangular" holds for every `g`; guards clopen, compactness generic | none |
| r30-cap18-idx34-ordered-defect-dictionary, -correction-depth, -actual-prefix-transfer-refuted | FINITE-ONLY | seam-34 letters `A, B, D` are OR scans | not replayed |

Counts: HOLDS-VERBATIM 7, HOLDS-FOR-SOME 5, USES-OR 3 rows (two records, the survival record
split by component), FINITE-ONLY 12 rows covering 44 records, UNCLEAR 3.

## 4. OR entry point

Reading the route's intended chain from the target upward:

1. `cap18_idx8/15/23/34` and `cap17` closures: finite Rule 30 computations (FINITE-ONLY). The
   guarded-lift lemmas that organise them are group-theoretic and hold for every `g` with a
   left-only guard, so they cannot be the separating step.
2. `capacity -> mortality` (`mortality_of_capacity_budget`): the first all-n step, and it is
   USES-OR through the survival inequality `r + N + 1 <= 2^(D+1)(r+2)`, whose proof is the
   OR-specific run bound (Rule30SurvivalBridge.lean:93) and whose statement is false for Rule 210
   (`12`, `r = 2`, `N = 6`, `D = 0`).
3. `mortality -> pt2`: the dictionary is HOLDS-FOR-SOME (210 yes, 90/150 no); the pinned value 1
   is the OR's absorption. For Rule 210 the analogous mortality is false while period-two
   exclusion appears true, so this bridge, valid there, carries nothing.

The first USES-OR step is therefore the survival inequality inside record
`r30-lean-survival-inequality-budget-capacity-mortality`, at the edge `capacity -> mortality`.
Everything below it in the route (the capacity-18 seams, the guarded lift, the mass censuses) is
either a finite Rule 30 computation or a lemma about the eight-element affine group that Rule 210
shares.

The more consequential finding is at the statement level. Z-frontier mortality is not
column-blind: it is false for Rule 210 (`1 0^n`) and the route's whole target is that statement
for Rule 30. What makes it plausibly true for Rule 30 and false for Rule 210 is the value of the
pin: `g(1,.) = 1` writes a 1 (the non-quiescent, absorbing symbol) into the frontier at every
guard, while `g(1,.) = 0` writes the quiescent 0 and the guard `u = 0` is satisfied by the memory
`(0,1,0)` forever. No record in the route states or uses this contrast; the finite certificates
use it implicitly by computing with OR, and the only all-n use is the run bound.

## 5. Verdict

OR ENTERS AT the survival inequality (`survival` / `runBound` in
`Rule30SurvivalBridge.lean`, record `r30-lean-survival-inequality-budget-capacity-mortality`,
edge `capacity -> mortality`). Everything before it on the route is column-blind support
(guarded-lift group lemmas, two-adic compactness, closure-certificate program) or finite Rule 30
computation (all capacity-17/18 closures, censuses and refutations). The open obligation, uniform
repeat bounds on the four capacity-18 seams, is a finite Rule 30 computation whose control
analogue does not exist as a family; the reason the route can close pt2 for Rule 30 and not for
Rule 210 is not any lemma the route carries but the absorbing pin in the frontier's guard, which
a structural argument for the seams (the "missing" field of the route) would have to use
explicitly. A candidate all-n mechanism that does not mention that the guard writes a 1 is one
that also proves Rule 210 frontier mortality, which is false.

## 6. Replay

```sh
cd experiments/rule30/rule90-filter
uv run --no-project --with numpy python cap18_frontier_control.py   # 58 s; writes cap18_frontier_control.json
uv run --no-project python cap18_capacity_control.py                # 5 s;  writes cap18_capacity_control.json
```
