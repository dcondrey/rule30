# Control-rule filter: route `p1-wedge` (nodes bwh, psi_alt, pt2)

Date: 2026-09-29. Protocol: `PROTOCOL.md` in this directory. Target statement of the
route: `M_c(n) <= n+1` for every `n >= 7` and `c in {2,3}` (BWH+), equivalently the
forced defect word `Psi_n(W)` is nonconstant (PSI); its declared consequence chain is
BWH+ and SmallRW -> RW -> SEP -> PT2 (period-two exclusion for finite rows).

Scripts (all in this directory, `uv run --no-project python`):
`wedge_control_census.py` (bit-sliced `M_c(n)` for Rules 30/210/90/150, exhaustive to
`n=18`, sampled at `n=29..32`), `wedge_lemma_checks.py` (the uniform lemmas per rule),
`wedge_rule210_family.py` (Rule 210 maximisers and named families to `n=64`),
`wedge_control_table_facts.py` (table facts, constant-`Psi` counts, ANF degrees),
`wedge_pt2_control.py` (nonconstant period-two centre traces of finite rows, needs
`--with numpy`). The Rule 30 tables of the generic kernel are asserted equal to
`psi_kernel.py`'s `INVERSE`, `BOUNDARY`, `CONE`, and the Rule 30 census replays the
published `M_c(n)` for `1 <= n <= 18` exactly (36 of 36 cells, including `M_3(15)=16`).

## 1. What "right-permutivity forces the continuation" means

