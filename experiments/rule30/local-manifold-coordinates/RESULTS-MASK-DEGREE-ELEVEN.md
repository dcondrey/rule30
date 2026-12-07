# Uniform removal of the depth-eleven quartic

Date: 2026-09-25.

## 1. Registered calculation and retained inputs

The input is the saved depth-nine expansion in `mask_degree_nine.json`.
The calculation extracts its `Z0*Z3*Z6` coefficient and transfers it to
the only possible depth-eleven quartic by the highest-index lemma. No
depth-ten or depth-eleven full expansion, seed census, old cubic search,
or previously checked depth-eight identity is to be recomputed.

The proposed removal uses the retained quadratic replacement for
`C2*Z0*Z3*Z6`, its time shift by three, and the retained all-gap zero-run
identity. Verify the new coefficient decomposition as an exact Boolean
polynomial identity, then cross-check the resulting quartic-to-cubic
identity on one free driven-right cone with ten center bits and ten
right seed bits. The written proof is the uniform argument; the new
solver query is a cross-check, not an exported proof certificate.

## 2. Index and witness-scope corrections

The retained essential depth-nine cube is

```text
C0...C9 = 0110010010,
Z0...Z8 = (a,0,0,b,1,0,0,c,0),
A9(0) = b+c+bc+abc.
```

Thus its essential interaction is `Z0*Z3*Z7`, not `Z0*Z3*Z6`:
`Z6` is identically zero on the certificate. The cube argument requires
even parity for all quadratic mask features, as well as the constant
and linear ones. Mask XOR alone only excludes an affine formula.

The proposed quartic-test center `01100110010` pins both `Z6` and `Z9`
to zero, since `C6=C9=1`. It cannot realize a cube varying those mask
coordinates. A depth-eleven reconstructed bit uses `C0...C11` and
`Z0...Z10`; the last center bit enters additively, so its choice does
not affect a cube parity test.

An odd output parity on a realizable affine four-cube is a valid
quartic obstruction. Even parity on one selected cube does not imply
a cubic bound on the entire realizable mask set. Conversely, eliminating
the unique quartic from a valid representation *does* prove such a bound.

## 3. The unique quartic coefficient comes from the saved depth-nine cubic

The retained spacing bound is `deg_Z A_k <= floor((k+1)/3)` for `k>=2`.
The highest mask coordinate `Z_(k-1)` enters alone. A quartic in `A11`
therefore uses four 3-separated indices from `0..9`, uniquely `0,3,6,9`.

In

```text
A11(0) = A10(1)+A10(0)+A9(0)+A10(0)*A9(0),
```

the first three summands have degree at most three. Any term containing
`Z9` in the product comes from the lone `Z9` term of `A10(0)`. The
deterministic distance-one/two reduction only removes mask indices;
when it removes one from a close pair it removes the larger index.
Consequently no other cubic support in `A9` can reduce to `0369` after
multiplication by `Z9`. The unique formal quartic coefficient is exactly
the saved coefficient of `036` in `A9`:

```text
K = C1+C2+C1*C2+C1*C4+C1*C2*C4+C1*C5+C2*C4*C5.       (1)
```

This extracts one coefficient from an existing artifact; neither
`A10` nor `A11` needs to be expanded.

## 4. An explicit cubic replacement, uniform in the center

Let `F_t` denote the retained quadratic polynomial satisfying

```text
F_t = C_(t+2)*Z_t*Z_(t+3)*Z_(t+6)                    (2)
```

on every actual right-compatible mask. Explicitly, put

```text
H_t = (1+C_(t+4))*(1+C_(t+5)),
D_t = (1+C_(t+6))*C_(t+5),
P_t = C_(t+1)*C_(t+2)*C_(t+4).

F_t = C_(t+1)*C_(t+2)*H_t*(1+C_(t+6))*Z_t*Z_(t+3)
      + P_t*(1+C_(t+3))*(Z_t*Z_(t+6)
                         + D_t*Z_t + D_t*Z_t*Z_(t+3)).       (3)
```

Equation (3) is the already proved
[depth-eight compatibility replacement](RESULTS-MASK-CUBIC.md#4-a-uniform-identity-removes-the-only-depth-eight-cubic),
translated in time. It has mask degree at most two, even though its
equal expression in (2) has degree three.

Set

```text
a=Z0, b=Z3, c=Z6, d=Z9,
U=1+C1+C1*C4+C4*C5,
H=(1+C4)*(1+C5).
```

The coefficient in (1) has the exact Boolean decomposition

```text
K = C2*U + C1*C4*C5 + C1*H.                         (4)
```

Multiply (4) by `abcd`. In its first term replace `C2*abc` by `F_0`.
In the second replace `C5*bcd` by `F_3`. In the third use

```text
H*b*c = H*(1+C6)*b,                                (5)
```

the retained zero-run identity for positions 3 and 6. This gives

```text
K*a*b*c*d = U*d*F_0 + C1*C4*a*F_3
            + C1*H*(1+C6)*a*b*d.                   (6)
```

Every summand on the right has mask degree at most three. Equations
(4) and (5), together with the retained identity (2), prove (6) for
every center and every actual right mask, uniformly under time shift.
No four-cube realizability assumption is needed.

**Theorem.** `A11(t)` admits a mask-degree-at-most-three representation
for every time and every actual right-compatible mask. The spacing
bound already gives this upper bound through depth ten. Therefore an
essential quartic cannot occur before depth twelve. If a finite first
quartic depth is denoted `d4`, then `d4>=12`; relative to the packing
threshold eleven, its delay is at least one. Existence at a later depth
has not been proved.

This establishes a genuine gap in attainment of the coarse packing
bound at eleven. It does not establish bounded mask degree at all
depths, or unbounded degree, or locate the first essential quartic.

## 5. Verification, scope, and retained next target

The checker `mask_degree_eleven.py` extracts (1) from the fingerprinted
saved depth-nine artifact, verifies (4) symbolically, constructs (6),
and verifies that the replacement has mask degree at most three. One
new generic driven-cone SMT query checks for a violation of (6); its
result is recorded in `mask_degree_eleven.json`. This is a check of the
new identity, not a rerun of either retained depth-eight identity query.

The written argument in sections 3 and 4 is the uniform proof. No full
depth-eleven polynomial expansion, 16-corner search, seed census, or
prize-problem computation is needed. Any realizable affine four-cube at
depth eleven has even output parity as a consequence of the theorem,
not as an inference from a failed search.

The degree here concerns spatial reconstruction as a function of the
mask at fixed center. It is not the seed-variable algebraic degree in
the PSI/BWH+ experiments; no reduction between those degree quantities
has been supplied. The finite-origin intersection, LE, R1, P1 and
BWH+/PSI remain unresolved. The next local degree question starts at
depth twelve and would require its own calculation and scope statement.

The later [depth-twelve cube audit](RESULTS-MASK-DEGREE-TWELVE.md) finds
two impossible corners in the proposed `03710` extension and removes its
quartic on that selected family. A general witness query times out;
the later [complete cubic-span certificate](RESULTS-MASK-CUBIC-SPAN.md)
then verifies a cubic representation at depth twelve for every actual
mask. That raises the lower bound on a first essential quartic to thirteen.
