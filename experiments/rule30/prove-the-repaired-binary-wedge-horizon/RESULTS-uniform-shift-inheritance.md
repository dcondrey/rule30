# Uniform maximal-drop inheritance for the binary wedge

Date: 2026-09-25.

**Status: the maximal-drop inheritance conjecture is proved for every depth.
BWH+ / PSI remains open.** This closes the auxiliary catalog claim
`r30-bwh-maximal-drop-inheritance`, not the BWH+ ladder node. No horizon census
is extended or repeated.

The underlying shift identity is already proved in
[`RESULTS-ROTATED-PEEL-IDENTITY.md`](../p1-period2-invariant/RESULTS-ROTATED-PEEL-IDENTITY.md),
section 1. Its guarded run consequence appears as L1 in
[`RESULTS-SEAM-HISTORY-GUARDS.md`](../p1-period2-invariant/RESULTS-SEAM-HISTORY-GUARDS.md),
section 2. The contribution here is the explicit arbitrary-binary corollary,
the resolution of the separate maximal-drop conjecture, and a kernel proof.
The lower-bound direction was also identified in
[`fembed_RESULTS.md`](../p2-needle-attack/fembed_RESULTS.md), section E.2;
it is not a new upper-bound method.

## 1. Exact shift of a forced continuation

**Uniform identity.** Let `sigma` delete the first endpoint symbol and let
`G_n = P^n I`. For every four-state endpoint, every `n >= 0`, and every exposed
coordinate,

```text
G_(n+1)(sigma e) = sigma^2 G_n(e).                 (1)
```

Indeed, `P I(sigma e) = sigma^2 I(e)`, and applying `P^n` commutes with the
two-coordinate shift. This is an identity of the actual local recurrence,
not an assertion about fitted maxima.

Fix a binary source `W` of length `n >= 1` and a target `c` in `{2,3}`. In this
report, `Q_c(W)` denotes its infinite four-state forced continuation, so
`G_n(W Q_c(W)) = c^omega`; right-permutivity gives its uniqueness. Its initial
binary segment has length `b_c(W)`, possibly infinite. If `b_c(W) >= 2`, put

```text
S_c(W) = W[1:] Q_c(W)[:2].                       (2)
```

This is a binary source of length `n+1`. Its endpoint followed by the suffix
`Q_c(W)[2:]` is exactly `sigma(W Q_c(W))`. Equation (1) makes its entire cut
constant `c`; uniqueness of the forced continuation therefore gives

```text
Q_c(S_c(W)) = Q_c(W)[2:],
b_c(S_c(W)) = b_c(W) - 2.                        (3)
```

For a finite exit, the first nonbinary symbol is the same symbol in both
words, moved two positions earlier in the continuation. Thus (3) is an exact
exit identity, not merely a successful-prefix inequality. For an infinite
binary continuation both sides remain infinite. No hard-core or terminal-pull
hypothesis occurs in this argument.

## 2. Maximal-drop inheritance is a theorem

**Maximal-drop theorem.** Whenever the two maxima are finite and

```text
M_c(n+1) + 2 = M_c(n),
```

every source attaining `M_c(n)` supplies, by (2), a source attaining
`M_c(n+1)`, whose maximal binary continuation is the old one with its first two
symbols deleted.

Proof: if `b_c(W)=M_c(n)`, equation (3) gives
`b_c(S_c(W))=M_c(n)-2=M_c(n+1)`. In particular, some maximal continuation at
the new depth is inherited. This proves the existence form recorded as a
conjecture in `RESULTS-BINARY-WEDGE-HORIZON.md` section 4b and in the held-out
`n=30` report; the nine retained qualifying steps are instances of this
identity and require no further trial.

The quantifier is **every parent maximizer supplies a child maximizer**, not
every child maximizer has a parent. The additional, noninherited child maxima
already recorded at `18->19, c=3`, `22->23, c=3`, and `29->30, c=2` do not
contradict the theorem. It also does not assert inheritance when the maximum
fails to drop by two.

## 3. Why this does not prove BWH+ or reverse into an induction