The phrase (RESULTS-BINARY-WEDGE-HORIZON.md:19-21, "triangular right-permutivity
uniquely forces endpoint symbols `Q_0,Q_1,...` so that each newly exposed
inverse-terminal cut cell equals `c`") is not a claim that Rule 30 is right-permutive
as a cellular automaton. It is about the local map `phi = CONE` of the pair-coded
inverse recurrence, `cone_local(l, r) = INVERSE[swap(l)][r]` (psi_kernel.py, module
docstring), where `INVERSE[s]` is the inverse of the pair-coded forward action
`(c,d) -> (c XOR g(a,b), d XOR g(c,a))` at driving symbol `s=(a,b)`. That forward
action is a permutation of the state for every `s` exactly because the rule
`p XOR g(q,r)` is left-permutive in `p`; its inverse is therefore a bijection in the
state argument, which is `phi`'s right argument. So "right-permutivity of `phi`" is
left-permutivity of the rule, transported through the inversion. Every control rule
has it: `wedge_lemma_checks.py` check A (`CONE[l][.]` bijective for all `l`) passes
for 30, 210, 90 and 150. The forced continuation is the composition of the boundary
bijection `BOUNDARY = INVERSE[3]` with fixed-left `phi` rows along the new dependency
diagonal (RESULTS-BINARY-WEDGE-HIGH-ELIMINATION.md:25-30), all bijections in the new
symbol, for every `g`. The step does not use the OR. Neither does the high-bit
elimination that makes the forced symbol binary: `H(phi(L,R)) = H(R) + f_g(L)` is
affine in the right high bit for every `g` (check B), with `f_OR(L) = [L != 0]`,
`f_210(L) = [L == 2]`, `f_90(L) = H(L)`, `f_150(L) = H(L)+Lo(L)`; the binary
high-bit forcing is unique for every rule on all sources to `n=8` (check E).

## 2. The control analogue of `M_c(n)` and its values

The same construction with the rule's own tables defines `M_c^(g)(n)`. Exhaustive
over `{1,2}^n` (`wedge_control_census.py`, `3n+4` appends, no source still binary at
the cap for any rule or `n`):

| n | 30: M_2, M_3 | 210: M_2, M_3 | 90: M_2, M_3 | 150: M_2, M_3 |
|---:|---|---|---|---|
| 1..5 | 1,2; 2,1; 1,4; 2,3; 2,8 | 3,0; 6,1; 5,0; 4,1; 3,1 | 2,0; 0,1; 1,0; 2,0; 0,1 | 0,1; 1,0; 0,1; 1,0; 0,1 |
| 6 | 9, 6 | **10**, 1 | 1, 0 | 1, 0 |
| 7 | 7, 6 | **9**, 0 | 2, 0 | 0, 1 |
| 8 | 6, 7 | 8, 1 | 0, 1 | 1, 0 |
| 9 | 5, 8 | 7, 1 | 1, 0 | 0, 1 |
| 10 | 9, 9 | 6, 1 | 2, 0 | 1, 0 |
| 11 | 9, 8 | 5, 1 | 0, 1 | 0, 1 |
| 12 | 9, 11 | 4, 1 | 1, 0 | 1, 0 |
| 13 | 10, 10 | 3, 1 | 2, 0 | 0, 1 |
| 14 | 11, 11 | **18**, 1 | 0, 1 | 1, 0 |
| 15 | 11, 16 | **17**, 0 | 1, 0 | 0, 1 |
| 16 | 14, 14 | 16, 1 | 2, 0 | 1, 0 |
| 17 | 13, 13 | 15, 1 | (not run) | (not run) |
| 18 | 17, 18 | 14, 1 | (not run) | (not run) |

Bold entries violate `M_c(n) <= n+1`. Sampled (65,536 pseudo-random sources per `n`,
seed 0, lower bounds on `M`): Rule 210 `n=29`: 3, 1; `n=30`: **34**, 1; `n=31`:
**33**, 0; `n=32`: 32, 1. Exact witnesses (per-source kernel, `wedge_rule210_family.py`
`horizon`): `n=14`, `W=22211212222221`, `b_2=18`; `n=30`,
`W=122222121121121212212122222222`, `b_2=34`; `n=31`,
`W=1122112212122112122212122222222`, `b_2=33`. Under Rule 30 each of these words has
`b_2=0`.

Readings.

* Rule 90 and Rule 150: `M_c(n) <= 2` at every `n`, and every source attains the
  maximum (`2^n` of `2^n` maximisers at each cell): the defect word `Psi` has ANF degree
  0 or is identically zero in every coordinate (`wedge_control_table_facts.py`, `n=4..12`),
  i.e. it does not depend on the source at all. BWH+ holds for both with slack `n-1`,
  vacuously in the sense that no source ever survives `n+2` binary symbols.
* Rule 210: the tail-3 horizon is `0` or `1` at every `n` (some `Psi_j` is identically
  zero, so `b_3 <= 1`), while the tail-2 horizon follows `M_2(n) = 2^k - n` with `k`
  minimal such that `2^k - n >= 3`, matching all 18 exhaustive rows and the sampled
  `n=29..32`. This violates BWH+ at `n = 6, 7, 14, 15, 30, 31` (exact) and, if the
  staircase continues, at `n = 2^k - 2` and `2^k - 1` for every `k >= 3`, an infinite
  2-adic family. Between those lengths the bound holds with slack growing to `n-3`.
  Maximisers are numerous and unstructured (690 at `n=14`, 2,790 at `n=18`); none of
  `1^n`, `2^n`, `(12)^*`, `(21)^*`, `1^(n-1)2`, `2^(n-1)1` attains the staircase.
* So BWH+ as a statement is column-blind against the linear controls (true for them)
  and separating only against Rule 210. A proof of BWH+ must therefore use a property
  that Rule 210 lacks; nonlinearity is not it (210 is nonlinear). The candidate is the
  absorbing OR: `g(1,0)=g(1,1)=1`, against `g_210(1,0)=g_210(1,1)=0`. The Rule 30
  constant-`Psi` count is 0 at every `7 <= n <= 12` (3 at `n=6`, 2 at `n=5, c=3`, both
  the known small exceptions), the Rule 210 count is 8 at `n=6` and 18 at `n=7` and then
  0 through `n=12` before the `n=14,15` jump. The independence heuristic (`~1/2` per `n`)
  models neither.
* Rule 30 census-only statements (no drop by exactly 2 anywhere in the Rule 210 or
  linear tables) have no control trials: the converse maximal-drop inheritance question
  is empty for all three controls.

## 3. Is the route's target false for the controls?

The protocol's premise is that the prize statement is false for every control. PT2 is
not the prize statement. `wedge_pt2_control.py` (all nonzero rows with support in
`[-a,a]`, `a <= 7`, `T=64`): no row alternates its centre to the horizon under any of
the four rules; longest alternating prefixes 10 (Rule 30), 11 (210), 11 (90), 9 (150).
For Rules 90 and 150 this is decisive at those widths: `(1+x^-1+x)^(2^m)` and
`(x^-1+x)^(2^m)` are sparse, so `x_0(2^m + t') = x_0(t')` (150) or `x_0(2^m+t') =
x_0(t')` up to terms beyond the light cone (90) once `2^m` exceeds the support, and an
alternating centre would have to alternate from time 0, which the horizon-64 check
refutes for `a <= 7`. For Rule 210 it is finite evidence. As far as measured, then,
PT2 is TRUE for all three controls; SEP, RW and small-`n` RW are true for the linear
controls because no binary continuation survives 3 symbols. Consequently no step of
BWH+ -> RW -> SEP -> PT2 is required to use the OR, and a column-blind proof of PT2
would not be wrong. The filter's separating force applies only to BWH+ itself
(against Rule 210) and to the larger P1 target, whose failure for the controls is the
period-one singleton column, outside this route's scope.

## 4. Classification table

Source lines were read for every row. "Check X" refers to `wedge_lemma_checks.py`;
"fact k" to `wedge_control_table_facts.py`.

| id | classification | where the OR enters / why not | control replay |
|---|---|---|---|
| c43c49cbf6dc8804 (definition, forced continuation) | HOLDS-VERBATIM | `phi` right-permutive for all `g` (check A); BOUNDARY bijective (check C); section 1 above | `M_c^(g)(n)` defined and computed for all three controls |
| f6a3aec43aa87014 (local Peel operator in `(H,E)`) | USES-OR (table transcription only) | RESULTS-BINARY-WEDGE-HORIZON.md:390-391 `H(phi) = H_R + 1 + E_L + E_L H_L`: the `L`-constant is `[L != 0]`, the absorbing OR of `Lo(L), H(L)`. Structural content (affine in `H_R`, one-bit `L` dependence) holds for every `g` with `f_g(L)` listed in section 1 | `f_g` tabulated per rule (check B) |
| c0da072b2c493370 (BWH+ implies DLP) | HOLDS-VERBATIM | RESULTS-BINARY-WEDGE-HORIZON.md:47-57 is counting: a witness forces `n+r+2 >= n+2` binary symbols. No table property used | vacuous for 90/150 (`M <= 2`); hypothesis false for 210 at `n=14,15,30,31` |
| r30-bwh-plus (BWH+ conjecture) | UNCLEAR (open target; statement-level control result) | Not an argument. Decided for the controls by computation: TRUE for 90, 150 (`n <= 16`), FALSE for 210 at `n = 6,7,14,15,30,31` | section 2 |
| r30-formalization-ledger | HOLDS-VERBATIM | Rule-agnostic program statement (FORMALIZATION-LEDGER.md:1-18) | none |
| r30-closure-certificate-program | HOLDS-VERBATIM | Rule-agnostic program statement (FORMALIZATION-LEDGER.md:19-30) | none |
| r30-degree-state-correction | HOLDS-VERBATIM | Boolean-function fact about AND (RESULTS-PSI-ANCESTRY-LAW.md:279-286), no CA property | none |
| r30-bwh-drop-inheritance-low-n | FINITE-ONLY | Rule 30 census steps with drop exactly 2 | no such step exists in any control table to `n=18` (210 drops by 1 per step or jumps; 90/150 oscillate in `{0,1,2}`); no trial |
| r30-backward-profile-unbounded-periods | HOLDS-FOR-SOME | RESULTS-BACKWARD-TAIL-PROFILES.md:46-47 "The local table gives `B_P(0)=0` and `B_P(c)=0` for both constants `c=2,3`". Fact 1: `phi(3,3)=0` for 30 and 90, `=3` for 210 and 150, so the `c=3` half fails for 210/150; the pigeonhole `m+2 <= 4^p` is generic. Holds verbatim for Rule 90 | fact 1 |
| r30-rw-periodic-source-return-certificates | FINITE-ONLY | Rule 30 family `(1222)^inf` at fixed depth; the periodic-source formula (PERIODIC-SOURCE-CERTIFICATE.md:33-45) is the generic triangle | not replayed (quantity is the hard-core constant-cut run, not `b_c`) |
| r30-rw-small-period-source-filtered-exclusion | USES-OR | RESULTS-PERIODIC-SOURCE-INVERSE-ORBIT.md:188-191 "an actual right trace under center drive `0101...` has no `00000`. Endpoint symbol 2 encodes rho=0. The sole sixteen-cell survivor ... is forbidden by that uniform theorem." Fact 3: column `+1` under alternating drive contains `00000` for 0 of 2,048 Rule 30 half-lines, 2,048 of 2,048 for 210 and 90, 632 of 2,048 for 150 | fact 3 |
| r30-rw-221-exceptional-inverse-orbit-class | FINITE-ONLY | exact Rule 30 progression at depth 21 | not replayed |
| r30-carry-signature-driven-rule30-identity | USES-OR (table transcription only) | signature-wall-audit/RESULTS.md:80 `(S_next)_j = S_(j+1) XOR (S_j OR S_(j-1))` is the Rule 30 rule written on the half-line; the height-increment consequence uses only the speed-one edge `g(0,1)=1`, shared by all controls | none |
| r30-bwh-uniform-exact-exit-shift | HOLDS-VERBATIM | RESULTS-uniform-shift-inheritance.md:20-27 `G_(n+1)(sigma e) = sigma^2 G_n(e)` is prefix locality of the triangle; check D passes for all four rules on all four-state endpoints of length `<= 8` | check D |
| r30-bwh-maximal-drop-inheritance | HOLDS-VERBATIM | pure consequence of the shift identity (same doc :58-75); `M_c(n+1) >= M_c(n)-2` is visible in the Rule 210 staircase (drop 1 per step) | section 2 |
| r30-bwh-saturator-has-no-binary-parent | FINITE-ONLY | deduction from retained Rule 30 values (`M_3(14)=11`) | same shape under 210: the `n=14` witness `b_2=18` would need a depth-13 parent with `b_2=20` against `M_2(13)=3`; the reverse-shift obstruction is not Rule 30 specific |
| r30-lean-bwh-implies-rw | HOLDS-VERBATIM | RESULTS-formalize-the-reduction-chain.md:246-262: prefix locality, truncation of a length `2n+r+2` witness to `2n+2`, and a split at `n=7` with SmallRW as hypothesis; no table entry beyond the four-state recurrence itself | none (implication with false antecedent for 210) |
| r30-lean-rw-implies-sep | HOLDS-VERBATIM (with the rule's own `I(2^inf)`) | :304-311 "the endpoint is all twos ... But `I(2^infinity)=(12)^infinity`, and this alternating cut is fixed by `P`". The property used is that `I(2^inf)` is not eventually constant. Check G: `I(2^inf)` is `(202)^inf` (210), `(231)^inf` (90), `(2302)^inf` (150), none eventually constant, so the contradiction survives; the no-11 step is combinatorics on words | check G |
| r30-lean-separator-equivalence | HOLDS-FOR-SOME | :348-349 "right-permutivity gives `x_(t+1)=unphi(x_t,0)`. This unary map reaches a fixed symbol in `{0,2,3}` after one step" and :341-343 label normalisation `3 -> 1` ("the relevant table rows coincide"). Fact 2: fixed set is `{0,2,3}` for 30, `{0,1,2}` for 210, all four for 90, `{0,2}` for 150; `CONE[1]==CONE[3]` for 30 and 210 only. Argument shape survives for 210 with a changed fixed set; fails as written for 90 and 150 | fact 2 |
| r30-lean-sep-implies-pt2 | HOLDS-VERBATIM | :360-372: `phi(D_y(t,i), D_y(t+1,i-1)) = D_y(t,i-2)` is pair-coded left-permutivity (check F passes for all four rules on real orbits); the zero cut at `d=|a|+o+2` uses finite support and the quiescent background | check F |
| 7921c4b0fba42c56 (4-state Moore transducer) | HOLDS-VERBATIM (structure); table OR-specific | `T[u][d] = phi(T[u-1][d-1], T[u][d-1])` is by definition a 4-state Moore machine reading column `u-1` for every `g`; the 3-letter quotient `([T=0],[Lo(T)=0])` (PSI-ANCESTRY-LAW.md:97-99) is the OR's; 210 also quotients to 3 letters (`[L==2], Lo(L)`), 90 and 150 need all 4 | check B |
| 10934cf067f878ee (truncated column loses one bit) | FINITE-ONLY | exact `n=2` Rule 30 conflict | not replayed |
| 371707e803ab2286 (Delta has full degree) | FINITE-ONLY | Rule 30 ANF census | fact 5: 210 also has `max deg Delta_j = n` at `n=4..12` (with some `Psi_j` identically zero); 90 and 150 have degree `<= 0`. Full degree is therefore not the OR's signature; nonlinearity alone gives it |
| 8359108e6fc67d58 (independence heuristic) | FINITE-ONLY / UNCLEAR | heuristic count | fact 4: constant-`Psi` sources at `n=7..12` are 0 for 30, 210 (after 18 at `n=7`), 90, 150; the `~1/2` null fits none of the four |
| r30-bwh-plus-exhaustive-n30 | FINITE-ONLY | Rule 30 census | section 2: 210 violates at `n=14,15` inside the certified range and at `n=30,31` at its edge; 90/150 never exceed 2 |
| r30-bwh-nested-continuation-law-refuted | FINITE-ONLY | Rule 30 continuation words | not replayed |
| r30-capsule-psi-delta-equivalence | HOLDS-VERBATIM | restatement `Delta_j = Psi_j + Psi_(j+1)` | none |
| f928d5d9f3c91033 (exact triangular elimination) | HOLDS-VERBATIM | HIGH-ELIMINATION.md:17-30: composition of bijections, `H_out = h + alpha` (check B, E) | checks B, E |
| 796d52d4df0a7152 (one-bit map `Psi_n`) | HOLDS-VERBATIM | definition (HIGH-ELIMINATION.md:47-58) | defined per rule; computed |
| 7254f7ae936e59b6 (census and falsifier) | FINITE-ONLY | Rule 30 | replayed 36/36 cells; control tables in section 2 |
| r30-bwh-sharp-refuted | FINITE-ONLY | Rule 30 `n=15` witness | 210 refutes `<= n` at `n=6,7,14,15,30,31`; 90/150 satisfy it |
| r30-degree-state-inference-refuted | HOLDS-VERBATIM | Boolean-function counterexample | none |
| DLP scale placement (RESULTS-LATE-PULL-DIAGONAL.md:31-58, no support id) | HOLDS-VERBATIM | `n=floor(m/3)`, `j=m-2n` is arithmetic on positions plus the shift identity; "only finitely many pulls is eventually `2^omega`" is hard-core word combinatorics | none |
| r30-r90c-outcome-b-ruled-out (existing Rule 90 control, p2 census) | FINITE-ONLY (control record) | already a control replay in the catalog: Rule 90 carry kernels degenerate the p2 census | consistent with the present Rule 90 result (`Psi` source-independent) |

Counts: HOLDS-VERBATIM 16 (two of them, 7921c4b0fba42c56 and r30-lean-rw-implies-sep,
read the rule's own table into a rule-blind structure), HOLDS-FOR-SOME 2, USES-OR 3 (one genuine: the no-`00000` right-trace fact;
two table transcriptions from which the route draws no consequence), FINITE-ONLY 12,
UNCLEAR 1 (the BWH+ conjecture itself).

## 5. OR entry point

The route's intended chain is: forced continuation (verbatim) -> high-bit elimination
(verbatim) -> PSI ancestry law and transducer (verbatim in structure) -> [open: PSI
nonconstant for all `n >= 7`] -> BWH+ implies RW (verbatim) -> RW implies SEP (verbatim
with the rule's own `I(2^inf)`) -> SEP implies PT2 (verbatim). No step of the chain is
USES-OR. The only genuine USES-OR record in the support set,
r30-rw-small-period-source-filtered-exclusion, sits on the `p1-sep` side (periodic
source templates under the right-trace filter) and is not a link of this chain; the
two other USES-OR rows are transcriptions of the Rule 30 table with no consequence drawn
from the OR.

The open obligation (BWH+/PSI) is false for Rule 210 at `n = 14, 15, 30, 31`, so whatever
closes it must fail for Rule 210. The recorded structural facts do not: full ANF degree
of `Delta` (fact 5) and the bounded-state transducer are shared with Rule 210. The
absorbing OR is the only listed property of `g` that separates 30 from 210
(`g(1,0)=g(1,1)=1` versus `0`), and the constant-`Psi` counts (fact 4) show the Rule 210
failures are a 2-adic staircase, so a lossy asymptotic bound of the kind
RESULTS-BINARY-WEDGE-HORIZON.md section 4a asks for (`g(n) <= 0.95 n` for large `n`)
cannot be column-blind against 210 either: for 210, `M_2(n)` is `n+2` at `n=2^k-1` and
`n+4` at `n=2^k-2` at every measured `k`.

## 6. Verdict

**OR ENTERS ONLY IN CENSUSES.** Every all-`n` statement in the route (forced
continuation uniqueness, high-bit elimination, the ancestry law's structure, the shift
and maximal-drop theorems, and the three kernel-checked bridges) holds for the three
controls with their own four-state tables; the OR appears only in Rule 30 finite
computations (censuses, ANF census, saturator, continuation-word sweeps) and in two
table transcriptions. The route has no candidate all-`n` mechanism that distinguishes
Rule 30 from Rule 210, which is the one control that falsifies BWH+.

Two qualifications the protocol's categories do not carry. First, the route's target
PT2 is, as far as measured, true for all three controls (section 3), so the filter
cannot rule out a column-blind proof of PT2 as such; it rules out a column-blind proof
of BWH+, and it says the eventual separation of Rule 30 from the controls for full P1
must come from the period-one case, outside this route. Second, the linear controls are
degenerate for this construction (`Psi` is source-independent), so the informative
control for anything on this route is Rule 210 alone; a future lemma should be tested
against 210 first, and the target it must clear is the staircase `M_2^(210)(n) = 2^k - n`.
