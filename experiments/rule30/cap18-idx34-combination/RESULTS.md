# The periodic-tape obstruction does not shrink seam 34

Date: 2026-09-29. Target node: `cap18_idx34`, the family
`30322(2)^a100(0)^b32`. Question and criteria: [SCOPE.md](SCOPE.md).
Inputs:
[periodic-tape orbit obstruction](../cap18-idx34-periodic-tapes/RESULTS.md)
and [ordered-defect dictionary](../cap18-prefix-relations/RESULTS-ORDERED-DEFECT.md).

Outcome: **the combination closes nothing, and it makes no seam-34 obligation
smaller.** Four statements are proved here. (i) The capacity-18 rung needs
one repeat bound `D <= B` for all members. That requirement is weaker than
the node's common-depth statement and stronger than mortality of each
member. (ii) Uniform (common-depth) mortality of the family is equivalent to
the absence of a guard-passing column at any 2-adic parameter pair. This
upgrades the parent's 2-adic remark to a theorem. (iii) The residual set
`S = {t : sig(t) in V_inf}` is empty if and only if every legal auxiliary
frontier is mortal, which is the whole `mortality` node. So excluding
aperiodic tapes from `S` is the open problem itself, not a reduction of it.
(iv) No catalogued result excludes aperiodic tapes in `V_inf`.

| Step | Statement | Status |
|---|---|---|
| 1 | Mortality notions and what each consumer needs | proved (logic over retained, kernel-checked statements) |
| 2a | One member has at most one surviving tape | proved |
| 2b | Uniform mortality iff no guard-passing 2-adic column | proved; unitriangularity and 2-power orders also checked at small depth |
| 2c | Uniform `D` bound versus 2-adic limits | two one-way implications proved; the converse is open |
| 3 | `S` empty iff `mortality`; the per-member residual is a restatement | proved |
| 4 | Catalogued results excluding aperiodic `V_inf` tapes | none apply (search result) |
| 5 | Distance to P1 | bookkeeping from the synthesis edges |

Notation follows the parent documents. A column `x` is a sequence of pairs
`x_j = 2u_j + v_j`. For a tape `t` in `{0,1}^N`, `sig(t)` is the unique column
that passes every chronological guard with future scalars `t`. `H = A^-1`,
`V_N = {x : H^N x eventually zero}`, and `V_inf` is the union of the `V_N`.
Member `(a,b)` has the column `x_(a,b) = D^2 A^b S D^a P(0)`, with `S = A^2 B`
and `P = D^3 B D`. Products are rightmost first. `N(w)`, `D(w)` and `r(w)` are
the lifetime, the number of repeats and the length of a frontier `w`, as in
`Rule30SurvivalBridge.lean`.

## 1. Which mortality closure of seam 34 must deliver

**Mortality-notion hierarchy.** For seam 34, consider three statements.
Uniform mortality: there is an `n` such that every member dies within `n`
guards. Uniform repeat bound: there is a `B` such that every successful
prefix of every member's tape has at most `B` repeats. Individual mortality:
every member dies. Uniform mortality implies the uniform repeat bound, which
implies individual mortality. The capacity-18 rung, as consumed by the
kernel-checked `capacity -> mortality` edge, needs the uniform repeat bound.
It does not need uniform mortality, and individual mortality is not enough
for it.

**Proof.** A tape that survives `n` guards has at most `n-1` repeats, which
gives the first implication. For the second, each member has a fixed length
`r = a+b+10`. The kernel-checked survival inequality
`r + N + 1 <= 2^(D+1)(r+2)` bounds its lifetime by `2^(B+1)(r+2) - r - 1`.

The rung's consumer is `mortality_of_capacity_budget` in
[Rule30SurvivalBridge.lean](../formalize-the-reduction-chain/Rule30SurvivalBridge.lean).
Its hypothesis `hQ` reads: for every `K` there is one `B` such that
`repeats tape <= B` for every legal `w` with `Q w <= K` and every successful
run. At `K = 18` this is a single repeat bound over all capacity-18
originals. The capacity-18 language is a finite union of patterns, 15 of
which have uniform certificates. The requirement therefore amounts to one
bound `B_34` over all pairs `a,b >= 0`, and likewise for seams 8, 15 and 23.

