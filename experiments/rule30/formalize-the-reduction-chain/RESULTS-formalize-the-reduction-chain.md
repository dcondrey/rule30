# Formalizing the reduction chain

Date: 2026-09-21, updated 2026-09-26. **STATUS: all six bridges named by
`formal_reductions` are kernel-checked; this formalization obligation is complete (section 14).
The final bridges are RW -> SEP (11) and SEP -> nonconstant period two (12–13). All prize problems remain open.**

Artifact: [Rule30P2Bridge.lean](Rule30P2Bridge.lean), Lean 4.33.1, core only
(`import Std.Tactic`), no Mathlib, no lake project. Replay output:
[replay.txt](replay.txt).

## 1. What is proved

**PROVED (Lean kernel, every sequence `c : Nat → Bool`):** the P2 target and
its three ladder forms are one statement.

| Lean theorem | Ladder edge | Source claim |
|---|---|---|
| `densityHalf_iff_shellMaxLittleO` | `shell_max <-> p2` | P2.1, `A(T) - T/2 = o(T)` iff `M_k = o(N)` |
| `shellMaxLittleO_iff_flexibleEnergyToZero`, `densityHalf_iff_flexibleEnergyToZero` | `energy <-> p2` | `P2 <=> F_k -> 0`, RESULTS-p2-flexible-scale-audit.md section 1 |
| `shellMaxLittleO_iff_orderedEnergyLittleO`, `orderedEnergyLittleO_iff_maxBlockEnergyLittleO`, `densityHalf_iff_orderedEnergyLittleO` | `ordered_energy <-> p2` | P2.2, `P2 <=> H_k = o(N^2) <=> max_j E_(k,j) = o(N^2)` |

The theorems are quantified over every Boolean sequence, so they hold for
the Rule 30 centre column without using anything about Rule 30. The file
states them for it as `center_densityHalf_iff_shellMaxLittleO`,
`center_densityHalf_iff_flexibleEnergyToZero` and
`center_densityHalf_iff_orderedEnergyLittleO`, where `center t` is the bit at
coordinate zero after `t` steps of `l XOR (c OR r)` from the singleton.
`center_first_eight` checks `c_0..c_7 = 11011100` by kernel evaluation, with
no axiom.

Intermediate results a later bridge can reuse: Cauchy-Schwarz for finite
integer sums (`sumTo_sq_le`), the squared prefix estimate
`(M - L)^2 L <= N E_(k,j)` when `M > L` (`prefix_estimate`), and
`H_k <= 8 M_k 2^k` (`orderedEnergy_le`).

## 2. Definitions and how the little-o statements are written

Everything is over `Nat` and `Int`; no rationals or reals appear. Each
little-o is written with its denominator cleared.

| Object in the documents | Lean |
|---|---|
| `z_t = 1 - 2 c_t` | `z c t` |
| `A(T)`, ones among `c_0..c_(T-1)` | `ones c T`, with `signedSum_eq : S c T = T - 2 * ones c T` |
| `M_k = max_(0<=u<=N) abs(sum_(r<u) z_(N+r))`, `N = 2^k` | `shellMax c k`, both ends of `0 <= u <= 2^k` included |
| `b_(k,j,a)`, `E_(k,j)`, `H_k` | `blockSum`, `blockEnergy`, `orderedEnergy` |
| `A(T) - T/2 = o(T)` | `DensityHalf`: for every `m`, eventually `m * abs(2 A(T) - T) <= T`; this is `abs(A(T) - T/2) <= T/(2m)` |
| `M_k = o(N)` | `ShellMaxLittleO`: for every `m`, eventually `m * M_k <= 2^k` |
| `F_k -> 0`, `F_k = min_(j<=k) (V_(k,j) + 4^(j-k))`, `V_(k,j) = E_(k,j)/(N 2^j)` | `FlexibleEnergyToZero`: for every `m`, eventually some `j <= k` has `m * (E_(k,j) 2^k + 8^j) <= 4^k 2^j`, which is `m (V_(k,j) + 4^(j-k)) <= 1` multiplied by `4^k 2^j` |
| `H_k = o(N^2)`, `max_j E_(k,j) = o(N^2)` | `OrderedEnergyLittleO`, `MaxBlockEnergyLittleO`, against `4^k` |

