# Exact real coordinates: local closure and differentiability obstructions

Date: 2026-09-24. **P1, P2, and P3 remain open.**

Two distinctions govern a finite-dimensional geometric description of Rule 30.
A coordinate function of a fixed finite window cannot have a nonconstant
autonomous update valid for all finite input rows. Coordinates storing entire
half-rows do have an exact autonomous update in the real plane. For the explicit
base-four encoding below, that update is Lipschitz but has no differentiable
extension at any finite-row point, including every point of the singleton orbit.
A stronger argument excludes differentiable universal closure for every
nonzero vector of linear weighted coordinates whose weights tend to zero.

These statements do not exclude all smooth realizations or a special construction
restricted to the singleton orbit. They identify the precise scope of two natural
coordinate choices. [The scope and prior-work comparison](SCOPE.md) separate them
from the earlier local gate graph, additive conservation, and 2-adic work.

## 1. No universal nonconstant finite-window autonomous coordinate

Let `F` be Rule 30, with gate

```
f(a,b,c) = a XOR (b OR c).
```

**Theorem.** Let `g(x)` depend on finitely many sites of a binary row. Its values
may lie in any set `Y`. If a function `H:Y -> Y` satisfies

```
g(Fx) = H(g(x))                                      (1)
```

for every finite-support row `x`, then `g` is constant on those rows, and hence
on all binary rows with the same local definition.

In particular, this excludes nonconstant universal autonomous coordinates
obtained from any fixed finite window with values in `R^4`, or in any other
finite-dimensional manifold. The conclusion allows arbitrary nonlinear `H`.
Finitely many finite-window coordinate functions fit in one common window.

**Proof.** Enclose the sites on which `g` depends in a consecutive window of
length `n`. Every binary word of length `n+2` can occur in a finite row. Thus (1)
is precisely the finite-block identity

```
g(step(z)) = H(g(middle(z))),                         (2)
```

where `step` applies the gate to consecutive triples, and `middle` removes the
two endpoint input bits. Both resulting words have length `n`.

The identity `f(f(d,b,c),b,c)=d` allows any desired output block to be backsolved
from right to left, holding its last two input bits fixed. Consequently, for
any length-`n-1` word `w`, there are two length-`n+2` input words which differ
only in their first bit, whose output words are `0w` and `1w`. Their middle
words are identical. Equation (2) gives

```
g(0w) = g(1w).                                      (3)
```

Define `g'(w)=g(0w)`. It also satisfies (2), now at width `n-1`: prepend any one
input bit to an arbitrary length-`n+1` word and apply (2) for `g`; remove the
first bit of each of its length-`n` arguments using (3). Induction reduces to
width zero, where the observable is constant. This proves the theorem.

[LocalFactor.lean](LocalFactor.lean) checks this argument for every natural
width, every codomain `Y`, and every update `H`. The main theorem
`autonomous_is_constant` depends on **no axioms**. The passage from the
finite-block identity to finite-support spatial rows is the padding argument
above, not an additional Lean theorem.

The same reasoning applies to any binary gate permutive in its left input.
In particular, the obstruction holds for Rule 90 as well. It cannot by itself
distinguish the singleton center behavior of the two rules.

### A restricted statement on the singleton orbit

The universal-input hypothesis must not be silently replaced by a singleton
hypothesis. On the singleton orbit alone, an autonomous finite-window coordinate
would take only finitely many values and hence become eventually periodic.
If it decoded the center, it would imply an eventually periodic center; excluding
all such center-only constructions would require P1 itself.

If the coordinate decoded **two adjacent ordinary cells**, it is already
impossible. Eventual periodicity of both columns propagates indefinitely to the
left, with the same period and onset, by

```
x_(i-1)(t) = x_i(t+1) XOR (x_i(t) OR x_(i+1)(t)).
```

This contradicts the leftmost one advancing one site left per step from a
finite-support nonzero row. For example, at the common onset `N`, let that
leftmost site be `L`. At `N+kp` the site `L-kp` contains one; at `N` it contains
zero. Take `k` large enough that this site lies to the left of the observed
pair. This is the existing finite-left obstruction used in the
[source-band theorem](../descent-wave-source/RESULTS-SOURCE-BAND.md), not a
solution for one ordinary center column.

## 2. An exact nonlocal real-plane model with a fixed center readout

Let

```
C = { sum_(j>=0) b_j 4^(-j-1) : b_j in {0,1} },
K = C x C subset [0,1/3]^2.
```

Encode a full two-sided row by

