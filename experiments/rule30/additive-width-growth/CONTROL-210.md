# A nonlinear control: interaction-width growth does not imply seed aperiodicity

Date: 2026-09-24. Exact control for the
[interaction-width theorem](RESULTS.md); no new simulation.

Rule 210 has the same strict growth of interaction width proved for
Rule 30, including abelian-group coefficients. Its singleton center is
nevertheless `1,0,0,0,...`. Thus even the strict growth theorem, rather
than merely absence of conserved quantities, is insufficient for P1,
P2, or a computational lower bound for the singleton trace.

## 1. The gate and its two boundary inputs

Over the Boolean field, Rule 210 is

```
f210(a,b,c) = a XOR c XOR (b AND c)
           = a XOR ((NOT b) AND c).
```

Its output-one neighborhoods are `001,100,110,111`, which give rule
number `2+16+64+128=210`. It is left-permutive, is nonlinear, and has
quiescent zero. Both ends of a nonzero finite row advance by one cell
per step: `f210(0,0,1)=f210(1,0,0)=1`.

## 2. The interaction-width proof still applies

For a density of canonical interaction width `m>=2`, prescribe the two
rightmost interior input bits to be zero. Given any desired middle
output word `v`, set recursively

```
x_(j-1) = v_j XOR ((NOT x_j) AND x_(j+1)),
j=m-2,m-3,...,1.
```

The output window is then

```
(F210 x)_[0,m-1] = (a XOR sigma, v, b),
sigma = (NOT x_0) AND x_1,
a=x_-1, b=x_m.
```

The widest-summand isolation and mixed-difference argument from the
Rule 30 proof now apply unchanged: interaction width increases by two.
This conclusion includes coefficients in an arbitrary abelian group.

For width one, the ordinary integer polynomial is

```
f210(a,b,c) = a+c-bc-2ac+2abc.
```

For `E(x)=sum_i c_i x_i`, the coefficient of `x_(i-1)x_(i+1)` is
`-2c_i`. If any such coefficient is nonzero, the new width is three.
If all `2c_i` vanish, the adjacent coefficient is `-c_i`, so the new
width is two. These are exactly the two width-one alternatives for
Rule 30. In particular Rule 210 also has no nontrivial conserved
finite-width local additive quantity of the stated kind.

## 3. Its singleton orbit is exactly the Rule 90 orbit

Suppose a row is supported on a single parity class of the spatial
lattice. Then `x_i x_(i+1)=0` at every site. The nonlinear term of
Rule 210 vanishes everywhere, leaving

```
(F210 x)_i = x_(i-1) XOR x_(i+1).
```

The result is supported on the opposite parity class. Induction from
the singleton therefore gives

```
F210^t(delta_0) = F90^t(delta_0), all t>=0.
```

For `t>0`, the full Laurent polynomial of that row is

```
(z+z^-1)^t = product_(k: bit_k(t)=1) (z^(2^k)+z^(-2^k))
```

over the Boolean field. Its constant coefficient is zero: the largest
selected power of two exceeds the sum of all the smaller selected
powers, so no choice of their signs sums to zero. The center is thus
one only at time zero. Its limiting density is zero and its positive-time
center query is constant.

## 4. What a Rule 30 argument must additionally use

For Rule 30, the singleton does not stay on this parity subspace:
the first row has support `{-1,0,1}`. In the decomposition into Rule 150
plus the adjacent-ones source, that source is mandatory at the left
edge after the first step, as established in the
[edge-source theorem](../../../docs/rule30/RESULTS-other/RESULTS-duhamel-left-edge-thue-morse.md).

The distinction is that the actual Rule 30 orbit keeps activating its
nonlinear term. The interaction-width theorem concerns the response to
arbitrary inputs and, as this control shows, does not by itself say how
that activation affects a designated trace. Nor does activity alone
exclude cancellation: the existing edge-wave analysis explicitly leaves
the endogenous residual unresolved.

Any inference from interaction-width growth to a Rule 30 prize therefore
requires additional information about the singleton orbit. This control
does not weaken the conservation-law theorem; it fixes its target scope.

