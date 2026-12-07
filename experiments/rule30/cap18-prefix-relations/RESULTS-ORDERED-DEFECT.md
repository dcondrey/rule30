# An exact ordered-defect representation of capacity-18 family 34

Status: **written all-depth identities and sharp support theorem**, with an
independent closed Mealy certificate for the elementary defect. The failed
seam transfer has a correction of order four supported on two temporal
pairs. Repeated transfer requires an ordered interval of conjugate
corrections whose exact support depths grow without bound.

This is a family-specific dictionary into an ordered-defect problem. The
general usefulness and limitations of defect normal forms are already
retained in the P3 program; they are not new claims here. No uniform
mortality, repeat bound, or fast evaluation of the interval is established.

## 1. Column actions and the exact elementary correction

All products below use ordinary composition, with the rightmost map applied
first. Temporal pair `x_j=2u_j+v_j`, indexed from `j=0`, is the input letter
of a vertical column automaton. Its minimized state is `(a,c)`, with
`c=previous OR b`. The map `F_(a,c)` reads a pair `(u,v)`, emits

```text
V = v XOR c,
U = u XOR (V OR a),
```

and changes its state to `(U,u OR V)`. This is exactly the retained
eight-state spatial-letter machine after identifying states with the same
`a` and `previous OR b`; no temporal input is discarded.

Write

```text
A = F_(0,0),     B = F_(0,1),     D = F_(1,1),
S = A^2 B,      E = D^-1 B^-1 A B.
```

These letters denote temporal-column automorphisms, not the similarly named
original binary maps in the P3 reports. A repeated spatial `0` acts as `A`,
a repeated spatial `2` acts as `D`, and the seam `100`, entered with original
high bit one, acts as `S`.

**Exact two-pair seam defect.** For every infinite temporal input,

```text
E(x0,x1,x2,...) = ((x0+1) mod 4, x1 XOR [x0<2], x2,...).       (1)
```

In particular `E` has order exactly four, and

```text
A S = S D E.                                                (2)
```

The initial original high bit is unchanged by the correction. Equation (2)
therefore states the precise repair of `Phi_1000=Phi_2100` on its required
high-bit-one slice, retaining every temporal depth.

**Proof of (1).** An inverse letter presented with output `(U,V)` emits

```text
u = U XOR (V OR a),
v = V XOR c,
```

and changes state to `(U,u OR V)`. On common output pairs, all four inverse
initial states coincide after two pairs. Let `tau` flip the low bit of the
first pair, let `H=A^-1`, and put `Q=D^-1 A`. The inverse equations give the
complete maps

```text
B^-1 A = tau,
Q(x0,x1,tail) = ((x0-1) mod4, x1 XOR [x0 even], tail),
H tau H^-1(x0,x1,tail)
    = (x0 XOR3, x1 XOR [x0 in {0,3}], tail).
```

For the last identity, flipping the first input low bit before `H` changes
both bits of its first output pair, changes the next low bit exactly when
the original first high bit is zero, and changes no later coordinate.
In the output coordinates that condition is equality of the first two
bits. Thus all three displayed identities include the entire tail.

Substituting `D^-1=QH` and `B^-1=tau H` gives
`E=Q H tau H^-1 tau`. The first digit is incremented modulo four. The next
low bit changes on the symmetric difference of `{1,2}` and `{0,2}`, which
is `{0,1}`; every other coordinate is fixed. This is (1). Four iterations
cycle the first digit once and flip the second low bit twice, proving
order four. Equation (2) follows from `AB=BDE` and `S=A^2B`.

## 2. The full family is one power and an ordered interval

Define

```text
E_j = D^-j E D^j,                     j >= 0.
```

**Exact all-parameter interval identity.** For all independent integers
`a,b>=0`,

```text
A^b S D^a = S D^(a+b) E_(a+b-1) ... E_(a+1) E_a.             (3)
```

The interval is the identity when `b=0`. This is equality of complete
column operators on the original-high-bit-one slice, not merely equality
of finite sampled histories.

**Proof.** Equation (2), iterated `b` times, gives
`A^b S=S(DE)^b`. The elementary product identity
`(DE)^b=D^b E_(b-1)...E_0` preserves the indicated order. Moving the final
`D^a` to the left conjugates each `E_j` into `E_(a+j)`, proving (3).

The actual fixed prefix `30322` has operator `P=D^3 B D`, acting on the
zero temporal column, and the suffix `32` has operator `R=D^2`. Consequently
the full endpoint `30322 (2)^a 100 (0)^b 32` has temporal column

