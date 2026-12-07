# An exact cubic-surface lift and its assembly constraints

Date: 2026-09-24. A local arithmetic lift is proved. Its two proposed
extensions below fail exactly. No solution of P1, P2, or P3 follows.

There is a concrete connection between the Rule 30 gate and a cubic
surface: complement the bits, lift to integers, and the gate becomes a
Vieta involution. It preserves a polynomial in three coordinates. However,
the simultaneous Rule 30 update does not preserve that polynomial on its
spatial triples. The standard scalar cube extension is also inconsistent,
already modulo two. These distinctions are necessary before using
cubic-surface dynamics to study the center column.

## 1. Exact projection from an integer lattice system

Define an integer field on the original spacetime lattice by

\[
Y_i^{t+1}=1+Y_i^tY_{i+1}^t-Y_{i-1}^t,
\qquad Y_i^0=1-\mathbf1_{\{i=0\}}. \tag{1}
\]

Every finite-time value is an integer. The constant row one is fixed,
so finite propagation gives `Y_i^t=1` outside `[-t,t]`.
Let `y_i^t` be its residue modulo two and put `x_i^t=1+y_i^t` in F_2.
Then

\[
x_i^{t+1}=y_i^ty_{i+1}^t+y_{i-1}^t
=x_{i-1}^t+x_i^t+x_{i+1}^t+x_i^tx_{i+1}^t. \tag{2}
\]

Thus `x` is exactly the singleton Rule 30 diagram. In particular, its
center bit is

\[
c_t=1-(Y_0^t\bmod2). \tag{3}
\]

The parity projection is valid on every integer input triple, not only on
the eight Boolean triples. Integer values can leave `{0,1}` immediately;
they must not be identified with the original bits before projection.
This differs from a smooth extension which agrees with the Boolean gate
as a real-valued function at every Boolean vertex.

## 2. The local Vieta invariant

Set

\[
I(a,b,c)=a^2+b^2+c^2-abc-a-b-c,
\qquad V_a(a,b,c)=(bc+1-a,b,c). \tag{4}
\]

As a polynomial in `a`, `I` is

\[
a^2-(bc+1)a+(b^2+c^2-b-c).
\]

Its two roots at a fixed level sum to `bc+1`. Therefore exchanging the
roots gives the polynomial identities

\[
\boxed{I\circ V_a=I,\qquad V_a^2=\mathrm{id}.} \tag{5}
\]

