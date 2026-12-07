# Rule 22: an exact sparse-sector reduction and a randomness-proof correction

Date: 2026-09-24. **No solution to Rule 30 P1, P2, or P3.**

The [Rule 22 comparison paper, v1](https://arxiv.org/html/2604.00165v1)
asserts that Rule 22 is permutive in every argument and uses a dependent-XOR
lemma in its ensemble argument. Both assertions are false. The stated
fair-marginal theorem for left-permutive rules is nevertheless true; the
repository already contains a stronger correct theorem. The support
recurrence also has an exact proof, through a sparse invariant subspace.

This note supplies that proof and identifies the term that breaks its
two-step evolution law for Rule 30. It does not extend the prior support,
compression, Mersenne-support, or statistical experiments.

## 1. Two elementary corrections

Use the convention `(F x)_i = f(x_(i-1),x_i,x_(i+1))`. Over the Boolean
field,

```
f22(a,b,c) = a + b + c + abc,
f30(a,b,c) = a + b + c + bc.
```

Here and below addition in Boolean formulas is XOR. Rule 22 outputs one
exactly when one input is one. In particular,

```
f22(0,1,1) = f22(1,1,1) = 0.
```

It is not left-permutive. Symmetry gives the corresponding failures in the
other two arguments. For three independent fair inputs its output has
probability `3/8` of being one. Thus even the first-step fair-marginal claim
fails for Rule 22 under independent fair initial conditions.

Also, if `X` is a fair bit and `Y=X`, then `X XOR Y=0` almost surely.
Fairness of one summand does not imply fairness of their XOR when the
summands can be dependent.

For a genuinely left-permutive rule, there is a correct proof using the
initial leftmost causal input. For every `t>=1`,

```
(F^t x)_0 = x_-t XOR H_t(x_(-t+1),...,x_t).
```

To see this, follow the unique fastest path from `(0,-t)` to `(t,0)`.
At each gate this input arrives through the left argument; the other
arguments have initial causal intervals strictly to its right. Composing
these gates preserves dependence on `x_-t` as one XOR summand.

Fix any entire nonnegative initial half. If the negative initial bits are
independent and fair, then the center bits at times `1,2,...` are independent
and fair: the map from `(x_-1,...,x_-n)` to the first `n` positive-time
center bits is triangular with diagonal coefficients one, hence bijective.
This is the existing [boundary-ensemble theorem](../RESULTS-other/RESULTS-boundary-ensemble-transfer-obstruction.md),
not a new randomness result. The lone seed fixes every negative initial
bit, so it supplies none of these independent inputs. The same theorem
holds for Rule 90, whose lone-seed center is eventually zero. It therefore
cannot settle either Rule 30 P1 or P2 by itself.

## 2. An exact sparse invariant subspace for Rule 22

For any two-sided Boolean sequence `z`, define `E_r(z)` by

```
E_r(z)_(4j+r) = z_j;
E_r(z)_i = 0 when i is not congruent to r modulo 4.
```

The subscript `r` may be any integer, with the indexing retained as written.
Define `(D z)_j = z_j XOR z_(j+1)`.

**Proposition.** For every sequence `z`, finite or infinite,

```
F22^2 E_r(z) = E_(r+2)(D z),
F22^4 E_r(z) = E_r(F90 z),
(F90 z)_j = z_(j-1) XOR z_(j+1).
```

**Proof.** One step replaces each occupied position `4j+r` by its three
positions `4j+r-1,4j+r,4j+r+1`. These triples do not overlap. All three
values in this triple equal `z_j`; the separating position `4j+r+2` is zero.

On the second step the neighborhoods at positions `4j+r-1,4j+r,4j+r+1`
are respectively

```
(0,z_j,z_j), (z_j,z_j,z_j), (z_j,z_j,0).
```

Each has Rule 22 output zero. At `4j+r+2`, the neighborhood is
`(z_j,0,z_(j+1))`, whose output is `z_j XOR z_(j+1)`. This proves the first
identity for every index, without a finite-size assumption.

Applying the identity twice gives `E_(r+4)(D^2 z)`. Since
`(D^2 z)_j=z_j XOR z_(j+2)`, its value at `4k+r` is
`z_(k-1) XOR z_(k+1)`, proving the second identity. QED.

The image of `E_r` is consequently invariant under four Rule 22 steps,
and the restriction is conjugate to Rule 90. This is an exact symbolic
subspace, not an assertion of a smooth invariant manifold or a continuum
limit. No novelty claim relative to the wider Rule 22 literature is made.

## 3. The support formula follows for all times

For a finite row let `P(w)` be its full Laurent support polynomial over
the Boolean field. On a row supported on one residue class modulo four,
the preceding proof says that two Rule 22 steps multiply `P(w)` by
`w^-2+w^2`. The output is again supported on one residue class modulo four,
so the calculation can be iterated. From the lone seed,

```
P_(2k)(w) = (w^-2+w^2)^k
         = w^(-2k) product_(h: bit_h(k)=1) (1+w^(4*2^h)).
```

All subset exponents in the product are distinct. Equivalently,

```
supp(F22^(2k) delta_0) = {-2k+4j : j is a bitwise subset of k}.
```

Therefore the full support has `2^popcount(k)` elements. One more step
thickens these separated positions into disjoint triples, giving
`3*2^popcount(k)` elements at time `2k+1`.

For `k>0`, the even support does not contain zero. Indeed, an exponent
zero would require `j=k/2`; if `k` is odd this is not integral, while for
even positive `k`, the lowest one-bit of `k/2` is absent from `k`. Since
the even support contains only even positions, its thickening also cannot
contain zero. Symmetry then gives the right-half cardinality

```
|S_1| = 2;
|S_m| = 2^(popcount(floor(m/2))-1) * 3^(m mod 2),  m>=2.
```

This proves the corrected formula already used by
[support_state_probe.py](../../../experiments/rule30/support_state_probe.py).
The printed formula in the comparison paper counts the full support,
whereas its set definition selects the right half.

The same product identity proves the previously tested recurrence:
odd steps thicken the right-half support (with nonnegative positions
retained), and `S_(2k)=2*{r in S_k : r=k modulo 2}`. For even `k`, this
is the Frobenius identity `P_(2k)(w)=P_k(w^2)`. For odd `k`, retaining
the odd positions of each triple and then doubling them produces the two
factors `w^-2+w^2` and `P_(k-1)(w^2)`, whose product is `P_(2k)(w)`.

## 4. The exact term that obstructs transfer to Rule 30

The difference of the two local rules is

```
f30(a,b,c) XOR f22(a,b,c) = (1+a)bc.
```

It is the indicator of the neighborhood `011`. No such neighborhood
occurs in `E_r(z)`, so the first steps of both rules agree. In the resulting
row of separated triples, `011` occurs precisely at the left end
`4j+r-1` of a triple with `z_j=1`. Consequently,

```
F30^2 E_r(z) = E_(r+2)(D z) XOR E_(r-1)(z).
```

The two terms occupy disjoint residue classes. For every nonzero `z`, the
second term prevents the Rule 22 two-step reduction from being a Rule 30
identity. For nonzero finite `z`, both terms are nonzero: `D z=0` would
force `z` to be constant, hence zero. The Rule 30 row then occupies two
residue classes, so the hypothesis needed to iterate the sparse Rule 22
calculation no longer holds. The infinite constant-one sequence is an
exception to this last two-class statement, since its `D z` vanishes.

Leaving a subspace after two steps alone would not exclude returning after
four. The proposed four-step Rule 90 identity also fails, as direct local
evaluation of the lone seed shows:

```
Rule 30 supports:
t=0: {0}
t=1: {-1,0,1}
t=2: {-2,-1,2}
t=3: {-3,-2,0,1,2,3}
t=4: {-4,-3,0,4}.
```

By contrast, `E_0(F90 delta_0)` has support `{-4,4}`. This is a
counterexample to that particular conjugacy, not to all geometric
representations or renormalizations of Rule 30.

## 5. Scope and retained evidence

The all-time support statement above rests on the symbolic proof, not a
longer simulation. Existing recurrence and cardinality checks in
[test_support_state_probe.py](../../../experiments/rule30/test_support_state_probe.py)
were not rerun. The prior
[Mersenne-support comparison](../RESULTS-p2/RESULTS-p2-mersenne-and-walsh-20260909.md)
already rejects the proposed transfer from full-row counts to center
density; its measurements are retained without extension.

For the wave/manifold direction, the useful distinction is exact
invariance plus an observable correspondence. Rule 22 has both here:
the sparse subspace is invariant at the stated time scale, and its
coarse cells evolve by Rule 90. Rule 30 fails these specific identities.
An alternative invariant structure or a bound controlling its extra term
along the actual seed orbit remains unproved.
