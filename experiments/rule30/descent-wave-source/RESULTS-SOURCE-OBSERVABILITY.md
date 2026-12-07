# Exact local evolution of the Rule 30 wave source with three time layers

Date: 2026-09-24. **Exact reformulation; no solution to P1, P2, or P3.**

The run-end source in the Rule 90 wave decomposition has an exact local
evolution using three consecutive source layers. Two layers suffice to
recover a finite row by a spatial scan, but no fixed spatial radius can
predict the next source from only those two layers on all finite rows.
Thus three is the minimum number of consecutive source layers for a
uniform local evolution of this observable. No minimum spatial radius is
claimed for the three-layer rule.

The separate [source-band theorem](RESULTS-SOURCE-BAND.md) proves a
spatial-width result using a different observation rectangle: three
source sites across eight time layers determine four ordinary cells
one step later. It does not change the temporal-memory minimum here.

The construction retains the nonlinear source closure. It does not treat
the source as independent noise, and it does not assert that the resulting
system is easier to predict.

## 1. Notation and the two-layer scan

Let `F` be Rule 30 on two-sided binary rows, with

```
(Fx)_i = x_(i-1) XOR (x_i OR x_(i+1)),
a_i(x) = x_i * (1-x_(i+1)).
```

The [wave identity](RESULTS.md) is `F x = B90 x XOR a(x)`. In this report
uppercase `A,B,C` denote source layers, not the linear Rule 90 operator:

```
A = a(x), B = a(Fx), C = a(F^2 x).
```

**Decoding identity.** For every row and every site,

```
x_i = (1-A_(i-1)) * (x_(i-1) OR A_i OR B_i).               (1)
```

**Proof.** If `x_(i-1)=1`, then `A_(i-1)=1-x_i`, so the right side is
`x_i`. If `x_(i-1)=0` and `x_i=0`, then `A_i=B_i=0`. Finally suppose
`x_(i-1)=0` and `x_i=1`. When `x_(i+1)=0`, `A_i=1`. When
`x_(i+1)=1`, `(Fx)_i=1` and `(Fx)_(i+1)=0`, so `B_i=1`. These cases
exhaust the inputs. QED.

Each step of (1) is one of three maps on its incoming bit: constant zero,
constant one, or identity. It never complements the incoming bit.
An `A_(i-1)=1` resets the carry to zero; with that bit zero, an
`A_i OR B_i=1` resets it to one.

For a finite row, initialize the scan in its zero left tail. This proves
that `(a(x),a(Fx))` determines `x` uniquely among finite rows. More
generally the statement holds for rows with a zero left tail. It gives
an inverse by a scan, not a fixed-radius inverse.

One source layer alone does not determine its successor, even if the
entire layer is supplied. The rows `{0}` and `{-1,0}`, written as supports,
both have source `{0}`, but their next sources are respectively `{1}` and
`{-1,1}`.

## 2. Two source layers have no uniform local evolution

Fix any proposed spatial radius `R>=0`, and let `M=R+4`. Compare

```
u = {0}, v = {-M,-M+1,...,0}.
```

Their first two source layers are exactly

```
a(u) = a(v) = {0},
a(Fu) = {1}, a(Fv) = {-M,1}.                               (2)
```

The second formula follows from `Fv={-M-1,-M,1}`. Thus both layers agree
on the entire radius-`R` window around site `-1`. However,

```
a_(−1)(F^2 u) = 1, a_(−1)(F^2 v) = 0.                    (3)
```

Indeed, `F^2 u={-2,-1,2}`. For `v`, the row `Fv` has no one at any of
`-2,-1,0` when `M>=4`, so `(F^2 v)_(-1)=0`.

Equations (2)–(3) exclude every fixed-radius rule that predicts the next
source layer from the preceding two on all finite inputs. They also
exclude every fixed finite observation shape, since it lies in some
radius-`R` window. This is compatible with section 1: its inverse can read
the remote marker at `-M`.

These are variable finite initial rows. The result alone does not exclude
a smaller rule valid only along the one designated singleton orbit.

## 3. Three layers locally reconstruct the next row

There is a decoder `D` such that

```
D(A,B,C)_i = (Fx)_i,                                     (4)
```

using only source sites `i-3,...,i+1`. Its two branches are explicit.
Put

```
Z_i = A_(i-3) OR A_(i-2) OR A_(i-1) OR B_(i-2) OR B_(i-1).
```

If `Z_i=1`, initialize a provisional bit `v_(i-3)=0` and apply

```
v_j = (1-A_(j-1)) * (v_(j-1) OR A_j OR B_j),
      j=i-2,i-1,i,i+1.
```

Then set

```
D(A,B,C)_i = v_(i-1) XOR (v_i OR v_(i+1)).                 (5)
```

If `Z_i=0`, initialize `w_(i-2)=0` and instead apply

```
w_j = (1-B_(j-1)) * (w_(j-1) OR B_j OR C_j),
      j=i-1,i.
D(A,B,C)_i = w_i.                                        (6)
```