Individual mortality at a fixed length `r` gives only `BudgetAt r`, through
`budgetAt_iff_mortalAt`. Seam-34 members have unbounded `r`, so individual
mortality of the family supplies no single `B` at capacity 18. Individual
mortality of every capacity-18 original is still a genuine slice of the
`mortality` node, which is `forall w, Legal w -> exists N, run w N = none`,
but it does not feed the capacity edge. As section 2 shows, it also has no
known finite-certificate shape.

The node's own success criterion, a common finite depth, is therefore
stronger than what the rung consumes. The route already records this for
index 15, and the same holds for index 34.

`mortality -> pt2` is kernel-checked (`periodTwoExcluded_of_mortality'`,
[RESULTS-formalize-the-reduction-chain.md section 9](../formalize-the-reduction-chain/RESULTS-formalize-the-reduction-chain.md#9-the-alternating-trace-reconstruction-and-the-mortality---pt2-bridge)).
It consumes the whole `mortality` node, meaning every legal frontier of
every capacity. Closing seam 34 in any of the three senses discharges no
part of that hypothesis beyond the seam's own members.

## 2. Compactness, with the actual transition structure

**Single-member determinism.** For one member there is at most one tape.
It survives `n` guards if and only if its first `n` column pairs equal
`sig(t[:n])` for the unique such `t`. Unbounded survival is therefore the
same as passing every guard. No compactness argument is involved.

**Proof.** `Z` is a function, so `run w n` is determined. Equivalently, in
column form, the guard at update `j` reads only `x_0..x_j` and accepts exactly
one pair for each scalar (the retained signature theorem,
`cumulative_history_transfer.signature`, which asserts one candidate). So a
given pair `x_j` passes for at most one scalar. The set of columns that pass
every guard is `sig({0,1}^N)`, the intersection of the clopen sets
"passes `n` guards". It is closed, as the continuous image of a compact set.

The branching the route calls a survivor tree is branching in the
parameters, not in the tape. That is where compactness has content.

**Two-adic compactness theorem.** The map `(a,b) -> x_(a,b)`, for `a,b >= 0`,
extends continuously to `Z_2 x Z_2`, with the product topology on columns.
The family-34 seam is uniformly mortal if and only if no 2-adic pair
`(alpha,beta)` has a column `x_(alpha,beta)` that passes every chronological
guard.

**Proof.** Order the column bits `v_0,u_0,v_1,u_1,...`. The letter `F_(a,c)`
emits `V_i = v_i XOR c_i` and `U_i = u_i XOR (V_i OR a_i)`, where the state
`(a_i,c_i)` depends only on pairs before `i`. So each output bit equals its
input bit XOR a function of strictly earlier input bits: the map is
unitriangular. Inverses of unitriangular maps are unitriangular.

A unitriangular permutation `f` of `{0,1}^m` has 2-power order, by induction
on `m`. Write `f(x,y) = (g(x), y XOR h(x))` with `g` unitriangular on the
first `m-1` bits. If `g^e = id`, then `f^e(x,y) = (x, y XOR k(x))` and
`f^(2e) = id`.

Hence the restriction `A_m`, `D_m` of `A`, `D` to the first `m` pairs has
2-power order. The depth-`m` prefix of `x_(a,b) = D^2 A^b S D^a P(0)` depends
only on `a mod ord(D_m)` and `b mod ord(A_m)`, because every letter is causal.
So the prefix map is locally constant in the 2-adic topology, and extends
uniquely to `Z_2^2`.

Passing `n` guards depends only on the first `n` pairs. The set `U_n` of
2-adic pairs passing `n` guards is therefore clopen. If `U_n` is nonempty it
is open, so it contains nonnegative integers, which are dense. So
`U_n = {}` is equivalent to "every member dies within `n` guards".

The `U_n` are compact and decreasing. They are all nonempty if and only if
their intersection, the set of 2-adic pairs whose column passes every guard,
is nonempty. That is the claim. On the guarded-lift side, the same statement
is König's lemma on the tree of surviving residue classes. Each class mod
`2^k` has four children mod `2^(k+1)`, so branching is finite, and the
balanced guard lemma (`r30-gtb-balanced-guard-recurrence`) bounds the number
of surviving column lifts.

**Novelty and scope of 2b.** Retained: the direction "a guard-passing 2-adic
column gives non-uniform mortality" (parent section 6), the route's statement
that the family is uniformly mortal exactly when some `mu_n = 0`, and the
covering-box periodicity used by the index-15 census. New: the unitriangular
proof that every letter has 2-power order at each depth, and the compactness
converse. The proof uses only causality and unitriangularity of the letters,
so it holds verbatim for seams 8, 15 and 23. Each of those is a word
`u v^a w x^b y` in the letters, and products of unitriangular maps are
unitriangular.

**Two-adic limits and the repeat bound.** Two implications hold. (i) If
some 2-adic pair has a guard-passing column whose tape has infinitely many
repeats, then the family has no uniform repeat bound. (ii) If the family has
a uniform repeat bound `B`, then every guard-passing 2-adic column has a tape
with at most `B` repeats. Such a tape is eventually strictly alternating.
The converse of (i) is **open**. The members that realise the repeat counts
could push their repeats past every common prefix, so their 2-adic limit
might have finitely many repeats.

**Proof.** In (i), each prefix `t[:n]` is the tape prefix of every member in
the clopen neighbourhood of `(alpha,beta)` that fixes the first `n` pairs.
That neighbourhood contains nonnegative integers. For (ii), apply the same
fact to every prefix.

Semi-decidability follows directly. Uniform mortality is semi-decidable:
enumerate `n` and check `U_n = {}` over one residue box of side
`(ord(D_n), ord(A_n))`, which is the covering-box principle of the retained
grid census. Death of a single member is semi-decidable by running it.
Neither individual mortality of the whole family nor the uniform repeat
bound is known to be. A guard-passing column in `V_inf` would have an
aperiodic tape (section 3), so a lasso cannot witness it.

**Scope of the 2-adic statement.** The parent's remark that "each
finite-depth prefix of a 2-adic endpoint is an integer endpoint's prefix" is
now proved, in the form above. The periodic-tape obstruction has no force at
a noninteger 2-adic pair, because such a column need not lie in any `V_N`. A
2-adic column with an eventually periodic tape is not excluded by any result
in the catalog.

### Implementation checks

[build_combination.py](build_combination.py) writes
[combination_checks.json](combination_checks.json). The checks cover the
following:

- unitriangularity of all four letters and their inverses at depths 1 to 5,
  exhaustively;
- the orders of `A`, `B`, `D` at depths 1 to 8, all powers of two (`D`: 2,
  8, 16, 32, 64, 128, 256, 512);
- periodicity of the seam-34 prefix in `(a mod ord(D_m), b mod ord(A_m))` for
  depths `m <= 6`, over two full periods in each parameter;
- for all 2,730 legal frontiers with `r <= 6`, that the column
  `F_(s_(r-1))...F_(s_0)(0)` equals `sig` of the frontier's Z tape through its
  lifetime and fails the next guard.

These checks test the implementation. The proofs above do not depend on
them.

## 3. The residual set is the whole mortality problem

Let `S = {t : sig(t) in V_inf}`. The periodic-tape theorem says `S` contains
no eventually periodic tape. The parent's section 6 says every finite signed
word `W` has `W(0)` in some `V_N`. So if a member, with parameters of either
sign, passes every guard, its tape lies in `S` and is aperiodic.

**Residual-set equivalence theorem.** `S` is empty if and only if every legal
auxiliary Z-frontier eventually fails a chronological guard. That is the
`mortality` node, `Mortality` in `Rule30SurvivalBridge.lean`. Moreover `t` is
in `S` if and only if `sig(wt)` is eventually zero for some, equivalently
every, finite word `w` of length `N`, where `N` is any level with `sig(t)` in
`V_N`.

**Proof of the second sentence.** Apply the shift-invariance lemma
(periodic-tapes section 2) `N` times: `sig(wt)` lies in `V_0` iff `sig(t)`
lies in `V_N`, whatever the letters of `w`.

**(S empty implies Mortality.)** Let `w` be a legal frontier that passes every
guard with tape `t`. Its bulk column is the positive letter word
`F_(s_(r-1))...F_(s_0)` applied to the zero column, where `s_i` has letter
`(high s_i, high s_(i-1) OR low s_i)`. This is the retained eight-state
spatial-letter machine
([ordered-defect section 1](../cap18-prefix-relations/RESULTS-ORDERED-DEFECT.md#1-column-actions-and-the-exact-elementary-correction)),
of which the parent's (4) is the family-34 instance, and it is checked above
for `r <= 6`. By the written
[signature theorem](../../../docs/rule30/RESULTS-other/RESULTS-cumulative-history-transfer.md#3-a-tape-specifies-exactly-two-accepting-column-states)
(every `r`, every guard), a column that passes every guard with tape `t`
equals `sig(t)`. The parent's
section 6 puts it in `V_r`, so `t` is in `S`.

**(Mortality implies S empty.)** Suppose `t` is in `S`. By the second
sentence there is a tape `t' = wt` with `sig(t')` eventually zero, say zero
from pair `L` on. `sig(t')` passes every guard. From update `L+1` on, the
incoming pair is `0` and the carried high bit is `0`.

With incoming pair `0` and carried high bit `0`, the guarded update of the
birth suffix is exactly Lean's `Z` on that suffix. Both scan from memory
`(0,0,0)` by `v' = v XOR (alpha OR b)`, `u' = u XOR (v' OR a)`, pass exactly
when `u = v`, and append `3 - s = (1, NOT s)`. So from update `L+1` the process
is the Z run of a finite frontier `beta`, whose last symbol is a birth symbol
in `{2,3}`.

Leading zero symbols are transparent. Scanning `0` from `(0,0,0)` leaves the
memory at `(0,0,0)` and emits `0`, so `Z(0^k w)` has the lifetime of `Z(w)`.
A head `1` becomes `3` after one successful update: scanning `(0,1)` from
`(0,0,0)` emits `(1,1)`. So after stripping zeros and at most one update,
the run is the Z run of a legal frontier. Mortality makes it fail, which
contradicts `sig(t')` passing every guard.

The identity between the zero-input update and `Z` is checked symbol by
symbol, until death, for all 3,559 guarded histories of length `L <= 12`
whose first zero step passes. At every one of them the suffix head was
already legal. The stripping and head-`1` facts are checked for all words of
length `<= 7`.

**Consequences for seam 34.** The per-member residual is a restatement.
Member `(a,b)` passes every guard if and only if `sig(w t)` does, for its tape
`t` and any `w` of length `a+b+10`, and that column is eventually zero. That
is the Z run of one birth-suffix frontier, which is determined by the unknown
tape `t` and the support `L`, not explicit. So "no seam-34 tape lies
in `S`" is "a specific other family of frontiers is mortal": the same kind
of statement, with no parameter removed.

Globally, "`S` is empty" is exactly `mortality`. That node is strictly larger
than seam 34, and it is the hypothesis of the kernel-checked `mortality ->
pt2` edge. Excluding aperiodic tapes in `V_inf` is therefore not a smaller
problem than seam 34. It is the full auxiliary-mortality problem.

The periodic-tape obstruction is thus the eventually periodic part of
`mortality`. For physical frontiers (`a,b >= 0`) the panel bound
`L <= r+3p-1` in [panel/transcript4.md](../panel/transcript4.md) already
covered that part, though it is unaudited and not a catalog record. The
periodic-tape theorem now gives it an independent written proof, since it
applies to every `W(0)`, positive words included. What the theorem adds
beyond the panel is only the negative-integer parameters, and they enter
none of the three notions of section 1.

## 4. Catalogued results tested against aperiodic `V_inf` tapes

The catalog, 2,210 records across all problems, was searched for:

- aperiodic, 2-adic, signed word, signed column, compactness, zero-input,
  birth suffix, tail capture, individual mortality;
- the records named in the question.

No result excludes an aperiodic tape in `V_inf`.

| Result | Applies? | Reason |
|---|---|---|
| `r30-cap18-idx34-ordered-defect-dictionary` | No | It supplies the column `W(0)` and `V_N` membership, the input to section 3. It constrains the column, not the tape. Its constant-tape exclusion is the period-one case. |
| `r30-cap18-idx34-correction-depth` | No | This is support growth of `E_j` on all columns. The record itself notes that `E_6` has support 8 globally but only 3 on the actual ray. No tape constraint follows. |
| `r30-cap18-safe-set-guard-independent-survival-count` | No | `SAFE_n > 0` is a sufficient condition for survival at finite depth. It points the other way, and the record says it decides neither uniform nor individual mortality. |
| `r30-cap17-mortality` and `panel/cert33.py` covering lanes | No | This is a uniform-`N` closure of a finite capacity class (`N <= 24`). Seam 34 has a member with `N = 30` (`r30-cap18-open-seam-lifetime-witnesses`) and certificate depth at least 29. The method is a finite closure and carries no statement about tapes. |
| `panel/transcript4.md`, `L <= r+3p-1` | Periodic only | This covers physical frontiers with eventually periodic tails. The record says in so many words that aperiodic tails are not addressed. |
| Uniform capture ([RESULTS-PERIODIC-DRIVE-INVASION.md section 2](../one-way-rise-wave/RESULTS-PERIODIC-DRIVE-INVASION.md#2-uniform-capture-by-a-constant-one-wall)) | No | It concerns the right half-line of the space-time diagram under a constant-one centre drive: a different object, and period one. |
| Noninteger 2-adic remark (ordered-defect section 6, periodic-tapes section 5) | Opposite direction | It is proved in section 2 here. It turns a guard-passing 2-adic column into non-uniform mortality. It excludes nothing. |
| `r30-lean-survival-inequality-budget-capacity-mortality` (`runBound`) | Alternating case of physical frontiers only | An alternating run from a legal frontier of length `r` has length at most `r+3`. That rules out alternating tails of finite frontiers, not of 2-adic columns, and says nothing about aperiodic tapes. |
| `r30-rbc-c-exhaustive-r1-20` | Finite | It gives mortality for `r <= 20`. Through section 3 this covers birth-suffix frontiers of length `<= 20`, but no unbounded class. |
| `c2f3ed9d8339884f` (bounded prefix under periodic source tail) | No | Its scope excludes aperiodic source tails. |
| `r30-cap18-open-seams-8-and-34-guarded-lift` | Finite-depth shadow | Its guarded lift to depth 17 approximates the sets `U_n` of section 2. It excludes nothing at unbounded depth. |

## 5. Distance to P1

Full closure of seam 34, even in the strongest form (a common depth), closes
one of the four open capacity-18 seams. The others are indices 8, 15 and 23.
The rung needs all four in the uniform-repeat-bound form of section 1.

After that the chain still needs the following.

- The `capacity` node, a bound at every `K`. Only `K <= 17` is proved
  (`cap17 -> capacity` is a partial case). No uniform argument over `K`
  exists.
- The kernel-checked `capacity -> mortality` and `mortality -> pt2` edges.
  These are done.
- `pt2 -> p1`, a partial case: period two is one rung, and every other
  nonconstant period and every onset must also be excluded (synthesis edges
  `pt2 -> p1` and `pt2 -> finite_all_periods`).

So seam 34 sits four levels below P1: seam, capacity-18 rung, every
capacity, and then period two only.

## Net effect

- **No obligation becomes smaller.** The seam-34 node still requires
  "no 2-adic pair `(alpha,beta)` has a guard-passing column" for its
  common-depth form, and section 2 proves the two equivalent. The periodic-tape
  theorem does not touch noninteger 2-adic pairs.
- The capacity rung needs "one repeat bound over all `a,b >= 0`", and that
  obligation is also unchanged.
- For individual mortality, the only new exclusion is eventually periodic
  tapes. For `a,b >= 0` the panel argument already covered these, and they
  now also have an independent written proof.
- The residual "no aperiodic seam-34 tape in `S`" is an exact restatement of
  individual mortality. Its global form "`S` is empty" is equivalent to the
  whole `mortality` node (section 3). The combination is therefore circular,
  not a reduction.
- **What is new and proved:** the mortality-notion hierarchy together with
  the precise rung requirement (section 1); the two-adic compactness theorem
  and the two one-way repeat-bound implications (section 2); and the
  residual-set equivalence theorem (section 3).
- **What remains open:** the uniform repeat bound for seam 34; whether a
  guard-passing 2-adic column exists; and whether the converse of 2c(i)
  holds.

Conjectured: none. Refuted: none. The negative content is carried by the
residual-set equivalence theorem.

Proposed wording change for the node's next action: "noninteger 2-adic
parameter limits" is not a separate open alternative. By the two-adic
compactness theorem, a guard-passing 2-adic column is exactly the negation
of uniform mortality.

```sh
uv run --no-project python experiments/rule30/cap18-idx34-combination/build_combination.py
uv run --no-project python experiments/rule30/cap18-idx34-combination/verify_combination.py
```

Verification: [verification.json](verification.json). The verifier
recomputes the letters through the retained spatial cascade
(`column_seam_intertwining`), the signatures through
`cumulative_history_transfer.signature`, and `Z` from the Lean definition. It
does not import the builder. It re-derives the orders at depths 1 to 7, the
column dictionary for `r <= 6`, the zero-continuation identity for `L <= 10`
and the seam-34 periodicity at depth 5. Four corrupted inputs, five
checks in all, must fail and do:

- a pair 3-cycle, which must be rejected as not unitriangular and as having
  order 3;
- birth symbol `3t` in place of `3-t`;
- letters applied in reversed spatial order;
- a tampered saved order.
