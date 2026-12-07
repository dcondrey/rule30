# Rule 30 strictly increases the interaction width of every local additive functional

Date: 2026-09-24. **All-width theorem; no solution to P1, P2, or P3.**

Rule 30 has no nontrivial local additive conserved quantity of any finite
width, with values in any abelian group. The result allows spatially
varying coefficients, so it includes periodic weights and every complex
spatial twist. It also rules out a universal finite-dimensional linear
evolution of finitely many such additive coordinates.

The proof is a strict growth statement for the interaction width after
spatial cancellations have been performed. It replaces a possible
extension of the existing finite-window rank searches; those searches
were not rerun. Its boundary back-solving identity is kernel-checked in
Lean. The complete interaction-normal-form argument is proved below but
is not claimed to be formalized in Lean.

## 1. Scope and canonical interaction width

Let `G` be any abelian group, written additively, and let `x` range over
binary configurations of finite support on the integer line. A local
additive functional is a sum of finite-window functions, with one
uniform finite bound on their window widths. Each summand is normalized
to vanish on its all-zero input. Its coefficients may depend on the
spatial position. The total is therefore a finite sum for each such `x`.

Every function on a finite Boolean cube has a unique multilinear
expansion with coefficients in `G`. Only addition, subtraction, and
multiplication by the Boolean values zero and one are needed. Expanding
the summands and collecting all equal spatial monomials gives

```
E(x) = sum_(i,S) c_(i,S) * product_(s in S) x_(i+s),       (1)
```

where `S` is nonempty, `min S=0`, and all sets have bounded diameter.
Terms that are spatial translates inside a density have already been
combined in (1); a spatial coboundary has zero coefficients here.

This representation of the total functional is unique. For each finite
nonempty set `U`, let `c(U)` be the coefficient of its spatial monomial.
Evaluation on the row with support `V` gives
`E(1_V)=sum_(U subset V) c(U)`, with the empty coefficient zero. Hence

```
c(U) = sum_(V subset U) (-1)^(|U|-|V|) E(1_V).            (2)
```

This finite inclusion-exclusion formula is valid in every abelian group.
It proves uniqueness and detects exactly when `E` is identically zero.

For nonzero `E`, define

```
w(E) = max {1+max S : c_(i,S) != 0}.                      (3)
```

This is the width of an interaction in the total functional, not the
literal window of a density before its spatial cancellations.

Write `F` for Rule 30 and `F*E=E o F`. Since `F(0)=0` and the rule has
radius one, `F*E` is another functional of this class with width at most
`w(E)+2`.

**Theorem.** For every nonzero `E`,

```
w(F*E) = w(E)+2,                    if w(E)>=2;
w(F*E) = 3,                         if w(E)=1 and some 2c_i != 0;
w(F*E) = 2,                         if w(E)=1 and every 2c_i = 0.
                                                               (4)
```

In the width-one cases, `E(x)=sum_i c_i x_i`. In particular, pullback
strictly increases width in every case and never sends a nonzero
functional to zero.

## 2. Isolating a widest interaction

Suppose `m=w(E)>=2`. Group the canonical summands by their leftmost
position:

```
E(x) = sum_i h_i(x_i,...,x_(i+m-1)),
```

where every nonzero monomial of `h_i` contains its first argument.
Choose a site `i` where a width-`m` coefficient is nonzero. Of those
coefficients at this site choose a monomial `S*` of smallest cardinality,
and call its coefficient `g != 0`.

Use relative coordinates with this site at zero. Let `v` be the
`m-2` interior bits equal to one precisely at `S*`'s interior positions.
The mixed difference in the two endpoint arguments of `h_i` is then

```
h_i(1,v,1)-h_i(1,v,0)-h_i(0,v,1)+h_i(0,v,0) = g.         (5)
```

Indeed, the difference keeps only monomials containing both endpoints.
Evaluation at `v` keeps only those contained in `S*`. By minimal
cardinality, the sole remaining nonzero coefficient is that of `S*`.

