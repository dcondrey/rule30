# Admissible mask products and the limit of local affine reconstruction

Date: 2026-09-25. **P1, LE, R1, and BWH+ / PSI remain open.**

## 1. Registered local calculation

The candidate is precise: for each depth k and fixed center prefix
C_0,...,C_k, is the reconstructed initial bit B_k=A_k(0) an affine
function of Z_0,...,Z_{k-1} on the mask prefixes realizable by the
right half-line driven by that center?

This is a finite-cone identity question, not a classification of
infinite center-trace fibers. Every such right prefix can be padded
to a finite right seed; triangular reconstruction supplies a finite
left seed realizing the prescribed center through time k. No claim
of infinite common center traces is part of the test.

The registered bounds are k=3,4,5,6, stopping at the first affine
obstruction. At depth k the right seed uses exactly k bits, enough
to determine the first k boundary observations. The center prefix
has k+1 bits. An affine obstruction must include explicit realizable
mask prefixes and outputs whose XOR violates an affine relation,
plus finite initial rows realizing those prefixes. A numerical fit
or growth trend is not success. If all these depths pass, no
all-depth linearity claim follows.

The symbolic reduction will use only proved local mask identities:
C_t Z_t=0 and the one- and two-step product relations. It will
separate cancellations following from those identities from a
claim about arbitrary masks. No existing PSI ANF census, forward
halving test, radius-eight trace census, or gauge experiment is rerun.

Catalog searches across all problems for mask linearity, valuations,
triangular coding, third-left-column identities, and Boolean ideals
found the retained second-left difference identity and related
boundary-return laws. The relevant prior sources are
[mismatch sharpness, section 3](../../../docs/rule30/RESULTS-r1/RESULTS-r1-mismatch-sharpness.md),
[the two-step return identities](../r1-zero-set-attack/construction/SOFIC-RETURN-COVER.md),
and [the exact mask coding](RESULTS-MASK-FIBERS.md). The registered
calculation tests affine reconstruction of the marked initial-left
bit, not the older source functions or their measured degrees.

## 2. Right compatibility makes the first four left columns affine

**Four-column affinity.** For an actual Rule 30 diagram, put
`C_t=x_0(t)`, `Z_t=(1+C_t)x_1(t)`, and `A_k(t)=x_(-k)(t)`.
All sums and products below are in the Boolean ring over F2. At any
time t, abbreviate `C_(t+j),Z_(t+j)` by `C_j,Z_j`. Then

```
A_1(t) = C_0+C_1+Z_0,
A_2(t) = C_0+C_2+C_0 C_1+Z_0+Z_1,
A_3(t) = C_0+C_2+C_0 C_2+C_3+C_2 Z_0+C_0 Z_1+Z_2,
A_4(t) = K_4(C)+(C_1+C_3)Z_0+(1+C_0)(1+C_1)Z_2+Z_3,

K_4(C) = C_0+C_1+C_2+C_0 C_2+C_0 C_3+C_1 C_3
         +C_0 C_1 C_3+C_2 C_3+C_4.                  (1)
```

These identities hold at every time, for arbitrary initial rows. In
particular, for fixed C they are affine in the mask. They are not
identities on unrestricted, independently assigned C and Z.

The needed right-side laws are

```
C_j Z_j = 0,
Z_j Z_(j+1) = (1+C_(j+1))Z_j,
Z_j Z_(j+2) = (1+C_(j+1))(1+C_(j+2))Z_j.          (2)
```

To prove (2), its last two equations are immediate when `Z_j=0`.
When `Z_j=1`, the actual right neighbor has `r_j=1` and `C_j=0`.
Consequently `r_(j+1)=1` and `r_(j+2)=1+C_(j+1)`, irrespective
of column two. Multiplication by the appropriate center-zero masks
gives both equations. This uses the same two-step boundary rule
retained in the [return-cover report](../r1-zero-set-attack/construction/SOFIC-RETURN-COVER.md).