A reader checking faithfulness needs only the definitions at the top of the
file, lines 34 to 129, and the theorem statements. The proofs are checked
by the kernel.

## 3. Control

**CONTROL (kernel-checked, the weakened bridge is false):**
`dyadicEndpoints_bridge_fails` and `unpenalizedEnergy_bridge_fails` refute the
two natural weakenings. The witness `halfShell` is `+1` on the first half of
every shell and `-1` on the second. Its dyadic endpoint sums are constant,
`S(2^k) = 2`, and its top-scale energy `E_(k,k)` is zero, so
`DyadicEndpointsLittleO` and `UnpenalizedEnergyToZero` both hold, while
`S(3 * 2^(k-1)) = 2 + 2^(k-1)` and `DensityHalf` fails at `m = 4`. This is the
sentence of P2.1, "checking only dyadic endpoint densities is insufficient",
and the reason `F_k` carries the penalty `4^(j-k)`, both now theorems.

Two checks on the pipeline itself. A first assembly of the file with one
helper lemma replaced by a weaker one of the same name was rejected by `lean`
with exit code 1, so a wrong proof does not pass. And the definitions in the
committed file are byte-identical to the ones the statements were written and
type-checked against before any proof existed.

## 4. What this does not prove

Nothing here bounds `M_k`, `F_k` or `H_k` on the centre column. The file
contains no estimate that uses Rule 30, and P2 stays open. What changes is the
trust in three arrows: a proof of any one of the four forms is now a proof of
P2 by a kernel-checked implication, not by a source-reviewed one.

The other two arrows into `p2` with a P2-side proof, `fixed_window -> p2` and
`matching -> p2`, are not formalized here. Neither is the merge recurrence
`E_(k,j+1) = 2 E_(k,j) - D_(k,j)` on these definitions; its list form is in
`experiments/rule30/Rule30ResearchReduction.lean` and the two files are not
connected.

Axioms: every result depends on `propext`, `Classical.choice` and
`Quot.sound` only, the three standard ones, and `center_first_eight` on none.
The two earlier Lean files in this repository stay on `propext` and
`Quot.sound`; this one also uses `Classical.choice`, which the `grind` tactic
introduces.

## 5. The capacity bridge is not the pigeonhole shape

**CORRECTION (capacity -> mortality):** `capacity_bounds_length` in
`experiments/rule30/Rule30P1Reduction.lean` bounds the length of a walk over a
finite alphabet in which each letter occurs at most `cap` times, and its
docstring matches `cap` to `K = 8` of `bounded_capacity_language.py`. That `K`
is the threshold at which inverse path counts saturate, "replace every count
n by min(n,K+1) after every update"
(docs/rule30/RESULTS-other/RESULTS-bounded-capacity-language.md:81-85). It is
not a bound on how often a state recurs. The bridge as the ledger states it,
"Every original has finite `Q_2`; a repeat bound at its capacity and the
survival inequality force finite lifetime", contains no walk and no occurrence
bound: it instantiates `B` at `K = Q_2(w)` and applies
`r + N + 1 <= 2^(D+1) (r + 2)`. So instantiating the abstract shape against
`capped_edge` would not produce the bridge. The whole weight of both
`capacity -> mortality` and `budget <-> mortality` is the survival inequality
of docs/rule30/RESULTS-other/RESULTS-repeat-budget-lower-bound.md, which
section 8 now proves.

A read-only extraction pass over the five P1 bridges, with definitions,
proof locations and size estimates, is saved beside this file as
`p1-bridge-specs.json`. Nothing in it has been verified here except the point
above, and no claim in this document rests on it.

## 6. Replay

From the repository root, where `lean-toolchain` pins 4.33.1:

```sh
lean experiments/rule30/formalize-the-reduction-chain/Rule30P2Bridge.lean; echo $?
lean experiments/rule30/formalize-the-reduction-chain/Rule30SurvivalBridge.lean; echo $?
lean experiments/rule30/formalize-the-reduction-chain/Rule30AlternatingTraceBridge.lean; echo $?
```