Now inspect the mixed difference of `E(Fx)` in input sites `-1,m`.
The input interval for the summand anchored at `j` lies in
`[j-1,j+m]`. It contains both selected sites only when `j=0`.
Every other summand therefore has zero mixed difference, irrespective
of its coefficient and of the surrounding configuration. This is the
step that prevents cancellation by neighboring translated densities.

## 3. Back-solving preserves that mixed difference

Prescribe the two rightmost interior input bits

```
x_(m-2)=x_(m-1)=0.
```

For `j=m-2,m-3,...,1`, solve backwards for

```
x_(j-1) = v_j XOR (x_j OR x_(j+1)).                       (6)
```

The middle output bits `(Fx)_1,...,(Fx)_(m-2)` now equal `v`.
For the free outer input bits `a=x_-1` and `b=x_m`, the complete output
window is

```
(Fx)_[0,m-1] = (a XOR sigma, v, b),
sigma = x_0 OR x_1.                                     (7)
```

For `m=2`, the middle word and the backward loop are empty, the interior
is `00`, and the same statement holds with `sigma=0`.

Combining (5) and (7), the mixed difference of `E(Fx)` at sites `-1,m`
is `g` or `-g`. It is nonzero in any abelian group. By the uniqueness
formula (2), some monomial of `E o F` contains both sites. Its width
is at least `m+2`, attaining the previously established upper bound.
This proves the first line of (4).

The four configurations obtained by varying `a,b`, with everything
outside the displayed interval zero, also provide a constructive
certificate. The mixed difference of `E(x)` at these sites is zero,
because its width is only `m`. Consequently at least one of the four
configurations violates `E(Fx)=E(x)`. No search over widths or candidate
densities is required to construct this certificate from its coefficients.

## 4. The width-one case, including order-two coefficients

The ordinary integer polynomial of Rule 30 is

```
f(a,b,c) = a+b+c-bc-2ab-2ac+2abc.                         (8)
```

This is an identity on Boolean inputs. It may be multiplied by a group
element, interpreting integers as repeated addition and subtraction.

For `E(x)=sum_i c_i x_i`, the coefficient of
`x_(i-1)x_(i+1)` in `E(Fx)` is `-2c_i`; no other output site contributes
to that monomial. If some `2c_i != 0`, width is exactly three.

Otherwise every term multiplied by two vanishes. The coefficient of
the adjacent monomial `x_i x_(i+1)` is then `-c_i`, nonzero at some
site since `E` is nonzero. Width is exactly two. This proves the
remaining cases of (4).

The order-two case is essential. Over `Z/2Z`, Rule 150 preserves the
parity of the total number of ones: summing its three linear inputs
counts each input three times. Rule 30's extra adjacent-product term
prevents that conservation law. Thus an argument asserting only that
permutivity destroys every group-valued law would be invalid; (8) is
the additional Rule 30 step used here.

## 5. Consequences for conserved quantities and coordinate systems

If `E(Fx)=E(x)` for all finite `x`, equality of the canonical expansions
would give equal widths. This contradicts (4) unless `E` is zero.

For a translation-invariant local density, zero total functional is
exactly the usual trivial case after subtracting its background value:
a spatial coboundary. To see this directly, translate each monomial
to have its leftmost variable at zero. The coefficient sums of the
translated monomials vanish by (2). Each difference between a monomial
and its translate telescopes into adjacent spatial differences, producing
the coboundary representation. This argument works over any abelian group.

Several extensions follow without further computation:

- **All spatial weights.** The coefficients in the proof may vary with
  `i`. Every finite-period weighting and every complex Fourier weighting
  is included; no finite list of root-of-unity orders is involved.
- **Temporal multipliers and fixed-time sampling.** Over a field,
  `E(Fx)=lambda E(x)` cannot hold for nonzero `E` and any scalar
  `lambda`. More generally, applying an abelian-group endomorphism to
  the value of `E` cannot increase its interaction width. The same
  contradiction therefore holds for `E(Fx)=L(E(x))`, and iteration
  excludes a conserved quantity of `F^k` for every `k>=1`.