For completeness, (1) is a finite algebraic consequence of (2), not an
extrapolation from the registered observations. Start with
`A_0=C`, `A_1=sigma C+C+Z` and repeatedly substitute

```
A_k(t) = A_(k-1)(t+1)+A_(k-1)(t)+A_(k-2)(t)
         +A_(k-1)(t)A_(k-2)(t).                  (3)
```

Use `C_j Z_j=0` to obtain the displayed A_2. In the A_3 expansion,
the only mask product is `Z_0 Z_1`; the second equation of (2)
reduces it and gives the displayed A_3. Substituting this A_3 and
A_2 into (3) for A_4 produces only products among `Z_0,Z_1,Z_2`.
Each pair is at distance one or two, so (2) reduces every term to
mask degree at most one. Collecting coefficients gives K_4 and the
three mask coefficients in (1). The checker records the polynomial
expansion and checks it against the separate driven-half calculation.
Every rewrite is an equality on actual masks; no confluent normal
form for a Boolean ideal is assumed.

For two diagrams with the same C, put `E=Z+Z'` and
`D_k=A_k+A'_k`. The new difference formulas are therefore

```
D_3(t) = E_(t+2)+C_(t+2)E_t+C_t E_(t+1),
D_4(t) = E_(t+3)+(C_(t+1)+C_(t+3))E_t
         +(1+C_t)(1+C_(t+1))E_(t+2).             (4)
```

They extend the retained `D_1=E`, `D_2=E+sigma E` identity.
They do not assert that all deeper differences depend linearly on E.

## 3. A realizable four-corner obstruction at depth five

**Local affine reconstruction fails at depth five.** Fix the center
prefix `C_0...C_5=011000`. The pin gives `Z_1=Z_2=0`. Write
`u=Z_0`, `v=Z_3`, and `w=Z_4`. Direct use of (3) gives the
following column prefixes, in time order:

```
A_1 = (1+u, 0, 1, v, w),
A_2 = (1+u, 0, 1+v, v+w),
A_3 = (1+u, 1+v, 1+v+w),
A_4 = (u+v, w),
A_5(0) = 1+w+uv.                               (5)
```

The last step uses `(u+v) OR (1+u)=1+uv`. Thus the potential
nonlinearity is explicit, without relying on a fitted degree. The
following finite full rows show that it cannot be eliminated using
all right-realizability constraints for this cone:

| Initial set of ones | Center through time 5 | Mask through time 4 | B_5=x_(-5)(0) |
| --- | --- | --- | --- |
| {-3,-2,-1} | 011000 | 00001 | 0 |
| {-4,1,2,3} | 011000 | 10001 | 0 |
| {-4,-3,-2,-1,2} | 011000 | 00011 | 0 |
| {-5,1} | 011000 | 10011 | 1 |

Here w=1 and (5) is `B_5=uv`. The four mask words XOR to zero,
whereas their B_5 values XOR to one. Any affine map has zero XOR
over four inputs whose XOR is zero. These four *realizable* points
therefore refute an affine representation on the whole right-realizable
mask set for this fixed center prefix.

For general C, reduction by (2) leaves just one quadratic mask term
at depth five, `C_2 Z_0 Z_3`; its complete affine remainder is saved
in [the polynomial artifact](mask_affinity.json). Equations (5) and
the four rows suffice for the obstruction independently of that
general expansion. The surviving product connects observations in
different zero runs, separated here by the center word `11`.

**Scope.** These rows share a six-bit center prefix, not an asserted
infinite center trace. They are not a counterexample to LE. Their
center begins with zero; no failure restricted to `C_0=1` is claimed.
Equations (1) prove affinity through four columns for all C, and (5)
refutes its unrestricted local extension to depth five. This does
not rule out a stronger conclusion under additional infinite-trace
or finite-origin hypotheses. It supplies no unbounded-degree,
automaton-state, or singleton prediction lower bound.