**Proof.** In the first branch, at least one of the scan maps for
`j=i-2,i-1` is constant. Hence by site `i-1` the provisional scan agrees
with the true row regardless of its initial bit. The next two values
also agree, and (5) is the true Rule 30 gate.

In the second branch both scan maps are identities. Equation (1) then
gives

```
x_(i-3) = x_(i-2) = x_(i-1).
```

Rule 30 sends both uniform neighborhoods `000` and `111` to zero, so
`(Fx)_(i-2)=0`. Applying (1) to the row `Fx`, whose first two source
layers are `B,C`, now starts from a known true zero. The two steps in
(6) give the true value `(Fx)_i`. QED.

This is a local decoder of the *next* row. There is no fixed-window
decoder of the current row from any fixed finite number of future source
layers: compare zero with a solid interval extending beyond the entire
observed causal cone. Their observed sources are all zero, but their
current central bits differ. The first update of the solid interior is
zero, so this obstruction does not conflict with (4).

## 4. A closed local source system and its singleton initial state

For any three source fields define

```
K(A,B,C) = a(F^2(D(A,B,C))),
G(A,B,C) = (B,C,K(A,B,C)).                                (7)
```

Formula (4) proves, for every actual row `x`,

```
K(a(x),a(Fx),a(F^2x)) = a(F^3x).
```

Thus `G` advances the source triple exactly. It is a cellular automaton
on the eight possible site states `(A_i,B_i,C_i)`. Its last output at
site `i` reads only source sites `i-5,...,i+4`: `a(F^2 y)_i` reads
`y_(i-2),...,y_(i+3)`, and each `y_j=D(A,B,C)_j` reads `j-3,...,j+1`.
The zero triple is quiescent.

The source triples that actually arise from rows form an invariant
subset under `G`. Equation (7) defines an extension to other triples,
but no interpretation of those additional trajectories as Rule 30 is
asserted. The finite singleton triple is explicitly

```
A^0 = {0}, A^1 = {1}, A^2 = {-1,2}.
```

With state encoding `A_i+2B_i+4C_i`, this is the four-cell word
`4,1,2,4` at sites `-1,0,1,2`, and zero elsewhere. Induction using (7)
gives its exact source evolution for all time. The original center has
the local observable

```
c_(t+1) = D(G^t(A^0,A^1,A^2))_0.                         (8)
```

Sections 2 and 4 together establish the minimum temporal memory claim:
one layer fails even with global spatial access, two fail at every fixed
radius, and three suffice at the displayed finite radius. This minimum
concerns autonomous source-only evolution on all finite Rule 30 rows.

## 5. Two layers recover the full spatial information rate

The source `a(x)` alone ranges over precisely the binary sequences with
no adjacent ones. Necessity follows from its definition; conversely any
such sequence `z` satisfies `a(z)=z`. Its length-`L` language has
Fibonacci growth.

Let `N_L` count the distinct length-`L` words of source pairs
`(a(x),a(Fx))` obtained from arbitrary rows. Then

```
2^L <= N_L <= 2^(L+3).                                   (9)
```

For the upper bound, the observed pair word on `0,...,L-1` depends only
on input sites `-1,...,L+1`. For the lower bound, take all `2^L` input
words on `0,...,L-1`, padded with zeros. Their observed pair words must
be distinct: (1), starting with `x_-1=A_-1=0`, reconstructs all `L`
input bits from each pair word.

Consequently the source-pair language has spatial entropy exactly one
bit per site. The same holds for source triples: their word counts lie
between `2^L` and `2^(L+5)`. These counts describe arbitrary inputs;
they imply neither a complexity lower bound nor a randomness theorem
for the fixed singleton orbit.

## 6. Verification and remaining prize obligation

The [checker](verify_source_observability.py) uses the numbered Rule 30
truth table to build its reference outputs. The
[verification record](source_observability_verification.json) contains:

- all 16 local assignments for (1); removing the next-source term fails
  on two assignments;
- all 1,024 input assignments in the complete cone `i-5,...,i+4` for
  (4), with only the claimed source window supplied to the decoder;
- 832 reset cases and 192 cases using the known zero in the next row;
- finite index checks for the symbolic obstruction families, and 125
  checks of the composed three-layer rule on five stated finite inputs.

The decoder's exhaustive cone is an all-input local certificate.
The all-radius impossibility and entropy conclusions instead follow
from their symbolic proofs. The prior wave-source controls, pair-factor
classification, and seed-orbit experiments were not rerun.

Checker SHA-256:
`17d1989206d484369b774cf263482e77d2326b36f6f58b686010218dad16eb14`.

This supplies an exact local source evolution with the finite origin and
center observable specified. It does not bound the cancellations in the
wave sum or establish nonperiodicity, balance, or a sublinear query
algorithm. A prize proof still needs a theorem about this particular
orbit and observable, rather than about unconstrained source fields.

The subsequent [interaction-width theorem](../additive-width-growth/RESULTS.md)
excludes a universal local additive conserved quantity on these admissible
source states at every finite spatial width and fixed temporal depth.
Such a quantity pulls back to a Rule 30 row functional, whose interaction
width strictly increases. This leaves orbit-specific identities,
nonadditive quantities, and inequalities as separate possibilities.