**Only a lower bound follows.** Taking maxima in (3) gives

```text
M_c(n+1) >= M_c(n) - 2                            (4)
```

whenever `M_c(n) >= 2`, with the extended-value interpretation if necessary.
Equation (4) controls a decrease; it supplies no upper bound on a new maximum.
No finiteness or asymptotic growth bound for all depths is asserted here.

**The inverse shift has a genuine seam obligation.** For a proposed new
source `W'` of length `n+1`, either binary prepend `a` defines the candidate
parent `a W'[:-2]` of length `n`. To make `W'[-2:]` its first two constant-cut
continuation symbols, both initial cells of `G_n(a W')` must be `c`. Equation
(1) fixes the cut only after those two cells. It does not make the seam pass.

The retained sharp-bound counterexample is an exact obstruction to any
unconditional reverse construction:

```text
W' = 111122211212112, n+1 = 15, c = 3,
b_3(W') = 16, whereas M_3(14) = 11.
```

If either prepend passed its two seam cells, the resulting depth-14 parent
would have horizon `16+2=18`, contradicting the retained exhaustive maximum
11. No new computation is needed. The guarded orphan results in
`RESULTS-SEAM-HISTORY-GUARDS.md` already identify the same reverse-direction
obstruction in the narrower language.

This result uses no estimate that would falsely prove BWH+ at `n=5` or `n=6`:
the known exceptions remain compatible with (3). It also supplies no reason
why the final defect bit of the `n=15` saturator must flip. The distinction
between `Delta=0^(n+1)` and `Delta=0^n 1` therefore remains unresolved for
arbitrary sources. The certified range `7<=n<=30` and all fitted slopes are
unchanged. Finite slopes establish no asymptotic slack.

## 4. Kernel certificate and the separate BWH+ to RW bridge

Artifact:
[`Rule30WedgeBridge.lean`](../formalize-the-reduction-chain/Rule30WedgeBridge.lean).
Output: [`replay-wedge.txt`](../formalize-the-reduction-chain/replay-wedge.txt).
Lean 4.33.1, `import Std.Tactic`, no Mathlib dependency.

The formal definitions use exactly the four-state table, the second-order
inverse-cone recurrence, and the adjacent-cell Peel operator. `wedge_prefix`
proves that output coordinate `t` at depth `n` depends only on the endpoint
prefix through `t+n`, so streams represent finite witnesses without an
implicit tail assumption.

| Theorem | Meaning |
|---|---|
| `rotated_peel`, `wedge_shift` | The existing commuting identity and (1), for every four-state endpoint and every depth |
| `binary_run_shift` | A binary constant-cut witness of length `k+2` at depth `n` gives one of length `k` at depth `n+1` |
| `exact_exit_shift` | The first nonbinary forced symbol is transported too |
| `horizon_drop_floor` | Inequality (4), using finite maxima defined by attaining witnesses and universal bounds |
| `maximal_drop_inheritance` | The maximal-drop theorem, including the literal continuation suffix equality |
| `rw_truncates_to_bwh`, `bwh_implies_rw` | BWH+ together with the separately stated six small RW cases implies RW |

`SmallRW` is an explicit hypothesis matching the retained finite certificate;
that census is not re-run or imported as a new axiom. The implication is
kernel-checked, while BWH+ itself is an unproved hypothesis. No theorem here
concludes BWH+ or RW without those hypotheses.

The retained `n=5,c=3` endpoint `1212112112121` is evaluated by Lean's kernel:
it is binary, its depth-five cut is eight threes, and its penultimate pair is
`12`, but its source junction is `11`. `hard_core_guard_control` proves this
witness enters the small relaxed RW predicate when the junction condition is
dropped. `small_bwh_control` proves the corresponding depth-five BWH+ claim
false. These check the new formal encoding against a known exception, without
repeating an exhaustive experiment. All printed proof dependencies are
`propext` and `Quot.sound` only; there is no `sorryAx`, `native_decide`, or
new axiom.

Reproduction of the new proof certificate only:

```sh
lean experiments/rule30/formalize-the-reduction-chain/Rule30WedgeBridge.lean
```
