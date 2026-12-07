# The first possible mask cubic: coefficient and realizability audit

Date: 2026-09-25. P1, LE, R1, and BWH+ / PSI remain open.

## 1. Registered coefficient and realizability checks

The retained mask-spacing proof permits just one cubic mask support at
depth eight: `{0,3,6}`. The new calculation extracts its coefficient
from the saved A_6 and A_7 expansions. It does not expand all of A_8
and does not rerun the depth-three-to-five scan or the depth-six/seven
symbolic calculation.

A formal cubic coefficient alone does not establish degree three on
actual masks. A targeted realizability check will therefore use the
single center prefix `011011000`, with eight mask words
`a00b00c1`, `(a,b,c) in {0,1}^3`. Each requested mask is an independent
finite right-cone SAT query. If all eight are realized and the XOR of
their reconstructed B_8 values is one, they certify that no degree-two
polynomial agrees with B_8 on all right-realizable masks for that center.
Every SAT witness will be converted into a finite full row and replayed
using the numerical Rule 30 table. Failure to realize a corner is only
failure of this selected cube, not a proof of a degree-two bound.

The proposed no-`11` affine principle is a separate claim. One targeted
query will test it locally at center prefix `0100000`, using four right
seeds whose mask words XOR to zero and whose B_6 values XOR to one.
This is an existential affine-obstruction query at a single specified
center, not a center or seed census. If no witness exists, no general
no-`11` conclusion follows. No other center is included in this
registration.

An all-problem catalog search for no-`11`, no consecutive ones, isolated
ones, cubic terms, and mask affinity found the retained
[quiet period-four left-completion calculation](../descent-wave-source/RESULTS-QUIET-0001-LEFT.md).
At center `(0001)^infinity`, that calculation already has a non-affine
formal expression `e_4+e_2 e_4` at depth 18. Its scope retains actual
right extension as a further requirement. Neither that calculation nor
the older period-four boundary experiments will be repeated here.

## 2. Coefficient extraction and the correct zero-run reduction

The only term of A_7(0) containing Z_6 is the linear term Z_6. The
other summands of

```
A_8(0)=A_7(1)+A_7(0)+A_6(0)+A_7(0)A_6(0)
```

have mask degree at most two. In the product, the terms not using
Z_6 cannot produce it by the distance-one/two reductions, which only
remove mask indices. In particular, products of two quadratic terms
cannot contribute to the only possible surviving triple `{0,3,6}`.
The coefficient of `Z_0 Z_3` in the saved Q_6 is C_2, so the cubic
part in the specified reduction is exactly

```
C_2 Z_0 Z_3 Z_6.                                  (1)
```

The retained actual-mask identity replaces C_2 by C_1 C_2 in (1).
With `H_36=(1+C_4)(1+C_5)`, the all-gap identity gives

```
Z_3 Z_6 = H_36(1+C_6)Z_3+(1+H_36)Z_3 Z_6.        (2)
```

Within one zero run the product reduces to Z_3, the earlier
observation, not Z_6. Applying (2) to (1) gives an additional
quadratic term and the proposed cubic remainder

```
C_1 C_2 (1+H_36) Z_0 Z_3 Z_6.                    (3)
```

The shifted distance-three identity
`C_5 Z_3 Z_6=C_4 C_5 Z_3 Z_6` simplifies (3) further to

```
C_1 C_2 C_4 Z_0 Z_3 Z_6.                         (4)
```

These are equalities of functions on actual masks, not unique normal
forms for the full right-realizability quotient. Establishing an
essential degree-three interaction still requires the realizable-cube
test in section 1. Eliminating this particular cubic when C has no
`11` does not eliminate the other quadratic terms.

## 3. The selected cubic cube is missing one corner

The eight registered requests at `C_0...C_8=011011000` gave:

| (Z_0,Z_3,Z_6) | Requested mask | Outcome | B_8 |
| --- | --- | --- | ---: |
| 000 | 00000001 | Realized | 1 |
| 001 | 00000011 | Realized | 0 |
| 010 | 00010001 | Realized | 0 |
| 011 | 00010011 | Realized | 0 |
| 100 | 10000001 | Impossible | — |
| 101 | 10000011 | Realized | 1 |
| 110 | 10010001 | Realized | 0 |
| 111 | 10010011 | Realized | 0 |

The seven SAT rows are saved in [the artifact](mask_cubic.json) and were
independently replayed by the numerical Rule 30 table, including their
center prefixes and masks. The impossible corner was reported UNSAT by
the solver; section 4 proves its impossibility directly, and derives a
stronger identity valid for all centers. No degree-three witness was
obtained from this cube. Seven realizable corners do not certify the
degree of a function on an eight-corner cube.

## 4. A uniform identity removes the only depth-eight cubic

**Quadratic reconstruction through depth eight.** On every actual
right-compatible mask, A_8(t) admits a representation of mask degree at
most two, with coefficients depending on the center prefix. The formal
degree-three term in (1) is removable using additional right compatibility.

Write `a=Z_0`, `b=Z_3`, `c=Z_6`, and

```
P=C_1 C_2 C_4,       D=(1+C_6)C_5,
H=(1+C_4)(1+C_5).
```

The new local relation is

```
P(1+C_3)a(1+b)(c+D)=0.                            (5)
```

Proof: only the branch `C_1=C_2=C_4=1`, `C_3=0`, `a=1`, `b=0`
needs consideration. Put `r=x_1`, `s=x_2`, `u=x_3`. From `a=1`
follow `C_0=0`, `r_0=1`, `r_1=1`, `r_2=0`. Since `C_3=0`
and `b=0`, `r_3=0`. The update `r_3=1+(r_2 OR s_2)` forces
`s_2=1`. Subsequent values are forced regardless of the remaining
right context:

| Time | r | s | Reason |
| --- | --- | --- | --- |
| 2 | 0 | 1 | As above |
| 3 | 0 | 1 | s_3=r_2+(s_2 OR u_2)=1 |
| 4 | 1 | 1 | C_3=0, r_3=0, s_3=1 |
| 5 | 0 | 0 | C_4=1, r_4=s_4=1 |
| 6 | C_5 | Unneeded | r_5=s_5=0 |

Therefore `c=(1+C_6)r_6=D`, proving (5). In particular at the
registered center, `a=1,b=0` forces `c=1`, explaining the missing
corner independently of the solver.

Expanding (5) over F2 and using `C_3 b=0` gives

```
P a b c = P(1+C_3)(a c+D a+D a b).               (6)
```

Combining (2), (4), and (6) yields the explicit quadratic replacement

```
C_2 a b c = C_1 C_2 H(1+C_6)a b
            +P(1+C_3)(a c+D a+D a b).           (7)
```

Every term on the right has mask degree at most two. The spacing proof
and coefficient extraction show that (1) is the only cubic in the
specified A_8 reduction. Replacing it using (7) proves the theorem,
uniformly in time and center. No expansion of the remaining A_8 terms
is necessary. An independent symbolic-cone SMT check found no violation
of (5) or (7), allowing all seven relevant center bits and seven right
seed bits to vary; this supports the written proof but is not claimed
as a proof-assistant or exported solver certificate.

This improves the actual-mask degree upper bound at depth eight from
three to two. It does not establish an all-depth quadratic bound.
Any essential cubic, if one exists, must first occur at depth at least
nine. No depth-nine calculation was run.

## 5. No consecutive center ones does not imply affine reconstruction

**A realizable no-`11` affine obstruction at depth six.** For center
prefix `C_0...C_6=0100000`, substitution into the retained A_6
formula gives

```
B_6=Z_4+Z_5+Z_0 Z_4.                             (8)
```

The single registered existential query produced the following exact
finite-row witnesses, all verified independently by scalar Rule 30:

| Initial set of ones | Right seed P_1...P_6 | Mask Z_0...Z_5 | B_6 |
| --- | --- | --- | ---: |
| {-6,-4,-1,2} | 010000 | 000001 | 1 |
| {-1,3,4} | 001100 | 000111 | 0 |
| {-6,-5,-2,1,5} | 100010 | 100001 | 1 |
| {-6,-5,-4,-2,1,2,3} | 111000 | 100111 | 1 |

The masks have the form `(a,0,0,b,b,1)` with all four choices of
`(a,b)`. Formula (8) becomes `B_6=1+b+ab`. Their masks XOR to zero
and their B_6 values XOR to one. Consequently no affine formula fits
B_6 on the right-realizable masks for this center prefix, although
the prefix has no consecutive ones. This refutes the proposed local
no-`11` induction already before depth eight.

There is also an exact infinite driven interpretation, requiring no
additional computation. Prescribe the full center

```
C=(0,1,0,0,0,...).
```

For each displayed finite right seed, the neighbor at time 5 is one.
Every later center bit is zero, so the OR update retains that one
forever. Thus their full beta masks are exactly

```
Z(a,b)=(a,0,0,b,b,1,1,1,...).
```

All four share the same complete no-`11` center, and their complete
mask words XOR to zero. Inverse reconstruction gives actual full
diagrams with that center, allowing an infinite initial left half.
The four-corner contradiction therefore refutes no-`11` affinity on
the whole driven-right image beta_C(Fin), not just a formal polynomial
over unrealizable inputs. It even rules out an affine functional using
the full mask word, since the four complete words have XOR zero.

**Finite-origin scope.** The displayed finite full rows are only claimed
to share the finite center prefix. Their continuations need not equal
the prescribed infinite C. The infinite driven completions above do
not establish finite initial left support and supply no LE
counterexample. A theorem restricted to the intersection
`alpha_C(Fin) intersect beta_C(Fin)` would need that additional
restriction explicitly; this obstruction does not settle such a theorem.

## 6. Verification and ladder consequences

Artifacts: [coefficient and witness checker](mask_cubic.py),
[witness data](mask_cubic.json),
[uniform-identity check](mask_cubic_identity.py), and
[identity receipt](mask_cubic_identity.json). Reproduction commands are

```
uv run --no-project --script experiments/rule30/local-manifold-coordinates/mask_cubic.py
uv run --no-project --script experiments/rule30/local-manifold-coordinates/mask_cubic_identity.py
```

The coefficient was extracted from the retained A_6/A_7 artifact by
fingerprinted reading. The only new realizability queries were the eight
specified corners at one center and one four-row affine-obstruction
query at a second center. Seven cubic-test rows and four no-`11` rows
passed independent numerical-rule replay. The two additional SMT
queries cross-check the newly proved local identities. No previous
census, symbolic expansion, or period-four experiment was rerun.

The LE/R1 ladders receive a proved supporting identity removing the
depth-eight cubic and a counterexample to the unrestricted no-`11`
affine mechanism. Both are exact results with written arguments. The
all-depth quadratic representation question was unresolved by this
depth-eight calculation. The subsequent
[depth-nine certificate](RESULTS-MASK-DEGREE-NINE.md#4-first-essential-cubic-an-exact-depth-nine-certificate)
refutes the unrestricted quadratic mechanism on actual driven masks,
making nine the first essential cubic depth. Finite-origin phase
classification remains open. No prize or existing open LE/R1/BWH+
obligation is marked solved.
