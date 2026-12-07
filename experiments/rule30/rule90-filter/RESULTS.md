# Control-rule filter: where the OR enters each open route

Date 2026-09-29. Protocol `PROTOCOL.md`; control family `control_family.py` with record
`control_family.json`; per-route reports `ROUTE-<route>.md`; load-bearing record reports
`LOADBEARING-A.md` and `LOADBEARING-B.md`; independent check `verify.py` with receipt
`verification.json`. Nothing here changes the status of P1, P2 or P3. The filter is a
diagnostic on proof routes, and every verdict below is a statement about which written
arguments could, and which cannot, be the step that separates Rule 30 from a rule whose
prize statement is false.

## 1. The control family

**Control family theorem.** Among the sixteen radius-one rules of the form
`x' = p XOR g(q, r)`, exactly four preserve the zero background (`g(0,0) = 0`) and move the
left edge of a finite row one cell per step (`g(0,1) = 1`): Rule 90 (`g = r`), Rule 150
(`g = q XOR r`), Rule 210 (`g = NOT q AND r`) and Rule 30 (`g = q OR r`). All four are
left-permutive, preserve finite support and share the speed-one left edge. From the single
seed, the centre column of Rule 90 is `1` followed by zeros, that of Rule 210 is `1` followed
by zeros, and that of Rule 150 is constant `1`; each is verified through step 4000 and holds
for all time by the closed forms (Pascal, central trinomial coefficients, and the exact
coincidence of the Rule 210 and Rule 90 singleton orbits, which contain no `11`). Rule 30's
centre has no period at most 400 through step 4000. Hence for the three controls P1 is
false (the centre is eventually periodic), P2 is false (density 0, 0 and 1), and P3 is false
(the centre is computable in `O(log n)` or `O(1)` from binary `n`). The four rules with
`g(0,0) = 1` (15, 75, 135, 195) do not preserve the zero background and are outside the
family.

Two structural identities recur in every report. First, `g_30(q,r) = q XOR g_210(q,r)`
(`30 XOR 204 = 210`): Rule 210 is Rule 30 with the centre-one output complemented, so every
argument that uses only the *latch* (a one in the middle input makes the update ignore the
right input) holds for Rule 210 with the absorbed value changed from 1 to 0. Only arguments
that use the absorbed value itself, or its consequence `F(1^Z) = 0^Z`, separate Rule 30 from
Rule 210. Second, the inverse pair maps `T_y(b,c) = (y XOR g(b,c), b)` are bijections for
Rules 90 and 150 and non-injective for Rules 30 and 210 (reset words `0010` and `011`), so
every inverse-reset, finite-fibre or ambiguity-core mechanism fails for the linear controls
and transfers to Rule 210, whose centre is eventually zero.

**Filter principle.** A lemma whose proof uses only left-permutivity, finite support, the
speed-one left edge, surjectivity or generic symbolic dynamics holds for all three controls
verbatim and is column-blind. A route can close a prize statement only if some step of it
fails for every control, and that step is where `g(1,0) = g(1,1) = 1` with `g(0,0) = 0` (the
absorbing one) is used. A step that fails for Rules 90 and 150 but holds for Rule 210 uses
the latch or the non-injective inverse, not the OR, and is not the separating step either.

## 2. Route verdicts

Classification counts are per row of each report (a row is a record or a chain step).