Each exits 0 in a few seconds, printing the axiom reports saved as
`replay.txt`, `replay-survival.txt` and `replay-alternating-trace.txt`. Exit status alone is not the check: confirm the file has no
`sorry` and that the printed axiom lists are the ones above.

## 7. Earlier ladder changes (superseded by the completion in section 14)

- Edges `energy <-> p2`, `shell_max <-> p2` and `ordered_energy <-> p2`:
  `logic_verified` true, basis `lean_kernel_checked`.
- Node `formal_reductions`: one of six bridges checked; its closure text no
  longer sends the reader to instantiate the pigeonhole shape.
- Node `p2`: its closure text no longer says the three equivalences are not
  formally verified.
- Edges `budget <-> mortality` and `capacity -> mortality`: `logic_verified`
  true, basis `lean_kernel_checked` (section 8).
- Edge `mortality -> pt2`: `logic_verified` true, basis `lean_kernel_checked`
  (section 9).
- At this earlier stage no node status moved; the remaining bridges were
  sep -> pt2, rw -> sep, bwh -> rw. Sections 10–14 now complete them.

## 8. The survival inequality and the capacity/budget -> mortality bridge

Artifact: [Rule30SurvivalBridge.lean](Rule30SurvivalBridge.lean), same
toolchain and conventions. Replay output:
[replay-survival.txt](replay-survival.txt).

**PROVED (Lean kernel, every legal Z-frontier):** the survival inequality and
both mortality bridges, with no finite computation assumed.

| Lean theorem | Statement |
|---|---|
| `reconstruction` | After `n` successful updates, the high bit at depth `d` is the formal field `F_d` of the emitted scalars once `n >= 1 + floor(d/2)`, the low bit is `G_d` once `n >= 1 + ceil(d/2)`; from an onset with terminal high bit one the thresholds are `ceil(d/2)` and `1 + floor(d/2)` |
| `runBound` | A run with no repeated scalar from a legal frontier of length `a` has length at most `a + 3`, at most `a + 1` when the terminal high bit is one |
| `survival` | `r + N + 1 <= 2^(D+1) (r + 2)` on every successful prefix, and `(r + 1)` in place of `(r + 2)` when the terminal high bit is one |
| `budgetAt_iff_mortalAt`, `budget_iff_mortality` | Edge `budget <-> mortality`: a repeat budget at length `r` holds iff every legal frontier of length `r` dies, and so for all lengths; `horizon_of_budget` gives the explicit `N <= 2^(B+1)(r+2) - r - 1` |
| `mortality_of_capacity_budget` | Edge `capacity -> mortality`: if for every `K` one `B(K)` bounds repeats over the legal frontiers with `Q(w) <= K`, every legal frontier dies. Proved for every function `Q` at once, so it needs no definition of `Q_2` |

The frontier, the update `Z` and the chronological guards are the definitions
of RESULTS-variable-length-episode-composition.md:25-39, stated in lines 40 to
146 of the file. Before any proof was attempted the Lean `Z` and `run` were
compared with `aperiodic_mortality_audit.step` on all 682 legal frontiers of
length at most 5: counts, total lifetimes and a checksum of final frontiers and
repeat counts agree. `reconstruction`, `runBound` and `survival` were brute-force
checked as statements on every legal frontier of length at most 6, 8 and 8.

The period-28 table of RESULTS-repeat-budget-lower-bound.md:110-136 is not an
input: the file evaluates the two-bit recurrence in the kernel, proves its
return at depth 28 by `decide`, and derives the two pattern facts, no four
equal non-dash symbols and no three from an odd depth. The source's strings
`H_0` and `H_1` were reproduced exactly by `#eval` during the proof.

**CONTROL (kernel-checked, the counting step needs the run bound):**
`survival_counting_fails_without_runBound` shows `r + N + 1 <= 2^(D+1) (r + 2)`
is false for tapes in general, at `r = 1` with ten alternating scalars. Three
data controls were tried first and none fails, which is itself information:
through length 6 to 8, frontiers with `a_0 = 0` also satisfy the inequality, an
unguarded scan never alternates longer than `a + 3`, and an XOR variant of the
scan satisfies both bounds. The run bound is far from sharp at these lengths,
the longest initial alternating run found being 5 at `r = 6`.

