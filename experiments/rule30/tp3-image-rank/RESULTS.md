# One-step ancestry admits no bounded-below running-action additive rank

Date: 2026-09-27. **Exact all-word infeasibility certificates.** Restricting
the retained running-action additive rank to the exact one-step image
`X1=D(L_P)` does not produce a mortality rank, even with arbitrary signed
rational coefficients and a lower bound required only on live words.
The earlier timeout for this signed formulation is superseded by an exact
certificate for the unchanged model. Wordwise mortality of the `011` dual
and P1 remain open.

## Statement and domain

Use the inverse-carry generators, left-to-right word action, zero-output
guards and branch prefixes `P_0=200`, `P_1=202` from
[`period3_011_zero_tail_dual.py`](../period3_011_zero_tail_dual.py).
Let `L_P` consist of raw generator words avoiding `01`, `11`, and `220`
and beginning with `200` or `202`. Define

```text
X1 = {D(v) : v in L_P and D(v) is defined}.
```

The unconditional image theorem in
[`tp3-ordered-language/RESULTS.md`](../tp3-ordered-language/RESULTS.md)
gives `D(L_P) subset L_P`. Hence `X1` is forward invariant wherever
`D` is defined. An input in `X1` has an actual finite predecessor in `L_P`;
membership is not a bounded prefix approximation to that property.

For branch `d`, let `s_i` be the four-state residual-language automaton
state immediately before input letter `u_i`, and let `q_i` be the running
three-bit action at that point, starting at `B_0=0` or `B_1=7`.
Consider precisely the retained rank formula

```text
R_d(u) = k_d + sum_i weight[d,s_i,q_i,u_i] + terminal[d,s_final],
```

with arbitrary rational constants, weights and terminal coefficients.
The extra image-DFA state constrains which words are admitted; it is not
an additional argument of the rank coefficients.

**Theorem.** There is no rank of this form satisfying both

```text
R_d(u) >= 0,             R_e(D(u)) <= R_d(u)-1
```

for every raw word `u in X1` whose next two zero-output transitions exist,
where `d` and `e` are their actual respective branches.

Equivalently, no such decreasing rank is uniformly bounded below on this
live domain: adding the same integer to both branch constants converts any
finite lower bound to zero without changing a rank difference.
The unit decrement also loses no rational strict-descent formula. A common
denominator `D` for the finite coefficient list makes every rank difference
a multiple of `1/D`; scaling by `D` converts every strict decrease to a
decrease of at least one.

The theorem keeps both zero-output guards, both mandatory-prefix cases,
the complete order of the word, and the exact predecessor language.
It does not exclude nonadditive ranks, coefficients depending on richer
ancestry, or a different formula on normalized words.

## Exact one-step image automaton

The image construction starts from a DFA for `L_P`. It first emits the
branch prefix `P_d`. Its subsequent NFA state consists of a source-DFA
state and a three-bit action state initially equal to `B_d`. For each
possible source letter, it advances both states and emits that letter's
section. An NFA ending accepts exactly when the source word is accepted
and the action state is zero. Thus its finite output language is exactly
`D(L_P)` by the definition of `D`.

Subset construction, with the residual output-language filter retained,
produces 45 reachable DFA states. The filter changes nothing by the
unconditional image theorem. Partition refinement gives the saved
27-state DFA. This minimization is checked at every length: the complete
reachable-pair comparison has 45 states and 135 labelled edges, with
matching acceptance on every pair.

The independent checker also constructs an image NFA using a separate
source recognizer that records prefix progress and the last two source
letters. Its complete language-equivalence product with the saved DFA
has 49 states and 147 labelled edges, again with matching acceptance
throughout. This establishes the image domain independently of short-word
tests and independently of the minimization implementation.

## All-word reduction to rational inequalities

For each prior prefix and the next two branches there is a finite product
graph. It retains the two running action states, input and output
residual-language states, and the input's image-DFA state. The initial
three input letters and the inserted output prefix contribute their exact
rank costs. A terminal requires both action states to be zero and the
input image-DFA state to accept. Removing vertices without an accepting
continuation leaves 1,218 useful states in each of the eight cases.