```
u(x) = sum_(j>=0) x_j       4^(-j-1),
v(x) = sum_(j>=0) x_(-j-1) 4^(-j-1),
E(x) = (u(x),v(x)).                                  (4)
```

The expansions with digits zero and one are unique. Thus `E` is a bijection
between all binary rows and `K`, with the usual product topologies. Define on
`C` the leading digit, shift, and prepend operations

```
d(u) = floor(4u),
Q(u) = 4u-d(u),
P(b,u) = (b+u)/4.
```

Write `OR_C` and `XOR_C` for digitwise Boolean operations on the two base-four
expansions. These are **not ordinary addition or multiplication** of real
numbers. The exact autonomous update on `K` is

```
T_+(u,v) = XOR_C(P(d(v),u), OR_C(u,Q(u))),
T_-(u,v) = XOR_C(Q(v),      OR_C(v,P(d(u),v))).         (5)
```

Indeed, the three digit sequences in the first formula are the left, center,
and right neighbors of sites `0,1,2,...`. In the second they are those of sites
`-1,-2,-3,...`. Therefore, on every full binary row,

```
T(E(x)) = E(Fx).                                     (6)
```

The singleton starts at `(u,v)=(1/4,0)`. Unlike a comoving 2-adic encoding, this
encoding has a fixed center readout:

```
c_t = d(u_t).
```

The readout is separated by a gap. Leading digit zero implies `u<=1/12`;
leading digit one implies `u>=1/4`. The globally continuous piecewise-linear
function

```
chi(u) = min(1,max(0,6u-1/2))
```

therefore also satisfies `chi(u_t)=c_t`. A discontinuous threshold is not
responsible for the differentiability obstruction below.

### Lipschitz dynamics on an ambient manifold

The map `T` is `8`-Lipschitz in the maximum norm. To prove this, let `m` be the
first digit index at which either coordinate of two points of `K` differs.
At that coordinate, the first changed digit dominates every possible tail:

```
||z-z'||_infinity >= (2/3) 4^(-m-1).                 (7)
```

If `m>=1`, radius-one propagation preserves the first `m-1` digits of both
output coordinates. Consequently

```
||Tz-Tz'||_infinity <= 4^(-(m-1))/3,
||Tz-Tz'||_infinity <= 8 ||z-z'||_infinity.           (8)
```

For `m=0`, the output diameter is at most `1/3` while (7) is `1/6`, giving
the stronger factor two. Equal inputs need no estimate.

There is an explicit Lipschitz extension to the entire real plane. For
`j in {+,-}`, set

```
L_j(z) = inf_(a in K) [ T_j(a) + 8 ||z-a||_infinity ],
Tbar_j(z) = min(1/3,max(0,L_j(z))).                   (9)
```

The infimum is finite. The triangle inequality shows `L_j` is 8-Lipschitz.
For `z in K`, (8) bounds every quantity inside the infimum below by `T_j(z)`,
and choosing `a=z` gives equality. Clipping preserves both that equality
and the Lipschitz bound. Thus `Tbar` is an autonomous map of the smooth
ambient manifold `R^2`, exactly preserving Rule 30 on `K`.

It can also be placed in `R^4` as `(u,v,0,0)` with the update
`(u,v,a,b) -> (Tbar_+(u,v),Tbar_-(u,v),0,0)`. This is a literal exact
four-coordinate realization, with all the information in its first two
coordinates. Its existence does not turn the Cantor set `K` into a smooth
surface or supply smooth dynamics on the ambient space. The infimum in (9)
is a mathematical definition, not a constant-cost numerical algorithm.

## 3. No differentiable extension at any finite-row point

Fix a finite-support row `x` and put `z=E(x)`. For sufficiently large positive
`N`, every cell near `N` is zero and its one-step causal neighborhood is
disjoint from that of `x`. Write `epsilon_N=4^(-N-1)`.

First add a single one at `N`. Its Rule 30 successor has ones at
`N-1,N,N+1`. The input perturbation in (4) is `(epsilon_N,0)`, and the
output perturbation is

```
( (4+1+1/4) epsilon_N, 0 ) = ( (21/4) epsilon_N, 0 ).  (10)
```

Instead add ones at `N,N+1`. Their successor has ones at `N-1,N,N+2`.
Now the input perturbation is `((5/4)epsilon_N,0)`, while the output
perturbation is `((81/16)epsilon_N,0)`. Its slope in the same positive
`u` direction is

```
(81/16)/(5/4) = 81/20 != 21/4.                       (11)
```