What this does not prove: a budget at any length, a bound at any capacity, or
mortality. The correspondence between `Q_2` as computed by `capped_edge` and
its set-theoretic definition is evidence for `cap17` and `cap18` and is not
part of this bridge. The file carries five small helper lemmas twice, under a
suffixed name, because its four parts were proved independently.

## 9. The alternating-trace reconstruction and the mortality -> pt2 bridge

Artifact: [Rule30AlternatingTraceBridge.lean](Rule30AlternatingTraceBridge.lean).
Replay output: [replay-alternating-trace.txt](replay-alternating-trace.txt).
Every result depends on `propext` and `Quot.sound` only.

**PROVED (Lean kernel, every left-finite Rule 30 row):** an alternating centre
trace yields a legal finite Z-frontier that passes every chronological guard,
so mortality excludes period two.

| Lean theorem | Statement |
|---|---|
| `immortalFromAlternating` | If `y` has a leftmost one and its centre trace satisfies `c_(t+2) = c_t` for all `t` with `c_1 != c_0`, there is a legal frontier `w` with `run w n` defined for every `n` |
| `leftFinite_of_nonzero_finiteSupport` | A nonzero row of finite support has a leftmost one |
| `periodTwoExcluded_of_mortality'` | Edge `mortality -> pt2`: if every legal finite frontier eventually fails a guard, no nonzero finite row has a nonconstant centre trace of period two from time zero |

The written sources assert this bridge and never assemble it:
PRIZE-PROBLEM-DEPENDENCIES.md:63-65 and RESULTS-alt-trace-fiber.md:374-381 state
it as a sentence, and how the first frontier and its length come from the
diagram is not written anywhere. The proof here does not follow the documented
route through suffix parity, the zero-cost normal form and `last1`. It uses an
explicit dictionary: with the leftmost one at `-d`, a time `T0` with `c_T0 = 0`,
`p = floor((d + T0)/2)` and `q = T0 - p - 1`, the frontier after `n` updates is
`a_k(n) = x(q+1+n+k, -(p+n-k))`, `b_k(n) = x(q+n+k, -(p+n-k))`, `0 <= k < p+n`.
Each scan step is then Rule 30 at one cell (`scanStep_mem`, with no hypothesis),
the zero start memory and `a_0 = 1` come from the left front (`front`,
`mem_zero`, `symA_zero`), and the `n`-th guard is Rule 30 at the single cell
`(T0 + 2n + 1, -1)` given the pinned value one (`pin`, `guard`). Finiteness
enters in exactly those two places.

Before the proof was attempted the dictionary was brute-force checked here on
38,973 random left-finite rows of support within `[-9, 9]` whose centre
alternates on a finite window, 85 of them with the leftmost one at a
non-negative position: the frontiers are legal, `step` maps `w_n` to `w_(n+1)`,
and the `n`-th guard passes whenever the centre alternates through time
`T0 + 2n + 2`. A first version of that test, whose window stopped one step
short, reported guard failures on 73 percent of cases; the failures were the
test's, and they show the check can fail.

**CONTROL (kernel-checked, finiteness is load-bearing):**
`alternatingCenter_without_finiteSupport` exhibits the 7-periodic row with ones
at `j = 6 (mod 7)`. Its orbit 0000001, 1000011, 0100110, 1111101 has temporal
period 4 and its centre column reads 0, 1, 0, 1, so `PeriodTwoExcluded` is false
with `FiniteSupport` dropped. That row has no left front, which is why its
frontier is immortal without contradicting mortality.

What this does not prove: mortality, or period-two exclusion. It treats an
exact period from time zero; an eventual period is reduced to that by P1.1 and
is not formalized here. `Z` ignores the right-realizability of the scalar tape,
which only enlarges the set of frontiers mortality must kill, so no converse
holds or is claimed. The scalar the proof tracks is `x(T0 + 2n - 1, -2)`; its
identification with the column `+1` sample `x(T0 + 2n, 1)` is a two-line
consequence of the rule at the centre and is not part of the Lean file.