Each remaining path is exactly an admissible word with those prefixes
and branches. Conversely every such word gives a path. Its weight is
the rank difference, including the initial and terminal costs.

Introduce a free potential at each useful graph vertex. Initial
inequalities put the prefix cost below the start potential; edge
inequalities put each target potential above the source potential plus
the edge cost; terminal inequalities put the final potential plus terminal
cost at most `-1`. Summing along a path proves the desired rank decrease.

These inequalities are also necessary. If a rank decreases on every
accepted word, no useful cycle can have positive weight: repeating it
arbitrarily often would violate that decrease. Maximum path costs from
the start are therefore finite and supply the required rational graph
potentials. The finite system is consequently equivalent to the stated
all-word rank requirement, rather than only a sufficient template for it.

With coefficientwise nonnegativity, the system has 9,862 variables and
19,622 inequalities `A x <= b`. Its model digest is
`38e973031ffe55775d0dc16353def2685cd207a91ebf3cfb7cfbaf384df9dd3d`.

## The coefficientwise-nonnegative certificate

The narrower [certificate](certificate.json) has 429 positive rational
multipliers and satisfies

```text
y >= 0,                 A^T y = 0,                 b^T y = -1.
```

A feasible rank would therefore imply `0 <= -1`. The conclusion depends
on exact rational arithmetic, not the optimizer's infeasibility status.

The model reproducer rebuilds every matrix row and checks the certificate
without calling an optimizer. The [independent checker](verify.py) imports
neither the producer nor an optimizer. It reconstructs the three-bit
action table, verifies the exact image language as above, rebuilds the
eight useful product graphs, reconstructs every cited inequality from
its mathematical label, and sums the witness with `Fraction` arithmetic.
It rejects both a changed multiplier and a changed image-acceptance bit.
The [receipt](verification.json) records these checks and artifact hashes.

The previous unrestricted model digest was reproduced before constructing
the new restriction. Its old Farkas witness was not reused. The 429-row
certificate retains coefficientwise nonnegativity and uses only the
one-step image; the signed-coefficient enlargement is proved separately
below on that same image.

## Consequence and reproduction

The signed-coefficient theorem below strengthens this obstruction and
closes the specific positive attempt to repair the retained rank by
requiring one genuine predecessor. A successful mortality argument must
use information or a rank formula beyond this particular combination.
The exact one-step domain restriction remains available for other proof
mechanisms. No finite-word mortality or periodic-trace exclusion follows
from either negative certificate.

Both commands below check saved certificates and do not rerun optimization:

```sh
uv run --no-project python experiments/rule30/tp3-image-rank/build_rank.py \
  --verify experiments/rule30/tp3-image-rank/certificate.json
uv run --no-project python experiments/rule30/tp3-image-rank/verify.py
```

## Signed coefficients with nonnegative rank values: proved infeasible

Coefficientwise nonnegativity is stronger than the nonnegativity of rank
values needed for a mortality argument. A second formulation keeps the
same raw-word domain `X1`, the same rank formula and both guards, but allows
every coefficient to be an arbitrary rational number. It requires
`R_d(u)>=0` only for `u in X1` whose next two transitions exist. An immortal
orbit would satisfy this condition at every step, so a strictly decreasing
rank under these conditions would suffice for mortality.

This lower bound has its own exact finite graph encoding. On each of the
same eight useful graphs, assign edge cost equal to the negative input-rank
weight, initial cost equal to the negative input constant and prefix sum,
and terminal cost equal to the negative input terminal term. A separate
family of free graph potentials bounds every complete path cost by zero.
The same maximum-path argument used above proves equivalence with the
all-word lower bound. The original descent inequalities remain unchanged;
all coefficientwise nonnegativity inequalities are removed.