Both sequences of perturbed points lie in `K` and converge to `z`. A map
differentiable at `z` and equal to `T` on `K` near `z` would have to give
the same derivative in direction `(1,0)` along both sequences. Equations
(10) and (11) contradict that. Hence **no differentiable extension exists
at any finite-support row encoding**. This includes every singleton orbit
point, because finite propagation keeps every finite-time row finite.

This obstruction persists under regular `C^1` changes of these coordinates.
More generally, suppose a `C^1` embedding of the plane into a manifold has
local `C^1` inverses at the encoded input and output points. A `C^1` ambient
evolution realizing the same embedded `T` would, after composition with
these maps, provide the forbidden differentiable extension on the plane.
Thus adding smooth redundant coordinates in `R^4` cannot repair this
specified encoding. A different, nonregular encoding is outside the claim.

### A control with an eventually constant center

The same base-four obstruction occurs for Rule 90. A single added bit has
output slope `4+1/4=17/4`. Two added bits at `N,N+2` cancel their common
successor at `N+1`, leaving `N-1,N+3`; their slope is

```
(4+1/64)/(1+1/16) = 257/68 != 17/4.
```

Nevertheless, the Rule 90 singleton center is zero at every positive time.
For odd times there is no returning nearest-neighbor walk; for even positive
times reflection pairs all returning walks without a fixed walk, so their
count is even. The center bit is this count modulo two. Thus neither
nondifferentiability nor the existence of the exact real-plane model proves
Rule 30 center aperiodicity or balance.

### Every linear encoding with vanishing weights

The obstruction is not confined to base four or to positive scalar weights.

**Theorem.** Let `w_i in R^d` satisfy `||w_i|| -> 0` as `|i| -> infinity`,
and define, on finite-support binary rows,

```
E_w(x) = sum_i w_i x_i.
```

Suppose an autonomous map `H:R^d -> R^d` satisfies

```
H(E_w(x)) = E_w(Fx)                                  (12)
```

for every such row. If `H` is differentiable at `E_w(x*)` for even one
finite-support row `x*`, then **every `w_i` is zero**.

No injectivity, positivity, common geometric ratio, or summability of the
weights is assumed. Summable whole-row coordinates are a special case.
The differentiability assumption is at just one specified finite-row point,
not everywhere in the ambient space.

**Proof.** Write `z=E_w(x*)` and let `A` be the derivative of `H` at `z`.
For small `h`, put

```
r(h) = H(z+h)-H(z)-A h.
```

Differentiability supplies a neighborhood in which
`||r(h)|| <= ||h||/8`. Choose `i` sufficiently far into either spatial tail
that the relevant weights and their pairwise sums lie in that neighborhood,
and all added defects are causally disjoint from `x*` for one step.

The exact single-bit, adjacent-bit, and separation-two outputs give the
following vector identities. For the adjacent pair,

```
H(z+w_i)+H(z+w_(i+1))-H(z+w_i+w_(i+1))-H(z)
    = w_i+2w_(i+1).                                 (13)
```

For the separation-two pair,

```
H(z+w_i)+H(z+w_(i+2))-H(z+w_i+w_(i+2))-H(z)
    = 2w_(i+1).                                     (14)
```

The derivative terms cancel in both. The bound on `r` and the triangle
inequality therefore imply

```
4 ||w_i+2w_(i+1)|| <= ||w_i||+||w_(i+1)||,
8 ||w_(i+1)|| <= ||w_i||+||w_(i+2)||.                (15)
```

Apply the first inequality also at `i+1`, and set
`a=||w_i||`, `b=||w_(i+1)||`, `c=||w_(i+2)||`. Reverse triangle inequalities
give

```
3b-a >= 0,     5b-7c >= 0,     a+c-8b >= 0.          (16)
```

For example, `4a <= 4||w_i+2w_(i+1)||+8b <= a+9b`
gives the first; `8c <= 4||w_(i+1)+2w_(i+2)||+4b <= 5b+c`
gives the second. The third is (15). But the nonnegative combination

```
7(3b-a) + (5b-7c) + 7(a+c-8b) = -30b               (17)
```

forces `b=0`. Equation (16) then forces `a=c=0`.

Since the weights vanish at both infinities, this argument applies to every
sufficiently distant triple in either tail. All but finitely many weights
are therefore zero. Now `E_w` is a fixed finite-window observable satisfying
(12). Section 1 forces it to be constant. Its value at the zero row is zero,
and its value at a single-bit row is `w_i`, proving that every weight is zero.