- **Finitely many additive coordinates.** Take `G=R^d` or `C^d`.
  A vector of finite-window additive observables cannot satisfy a
  nontrivial universal linear or affine autonomous evolution. Subtract
  its value at the zero row to reduce the affine case to the linear one.
  This includes four such coordinates but does not exclude nonlinear
  coordinate dynamics or general manifold representations.
- **Finite temporal memory.** Any local additive functional of a fixed
  finite row history, when evaluated on genuine histories beginning at
  an arbitrary finite row, pulls back to one finite-window functional
  of that row. A universal conservation law for the history therefore
  also has zero value after background normalization.

In particular, let `H(x)=(a(x),a(Fx),a(F^2x))` be the
[three-layer source encoding](../descent-wave-source/RESULTS-SOURCE-OBSERVABILITY.md)
and let `G_source H=H F` be its proved local evolution. A local additive
quantity `Q` conserved on every admissible finite source state gives
`E(x)=Q(H(x))` with `E(Fx)=E(x)`. It follows that `Q` is identically
zero on these encoded finite rows after normalization. Introducing the
source coordinates therefore cannot create a new universal local
additive conserved quantity for the actual Rule 30 dynamics.

## 6. Relation to the existing atlas and literature

The existing [untwisted calculation](../../../docs/rule30/RESULTS-other/RESULTS-additive-conservation-probe.md)
certifies widths through 12; the
[twisted calculation](../p2-seam-routes/RESULTS.md) certifies widths
through 11 and a finite list of twist orders. Equation (4) supplies a
proof independent of those matrix ranks, covers all widths and spatial
weights, and includes abelian-group values. The old certificates remain
valid finite results and were not rerun.

The terminology and distinction between a density and its total
functional follow the standard framework reviewed in
[Taati, *Conservation Laws in Cellular Automata*](https://siamak.isoperimetric.info/articles/handbook09.pdf).
That framework is background, not the source of the Rule 30 proof given
here. No priority claim relative to the full conservation-law literature
is made.

## 7. Verification scope

[Rule30BoundaryRetraction.lean](Rule30BoundaryRetraction.lean) proves
`forward_endpoints` for an arbitrary list of middle bits. It is exactly
(6)–(7), with no bound on window length. It then proves the integer
mixed-difference identity and preservation of a nonzero mixed difference.
The endpoint identity itself is independent of the coefficient group.
The proof uses Lean 4.33.1 and `Std.Tactic`, with no admitted theorem or
native evaluation certificate. Its axiom reports are recorded in
[verification.json](verification.json).

**The normal-form uniqueness, isolation of the widest summand, and
abelian-group theorem are the written proofs in sections 1–4, not
claims of complete Lean formalization.**

[construct_witness.py](construct_witness.py) implements the four-row
certificate using a sparse monomial description of a density, with
optional spatial phases, integer modulus, and temporal multiplier.
It evaluates the original, unnormalized density on the constructed rows
and their numbered-rule images. The [saved witnesses](witnesses.json)
check a pure spatial coboundary, cancellation of a leading pair density,
order-two coefficients in `Z/2Z` and `Z/4Z`, a phase-dependent density
over `Z/5Z`, and an integer density of width 37. These are checks of the
construction, not a wider conservation-law census.

No claim about the singleton trace follows solely from this theorem.
It concerns equations valid on all finite input configurations. It does
not exclude an identity only on the singleton orbit, a genuinely nonlocal
functional, a nonlinear/nonadditive invariant, or a useful inequality.
P1, P2, and P3 remain unresolved by this work.

The [nonlinear Rule 210 control](CONTROL-210.md) sharpens this limitation:
Rule 210 has the same strict interaction-width growth and two expanding
finite-support edges, while its singleton stays in the Rule 90 parity
subspace and has an eventually zero center. The width theorem alone
therefore supplies no seed-trace conclusion even within nonlinear rules.