## 5. Kernel verification

[Rule210SeedControl.lean](Rule210SeedControl.lean) proves the full-row
identity `F210^t(delta_0)=F90^t(delta_0)` for every natural time and the
positive-time center value. The proof uses parity support and reflection
symmetry, without sampling a finite trajectory. Lean 4.33.1 accepted the
file with no warnings, admissions, or additional axioms; the reported
dependencies are Lean's `propext` and `Quot.sound`. The initial center
value requires neither.

The [verification receipt](control210_verification.json) records the
checked file's SHA-256 and compiler result. This formalization covers
the all-time singleton control; section 2's interaction-width extension
remains a written proof.

## 6. The characteristic square fixes a positive-entropy subshift

Amendment: 2026-09-28. **Reset structure, positive-word degree and exact
finite-front growth do not exclude returning finite perturbations of a
periodic background or positive-entropy characteristic fixed rows.** The
following strengthens the same Rule 210 control; it is not a Rule 30
counterexample or a claim about its singleton center.

Use `(sigma x)_i=x_(i+1)` and put `H=sigma F210`. On full-line rows,

\[
(Hx)_i=x_i\oplus x_{i+2}(1\oplus x_{i+1}).                 \tag{1}
\]

All products and sums in the next calculation are Boolean. With
`(a,b,c,d,e)=(x_i,...,x_(i+4))`, two applications give

\[
\begin{aligned}
(H^2x)_i
 &=a+c(1+b)+(c+e(1+d))(1+b+d(1+c))\\
 &=a+e(1+d)(1+b).
\end{aligned}                                               \tag{2}
\]

The terms `c(1+b)` cancel, while `c(1+c)=d(1+d)=0`. Consequently
`Fix(H^2)` is exactly the shift of finite type forbidding the four-bit
words `0001` and `0101`: these are the two possibilities for
`(b,c,d,e)` with `b=d=0,e=1`.

Let `X` be the subshift in which any two zero sites are at distance at
least three, equivalently the words `00` and `010` are forbidden. For
every `x` in `X`, the two factors `1+x_(i+1)` and `1+x_(i+3)` cannot
both be one. Equation (2) proves `H^2x=x` at every site. Every arbitrary
bi-infinite concatenation of `111` and `011` belongs to `X`, and its
aligned length-`3m` blocks include `2^m` distinct words. Hence

\[
h_{\rm top}(\operatorname{Fix}(H^2))
 \ge h_{\rm top}(X)\ge\tfrac13
\quad\text{bits per spatial site}.                          \tag{3}
\]

Here `X` is a subset of `Fix(H^2)`; invariance of `X` under one `H`
step is neither asserted nor needed. The branching is recurrent, not
merely a heteroclinic bridge. In the three-bit overlap presentation of
`Fix(H^2)`, the words appended along the two return paths `1111` and
`0111` both start and end at vertex `111`. The second path has vertices
`111,110,101,011,111`; every traversed four-bit word avoids the two
forbidden words. These distinct return paths lie in one recurrent
component.

There is also a direct finite-perturbation certificate. Let
`r_i=1` for all `i`, and let `y` equal `r` except for one zero at `j`.
Then `Hr=r`. In (1) the only nonzero toggle for `y` occurs at `i=j-1`,
so `Hy` has zeros exactly at `j-1,j`. For this two-zero row, the only
nonzero toggle again occurs at `j-1`, restoring `y`. Thus

\[
H^2y=y,\qquad
\operatorname{supp}(y\oplus r)=\{j\},\qquad
\operatorname{supp}(Hy\oplus r)=\{j-1,j\}.                 \tag{4}
\]

This is a returning finite perturbation over the same spatially periodic
background on both sides.

## 7. The same two-bit front growth and a three-state reset action

Read past bits nearest the right boundary first, putting the first bit
at integer bit zero. The current boundary pair consists of its nearer
bit followed by its farther bit. Pairs `00,01,10/11` select states
`A,B,C`, respectively. Equation (1), followed by the boundary update
`(near,far) -> (input,near)`, gives