The algebraic cancellation in (13) also explains why an adjacent pair alone
would not suffice for signed vector weights: approximate cancellation could
allow `w_(i+1)` near `-w_i/2`. The separation-two identity (14) removes that
possibility. No assumption about the direction of the vectors is used.

This is a theorem about **universal closure of linear weighted coordinates**.
It excludes nonlinear differentiable update maps `H` in that class and is
stronger in that respect than the earlier linear-closure obstruction. It
does not cover arbitrary nonlinear coordinate functions, or closure required
only along the singleton orbit. Regular smooth coordinate changes of this
encoding preserve the obstruction by the same composition argument as above.

## 4. What remains necessary for a prize implication

The real-plane model retains the entire input, encoded in arbitrarily deep
digits. For example, changing input site `-n` changes `v` by `4^(-n)` and
flips the time-`n` center: the extreme left input enters through a unique
chain of left-permutive gates. This is a sensitivity statement for arbitrary
input rows. It is not a lower bound for computing the fixed singleton in P3.

Even exact rational coordinates do not make the center behavior immediate.
At singleton time `t>=1`, the leftmost one is at `-t`, so `v_t` in lowest
terms has denominator exactly `4^t`. The orbit cannot repeat, but this does
not imply that its one-bit readout cannot repeat. Rule 90 supplies the same
denominator growth with an eventually constant center.

The remaining P1 question is exactly whether `chi(Tbar^t(1/4,0))` can be
eventually periodic. P2 requires its limiting mean to be `1/2`. No invariant,
measure estimate for this distinguished point, or algorithm meeting the P3
cost model has been established here. Infinite-precision digit operations
in (5) cannot be charged as ordinary constant-cost arithmetic.

### A smooth center factor can put the entire problem in its initial point

There is a simple reason not to turn the preceding obstructions into a claim
against all smooth models. For any row `x`, define the **temporal** coordinate

```
J(x) = sum_(t>=0) (F^t x)_0 4^(-t-1).
```

It satisfies `J(Fx)=4J(x)-d(J(x))`. Choose a smooth function `s:R -> R`
which is zero on `(-infinity,1/12]` and one on `[1/4,infinity)`. The smooth
map `B(u)=4u-s(u)` agrees with the digit shift on `C`. Therefore

```
J(Fx)=B(J(x)),       (F^t x)_0=d(B^t(J(x))).
```

This is a legitimate smooth one-dimensional **factor**, not an injective
encoding of the whole row. It already works for every binary temporal
sequence. In particular, `B'=4` throughout `C` for the chosen plateaus,
even on points with periodic or unbalanced digit sequences. The singleton
initial coordinate `J(delta_0)` is defined using the entire unknown center
trace. No independent arithmetic description of that point is supplied by
the construction.

This is the same limitation emphasized by the existing
[wall-trace conjugacy audit](../p1-period2-invariant/r-structure/theory-s3/refute-knot-theory.md):
shift dynamics alone omits the distinguished initial-point problem. It is
included here as a scope control, not as a new Rule 30 reduction or a repeated
test. A useful manifold proof must obtain additional information about the
specified initial point and its readout.

## 5. Verification

* [LocalFactor.lean](LocalFactor.lean) proves the arbitrary-width finite-block
  theorem. [Its receipt](lean_verification.json) records Lean 4.33.1, the source
  hash, successful exit, and the empty axiom sets.
* [verify_encoding.py](verify_encoding.py) uses exact rational arithmetic and
  the numeric Wolfram rules to check the four defect patterns, their distinct
  slopes, one new boundary-crossing input for (5), the readout gap, and the
  constants in (7)--(8). [Its receipt](encoding_verification.json) records the
  source hash and exact outputs.
* [verify_vanishing_weights.py](verify_vanishing_weights.py) reads the frozen
  single-bit and adjacent-bit output receipt, checks the new separation-two
  output, verifies the vector coefficients in (13)--(14), and verifies the
  nonnegative combination (17). [Its receipt](vanishing_weights_verification.json)
  records all coefficients. The differentiability and tail argument is the
  written proof above, not a numerical weight search or a Lean theorem.
* The infinite-series encoding, Lipschitz extension, limiting
  nondifferentiability argument, and coordinate-change consequence are written
  proofs above; they are not claimed as Lean theorems or inferred from a
  bounded sample.

No previous simulation, local-closure sweep, geometry statistic, or source
experiment was rerun. No prize or reduction-ladder node changes status.