```text
R S D^(a+b) E_(a+b-1) ... E_a P(0).                         (4)
```

The fixed input ray is exactly

```text
P(0) = 100(3322)^infinity.                                  (5)
```

A finite closed cycle of the prefix cascade proves (5); it is not a
guess from an observed prefix. The complete column in (4), followed by the
existing chronological birth-suffix/terminal-signature test, retains all
future guards and scalars. Formula (4) does not justify testing only its
latest pair or dropping the changing birth suffix.

## 3. Sharp support of the transported corrections

A complete column automorphism has support depth at most `m` here if it
fixes every pair with index at least `m`, on every infinite input. The
automorphisms are causal, so their modified prefix depends only on the
input prefix of the same length.

**Sharp support theorem.** For every `j>=0`, `E_j` has order exactly four
and support depth exactly `j+2`. At its last possibly changed pair, only
the low bit can change. In particular, all the `E_j` are distinct.

**Proof of the upper bound.** Put `K=D^-1`. Away from its initial boundary,
the inverse acts on an input `(U_i,V_i)` by

```text
u_i = U_i XOR (V_i OR U_(i-1)),
v_i = V_i XOR (V_(i-1) OR (U_(i-1) XOR U_(i-2))).            (6)
```

The first formula holds for `i>=1`, and the second for `i>=2`.
Suppose two inputs agree after index `r>=1` and have the same high bit at
index `r`. Equation (6) shows that their images agree after index `r+1`
and have the same high bit at `r+1`. This holds on arbitrary common tails.
Apply it to `x` and `E_j x`, then conjugate by `K`: since
`E_(j+1)=K E_j K^-1`, the depth grows by at most one and its last change
remains low-only. Equation (1) supplies the base depth two.

**Proof of sharpness.** Let `z=0^infinity` and `w=11 0^infinity=E z`.
The exact boundary calculation is `Kz=31 0^infinity`. If a finite input
has last nonzero pair at index `r>=1` and that pair is `1`, (6) gives a new
last pair `1` at `r+1` and zeros beyond it. Therefore, for `j>=1`,
`K^j z` ends at pair `j`, whereas `K^j w` ends at pair `j+1`. Moreover,

```text
E_j(K^j z) = K^j(E z) = K^j w.
```

The pair `j+1` really changes, proving exact depth `j+2`; `j=0` follows
directly from (1). Order four is preserved by conjugation.

**Scope of finite-phase exclusion.** No finite set of complete column
correction maps can contain `E` and be closed under `g -> D^-1 g D`.
It would have to contain the infinitely many distinct `E_j`. This excludes
a particular finite-action repair of the failed seam relation. A finite
state with a decoder that also depends on the unbounded index, or a quotient
defined only on actual-prefix histories, has different hypotheses.

The distinction already matters in a small exact control: `E_6` has global
support depth eight, but on the actual ray (5) its last changed pair has
index three. The depth-eight action and the support theorem certify that
all later pairs agree. Thus global support growth cannot be substituted for
a growth or distinguishability theorem on the actual family input.

## 4. Existing normal forms and the remaining construction

The retained
[P3 automaton-group normal form](../../../docs/rule30/RESULTS-p3/RESULTS-p3-automaton-group-identification.md)
already uses finite boundary permutations and their conjugates. Its
[balanced-defect theorem](../../../docs/rule30/RESULTS-p3/RESULTS-p3-balanced-defect-normal-form.md)
also proves exact growing support for a different recursively defined
commutator family, and provides a compact evaluator for that family.
Those results prevent interpreting generic defect growth as a new mechanism
or as a computational lower bound.

The distinct result here is the exact dictionary (1)--(5) for the previously
unreduced family-34 seam, including its fixed actual input and the correct
order and endpoints of the interval. Its conjugates are not the balanced
commutators from the P3 report, so that report's compact evaluator cannot
be applied without a further identity. The minimal elementary repair has
been found, and the complete-action finite-phase variant has been rejected.

The next mathematical obligation is to control the ordered interval in (4)
on (5), together with the chronological guard signature. An algorithm may
count repeated squaring or an encoded interval cheaply only after proving
an exact construction and charging the actual operand sizes, evaluations,
and decoding. The present formulas supply no such bound. Mortality remains
open uniformly in `a,b`; an arbitrary fixed-depth computation does not
decide it.

## 5. Independent verification

The elementary identity (1) has a complete product certificate with
14 vertices and 56 labeled edges. Each vertex compares the four-letter
expression `D^-1 B^-1 A B` with the explicit two-pair machine; all outputs
agree and the product is closed. Induction proves agreement on every
finite input and hence every infinite temporal column.