The resulting model has 19,606 variables and 39,008 inequalities, with
digest
`83ea838678e8273654b8079896d18cfbfcc855b8ba1eaa48a018e9ca7c3e2512`.
The initial direct solve reached a 600-second wall limit without a checked
verdict. The [attempt description](signed_attempt.json) preserves that
unresolved computation, with its status explicitly superseded by the
certificate below. The domain, observer, inequalities and model digest
did not change.

No gauge equivalence between the two formulations is assumed. Reweighting
the full product graph can use ancestry and future-guard states absent
from the fixed rank observer, so that generic operation does not establish
an equivalent nonnegative-coefficient formula of the stated kind.
No deeper image or further rank variant is used in the following decision.

### Eliminate the graph potentials exactly

Only 118 of the 19,606 variables are rank coefficients; the other 19,488
are free graph potentials. For a fixed rank vector, the potential system
is equivalent to the following inequalities on each useful graph:

* Every complete accepted path, including initial and terminal costs,
  has cost at most `-1` in a descent graph, or at most zero in a
  lower-bound graph.
* Every directed cycle has cost at most zero.

Necessity follows by summing the potential inequalities. Conversely,
nonpositive cycles allow every walk to be shortened to a simple path
without decreasing its cost. Maximum path costs are therefore finite
and give potentials satisfying every original inequality. Only simple
paths and simple cycles are needed, so this is a finite inequality family,
although explicitly enumerating it is unnecessary.

Each path inequality is the sum of its original initial row, edge rows
and terminal row. Each cycle inequality is the sum of its original edge
rows. Their potential terms cancel exactly. Consequently every generated
inequality comes with a nonnegative integral combination of original rows.
An infeasibility witness for the reduced system lifts to the original
system by multiplying and adding these recorded combinations.

The [separation implementation](separate_signed_rank.py) solves for the
118 rank coefficients and checks candidate path costs on the exact useful
graphs. Rational candidates are scaled by a common denominator, so all
separation arithmetic is integral. A violated accepted path or positive
cycle supplies another exact inequality. Floating-point LP output is used
only to select candidates and dual supports; exact linear reconstruction
and rational checks decide whether those objects are valid.

Thirteen separation rounds produced 184 inequalities. Sixty positive
rational multipliers give a reduced Farkas witness. Its lift has 570
positive rational multipliers and satisfies, for the unchanged full matrix,

```text
y >= 0,                 A^T y = 0,                 b^T y = -1.
```

This [signed certificate](signed-certificate.json) proves the theorem with
no sign restriction on the rank coefficients. In particular the result
does not infer infeasibility from the earlier timeout.

### Independent verification of the reduction and the full witness

The full-matrix verifier rebuilds all 39,008 inequalities and checks every
lifted row and rational multiplier. The independent checker additionally
reconstructs all 1,752 source rows used by the 184 generated cuts from
their graph labels. It checks potential cancellation, every reduced
coefficient, the 60-row reduced witness, and equality between its lift and
the saved 570-row full witness. Its checks of the exact image language and
both action guards are unchanged. A changed cut multiplicity, changed
multiplier and changed image-acceptance bit are all rejected.

The [signed verification receipt](signed-verification.json) records these
checks and the artifact hashes. The following commands use saved
certificates and do not run optimization:

```sh
uv run --no-project python experiments/rule30/tp3-image-rank/build_signed_rank.py \
  --verify experiments/rule30/tp3-image-rank/signed-certificate.json
uv run --no-project python experiments/rule30/tp3-image-rank/verify.py \
  experiments/rule30/tp3-image-rank/signed-certificate.json \
  experiments/rule30/tp3-image-rank/signed-verification.json
```

The signed model can be rebuilt without optimization using

```sh
uv run --no-project python experiments/rule30/tp3-image-rank/build_signed_rank.py --describe
```

The direct reproducer still supports `--output <path> --time-limit 600`.
The separation implementation supports the same output and limit options.
Both commands perform fresh calculations; neither is needed to check the
proved certificates.