\[
A=(A,C),\qquad B=\operatorname{swap}(A,C),\qquad C=(B,C).
                                                               \tag{5}
\]

The two sections are listed in input order `0,1`; `swap` flips the
emitted root bit. A generator word acts chronologically from left to
right. After two input bits, the section depends only on those bits,
not on the starting state. In low-bit-first numeric order `0,1,2,3`,
the sections are `A,B,C,C`. Thus the blocked action is a binary
two-bit reset action.

For a nonnegative integer `x`, with zero continuation after its last
occupied bit, these maps have the exact formulas

\[
\begin{aligned}
A(x)&=x\mathbin{\mathrm{XOR}}
 ((x\ll2)\mathbin{\mathrm{AND}}\mathrm{NOT}(x\ll1)),\\
B(x)&=A(x)\mathbin{\mathrm{XOR}}1,\\
C(x)&=A(x)\mathbin{\mathrm{XOR}}2(1-(x\bmod2)).
\end{aligned}                                                 \tag{6}
\]

`NOT` denotes bitwise complement; the AND with `x<<2` makes the
result finite. The formulas for `B,C` change only the first two output
bits, as is also obtained directly from (5).

**All-length front statement.** If `x>=1` has highest occupied bit `b`,
then each of `A(x),B(x),C(x)` has highest occupied bit exactly `b+2`.
Indeed the new bit at `b+2` in `A(x)` is one: `x<<2` is one there,
`x<<1` and `x` are zero there, and all higher bits vanish. The boundary
corrections in `B,C` cannot change this bit because `b+2>=2`. Induction
therefore gives, for every positive word `w` of length `q`,

\[
\operatorname{highestbit}(w(x))=\operatorname{highestbit}(x)+2q
\qquad(x\ge1).                                                \tag{7}
\]

In particular, equal positive transformations have equal word length;
that length defines their positive-word degree. Every binary section
of a positive word of length `q` is again a positive word of length
`q`, by the ordered section composition rule and (5). The degree is
therefore preserved by sections. No claim about a signed-word normal
form is needed here.

For comparison, the original Rule 30 recursion is
`A=(A,C), B=swap(A,C), C=swap(B,C)`, as fixed in the
[automaton identification report](../../../docs/rule30/RESULTS-p3/RESULTS-p3-automaton-group-identification.md).
The sole table difference is Rule 30's additional root swap in state
`C`. The Rule 210 action retains reset structure, positive-word degree
and the exact two-bit front growth, yet (3)-(4) hold. These properties
alone therefore cannot prove zero entropy of Rule 30 characteristic
fixed sets or exclude returning finite perturbations over a periodic
background. An argument for Rule 30 must use an additional property of
its actual gate. The all-period Rule 30 question in the
[travelling-wave report](../travelling-wave-scope/RESULTS.md#6-a-finite-difference-pair-on-a-heteroclinic-bridge)
remains unresolved; no P1 conclusion follows.

## 8. Separate verification of the characteristic control

The standard-library
[characteristic checker](verify_control210_characteristic.py) compares
(1) with numbered Rule 210 on all eight neighborhoods and (2) with two
numbered-rule cone steps on all 32 five-bit words. It checks the complete
eight-edge boundary-state table, all 12 two-bit reset transitions, the
packed formulas on 32 directed finite inputs, and the two recurrent
return paths. All-zero, all-one and alternating backgrounds and the
single-zero perturbation are checked from the numbered rule. The local
zero-separation implication is checked on its complete five-bit domain;
the arbitrary-length entropy bound and front statement are the written
proofs above, not extrapolations from finite tests.

Run from the repository root:

```text
uv run --offline --no-project python experiments/rule30/additive-width-growth/verify_control210_characteristic.py
```

The default run is read-only and checks the separate
[characteristic receipt](control210_characteristic_verification.json).
Passing `--write` refreshes that receipt, including report and checker
hashes. This checker does not verify the earlier interaction-width
theorem or rerun the Lean singleton proof. The existing
`control210_verification.json` remains the receipt for that separate
kernel verification.
