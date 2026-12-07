# Mask degree at depth nine

Date: 2026-09-25.

## 1. Registered calculation and scope

The retained depth-six and seven expansions are inputs, not calculations to
repeat. The new calculation forms depths eight and nine using the same
deterministic pin and distance-one/two product reduction. It extracts the
depth-eight coefficients of `Z0*Z6` and `Z3*Z6`, and specializes the saved and
new formulas to the prescribed center `01000...`. This tests the proposed
coefficient equality without a seed or center census.

Any residual cubic in this representation is not yet an essential cubic:
additional identities on right-realizable masks can change coefficients and
remove terms. The retained uniform depth-eight cubic replacement will also be
applied before interpreting depth-nine terms. If a nonzero cubic remains, a
separate, explicitly specified realizability calculation is needed to refute
degree two. No retained affine scan, depth-eight cube, or no-11 witness search
is to be repeated.

For the second proposed center prefix `0110110`, an extension by zeros is a
specific prescribed center; the seven supplied bits alone do not specify a
depth-nine reconstruction. No finite-origin or LE conclusion follows from a
driven-right calculation alone.

**Registered realizability query.** After the general depth-nine expansion,
test eight driven-right cones sharing a free ten-bit center prefix. Require
their nine-bit masks to form an affine three-dimensional cube, and the XOR
of their reconstructed depth-nine bits to be one. A satisfying assignment
is a quadratic obstruction, since every degree-at-most-two polynomial sums
to zero over such a cube. Replay any witness using the numerical Rule 30
truth table. An UNSAT or timeout result alone is not an all-mask quadratic
theorem. This is one symbolic existential query, with a 60-second solver
limit, not an enumeration of centers or seeds.

## 2. The proposed depth-eight coefficient equality is false

In the retained deterministic reduction, the new full depth-eight expansion
has 382 monomials, including the previously known removable cubic. Write
`Kij` for the coefficient of `Zi*Zj` in that specified representation. Then

```text
K06 = C1*C2*C3 + C1*C4 + C2*C4 + C1*C3*C4 + C2*C3*C4
      + C1*C2*C3*C4 + C1*C5 + C3*C5
K36 = C1 + C0*C1 + C0*C1*C2.
```

For `C=01000...`, these are respectively **0 and 1**, so the equality already
fails at the proposed test center. Coefficients in a chosen representation
are not invariant under all right-compatibility identities. The failure of
this equality alone does not prove an essential cubic.

At depth nine the 3-separated triples in the nonlinear index range `0..7`
are `036`, `037`, `047`, and `147`. In particular, a cubic involving `Z7`
can arise from the linear highest variable in `A8` times a quadratic in
`A7`; neither quadratic factor needs to contain `Z7`. Products between
linear and quadratic parts cannot be discarded. The new raw depth-nine
expansion has 999 monomials and the four cubic coefficients are

```text
036: C1 + C2 + C1*C2 + C1*C4 + C1*C2*C4 + C1*C5 + C2*C4*C5
037: C1 + C1*C2 + C2*C4 + C1*C5 + C2*C6
047: C1*C2 + C3 + C1*C3 + C2*C3
147: C0 + C0*C2 + C2*C3 + C0*C2*C3.
```

The complete formulas, and a second representation obtained by applying
the retained depth-eight cubic removal before taking the next step, are
in `mask_degree_nine.json`. Neither representation by itself is a lower
bound on degree.

## 3. Why the two-zero-run example cannot expose a cubic

**Zero-run count bound (corollary of the retained all-gap identity).** Fix
the center. Any monomial in the reconstructed mask prefix can retain at
most one mask factor from each zero-run intersecting that prefix: factors
at center ones vanish, and a product within one zero-run equals its
earliest factor. Thus the number of such runs is an upper bound on mask
degree, at every depth. This is a consequence of the existing zero-run
lemma, not a new finite-origin theorem.

The full prescribed center `01000...` has only two zero-runs. It therefore
admits degree at most two at every depth, including ten. Computing one
more depth for this center cannot test a general quadratic conjecture.
After the full zero-run reduction, the saved and new formulas give

```text
A6 = Z4 + Z5 + Z0*Z4
A7 = 1 + Z0 + Z5 + Z6 + Z0*Z3 + Z0*Z5
A8 = Z0 + Z4 + Z7 + Z0*Z5
A9 = Z4 + Z5 + Z8 + Z0*Z3 + Z0*Z6 + Z0*Z7.
```

For comparison, the zero extension of `0110110` gives, after pin and
zero-run reductions,

```text
A9 = Z6 + Z0*Z6 + Z0*Z3*Z6 + Z8.
```

Its displayed cubic is removable: the retained depth-eight compatibility
identity specializes here to `abc=ac+a+ab`, with `a=Z0`, `b=Z3`, `c=Z6`.
Hence `A9=Z6+Z0+Z0*Z3+Z8` on actual masks for this prescribed center.
The quadratic conclusion in these two examples is valid; the proposed
intermediate formulas and general cancellation argument are not.

## 4. First essential cubic: an exact depth-nine certificate

