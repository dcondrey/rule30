# Scope: exhaustive search for proper bounded-run invariant SFTs

Date: 2026-09-29.

## Question

`r30-invariant-sft-finite-seed-rigidity`
([report](../invariant-sft-zero-rigidity/RESULTS.md), Section 8) leaves open
whether a proper irreducible positive-entropy binary shift of finite type `X`
with `F^p(X) subseteq X` exists. Any such `X` omits both constant rows, so it
forbids some `0^a` and some `1^b`. This experiment decides, for every memory
`m` up to a measured feasibility wall and for `p in {1,2,3,4}`, whether such an
`X` with memory at most `m` (equivalently, presented by its set `E` of allowed
words of length `m+1`) exists.

## Exact reduction

An `(m+1)`-block SFT is determined by its essential word set `E`: the words of
length `m+1` that occur in some row. `E` is essential iff every word in it has
a left and a right extension inside `E`; then every path in the de Bruijn
subgraph extends bi-infinitely, so `L_n(X)` is exactly the set of length-`n`
words all of whose `(m+1)`-windows lie in `E`. Hence

`F^p(X) subseteq X  <=>  F^p(u) in E for every u of length m+1+2p with all windows in E`,

a finite propositional condition on the `2^(m+1)` membership bits. Irreducible
means the edge set `E` is strongly connected; positive entropy (for an
irreducible `E`) means some vertex has both out-edges in `E`. Excluding the
constant rows means `0^(m+1)` and `1^(m+1)` are not in `E`.

Rule 30 commutes with no reflection or complementation (its conjugates are
rules 86, 135, 149), so the only symmetry is the spatial shift, which the
block presentation already quotients out. No further symmetry reduction is
sound.

Reducible supports reduce to this class only partially: `F^p` maps each
irreducible component into one component, entropy is preserved by the
surjective (finite-to-one) map `F`, so positive-entropy components map to
positive-entropy components and some positive-entropy component `X_j` lies on
a cycle of length `k` of this component map and is `F^(pk)`-invariant. The
census covers a reducible support only when `pk` is at most the largest
iterate solved. `F^p`-invariance implies `F^(pk)`-invariance, so UNSAT at
`p=4` implies UNSAT at `p=1,2`; those runs are cross-checks.

## Method

1. SAT (pysat) over the membership bits with the invariance clauses,
   essentiality clauses, constant-row exclusion and a branching-vertex
   clause; strong connectivity is imposed lazily by cut clauses derived from
   each non-strongly-connected model (CEGAR). Each model is re-checked
   exactly outside the solver. UNSAT is the certificate of nonexistence at
   that `(m,p)`.
2. Brute-force cross-check at small `m` (all `2^(2^(m+1))` word subsets for
   `m<=3`) with an independent implementation: essential core by pruning,
   SCCs by Tarjan, invariance by explicit path enumeration.

## Controls (must behave as stated or the census is void)

* Rule 51 (complement) preserves the shift forbidding `000,111`: the pipeline
  must return SAT at `m=2`.
* Rule 170 (a pure shift) must return SAT.
* Rule 30 with the constant-exclusion clauses dropped: the only irreducible
  positive-entropy solution must be the full shift (the proved theorem).
* Independent verifier: separately written encoder using the rule-number
  table, a different SAT backend, brute-force agreement for `m<=3`, and a
  corrupted-input control (a deleted invariance clause, or the Rule 51
  instance labelled as Rule 30) that must fail.

## Pre-registered outcomes

* Kill (the bounded-run class is empty in the searched range): every
  `(m,p)` searched is UNSAT and the brute-force count agrees at small `m`.
  This is a finite-memory census only; it does not prove nonexistence for
  larger `m` and says nothing about sofic or non-finite-type supports.
* Success (a counterexample): any model found is re-verified exactly; its
  entropy (log2 of the Perron root) is reported. Singleton compatibility is
  tested on cone-interior windows only: for every `t` in `[1000,2000]`, every
  length-`(m+1)` window of `F^t(...0 1 0...)` whose positions lie in
  `[-t/2, t/2]` (distance at least `t/2` from both cone edges, clearing the
  periodic right-edge diagonals). A test on whole rows would be vacuous:
  every row contains `0^(m+1)`, and a proper `X` can contain no nonzero
  finite row at all by the finite-seed corollary.
* Wall: stop at the first `m` whose solve exceeds the time budget (per-call
  timeout recorded); the answer beyond is unknown.

Nothing here bears on P3. Neither outcome proves P1 or P2.