## 4. Registered calculation and independent witness replay

The registered calculation stopped at its first failure:

| Depth k | Center/right-seed pairs checked | Outcome |
| --- | ---: | --- |
| 3 | 128 | Every center passed; reduced mask degree 1 |
| 4 | 512 | Every center passed; reduced mask degree 1 |
| 5 | 224 | First failure at center 011000; reduced mask degree 2 |
| 6 | 0 | Not run, as required by the stopping rule |

The depth-five count is partial and is not a census of all centers.
The observation enumeration uses `a XOR (b OR c)`; the four full-row
witnesses are separately replayed by numerical Rule 30 lookup,
`(30 >> (4*a+2*b+c)) & 1`. That replay checks every displayed center
and mask bit, the reconstructed initial-left bit, and the affine XOR
contradiction. All checks passed. The written proof, not the finite
enumeration, supports the uniform identities in section 2.

Artifacts: [checker](mask_affinity.py), [results](mask_affinity.json).
Reproduction command (not a request for another search):

```
uv run --no-project python -B experiments/rule30/local-manifold-coordinates/mask_affinity.py
```

## 5. Zero-run proposal: retained results and exact corrections

The zero-run lemma is correct: on a center-zero run of length g,
the beta mask is `0^a 1^(g-a)`. This and its activation-delay
coordinates were already stated and used in
[activation delays, section 1](../activation-delay-defects/RESULTS.md#1-exact-coordinates-on-the-centers-zero-runs).
That report also derives the paired-event defect count. Neither
the zero-run lemma nor its phase encoding is registered again as
a new result here.

Run monotonicity is necessary but not sufficient even locally.
For example, `C=010`, `Z=101` has monotone words on its two
single-site zero runs and satisfies `C_j Z_j=0`. Nevertheless it
violates the distance-two equation in (2): `Z_0=1` forces `Z_2=0`
across the intervening center one. This is the retained two-step
return obstruction expressed in mask coordinates, not a new test.

For `C=0^infinity`, the finite-right beta image is exactly

```
{0^infinity} union {0^k 1^infinity : k>=0}.         (6)
```

The zero right seed realizes the first word; a singleton at positive
site k+1 realizes the second. Its left front first reaches site one
at time k, and the zero-driven OR update retains that one forever.

The driven negative singleton at -2 has boundary-neighbor prefix
`01001`, **not** the asserted entire word `01000...`. Its negative
sets of ones at times 0 through 3 are

```
{-2}, {-3,-2,-1}, {-4,-3}, {-5,-4,-2}.
```

At time 4, the one at -2 makes the neighbor at -1 equal one.
The prefix `010` already excludes beta realizability; an eventual
zero-tail claim was unnecessary and false. A single excluded left
seed alone does not prove that all nonzero finite rows are excluded.
The existing adjacent-column obstruction does: (6) would make both
columns zero and one eventually periodic. Equivalently, if a nonzero
finite negative seed driven by zero had an eventually periodic
boundary neighbor, inverse reconstruction would make every negative
column periodic with a common onset and period. The advancing left
front contradicts that common onset. This is the retained edge
argument, not a new rung closure.

For `C=1000...`, the zero negative seed does give neighbor prefix
`01101` and alpha prefix `11101`. It is already inadmissible at
time zero, since `C_0 Z_0=1`. Its later descent on the zero run
is a second obstruction. The beta tail includes the all-zero option
as well as `0^a1^infinity` with finite a.

Finally, for fixed C a complete sequence of zero-run switching
positions uniquely specifies Z (including zero at every center-one
time). By the existing triangular bijection it then specifies the
entire initial left half and its depth. Uniqueness of depth **for
the same phase sequence** is therefore automatic. LE asks that
**different finite-origin admissible phase sequences for the same
C** all have the same initial left edge. Neither run monotonicity
nor the identities through four columns establish that statement.

## 6. Consequence for the reduction ladders

The LE and R1 ladders gain two supporting records: the uniform
four-column affine identities and the depth-five local counterexample.
The missing implication is still an all-depth constraint on
`alpha_C(Fin) intersect beta_C(Fin)`. Cross-run mask interactions
cannot be discarded in a general local reconstruction induction:
they occur in the explicit finite-origin witnesses above. This is
a limit of the tested affine representation class, not a proof that
phase coordinates cannot help.

No existing open obligation is marked closed. LE, R1, P1, and
BWH+ / PSI retain their prior status. No retained trace census,
PSI degree calculation, or activation-delay experiment was rerun.

## 7. Registered symbolic continuation through depth seven

The next calculation expands A_6(0) and A_7(0) and reduces by exactly
the three local relations in (2), with the same deterministic rewrite
order as the depth-five calculation. It enumerates no seeds or
centers. It records every term of mask degree at least two, along
with their coefficient polynomials in C, and reports the maximum
remaining mask degree. Both requested depths will be calculated;
no further depth is authorized by this registration.

The candidate concerns this specified reduced expansion: mask degree
at most two, with every remaining pair supported on observations
separated by a center-one. A surviving cubic refutes that normal-form
pattern, but alone does not exclude further identities on actual
right-realizable masks. This distinction is essential because the
rewrite system is not claimed confluent or complete for right
realizability. A finite-depth pass would not prove an all-depth bound.
Different monomials in a coefficient must be collected before
assigning a meaning to an individual center factor.

The word `011000` has two consecutive intervening center ones, not
one. More generally, if `Z_0=1`, then `r_1=1` and `r_2=1+C_1`.
If also `C_2=1` and `Z_3=1`, the update at time 2 forces `r_2=0`;
thus `C_1=1`. Consequently actual masks satisfy

```
C_2 Z_0 Z_3 = C_1 C_2 Z_0 Z_3.                  (7)
```

Equation (7) is consistent with the retained prohibition across an
odd run of center ones. It does not enter the registered reduction
in this continuation, which intentionally uses only (2).

## 8. Depth-six and depth-seven symbolic results

**Exact specified-reduction result.** Write `A_k(0)=L_k(C,Z)+Q_k(C,Z)`,
where L_k is affine in Z. Using exactly (2), the quadratic remainder at
depth six is

```
Q_6 = C_2 Z_0 Z_3 + (C_1+C_3)Z_0 Z_4 + C_3 Z_1 Z_4.  (8)
```

At depth seven it is the sum of the following six coefficient/pair products:

| Mask pair | Coefficient in Q_7 |
| --- | --- |
| Z_0 Z_3 | C_1+C_1 C_2+C_2 C_4+C_1 C_5+C_2 C_6 |
| Z_0 Z_4 | C_1 C_2+C_3+C_1 C_3+C_2 C_3 |
| Z_0 Z_5 | C_1+C_1 C_2+C_3+C_2 C_4 |
| Z_1 Z_4 | C_0+C_0 C_2+C_3+C_2 C_3+C_0 C_2 C_3 |
| Z_1 Z_5 | C_0+C_0 C_2+C_0 C_4 |
| Z_2 Z_5 | C_0+C_1 |

There are no higher mask-degree terms at either requested depth. The
complete expansions, including L_k, have respectively 59 and 152 Boolean
monomials and are saved in [the symbolic output](mask_phase_symbolic.json).
The [symbolic calculation](mask_phase_symbolic.py) uses distinct variable
ranges for C and Z, including C_7, and checks the separation of the mask
indices in every resulting monomial. It enumerates **zero seeds and zero
centers**. The older depth-three-to-five observation scan was not rerun.

Depth six has the proposed intervening-center-factor form. At depth seven
the last three coefficients need not vanish when every center bit strictly
between their mask indices is zero. In particular `(C_0+C_1)Z_2 Z_5`
has no intervening center factor. Thus the literal pattern for this
specified reduction fails at seven. It does **not** follow that this term
is an intrinsic within-run nonlinearity on actual masks. Equation (10)
below reduces it when its two observations belong to one zero run.

No cubic obstruction to a representation on actual phase coordinates is
established. Absence of cubics through seven is forced by the bound in
section 9, not independent evidence for an all-depth quadratic conjecture.
The general reduced-degree bound is not constant, and no assertion that
actual degree grows without bound is made.

## 9. Uniform spacing bound and the all-gap zero-run identity

**Packing bound for the specified reduction.** For every depth k>=2,
the deterministic reduction by (2) terminates and has mask degree at most

```
floor((k+1)/3).                                    (9)
```

For k=1 the degree is one. Proof: each nonzero rewrite of a product at
distance one or two removes at least one mask variable and introduces
only center variables, so termination follows by the number of mask
variables. Every surviving monomial has mask indices separated by at
least three. The retained triangular identity says
`A_k(0)=Z_(k-1)+P_k(C_0,...,C_k;Z_0,...,Z_(k-2))`.
The highest mask variable enters alone and is unaffected by reduction.
All nonlinear monomials therefore use a 3-separated subset of
`{0,...,k-2}`, of size at most `1+floor((k-2)/3)=floor((k+1)/3)`.
The linear leading term also respects (9) for k>=2.

This proves that cubics cannot appear before depth eight in this reduction.
That calculation stopped at seven. The bound concerns the displayed polynomial
representation, not a lower bound or the minimal degree modulo all actual
right-mask identities. The depth-five four-corner witness proves sharpness
at the first depth where degree two is allowed.

There is also a uniform identity for arbitrary time separation, already a
direct consequence of the retained zero-run monotonicity. For i<j put

```
H_ij = product_(i<m<j) (1+C_m).
```

On actual right masks,

```
H_ij Z_i Z_j = H_ij (1+C_j)Z_i,
Z_i Z_j = H_ij (1+C_j)Z_i + (1+H_ij)Z_i Z_j.       (10)
```

Proof: when `H_ij Z_i=1`, the right neighbor starts at one and remains
one through all intervening zero-driven updates. Thus `r_j=1` and
`Z_j=1+C_j`. Otherwise the first equation has both sides zero; the
second follows by splitting one as `H_ij+(1+H_ij)`.

Equation (10) replaces any pair product by an affine contribution and a
product explicitly gated by the existence of an intervening center one.
For example, the last term in the section 8 table becomes

```
(C_0+C_1)(1+C_3)(1+C_4)(1+C_5)Z_2
+ (C_0+C_1)(C_3+C_4+C_3 C_4)Z_2 Z_5.             (11)
```

It follows that through depth seven there *is* a representation whose
nonlinear terms are quadratic and gated by intervening center ones,
even though the reduction using only (2) fails to display that form.
For any fixed C, at arbitrary depth, products of observations in a
single zero run reduce to the earliest observation; monomials can
therefore be chosen with at most one mask variable from each zero run.
This does not limit the number of distinct runs in a monomial to two.

This calculation alone does not decide the all-depth quadratic bound.
Which complete phase sequences come from finite right seeds,
and which also lie in alpha_C(Fin), remain separate unsolved questions.
Neither the normal-form pattern nor the packing bound proves LE, R1,
or BWH+ / PSI.

The subsequent [single-coefficient cubic audit](RESULTS-MASK-CUBIC.md)
proves that additional right compatibility removes the only possible
depth-eight cubic. It also supplies a depth-six counterexample to the
unrestricted no-`11` affine principle, using right-realizable masks.
The later [depth-nine certificate](RESULTS-MASK-DEGREE-NINE.md#4-first-essential-cubic-an-exact-depth-nine-certificate)
settles the unrestricted all-depth quadratic question negatively: an
eight-corner realizable mask cube has a nonzero third difference at depth
nine. The coarse packing bound (9) is still valid. Finite-origin phase
classification and LE/R1 remain open.