**Theorem.** On actual right-realizable masks, local reconstruction first
requires mask degree three at depth nine. In particular, the unrestricted
all-depth quadratic reconstruction conjecture is false.

**Certificate.** Fix the ten-bit center prefix

```text
C0...C9 = 0110010010.
```

All eight masks

```text
Z0...Z8 = (a,0,0,b,1,0,0,c,0),   (a,b,c) in {0,1}^3
```

are realizable. Their reconstructed initial bit is exactly

```text
B9 = A9(0) = b + c + b*c + a*b*c.
```

Here are finite right seeds, in position order `1..9`, realizing every
corner. Unlisted right positions start at zero.

| a | b | c | Mask | Right seed | B9 |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 000010000 | 000001001 | 0 |
| 0 | 0 | 1 | 000010010 | 000000000 | 1 |
| 0 | 1 | 0 | 000110000 | 011101001 | 1 |
| 0 | 1 | 1 | 000110010 | 010001001 | 1 |
| 1 | 0 | 0 | 100010000 | 111110010 | 0 |
| 1 | 0 | 1 | 100010010 | 111100110 | 1 |
| 1 | 1 | 0 | 100110000 | 100010010 | 1 |
| 1 | 1 | 1 | 100110010 | 100101001 | 0 |

The complete finite initial rows, including the reconstructed left bits,
are recorded in `mask_degree_nine_cube.json`. Each row was independently
evolved by the numerical Rule 30 truth table and reproduces all ten center
bits and all nine mask bits.

Every constant, linear, or quadratic polynomial in the nine mask bits
restricts to degree at most two in `a,b,c`. Its XOR over the eight corners
is therefore zero. The eight `B9` values above XOR to **one**. Consequently
no quadratic formula agrees on this realizable cube, regardless of further
right-compatibility identities. This is an obstruction on actual masks,
not a residual monomial in an incomplete reduction.

The retained packing bound gives degree at most three at depth nine. The
retained depth-eight identity gives degree at most two through depth eight,
uniformly in the center. These upper bounds and the certificate prove the
claimed first depth and exact degree for this local reconstruction class.

The relevant nonlinearity spans three zero-runs. The cube fixes `Z4=1`
but varies the activation at `Z3`; it fixes `Z6=0` but varies activation
at `Z7`. The delayed activation in the third run avoids the missing corner
that removed the earlier `Z0*Z3*Z6` candidate.

## 5. Extension to one complete prescribed center and mask cube

The obstruction can also use complete masks with one common infinite
prescribed center, rather than only a common finite center prefix. Keep
`C0...C8=011001001` and prescribe `C_t=1` for every `t>=9`.

The eight right seeds in section 4 still give the same first nine mask
bits, since those bits depend only on `C0...C8` and the seed. Every later
mask bit is zero because the center is one. Thus the eight *entire masks*
are exactly the cube of section 4 followed by zeros forever.

Changing `C9` from zero to one toggles `A9(0)` and leaves `A1(0)` through
`A8(0)` unchanged, by triangular coding. The new output is therefore

```text
A9(0) = 1 + b + c + b*c + a*b*c.
```

Its eight-corner XOR is again one. Even allowing later mask coordinates
cannot supply a quadratic representation on this complete driven-mask
cube: all of those coordinates vanish. The changed finite-row witnesses
are recorded in `mask_degree_nine_certificate.json` and have also been
replayed through time nine.

**Scope boundary.** The full prescribed center extends the driven right
half for each finite right seed and reconstructs an initial left half,
which need not have finite support. The finite full-row witnesses share
only the ten-bit center prefix, not a proved infinite trace. Consequently
this refutes quadratic reconstruction on `beta_C(Fin)` but does not
classify `alpha_C(Fin) intersect beta_C(Fin)`, prove LE or R1, or construct
an LE counterexample.

## 6. Verification and reduction-ladder consequence

`mask_degree_nine.py` reads the retained depth-six/seven formulas and forms
only the new depth-eight/nine expansions. `mask_degree_nine_cube.py`
performs one new existential SMT query at depth nine; it returns SAT with
the explicit certificate above. The solver is only a witness finder.
`verify_mask_degree_nine.py` verifies the saved witness without repeating
the solver query, replays 16 finite rows using the numerical rule table,
and checks all 46 constant/linear/quadratic feature parities. It also
checks both new symbolic representations on the certificate.

The written cube-parity argument and finite row replays establish the
obstruction. No exported SMT proof or proof-assistant verification is
claimed. No old census or retained depth-eight/no-11 search was rerun.

The all-depth quadratic reconstruction mechanism is closed as **refuted**
in its unrestricted driven-mask scope. The LE and R1 nodes remain
conjectured. An all-depth degree upper bound of two is no longer a live
target on `beta_C(Fin)`; finite-origin restrictions or genuinely nonlinear
phase structure are necessary for further work in this lane. No result
here bounds degree at all depths or proves it unbounded.

The subsequent [depth-eleven quartic removal](RESULTS-MASK-DEGREE-ELEVEN.md)
proves a uniform cubic representation through depth eleven by replacing
the unique quartic candidate with lower-degree terms. An essential
quartic, if one exists, must first occur at depth twelve or later.