## 10. The binary-wedge to rotated-wedge bridge

**PROVED (Lean kernel, conditional implication):** BWH+ at every `n>=7`,
together with the six finite small RW exclusions, implies RW at every `n>=1`.
Artifact: [Rule30WedgeBridge.lean](Rule30WedgeBridge.lean); kernel output:
[replay-wedge.txt](replay-wedge.txt).

The source is the concrete four-state table and the second-order inverse-cone
recurrence, with `G_n=P^n I`. `wedge_prefix` proves exact finite-prefix
locality. `rw_truncates_to_bwh` restricts a binary RW witness of endpoint length
`2n+r+2` to length `2n+2`, preserving the first `n+2` constant-cut cells.
`bwh_implies_rw` splits at `n=7`: the open BWH+ hypothesis kills all larger
witnesses; `SmallRW` supplies precisely the retained exclusions for
`1<=n<=6`, `0<=r<=2`, and `c` in `{2,3}`. No finite census is re-run, and
`SmallRW` is an explicit theorem hypothesis, not a new axiom or a claimed
kernel replay of that census.

The RW predicate retains the junction pair, final binary symbol, and the
penultimate `12`. The kernel checks the known endpoint `1212112112121` at
`n=5,r=1,c=3`: its cut is eight threes and the penultimate pair is `12`, but
the source junction is `11`. Removing that guard admits this small witness.
The same control prevents claiming BWH+ uniformly below its threshold.

The file also proves the arbitrary-depth rotated shift and its exact exit
law. These resolve the separate maximal-drop inheritance conjecture, described
in [the uniform inheritance report](../prove-the-repaired-binary-wedge-horizon/RESULTS-uniform-shift-inheritance.md).
They give a lower bound on successive maxima, not the BWH+ upper bound.

All printed theorem dependencies are `propext` and `Quot.sound`; there are no
holes or additional axioms. The two bridges still unchecked at this stage,
SEP -> period two and RW -> SEP, are completed below. BWH+, RW, SEP,
period-two exclusion, and P1 remain open.

## 11. RW implies the exact separator

**PROVED (Lean kernel, every hard-core endpoint):** the all-length RW
exclusion implies both the constant-tail separator and the normalized orbit
separator. Artifact: [Rule30SeparatorBridge.lean](Rule30SeparatorBridge.lean).

The alphabet, inverse cone `I`, Peel operator `P`, and RW predicate are imported
unchanged from `Rule30WedgeBridge.lean`. Write `HC` for infinite words over
`{1,2}` with no adjacent `11`. The two separator statements are:

- `ConstantTailSeparator`: for `c` in `{2,3}`, no `e` in `HC` has `I(e)`
  eventually equal to `c`.
- `OrbitSeparator`: for these same `c`, every finite label word `u` over
  `{0,1,2}` satisfies `T_u(c^infinity) != I(e)` for every `e` in `HC`.

Here `T_a(v)=w` is defined at the bit-table level by `w_0=a` and
`w_(j+1)=unphi(w_j,v_(j+1))`, where `unphi(l,.)` is the inverse permutation
of `phi(l,.)`. The label word is retained in full. There is no finite-state
summary or unproved queue correspondence in the definition.

Suppose `I(e)_t=c` for `t>=N`. A late pull `e_(m-1)e_m=12`, with
`m>=3(N+1)`, gives the concrete RW witness with `n=floor(m/3)`, `r=m mod 3`
and endpoint `sigma^n e`. The identity

`P^n I(sigma^n e) = sigma^(2n) I(e)`

supplies the constant cut; hard-core supplies every binary and junction guard,
including the last source symbol. RW excludes all these late pulls. Since an
occurrence of `1` in a hard-core word must be followed by `2`, the endpoint is
all twos from index `3(N+1)` onward. But `I(2^infinity)=(12)^infinity`, and
this alternating cut is fixed by `P`. The same rotated identity forces the
tail of `I(e)` to alternate, a contradiction.

For the orbit form, `P^|u| T_u(v)=sigma^|u| v`. Prepending `|u|` twos to an
endpoint preserves hard-core and makes a hypothetical orbit intersection
into an eventually constant inverse cut. This proves the separator even with
all four labels allowed; normalized labels are a restriction.