The independent checker reconstructs each inverse by inverting the retained
eight-state letter permutation, without importing the new producer. It
checks every product edge and reachability, the full order-four permutation,
the prefix cascade cycle, 1,024 finite orientation controls for (3) against
the opposite-loop-order column engine, and 13 witnesses for the written
support theorem. The finite witnesses check the implementation; equation
(6) and the preceding proof establish the unbounded theorem.

```sh
uv run --no-project python experiments/rule30/cap18-prefix-relations/build_defect_relation.py
uv run --no-project python experiments/rule30/cap18-prefix-relations/verify_defect_relation.py
```

Artifacts are [defect_relation.json](defect_relation.json) and
[defect_verification.json](defect_verification.json). These are a written
proof and exact finite closed certificate, not a Lean formalization.

## 6. Constant targets cannot be reached with negative integer parameters

One possible use of (4) is to allow integer parameters of either sign.
At every finite temporal depth the letter actions are permutations of
power-of-two order, so integer exponents have nonnegative representatives.
An infinitely guarded virtual column would therefore give genuine finite
endpoints surviving every prescribed finite horizon, even though no single
finite endpoint need survive forever. The proposed constant-tape instance
of this construction has an exact obstruction.

**Constant-target obstruction for finite signed column words.** Neither
`T0=(03)^infinity` nor `T1=(30)^infinity` equals `W(0)` for any finite signed
word `W` in the four column-letter automorphisms. Consequently no integer
pair `a,b`, of either sign, makes (4) have constant future scalar tape zero
or one.

**Proof.** Put `H=A^-1` and call a temporal column finite if it is eventually
zero. The inverse local formula (6), with the appropriate initial boundary,
shows that `H` fixes zero and sends finite columns to finite columns. If two
inputs agree after pair `m-1`, their images under `H` agree after pair `m+1`.
Thus `H^N Q H^-N` is finitary whenever `Q` is finitary and `N>=0`.

For each letter state `s`, put `Q_s=F_s^-1 A`. The two-output synchronization
proved in section 1 gives support depth at most two for `Q_s`, on every
input. Moreover `F_s^-1=Q_s H` and `F_s=H^-1 Q_s^-1`.
Let `V_N` be the set of columns `x` for which `H^N x` is finite.
Each `Q_s` and its inverse preserves `V_N`, since its conjugate by `H^N`
is finitary. The inverse letter `F_s^-1` therefore preserves `V_N`, and
the forward letter `F_s` maps it into `V_(N+1)`. Starting at zero proves
that `W(0)` lies in some `V_N`; the number of forward letters in `W`
is a sufficient choice of `N`.

In contrast, direct substitution in (6) shows that `H` exchanges the
eventual tails `03` and `30`. Boundary effects remain within a finite prefix
at each fixed iterate. Neither `H^N T0` nor `H^N T1` is finite for any
`N`, proving the orbit obstruction.

Finally these targets are precisely the two constant-tape terminal
signatures. For tape zero, after `j` successful updates the birth suffix
is the alternating `0,3` word of length `j` ending in `3`. The incoming
bulk pairs `0,3,0,3,...` scan it to an alternating word ending in `0`,
pass the scalar-zero guard, and append `3`. This proves the claim by
induction, starting with the empty suffix. For tape one, the suffix after
`j>=1` updates is an alternating word of length `j-1` ending in `3`,
followed by `2`. The incoming pairs `3,0,3,0,...` scan it to the next
alternating prefix ending in `3`, pass the scalar-one guard, and append
`2`. The signature theorem's uniqueness completes the identification.

The retained
[constant-episode bounds](../../../docs/rule30/RESULTS-other/RESULTS-variable-length-episode-composition.md#5-a-stronger-uniform-bound-on-each-episode)
already exclude infinite constant tapes for physical finite frontiers.
They do not directly apply to negative exponents, which need not represent
a physical frontier. The new scope here is the finite signed column-word
orbit. Its proof uses the same finite-defect localization principle as the
retained P3 normal form; no new general automaton-group classification is
claimed.

The verifier additionally checks all four depth-two boundary permutations
on 1,024 finite completions and both 24-symbol constant signatures against
the independent retained signature constructor. The all-length result
comes from the written orbit and birth-suffix proofs. This obstruction
does not exclude nonconstant infinite guarded tapes or noninteger 2-adic
parameters. Those remain the exact open alternatives to this construction.
