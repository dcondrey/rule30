# Reduced section lifts and a quantitative kernel bound

Date: 2026-09-27. **Written all-depth bound; independently verified local
identities.** Let beta be the real root greater than one of
`beta^3=beta+2`, so `beta=1.5213797068...`. The original carry action has
degree-zero comparison diameter `D_n^0=O(beta^n)`. This improves the
retained `5^ceil(n/2)` estimate. It does not prove polynomial diameter,
orbital growth, or an actual-singleton kernel premise.

## 1. Domain and prior interfaces

All products below use ordinary composition: the rightmost factor acts
first. The original binary generators are

```text
A=(A,C),       B=swap(A,C),       C=swap(B,C).
```

The [reset-group theorem](../../../docs/rule30/RESULTS-p3/RESULTS-p3-automaton-group-identification.md#2-a-direct-specialization-with-an-explicit-finite-localization)
supplies the signed degree `chi(A)=chi(B)=chi(C)=1`, preserved by
sections. Put

```text
tau=B A^-1,       sigma=C A^-1,
tau(x)=x XOR 1,
sigma(x)=4 floor(x/4)+((x-1) mod 4).
```

Their boundary group is `D8`; in particular `tau sigma tau=sigma^-1`.
The cost of a word is its expanded number of occurrences of
`A,B,C,A^-1,B^-1,C^-1`. A power or a repeated subexpression is not one
paid letter.

The [signed-graph estimate](RESULTS.md#10-signed-graph-stability-and-a-conditional-polynomial-improvement)
uses degree-zero paths to control a site-dependent cocycle. Its
polynomial improvement remains conditional on orbital growth. The
present argument instead gives an unconditional, explicit exponential
bound by reducing a boundary-group expression between successive
section lifts. The catalog was searched for section lifts, interleaved
reduction, lifted normal forms, and word substitutions; the nearby
balanced-commutator and parallel-pair evaluators concern compressed
evaluation and do not bound these expanded path lengths.

There is also a [rate-free finite-origin theorem](../finite-origin-kernel-rigidity/RESULTS.md#2-main-theorem-nonstationary-limits-and-continuity-at-the-zero-tail)
under continuous kernels, uniform nonnullness, and a common zero-tail
modulus; its stationary variant uses full support and one continuous
kernel. Thus Lipschitz regularity is not a newly sufficient condition in
every previously studied domain. The quantitative statement below
applies to arbitrary invariant measures with a full-support left limit,
and retains that hypothesis instead of assuming uniform nonnullness.

## 2. A chosen syntactic lift with three boundary symbols

Write `a=A^-1`, and introduce the macros

```text
t=tau=B a,       r=tau sigma=B a C a,       s=sigma^-1=A C^-1.
```

Their costs are respectively `2,4,2`; each has degree zero. Define a
substitution on these **written symbols**, including `A,a`, by

```text
Phi(A)=A,       Phi(a)=a,
Phi(t)=r,      Phi(r)=s A t a,      Phi(s)=A t a t.          (1)
```

**Exact macro lifts.** Every image in (1) fixes the first binary level.
Its section at input zero is exactly its original macro. More fully,

```text
Phi(A)=(A,C),        Phi(a)=(a,C^-1),
Phi(t)=(t,id),       Phi(r)=(r,s),       Phi(s)=(s,sigma).   (2)
```

To prove these identities, use the literal boundary actions to obtain

```text
tau sigma=(tau,id),
tau A tau A^-1=(sigma,sigma^-1).
```

The first gives the `t` row. Multiplying these two identities gives
`(tau sigma,sigma^-1)`; the boundary relation reduces its written
left-hand side to `sigma^-1 A tau A^-1`, proving the `r` row. Inverting
the second identity gives `A tau A^-1 tau=(sigma^-1,sigma)`, proving
the `s` row. The `A,a` rows are their given recursion and its inverse.
These are equalities on complete infinite inputs.

No endomorphism of the carry group is asserted. Lifting equal group
words can change their right sections: the boundary relator
`(tau sigma)^2=id` lifts to `(id,sigma^2)`. Equations (1)-(2) fix the
specific syntax used here and certify its required left sections
separately. Since every substituted macro fixes the root, the section
at zero of a product of substituted macros is the product of their
sections, in the same order. This is the only multiplicativity needed.

## 3. Expanded cost and degree-zero diameter

Define the literal macro words `w_0=t` and `w_(n+1)=Phi(w_n)`, with
substitution performed on every written symbol. Let `g_n` be the group
element represented by `w_n`.

**Deep-flip theorem.** For every `n>=0`, `chi(g_n)=0`, the element
`g_n` fixes the vertex `0^n`, and it interchanges that vertex's two
children. Its supplied expanded word length `L_n` satisfies

```text
L_0=2,       L_1=4,       L_2=6,
L_(n+3)=L_(n+1)+2 L_n+4,
L_n <= 4 beta^n-2.                                      (3)
```

Indeed `g_0=tau` flips the first bit. Equation (2) gives root fixing
and `g_(n+1)|_0=g_n`, proving the depth assertion by induction. Every
image in (1) has the same degree as its input symbol, so the initial
degree zero is preserved. The child interchange applies to every ray
with prefix `0^n`, independently of its remaining tail.

For the cost, let `T_n,R_n,S_n` count the three boundary symbols in
`w_n`, and let `Z_n` count both `A` and `a`. Directly from (1),

```text
(T_0,R_0,S_0,Z_0)=(1,0,0,0),
T_(n+1)=R_n+2 S_n,       R_(n+1)=T_n,       S_(n+1)=R_n,
Z_(n+1)=Z_n+2 R_n+2 S_n,
L_n=2 T_n+4 R_n+2 S_n+Z_n.                              (4)
```

Equation (4) preserves `Z_n=2(T_n+R_n+S_n)-2`, so
`M_n=L_n+2=4 T_n+6 R_n+4 S_n`. Each of `T,R,S`, and hence `M`,
satisfies `M_(n+3)=M_(n+1)+2 M_n`, with initial values `4,6,8`.
Since `beta>3/2` and `beta^2>2`, these are at most
`4,4 beta,4 beta^2`; induction using `beta^3=beta+2` proves (3).
Every macro copy is charged in (4), including repeated copies. Optional
additional cancellations are unnecessary for the bound.

**Comparison-path theorem.** If `D_n^0` denotes the largest shortest
expanded word length between two binary level-`n` vertices, restricted
to words of signed degree zero, then

```text
D_n^0 <= 2 sum_(0<=j<n) L_j
      <= 8 (beta^n-1)/(beta-1)-4 n.                      (5)
```

Starting at any vertex, correct its bits in increasing order. If bit
`j` is one after its predecessors have become zero, apply `g_j`.
It changes that bit to zero and preserves the earlier zeros. The path
to `0^n` has degree zero and length at most `sum_(j<n)L_j`. Join two
vertices through `0^n`, reversing one path, to obtain (5). This proves
the bound for every `n`, without a search for shortest paths.

## 4. Quantitative rigidity and the Lipschitz case

Let `mu` be a Rule 30 invariant measure on `{0,1}^Z`. At every integer
site let `g_i(z)` be a continuous version of
`P_mu(X_i=1 | X_(i+1),X_(i+2),...)`, defined on all binary right rays.
Set `s_i=1-2g_i` and

```text
v_m=sup_i sup_{z_[0,m)=z'_[0,m)} |s_i(z)-s_i(z')|.
```

**Improved quantitative criterion.** Suppose that

```text
liminf_(m->infinity) beta^m v_m=0,                       (6)
```

and that, along some `n_j->infinity`, the laws of
`X'_i=X_(i-n_j)` converge weakly to a full-support measure. Then `mu`
is fair Bernoulli.

The retained signed-graph argument bounds an exact continuous cocycle
by `(D_(m+1)^0+1)v_m`. Equation (5) makes this at most a constant times
`beta^m v_m`. Condition (6) therefore annihilates the limiting cocycle.
The entropy-gradient, left-limit compactness, and full-support steps
are exactly those of the
[retained full-support refinement](RESULTS.md#8-full-support-left-limit-refinement).
This substitution changes only the quantitative path estimate in that
proof. Uniform nonnullness of all kernels is a sufficient alternative
for its full-support left-limit premise, as in the retained theorem.

For the standard binary ultrametric `d(z,z')=2^-k`, where `k` is the
first differing coordinate, a common Lipschitz constant `K` for the
`g_i` gives `v_m<=2 K 2^-m`. Since `beta<2`, (6) follows. More generally,
a common Hölder bound of exponent `alpha>log_2(beta)` suffices, as does
`v_m<=K rho^m` with `rho<beta^-1=0.6572981061...`.

These are implications with the full-support left-limit premise still
present. No such regularity or support statement is proved for the
actual singleton's empirical accumulation measures. The path bound is
exponential, and P1, P2, and P3 remain open.

## 5. Independent verification

Run from the repository root:

```sh
uv run --offline --no-project python experiments/rule30/nonstationary-entropy-rigidity/verify_reduced_lifts.py
```

The [checker](verify_reduced_lifts.py) uses the original signed binary
Mealy table and finite-state equivalence of complete automorphisms to
verify every root and both sections in (2), without using their boundary
algebra proof. It independently checks the local packed generator
formula, expanded degree and costs, the count recurrence, and directed
deep-flip instances. It rejects a changed substitution and verifies the
nontrivial right-section image of the boundary relator. The
[receipt](reduced_lifts_verification.json) records these exact controls
and source hashes. The all-depth induction and measure implication are
the written proofs above; finite controls do not establish actual-limit
hypotheses.