| route | verdict | OR entry point | verbatim / some / OR / finite / unclear |
|---|---|---|---|
| p1-sep | OR ENTERS AT the diagram-to-endpoint dictionary | `r30-lean-sep-implies-pt2`, pin lemma `Rule30AlternatingTraceBridge.lean:191`: `c_(t+1) = x(t,-1) XOR (c_t OR x(t,1))` forces `x(t,-1) = 1` when `c_t = 1, c_(t+1) = 0`; the boundary `B(q) = 3-q`, the `{1,2}` endpoint alphabet and the no-`11` guard each use `1 OR r = 1` | 5 / 7 / 11 / 8 / 3 |
| p1-cap18 | OR ENTERS AT the survival inequality | `r30-lean-survival-inequality-budget-capacity-mortality`, `Rule30SurvivalBridge.lean:93`, the recurrence `F d j = F (d-1) j XOR (G (d-1) j OR F (d-2) (j+1))`; the bound `r+N+1 <= 2^(D+1)(r+2)` is false for Rule 210 (original `12`: `N = 6`, `D = 0`) | 7 / 5 / 3 / 12 / 3 |
| p1-repeats | OR ENTERS AT the Z-frontier construction, before the counting chain | `RESULTS-alt-trace-fiber.md:28-31`, `l_t = c_(t+1) XOR (c_t OR r_t)`, the absorption that makes the pinned feed and the guard `u = v` exist; every counting statement after it (survival inequality, suffix-fibre count, synchronisation reduction) replays true on all three controls | 7 / 1 / 5 / 7 / 2 |
| p1-wedge | OR ENTERS ONLY IN CENSUSES | none in the chain; "right-permutivity forces the continuation" is permutivity of the pair-coded inverse map, transported left-permutivity, and holds for every control; BWH+ itself is false for Rule 210 at `n = 6, 7, 14, 15, 30, 31` while true for Rules 90 and 150 | 16 / 2 / 3 / 12 / 1 |
| p2-energy | OR ENTERS ONLY IN CENSUSES | none separating; the entropy-gradient constants (`experiments/rule30/entropy-return-gap/RESULTS.md:81`, `:117-122`) use the pair-state collapse, but the entropy-profile theorem and "`e_+ = 1` forces fair" hold for Rule 210, where P2 is false; the Lean bridge compiles for `center90/150/210` | 11 / 2 / 2 / 2 / 1 |
| p2-spatial | OR ENTERS AT `spatial_current`, as a requirement only | none in a support record; the exact identity `x_0 = P(Fx) - P(x) + K(x)` holds for the whole family (quarter-wave weights for `g(1,0) = 1`, that is Rules 30 and 150); `P_t = o(t)` is TRUE on every control (`|P_t| <= 1`) and `sum (K_t - 1/2) = o(T)` is FALSE on every control | 3 / 8 / 2 / 12 / 0 |
| p3-scope | COLUMN-BLIND ROUTE | none; the B Mealy machine, digit correspondence, affine scans and two-channel block generalise verbatim to every `p XOR g(q,r)` (Rule 210's machine has three states); the one USES-OR record (`r30-p3-triangular-core-power-period`, `RESULTS-p3-triangular-core-power.md:97`) is off the chain and its bound is false for every control | 22 / 9 / 1 / 2 / 1 |

**Route verdict theorem.** Of the seven routes, three have an OR entry point at an all-`n`
step (p1-sep, p1-cap18, p1-repeats), and in each the entry is the same object: the pin
`c_t = 1 => x(t,-1) = 1 XOR c_(t+1)`, the absorbing value of the middle input, which is the
definition of the Z-frontier, the endpoint dictionary and the survival recurrence. Every
statement downstream of that entry in those three routes is either column-blind support or
a finite Rule 30 computation. Three routes (p1-wedge, p2-energy, p2-spatial) have no
separating all-`n` step: their targets are respectively false for Rule 210 (BWH+), reduce to
a full-support premise no theorem supplies (p2-energy), and are true for free on every
control except at the one term where they are false for every control (p2-spatial). One
route (p3-scope) is column-blind end to end.

**Three consequences.** (a) In the finite-closure ladder, nothing separates Rule 30 from Rule
210 except the value pinned by absorption; no route record states this, and the Rule 210
Z-frontier is immortal (`1 0^n` passes every guard forever, 8,336 of 16,384 length-8 origin-1
frontiers survive 200 updates) while the four-rule search finds no finite row with a
nonconstant period-two centre under any rule (width `<= 9`, 40 steps). So frontier mortality
is a genuinely Rule 30 statement, but the period-two rung is not where the controls' P1
fails: all three fail at the constant-trace case, which `PROOF-STATE-CAPSULE.md:29` already
excludes for Rule 30. (b) For P2, the potential term is free and the whole difficulty is the
current sum; the quarter-wave phase is a signature of `g(1,0) = 1`, shared with Rule 150, not
of the OR. (c) For P3, the constructive route has no step that could distinguish Rule 30 from
a rule with an `O(log n)` centre; its open obligation (a bounded or cheap renormalisation) is
exactly where Rule 30 must differ, since for Rules 90 and 150 the map `B` is `F_2`-affine and
the renormalisation closes by Lucas, while for Rules 30 and 210 it is not.

## 3. Load-bearing records

**Load-bearing filter theorem.** Of the 55 proved P1 records with catalog in-degree at least
three (`targets.json`, `high_indegree_proved_p1`) and the 27 further records that declare a
control-rule invariance, no all-`n` statement uses the OR as a separating step. In batch A
(28 records) the guarded-lift lemmas (`r30-gtb-*`) hold for every radius-one left-permutive
rule, because a one-variable restriction of `g` is affine over `F_2`, so the `(1,0)`-fixing
affine group, the balanced guard, the exact cover, entry supply and mass halving all go
through; the OR enters at `r30-mask-four-column-affine-reconstruction`
(`RESULTS-MASK-AFFINITY.md:73-74`, "When `Z_j = 1`, the actual right neighbor has `r_j = 1`
and `C_j = 0`. Consequently `r_(j+1) = 1`", which gives `r_(j+1) = 0` under Rule 210) and in
the wall and basin leaves. In batch B (82 records) 31 are column-blind, 18 are shared with
Rule 210, and every USES-OR step is a bounded local identity (`c227f1a19f95bfdf`: `11` and
`00000` excluded from even samples; `42631811e7474f41`: five zero-phase zeros;
`r30-cgr-eventual-zero-centre-prune`), a finite computation, a numerical constant, or a
negative result.

Control replays with the Rule 30 numbers reproduced first: the joint-column engine on the
four capacity-18 families under Rule 210 (family 15 becomes mortal at depth 12 or 4
depending on operand order; family 27 never closes in one order); the depth-nine mask cube
(satisfiable for Rule 30, unsatisfiable for Rule 210 at depths 9 to 12); tail rewrites E/O
(0/600 divergent pairs under Rule 30, 96/600 under 210, 600/600 under 90 and 150); sampled
words, horizon covers, driven locks, `0001` basins and mask affinity at depth five
(`lbB_*.py`).

**Overstated OR-specificity.** No record that declares "holds for Rule 90" rests on the OR.
The defects run the other way: a Rule 90 failure presented as OR-specificity when Rule 210
shares the mechanism. Eight records overstate: `61123c467d131a0a` ("specific to Rule 30's
OR-pin"; latch-specific), `9d4433eb486996b2` ("the principal Rule 30/Rule 90 separator";
Rule 210 has the identical pin with the complement removed), `f2436cda65ef8bae` ("OR
saturation"; the source is the non-injective inverse pair map, which Rule 210 shares),
`r30-src-missing-observation-words`, `r30-la3-neighbour-to-even-sample-translation`,
`r30-tpsn-rule90-right-cone-surjectivity`, `393cc1f083f6401a` (mild), and every record
citing the `carry_transducer.py use_or=False` control as Rule 90, which its own source
records is Rule 150 mislabelled (`r30-r90c-outcome-b-ruled-out`, `:772-774`).

## 4. What the filter does not say

It does not say any route is wrong, and it does not rank the routes. A column-blind lemma
is a correct component; the filter says only that it cannot be the closing step. It does not
say where a proof will come from; it says the three finite-closure routes must be attacked
at or after the pin, that the two P2 routes are missing one premise (full support of the
singleton's empirical limits, or the current sum) that every control fails, and that the P3
constructive route needs a step that fails for `O(log n)` rules before it can bear on P3.
The Rule 210 control is the sharper of the three: it is nonlinear, shares the latch, the
gated mask, the non-injective inverse and the pinned feed, and still has an eventually zero
centre. A future argument should be checked against Rule 210 first.

## 5. Reproduction

```sh
uv run --no-project python experiments/rule30/rule90-filter/control_family.py 4000
uv run --no-project python experiments/rule30/rule90-filter/verify.py
```

`verify.py` recomputes the four quiescent centres independently of `control_family.py`,
checks their periods against `control_family.json`, records the sha256 of this report and
of every route and load-bearing report, and rejects a tampered copy of `control_family.json`.
The per-route replay scripts are listed in each `ROUTE-*.md`.