The main declarations are `late_pull_witness`,
`rw_forces_eventual_twos`, `rw_implies_constant_tail_separator`, and
`rw_implies_orbit_separator`. This proves RW -> SEP directly; it makes no new
claim to have formalized the separately named RW/DLP coordinate equivalence.

**CONTROL (kernel-checked):** deleting the no-`11` hypothesis invalidates the
no-late-pulls-to-eventual-twos step: `1^infinity` is binary, has no `12`, and
is not eventually two (`no_pull_without_hard_core_control`). This is a control
on that proof step, not a counterexample to the fully stated RW implication.

## 12. The orbit definition and finite-rank obstruction agree

**PROVED (Lean kernel, no finite-width surrogate):** normalized-label
`OrbitSeparator` is equivalent to `ConstantTailSeparator`, and either excludes
every hard-core endpoint whose inverse cut has finite Peel rank. Artifact:
[Rule30SeparatorEquivalences.lean](Rule30SeparatorEquivalences.lean).

For the reverse implication between separator definitions,
`stack_factorization` proves, for each `n,j`, that some complete word `u` of
length `n` satisfies

`T_u(t |-> cone(e,t+n,j)) = (t |-> cone(e,t,j+n))`.

Thus an eventually constant inverse cut gives an orbit intersection after
shifting the endpoint. Arbitrary four-symbol words normalize by replacing
label `3` by `1`: the relevant table rows coincide, so only the output's first
symbol can change. An inverse hard-core cut starts in `{1,2}`, which is fixed
by that normalization. The equivalence therefore uses exactly the normalized
alphabet in the ladder, not a stronger unmentioned assumption about labels.

The zero-tail argument also has a terminating proof. If `P(x)` is zero from
`K`, right-permutivity gives `x_(t+1)=unphi(x_t,0)`. This unary map reaches a
fixed symbol in `{0,2,3}` after one step. The separator excludes `2` and `3`
when `x=I(e)`, leaving a zero cut. Applied to `sigma e`, the rotated identity
reduces the zero cutoff from `K` to `max(K-2,0)`. Induction ends at cutoff
zero, impossible because `I(e)_0` is in `{1,2}`. Prepending `d` twos extends
the contradiction from an eventually zero `I(e)` to an eventually zero
`P^d I(e)`.

The main declarations are `separator_equivalence`,
`separator_excludes_zero_cut`, and `separator_excludes_finite_peel_rank`.
These are conditional deductions from SEP. They do not establish SEP itself.

## 13. SEP excludes an actual finite-origin alternating center

**PROVED (Lean kernel, actual Rule 30 diagram):** SEP implies the exclusion
of a nonconstant period-two center trace for every nonzero finite row.
Artifact: [Rule30SEPToPeriodTwo.lean](Rule30SEPToPeriodTwo.lean).

The definitions of Rule 30 evolution, left-finiteness, and period-two
exclusion are imported unchanged from `Rule30AlternatingTraceBridge.lean`.
No abstract diagram-to-endpoint assertion is assumed. Let

`D_y(t,i) = 2 x_i(t) + x_(i-1)(t)`.

The kernel checks all sixteen local four-bit cases and proves

`phi(D_y(t,i), D_y(t+1,i-1)) = D_y(t,i-2)`.

For an alternating center choose a phase `o` with `x_0(o)=0`, and set
`e_j=D_y(o+2j+2,-1)`. The local pin and the two-step right-neighbor update
prove `e` is hard-core. Induction on the inverse-cone recurrence then gives
the exact coordinate dictionary:

`cone(e,n,j) = D_y(o+2j+n+1,-(n+2))`,

`P^d I(e)_t = D_y(o+t+1,-(2d+t+2))`.

All time indices are nonnegative. If the initial leftmost one is at `-a`,
the already checked left-front theorem puts the moving edge at `-a-s` at
time `s`. For example `d=|a|+o+2` places both coordinates of the last formula
strictly left of that edge for every `t`. Hence `P^d I(e)` is identically zero,
contradicting the finite-rank obstruction of section 12.