The Jacobian determinant of `V_a` is `-1`. Cyclically permuting the
coordinates gives the two other Vieta involutions, also preserving `I`.
These are familiar constructions for generalized Markoff cubic surfaces;
see Gamburd, [Arithmetic and dynamics on varieties of Markoff type,
section 1.6](https://ems.press/content/book-chapter-files/33180?nt=1).
No equidistribution theorem from that literature is being asserted for
the Rule 30 center.

For a Rule 30 gate, take

    a=Y_(i-1)^t, b=Y_i^t, c=Y_(i+1)^t, d=Y_i^(t+1).

Equation (1) is `d=bc+1-a`, so the valid local relation is

\[
I(Y_{i-1}^t,Y_i^t,Y_{i+1}^t)
=I(Y_i^{t+1},Y_i^t,Y_{i+1}^t). \tag{6}
\]

The right side contains one new-time coordinate and two old-time
coordinates. It is not the invariant evaluated on three adjacent cells
of the new row.

### The geometry, including the singular background

The graph `h=I(a,b,c)` is a smooth three-dimensional manifold in real
four-dimensional space: the defining equation has derivative `-1` with
respect to `h`. A fixed level `I=h` is a real surface where its gradient
does not vanish. A four-coordinate graph does not make the full cellular
automaton a closed four-dimensional dynamical system.

All critical points of `I`, over either the real or complex numbers, are

\[
(1,1,1),\qquad
\text{the three permutations of }(-2,-2,5/2). \tag{7}
\]

Their levels are respectively `-1` and `23/4`.
For a proof, the gradient equations are

\[
2a=bc+1,\quad 2b=ac+1,\quad 2c=ab+1.
\]

Subtracting two equations gives `(a-b)(2+c)=0` and its cyclic analogues.
If all coordinates agree, `(a-1)^2=0`, giving `(1,1,1)`. If two differ,
the remaining coordinate is `-2`; the other two then have sum `1/2` and
product `-5`, so they are `-2` and `5/2`. This exhausts the cases.

In particular, the far-field background of (1) lies on the singular level
`I=-1`. It is not legitimate to assume every relevant fixed-level surface
is a smooth manifold. The graph with `h` included remains smooth.

## 3. The invariant does not pass to the simultaneous row update

At time zero the center triple is `(1,0,1)`, with `I=0`. Equation (1)
gives the exact first row

    Y_-1^1=0, Y_0^1=0, Y_1^1=2, and Y_i^1=1 otherwise.

Its center triple is `(0,0,2)`, with `I=2`. Thus even on the actual lifted
singleton orbit,

\[
I(Y_{-1}^{t+1},Y_0^{t+1},Y_1^{t+1})
=I(Y_{-1}^t,Y_0^t,Y_1^t)
\]

is false. This uses only the first three local updates, not an extrapolated
simulation. The invariant (6) is intact: its new triple at this gate is
`(0,0,1)`, whose invariant is zero. The failure comes from replacing the
other two coordinates simultaneously.

The most direct sum over spatial triples also fails. The finite sum

\[
E(Y)=\sum_{i\in\mathbb Z}\bigl(I(Y_{i-1},Y_i,Y_{i+1})+1\bigr) \tag{8}
\]

has `E(Y^0)=3` and `E(Y^1)=9`. Its nonzero summands at time one, from
left to right, are `1,1,3,3,1`. This refutes conservation of (8); it does
not rule out all nonlocal or time-dependent quantities on the lift.

Reducing (5) modulo two gives only

\[
abc=dbc, \tag{9}
\]

because `a^2=a` on F_2. When `bc=1`, the complemented gate fixes `a`;
when `bc=0`, both sides are zero. This is already contained in the local
Rule 30 gate. The mod-two reduction of this invariant does not add a new
constraint on its trajectories.

### Unbounded growth on a smooth surface can have periodic parity

There is an explicit control using the same cubic and involution. The
three-coordinate map

\[
T(a,b,c)=(b,c,1+bc-a) \tag{9a}
\]

preserves `I`, by (5) and its symmetry. Starting at `(0,1,1)`, it lies on
the smooth level `I=0` and produces the successive scalar coordinates

    0, 1, 1, 2, 2, 4, 7, ...

The integer orbit is unbounded. Once a triple satisfies `2<=a<=b<=c`,
its new coordinate obeys

\[
1+bc-a\ge1+2c-b\ge c+1.
\]

The triple `(2,2,4)` satisfies that premise, which persists under `T`.
But the parity triples form the exact closed cycle

    011 -> 110 -> 100 -> 000 -> 001 -> 011.

Thus the scalar parity sequence is `(01100)^infinity`, of density `2/5`,
despite unbounded integer height on a smooth invariant surface. This is
not the Rule 30 row update. It is a control against inferring aperiodicity
or balance from the surface invariant and unbounded growth alone.

## 4. The scalar cube extension fails, and parity rules out its lifts

Consider the specific proposed quadrilateral equation

\[
u_{12}=f(u,u_1,u_2),\qquad f(x,y,z)=yz+1-x. \tag{10}
\]

This treats the same scalar gate as a face rule. It is a proposed extension
of the algebra, not a geometric identification of the original spacetime:
the original three input cells lie in a single spatial row.

Assign `u=x`, `u_1=a`, `u_2=b`, `u_3=c` on the lower vertex and three
incident edges of a cube. The lower faces determine

\[
u_{12}=ab+1-x,\quad u_{13}=ac+1-x,\quad u_{23}=bc+1-x.
\]

The two upper-face constructions based at `a` and `b` give

\[
w_a=u_{12}u_{13}+1-a,\qquad
w_b=u_{12}u_{23}+1-b.
\]

Their difference factors exactly as

\[
\boxed{w_a-w_b=(a-b)\,[c(ab+1-x)-1].} \tag{11}
\]

With `(x,a,b,c)=(0,0,1,0)`, all three lower-face values are one, but
`w_a=2` and `w_b=1`. Their residues modulo two are different. Hence this
scalar rule is not consistent around a cube, over either the integers
or F_2.

There is a useful uniform consequence. Suppose a proposed scalar lift has
a state set `S`, a projection `pi:S -> F_2` attaining both bits, and a
face map `F:S^3 -> S` with the pointwise projection property

\[
\pi(F(X,Y,Z))=1+\pi(X)+\pi(Y)\pi(Z) \tag{12}
\]

for every input triple. If using this same face map on all six faces were
consistent around every cube, applying `pi` to the two upper outputs
would make the two binary upper outputs agree. The displayed binary
witness contradicts that. Thus no such pointwise lift can repair this
particular scalar cube extension.

This includes any integer-polynomial lift with the same parity rule on
all integer inputs. It does not exclude orientation-dependent face laws,
additional data altering the projection rule, restricted cube data, or
geometric representations which do not claim cube consistency. It is
also distinct from the atlas's previously tested Yang--Baxter completions.

## 5. Verification and the remaining research target

The [verifier](verify_vieta_lift.py) checks the involution and invariant
symbolically, the gradient equations and critical levels, all eight
Boolean gate projections against the numeric Rule 30 truth table, the
exact first-row failures, and the cube factorization and binary witness.
It also verifies the closed five-state parity cycle of the unbounded
same-surface control and the inequalities used in its growth proof.
It includes a perturbed local involution and an incorrect parity lift
which the checks must reject. The [output](verification.json) records the
exact values and source hash.

```sh
uv run --no-project python -B experiments/rule30/vieta-manifold-lift/verify_vieta_lift.py \
  --output experiments/rule30/vieta-manifold-lift/verification.json
```

There is no new long trajectory or repeated spectral test. The genuine
remaining possibility is a global argument on the integer lattice system
(1), with a proved implication for the parity observable (3). The local
cubic invariant alone does not supply one. Neither a bounded-dimensional
center recursion nor an asymptotic parity estimate has been obtained.