The main declarations are `actual_cone_chart`, `actual_endpoint_hardcore`,
`actual_endpoint_finite_rank`, and `sep_implies_period_two`. The composed
declarations `rw_implies_period_two` and `bwh_small_implies_period_two`
connect the same checked predicates throughout the chain. The latter retains
both open BWH+ and the explicit finite `SmallRW` premise from section 10.

**CONTROL (kernel-checked):** `finite_origin_control` retains the exact
seven-periodic row whose center alternates, while its support is infinite.
It refutes unconditional exclusion with the finite-origin assumption omitted.
Separately, changing only the chart time `o+2j+n+1` to `o+2j+n+2` makes Lean
reject the proof with type mismatches; its transitive axiom reports then expose
`sorryAx`. The correct files compile without it. This checks that the replay
detects a wrong coordinate rather than merely printing theorem names.

The conclusion here is nonconstant period two from time zero. Constant
traces and the time-shift argument for eventual periods are separate steps;
no full P1 theorem is claimed.

## 14. Completion, replay, and ladder scope

**CLOSED (formalization obligation, 2026-09-26):** all six bridges named in
the existing `formal_reductions` node have kernel-checked proofs and controls.

| Required bridge | Checked artifact / section |
|---|---|
| P2 energy equivalences | `Rule30P2Bridge.lean`, sections 1–4 |
| Capacity/budget -> mortality | `Rule30SurvivalBridge.lean`, section 8 |
| Mortality -> nonconstant period two | `Rule30AlternatingTraceBridge.lean`, section 9 |
| BWH+ plus finite small cases -> RW | `Rule30WedgeBridge.lean`, section 10 |
| RW -> SEP | `Rule30SeparatorBridge.lean`, sections 11–12 |
| SEP -> nonconstant period two | `Rule30SEPToPeriodTwo.lean`, section 13 |

The abstract pigeonhole shape and the separate finite-origin mismatch theorem
are not counted among the six. Completing these implications closes the
formalization work item; BWH+/PSI, RW, SEP, mortality, period-two exclusion,
LE, R1, P1, P2, and P3 retain their existing open status.

The new replay uses the pinned Lean 4.33.1. From the repository root:

```sh
separator_build=$(mktemp -d)
lean -o "$separator_build/Rule30WedgeBridge.olean" experiments/rule30/formalize-the-reduction-chain/Rule30WedgeBridge.lean
lean -o "$separator_build/Rule30AlternatingTraceBridge.olean" experiments/rule30/formalize-the-reduction-chain/Rule30AlternatingTraceBridge.lean
LEAN_PATH="$separator_build" lean -o "$separator_build/Rule30SeparatorBridge.olean" experiments/rule30/formalize-the-reduction-chain/Rule30SeparatorBridge.lean
LEAN_PATH="$separator_build" lean -o "$separator_build/Rule30SeparatorEquivalences.olean" experiments/rule30/formalize-the-reduction-chain/Rule30SeparatorEquivalences.lean
LEAN_PATH="$separator_build" lean -o "$separator_build/Rule30SEPToPeriodTwo.olean" experiments/rule30/formalize-the-reduction-chain/Rule30SEPToPeriodTwo.lean
```

Every command exits zero. The twenty printed declarations in the three new
modules depend only on `propext` and `Quot.sound`; the finite pair table uses
only `propext`. The exact stdout and input hashes are retained in
[separator_bridge_verification.json](separator_bridge_verification.json)
and the linked replay files. The negative control changes the single time
expression in the statement of `actual_cone_chart`, leaving its proof intact;
its compiler output is in
[replay-separator-wrong-time-control.txt](replay-separator-wrong-time-control.txt).
No horizon census, mask-degree search, or trajectory experiment is repeated.

The prepared catalog closure attaches the two new bridges and the separator
equivalence to their ladder nodes, marks only `formal_reductions` proved,
and upgrades edges `rw -> sep` and `sep -> pt2` to `lean_kernel_checked`.
It does not mark any dynamical conjecture proved. The catalog registration is
specified by `separator_bridge_catalog_patch.json` and applied with
`experiments/rule30/catalog_separator_bridges.py`; the proof replay is independent
of the atlas rendering and source-index rebuild.
