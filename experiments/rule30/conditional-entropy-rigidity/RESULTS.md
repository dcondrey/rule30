# Reverse conditional probabilities and a characteristic Rule 30 map

Date: 2026-09-27.

An exact entropy identity reduces a class of invariant-measure questions
to a signed equation on the one-sided characteristic map. Under ergodicity
for that map, positive spatial entropy forces fair Bernoulli statistics.
This is a Rule 30 specialization of the conditional-probability method of
Parry and Pivato, with an elementary proof below. It is not a claim of a
new general measure-rigidity principle.

Without directional ergodicity, continuity gives a different concrete
target: density of certain finite periodic points. That density remains
open here. Neither statement establishes that the singleton orbit has the
required limiting measure or is a generic point. P2 remains open.

## 1. Domain, direction, and the exact conditional equation

Let `mu` be a probability measure on `{0,1}^Z`, invariant under both the
spatial shift and Rule 30 `F`. No ergodicity is initially assumed. Let
`X` have law `mu`, put `Y=F(X)`, and let `nu` be the law of the right
tail `X_[0,infinity)`.

Choose a version of the reverse conditional probability

```text
g(z)=P(X_-1=1 | X_[0,infinity)=z).
```

The direction is essential: the conditioning is on the right-infinite
future. Continuity of a past-conditioned kernel is not silently
substituted for this hypothesis. Define

```text
G(z)_i = z_i XOR (z_(i+1) OR z_(i+2)),   i>=0;
a(z)   = z_0 OR z_1;
h(z)   = 1-2g(z).                                      (1)
```

The map `G` observes Rule 30 along spatial speed `+1`. The marginal `nu`
is `G`-invariant, since `Y_[1,infinity)=G(X_[0,infinity))` and `mu` is
invariant under both ordinary dynamics and spatial shift.

**Conditional equation.** Almost surely under `nu`,

```text
g(Gz)=a(z)+(1-2a(z))*g(z),
h(Gz)=(-1)^a(z)*h(z).                                  (2)
```

**Proof.** Set `A=sigma(X_i:i>=0)` and `B=sigma(Y_i:i>=1)`. Locality gives
`B subseteq A`. Given `A`, the output `Y_0` is the input `X_-1` XOR the
known bit `a`. Hence

```text
P(Y_0=1 | A)=a+(1-2a)g(X_[0,infinity)).
```

Reverse one-step conditional entropy equals the spatial entropy rate of
a stationary finite-alphabet process. Invariance of the law gives

```text
H(Y_0 | B)=h_sigma(mu)=H(X_-1 | A)=H(Y_0 | A).           (3)
```

For a binary random variable and nested conditioning sigma-algebras, the
difference between the first and last conditional entropies is

```text
E D_KL(Bern(P(Y_0=1|A)) || Bern(P(Y_0=1|B))).
```

It is nonnegative and vanishes only when the two probabilities agree
almost surely, including the endpoint cases zero and one. Finally,
`P(Y_0=1|B)=g(Y_[1,infinity))` and `Y_[1,infinity)=G(X_[0,infinity))`.
This proves (2).

If `mu` has full support and `g` has a continuous version, both sides of
(2) are continuous functions on a space with full-support measure `nu`.
Consequently (2) holds at every one-sided point. Strict nonnullness is not
needed for this upgrade.

## 2. What directional ergodicity proves

**Theorem.** If additionally `nu` is ergodic for `G`, then either
`h_sigma(mu)=0` or `mu` is fair Bernoulli. In particular, strictly
positive spatial entropy is sufficient for fairness under this extra
directional-ergodicity hypothesis. No continuity assumption is needed.

**Proof.** Write `S` for the one-sided shift and define the probability
of the symbol actually observed at the first coordinate:

```text
k(z) = g(Sz) if z_0=1, and 1-g(Sz) if z_0=0.           (4)
```

The map `G` commutes with `S`, and its first output is
`z_0 XOR a(Sz)`. Applying (2) at `Sz` therefore gives
`k(Gz)=k(z)` almost surely. Ergodicity makes `k` a constant `kappa`
almost surely. On almost every conditional two-point fiber, every symbol
with positive conditional probability has probability `kappa`.

If both symbols occur in such a fiber, normalization forces
`kappa=1/2`; then every fiber has both symbols with probabilities one
half. If a fiber has only one supported symbol, `kappa=1`; then almost
every fiber is deterministic. These are the only possibilities. The
first yields fair Bernoulli by repeated reverse conditioning. The second
has zero reverse conditional entropy, hence zero spatial entropy.

This proof is the relevant special case of the commuting-map conditional
probability method: the shift has two-point fibers, and `G` permutes
each such fiber. The additional finite-to-one hypothesis also holds:
every output block of length `n` has exactly four input blocks of length
`n+2`, obtained by choosing the two rightmost input bits and solving
backward. Five different infinite preimages would eventually give five
different such finite prefixes, a contradiction. Thus each `G`-fiber
has at most four points. See
[Tal, version 8, Section 4.1, Lemma 4.2](https://arxiv.org/html/2604.10124v8#S4.SS1),
which reproduces Parry's lemma and discusses its relationship to
[Pivato's invariant-measure results](https://www.aimsciences.org/article/doi/10.3934/dcds.2005.12.723).
The proof here verifies the correspondence directly and does not assume
the additional bipermutativity or reciprocity hypotheses of other
theorems in those sources.

**Continuous-kernel corollary.** If `mu` has full support, `g` is
continuous, and `nu` is `G`-ergodic, then `mu` is fair Bernoulli.
Indeed, (2) makes `|h|` a continuous `G`-invariant function. Ergodicity
and full support make it constant everywhere. But `z=1000...` is fixed
by `G` and has `a(z)=1`. Thus `h(z)=-h(z)`, so that constant is zero.

Ergodicity for `G` has not been deduced from separate invariance, from
separate ergodicity for ordinary `F` and shift, or from joint ergodicity
under their action. The direction of the additional assumption remains
part of each theorem.

## 3. Removing directional ergodicity: an exact open target

Suppose only full support and a continuous reverse conditional kernel.
The function `|h|` is continuous and invariant under `G`. Topological
transitivity of this precise one-sided map would make it constant, and
the fixed point above would then force fairness. Ordinary Rule 30
transitivity is a statement about a different map and is insufficient
as a citation for this step.

There is a weaker sufficient target. For a right-eventually-zero point
`z`, the map `G` is a triangular permutation on a finite prefix with
zeros beyond it. Its orbit has a finite least period `P`. Define

```text
epsilon(z)=XOR_(0<=s<P) a(G^s z).                       (5)
```

Iterating (2) proves `h(z)=0` whenever `epsilon(z)=1`. Therefore density
of these odd-parity finite points would prove fairness for every
full-support stationary invariant measure with continuous reverse
conditional probabilities.

The parity is exactly period doubling when one additional bit is
prepended to the periodic tail: that bit accumulates the XOR in (5)
over each tail period. Unbounded periods on one distinguished ray do
not prove the required density in every finite-prefix cylinder.

Simple controls prevent replacing density by an incorrect pointwise
statement. With strings in increasing spatial order and zeros appended,
`1` has period one and odd parity; `01` has period two and even parity.
Similarly `001` has period two and odd parity, whereas `011` has period
two and even parity.

Nor does appending at most four bits suffice for every prefix. For
`w=0111100`, all 16 four-bit completions, followed by zeros, have even
parity. Shorter completions are included by zero padding. Appending
`00001` instead gives an odd-parity point of period 64. This is a
complete small obstruction to that fixed completion bound, not a
counterexample to density. No larger completion census is required or
claimed by the report.

## 4. A topological control valid at every time

**No determined full-prefix image.** For every nonempty finite word
`w` of length `m` and every `T>=1`, two continuations in its cylinder
have opposite `G^T` outputs at position `m-1`.

Take the continuations `w0^infinity` and
`w0^(2T-1)1 0^infinity`. The added one starts at position `m-1+2T`.
Until its first arrival at the prescribed prefix, the background on
its left is zero. Its leftmost discrepancy advances two sites left per
step: at the next site the OR gate sees a zero center neighbor and the
one at its rightmost input. At step `T` it reaches position `m-1` and
flips that output, regardless of the shared bit there. No earlier
prefix coordinate can yet be affected.

Thus no full prefix cylinder has a single determined image prefix of
the same width under any positive power of `G`; in particular, none
returns into itself in that way. The
[retained periodic cylinders](../../../docs/rule30/RESULTS-r1/RESULTS-r1-periodic-cylinders.md)
belong to the boundary-driven map `G_1 o G_0`, not to this characteristic
map. They cannot be imported as a counterexample here. Conversely,
absence of such cylinders does not prove transitivity or the density
required in Section 3.

## 5. Controls, verification, and the P2 gap

The retained biased invariant mixture
`theta*fair+(1-theta)*delta_zero`, `0<theta<1`, has reverse kernel one
half away from the all-zero future and zero at that future, almost
surely. There is no continuous version: full support forces any
continuous version to equal one half on each cylinder containing a one,
while the all-zero future has a positive-mass deterministic component.
This distinguishes continuity from full support alone.

The same mixture has strictly positive spatial entropy `theta` in base
two, yet is biased. Indeed, if `L` is the Bernoulli-versus-zero mixture
label, then an `n`-bit block has conditional entropy `theta*n` given `L`,
and its unconditional entropy differs from this by a number between zero
and `H(L)<=1`. Division by `n` gives the asserted entropy rate. The
characteristic map preserves the two components: the event that the
right tail is nonzero is invariant modulo this measure and has
probability `theta`. On the zero component `k=1`, while on the fair
component `k=1/2`. Thus positive entropy and full support cannot replace
the directional-ergodicity hypothesis in Section 2.

Ordinary Rule 30 invariance is necessary for the self-cocycle as well.
The retained nonfair order-two preimage of Bernoulli(`p`) has reverse
kernel `p` when the first two tail bits are `00`, and `1-p` otherwise.
Its output kernel is the constant `p`. These different kernels satisfy
the cross-kernel equation. When `p!=1/2`, its input kernel fails the
self-cocycle at the fixed tail `1000...`.

[`verify_conditional_controls.py`](verify_conditional_controls.py)
checks the finite signed gates using exact rational arithmetic, the
positive order-two preimage kernel from the
[Markov report](../markov-gibbs-rigidity/RESULTS.md), the four basic
periodic controls, all 16 completions of `0111100`, its explicit
five-bit positive completion, and fixed controls of the no-cylinder
construction. The saved receipt is
[`verification.json`](verification.json). The unbounded entropy and
topological claims have written proofs; finite cycles do not prove the
open density statement.

```sh
uv run --no-project python experiments/rule30/conditional-entropy-rigidity/verify_conditional_controls.py
```

The remaining continuous-kernel bridge is a topological or dynamical
claim about `G`, not an entropy inequality left unstated. Even a proof
of that bridge would still require a justified correspondence with
singleton time averages to establish P2. No such correspondence is
assumed here.

## 6. A binary invariant-factor criterion and component scope

Retain the stationary Rule 30 invariant law `mu` of Section 1. Neither
continuity nor characteristic ergodicity is assumed. The criterion
below needs no nonnullness hypothesis; strict nonnullness is used only
for its fairness corollary. The quantitative estimates involving
`epsilon` additionally assume, for some `0<epsilon<=1/2`,

```text
epsilon <= g(z) <= 1-epsilon       for nu-almost every z.
```

Let `Z` have law `nu`, let `W=S Z` be its
right tail after deleting the first bit, and let `I_G` be the completed
invariant sigma-algebra of `G` on the **full one-sided stream** `Z`.
Thus `I_G` is not initially assumed to be measurable from `W`.
Stationarity identifies `P(Z_0=1 | W)=g(W)`. Set

```text
A = {g(W) != 1/2},
H = sigma(W) join I_G,
q = P(Z_0=1 | H).
```

**Component-label collapse on every nonfair fiber.** Almost surely on
`A`, the variable `Z_0` is `H`-measurable and `q` is zero or one.
In particular, original uniform nonnullness cannot simply be carried
through the decomposition into characteristic ergodic components.

**Proof.** The selected-symbol probability from (4) is

```text
k(Z) = g(W) if Z_0=1, and 1-g(W) if Z_0=0.
```

It is `G`-invariant by (2), the commutation `S G=G S`, and the first-bit
update `G(Z)_0=Z_0 XOR a(W)`. Consequently `k` is `I_G`-measurable.
On `A`, the two values `g(W)` and `1-g(W)` differ, and therefore

```text
Z_0 = 1[k(Z)=g(W)]                    on A.
```

This is an exact formula, not a limiting or generic-component argument.

The entropy loss can be stated exactly without assuming an additional
property of the fair fibers. Write `H_b` for binary entropy in base two.
Conditional mutual information obeys

```text
I(Z_0 ; I_G | W)
 = E[1_A H_b(g(W))]
   + E[1_(A complement) (1-H_b(q))]
 >= H_b(epsilon) * nu(A).                              (6)
```

Indeed, this mutual information is
`E H_b(g(W))-E H_b(q)`. On `A`, the second entropy is zero; on its
complement the first entropy is one. Both terms on the second line of
(6) are nonnegative. The possible second term is retained: the argument
does not show that an invariant component leaves the two fair symbol
lifts together.

**A weaker positive criterion than characteristic ergodicity.** Define
the stationary binary process

```text
B_j(z)=1[k(S^j z)>1/2],              j>=0.
```

Each coordinate is `G`-invariant. Its spatial entropy rate satisfies

```text
h(B) >= E[1_A H_b(g(W))].                              (7)
```

This inequality does not require nonnullness. Consequently `h(B)=0`
forces `g` to belong to `{0,1/2,1}` almost surely. If merely
`0<g<1` almost surely, without a uniform lower bound, `h(B)=0` forces
fair Bernoulli statistics. Conversely, fairness makes `B` constantly
zero. Thus within this strictly nonnull class, fairness is equivalent
to zero spatial entropy of this binary factor.
No zero-entropy hypothesis on that process has been established from
nonnullness alone.

**Proof of (7).** For `j>=1`, the bit `B_j` is measurable from
`Z_[j,infinity)`. Consequently its entire strict future is measurable
from `W`, and the reverse entropy formula for stationary binary
processes gives

```text
h(B) = H(B_0 | B_[1,infinity)) >= H(B_0 | W).
```

Given `W`, the bit `B_0` equals `Z_0` if `g(W)>1/2` and equals
`1-Z_0` if `g(W)<1/2`; if `g(W)=1/2`, it is constantly zero. Thus
`H(B_0 | W)=E[1_A H_b(g(W))]`, proving (7). This proof does not use
an identification of relative entropy with conditioning on a merely
forward-stable factor.

Zero spatial entropy of the entire `G`-invariant factor is a sufficient
corollary, since it bounds `h(B)`. In particular this applies when
`I_G` is countably atomic, equivalently when the characteristic ergodic
decomposition is supported on at most countably many components, with
no remaining nonatomic part.
The spatial shift acts measure-preservingly on those atoms, because
`S^-1 I_G` is contained in `I_G`. Every positive-mass atom is periodic
under that action by recurrence; the resulting countable union of
finite cycles has entropy zero. Under strict nonnullness, this proves
fairness without characteristic ergodicity. The retained fair-plus-zero
mixture shows why the allowed kernel endpoints `0` and `1` cannot be
discarded when nonnullness is absent.

This is an application of the same selected-symbol conditional-
probability method as Section 2, not a new general rigidity principle.
The actual singleton limit still requires its own invariant-measure
and kernel hypotheses.

For precision, under strict nonnullness `0<g<1` almost surely, the following
three proposed component-preservation properties are equivalent:

1. `0<q<1` almost surely: both symbol lifts survive conditioning on
   the full right tail and the invariant component.
2. `q=g(W)` almost surely: that extra conditioning loses no first-bit
   conditional entropy.
3. `I_G` is contained in `sigma(W)`, modulo `nu`-null sets.

To verify the only nonimmediate implication, fix an invariant measurable
event `E`. On a fixed tail `w`, its indicator has two possible values,
one at `0w` and one at `1w`. If those values differ, knowledge of `W`
and `E` determines the first bit. Since both lifts have positive
original conditional probability, property 1 rules this out for
almost every tail. Thus every invariant event is right-tail measurable.
Property 3 implies property 2, and property 2 implies property 1.

Any of these properties would force `nu(A)=0` by (6). Hence `g=1/2`
almost surely, and repeated reverse conditioning gives fair Bernoulli
statistics. They are therefore sufficient bridges, rather than
consequences already supplied by original nonnullness. No converse
from fairness to these component-preservation properties is asserted:
that would require a further statement about `G` under fair Bernoulli
measure. In particular, the fiber collapse above is **not** an
exhibited spatially stationary nonfair uniformly nonnull invariant measure;
existence or exclusion of such a spatially stationary law remains open.

**Inverse synchronization does not coalesce a first-bit perturbation.**
Let `tau` flip only coordinate zero. The defining local rule gives
`G tau=tau G` on every one-sided stream: the zeroth output flips,
whereas all outputs with index at least one are unchanged. Moreover,
strict nonnullness makes `tau` quasi-invariant, with

```text
d(tau_*nu)/dnu(z) = p_(1-z_0)(S z)/p_(z_0)(S z),
p_1=g,  p_0=1-g,
epsilon/(1-epsilon) <= d(tau_*nu)/dnu <= (1-epsilon)/epsilon
    when the stated uniform bounds hold.
```

Thus both points of a first-bit-flip pair satisfy any almost-sure
property after discarding a common null set. If `G` admits an almost
sure inverse on an invariant conull domain, the same commutation holds
for that inverse after the common restriction. The paired points then
continue to differ at coordinate zero for every positive and negative
iterate. An inverse reset argument can provide finite coding of the
inverse while still leaving this discrepancy in place. This rules out
an inverse-coalescence proof based on removal of every finite-prefix
perturbation; it does not rule out ergodicity or prove failure of
uniform-nonnull rigidity.

## 7. Inverse resets and a binary-factor criterion without spatial stationarity

The retained four-state inverse reset joins the binary-factor entropy
argument to the site-dependent conditional kernels. It makes every
spatial entropy defect zero directly under uniform nonnullness, without
a left-translation limit or a continuity assumption.

**Theorem.** Let `mu` be any Rule 30 invariant probability measure on
`{0,1}^Z`. Spatial stationarity is not assumed. For every integer `i`,
choose a version

```text
g_i(z)=P_mu(X_i=1 | X_[i+1,infinity)=z).
```

Suppose one `0<epsilon<=1/2` satisfies `epsilon<=g_i<=1-epsilon`
almost surely at every site. Define the probability of the observed
symbol and its majority indicator by

```text
k_i(x) = g_i(x_[i+1,infinity))       if x_i=1,
         1-g_i(x_[i+1,infinity))     if x_i=0;
L_i(x) = 1[k_i(x)>1/2].
```

Then, simultaneously for every integer site,

```text
k_i(Fx)=k_(i-1)(x),       L_i(Fx)=L_(i-1)(x)             mu-a.s.   (8)
```

Consequently the law `lambda` of the field `(L_i)_(i in Z)` is spatially
stationary, even if `mu` is not. Its spatial entropy rate satisfies

```text
h(lambda) >= E_mu[1_{g_i!=1/2} H_b(g_i)]
          >= H_b(epsilon) * P_mu(g_i!=1/2)       for every i.      (9)
```

Here each `g_i` is evaluated at its actual right future. In particular,
`h(lambda)=0` forces `mu` to be fair Bernoulli. Conversely, a fair law
has every `L_i=0` and hence `h(lambda)=0`. No bound on kernel memory,
variation, or continuity appears in this criterion. Zero entropy of
the label field is an additional hypothesis. Section 8 constructs
uniformly nonnull nonstationary laws with positive label entropy.

**The inverse reset and its orientation.** For `w=Gz`, recover a pair
from right to left by

```text
T_y(b,c)=(y XOR (b OR c), b).
```

Encode pairs as `2b+c`, in the order `00,01,10,11`. The complete tables
are

```text
T_0 = [0,2,3,3],             T_1 = [2,0,1,1],
T_0 o T_0 o T_1 o T_0 = [3,3,3,3],
T_1 o T_0 o T_1 o T_0 = [1,1,1,1].                    (10)
```

Thus a spatial output block `0010`, written from left to right,
determines the input pair at its left endpoint to be `11`, independently
of the input pair beyond its right endpoint. The block `1010` similarly
determines `01`. The rightmost map in each composition acts first.
For comparison, spatial `0100` gives `[3,2,2,2]` and does not reset all
pairs. These are the
[retained exact inverse reset maps](../../../docs/rule30/RESULTS-r1/RESULTS-r1-cylinder-cover-obstruction.md#2-the-inverse-reset-u-plus-a-four-state-c-gate);
the four entries in each row also form a complete finite check of the
orientation used here.

Write `Y=F(X)`. Its law is again `mu`. For any prescribed four-bit word
at any site, conditioning its leftmost bit on the entire right future
and repeating gives conditional probability at least `epsilon^4`,
even after conditioning on the full tail beyond the four-bit block.
It follows, without independence, that avoiding `0010` in `N` disjoint
successive blocks has probability at most

```text
(1-epsilon^4)^N.                                                   (11)
```

Apply this bound after each fixed starting site. Almost surely `Y` has
reset blocks arbitrarily far to the right. This holds simultaneously
for the countably many starting sites.

For any actual output tail `w=Gz`, a reset at position `r` recovers
`z_r,z_(r+1)` by (10), and then recovers every earlier input bit using
the known intervening output bits. If resets occur arbitrarily far
right, this recovers each input coordinate measurably from `w`: choose
the first reset at or beyond that coordinate and apply the finite
backward computation. It proves uniqueness of the actual preimage,
not merely approximate reconstruction of a finite prefix.

In particular, with completed sigma-algebras under the joint law of
`X,Y`,

```text
A_i=sigma(X_j:j>=i) = sigma(Y_j:j>=i+1)=B_i             for every i. (12)
```

One inclusion is locality; the other is the measurable inverse just
constructed. If `nu_i` is the law of `X_[i,infinity)`, the map `G`
transports `nu_i` to `nu_(i+1)` and has an almost-sure inverse between
these tail laws. Individual `nu_i` need not be `G`-invariant.

**Conditional transport.** The site-dependent entropy-gradient
notation from the
[nonstationary report](../nonstationary-entropy-rigidity/RESULTS.md#2-exact-entropy-gradient-and-conditional-kl-identity)
is

```text
e_i=H(X_i | X_[i+1,infinity)),
a(z)=z_0 OR z_1.
```

Since `Y_i=X_(i-1) XOR a(X_[i,infinity))`, (12) gives directly

```text
e_i=H(Y_i|B_i)=H(Y_i|A_i)=e_(i-1),
g_i(Gz)=a(z)+(1-2a(z))*g_(i-1)(z)             for nu_i-a.e. z.     (13)
```

Thus all conditional-KL defects vanish at their original sites. If
`a=0`, the observed bit and its conditional probability are unchanged;
if `a=1`, both are complemented. In either case the probability of the
observed symbol agrees, proving (8). A countable intersection makes
these identities simultaneous over all integer sites.

Let `R` denote the spatial right shift, `(R l)_i=l_(i-1)`. Equation
(8) says `L o F=R o L` almost surely. Time invariance of `mu` therefore
implies `R_*lambda=lambda`; this establishes the spatial stationarity
used in (9), rather than assuming it for the original law.

For every `j>i`, the label `L_j` is measurable from `X_[j,infinity)`,
so the strict label future is contained in the strict input future.
The reverse entropy formula for the stationary binary law `lambda`
therefore gives

```text
h(lambda)=H(L_i | L_j:j>i) >= H(L_i | X_j:j>i).
```

Given this input future, `L_i` is `X_i` when `g_i>1/2`, is `1-X_i`
when `g_i<1/2`, and is constantly zero when `g_i=1/2`. The last
conditional entropy is exactly the first right-hand side of (9).
Its nonnegative integrand and strict nonnullness force `g_i=1/2`
almost surely at every site when `h(lambda)=0`. Repeated reverse
conditioning then assigns every finite word its fair probability,
which proves the theorem.

**Scope and controls.** Uniform nonnullness is used to guarantee the
reset recurrence in (11). More generally, the same transport and
entropy conclusion holds if `mu` is F-invariant, its rows almost surely
contain `0010` or `1010` arbitrarily far right, and every reverse kernel
is strictly between zero and one almost surely. In that version the
first inequality of (9) holds without a common `epsilon`.

Inverse reconstruction, zero spatial entropy defects, and label
transport alone do not establish zero label entropy. As a distinct-rule
control, take the spatial right-shift rule `F(x)_i=x_(i-1)` and biased
iid Bernoulli(`p`), `0<p<1`, `p!=1/2`. Its characteristic map is the
identity, the tail inverse is exact, and (8) holds. Its label field is
the input field or its complement, so `h(lambda)=H_b(p)>0`. This is a
control on that proposed inference, not a counterexample to the Rule
30 theorem. For fair Rule 30 statistics the labels are all zero, as
required by the positive control.

The theorem does not replace the full-support-left-limit
regularity result in the nonstationary report, which does not require
the nonnullness or reset recurrence used here. Nor has either the
nonnullness/reset premise or zero label entropy been proved for the
actual singleton time-empirical accumulation measures. The labels use
the limiting conditional kernels; they are not silently replaced by
finite-sample conditionals. P2 remains open.

Conditionally, if every singleton empirical weak limit satisfies this
theorem's common-in-site nonnullness and zero label entropy, all such
limits are fair and the empirical measures converge to fair Bernoulli.
The constant `epsilon` may differ between limiting measures. This gives
P2; the separate fresh-left temporal-word argument in
[the retained prize consequence](../nonstationary-entropy-rigidity/RESULTS.md#6-conditional-consequence-for-the-prize-questions)
also gives P1. That second implication uses fair frequencies of all
finite temporal words, not merely density one-half. Both new
applicability premises remain open.

## 8. Uniform nonnullness alone does not classify nonstationary invariant laws

**Claim card.** The proposed weakening was that uniform reverse
nonnullness might force fairness without either spatial stationarity or
kernel regularity. The construction below refutes precisely that
weakening. It joins a stationary randomly driven right half-line to the
exact left reconstruction, preserving a fresh independent boundary bit
at every spatial site. The closest catalogued stochastic boundary
control fixes the left input and randomizes the right input of a single
cell; it does not construct an invariant full-line law. The retained
inverse reset and Section 7 identify the resulting label entropy. No
finite horizon is being extrapolated, and no singleton ancestry is
claimed.

The deterministic fresh-bit identity is already retained in
[boundary-prefix control, equation (3)](../boundary-prefix-control/RESULTS.md#2-boundary-prefixes-biject-to-finite-right-rows).
Its zero-initialized triangular dependence is used here with an arbitrary
stationary initial right row; the all-row finite-cone version is proved
below. This is the bridge from boundary control to a full-line invariant
measure, rather than another boundary-prefix census.

**Theorem.** For every `0<p<1`, there exists a Rule 30 invariant law
`mu_p` on `{0,1}^Z` whose reverse kernels satisfy, at every integer site,

```text
min(p,1-p) <= g_i <= max(p,1-p)       almost surely,
P_(mu_p)(X_-1=1)=p.
```

In a stationary spacetime realization, the entire column at site `-1`
is iid Bernoulli(`p`) in time. The measure has full support. For
`p!=1/2`, it is nonfair and not spatially stationary. For those
parameters its reverse kernels take only the values `{p,1-p}`, and the
label field of Section 7 is iid Bernoulli(`max(p,1-p)`). Consequently
the entropy bound (9) is sharp at every site:

```text
h(lambda)=H_b(p)=E[1_{g_i!=1/2} H_b(g_i)],  p!=1/2.     (14)
```

For `p!=1/2`, the kernel `g_0`, immediately right of the prescribed
column, has no continuous version. Thus the example does not contradict
the retained kernel-regularity theorems. Nor does it decide the remaining
spatially stationary uniform-nonnull question.

**A stationary driven right half-line.** On the compact space
`Omega_+={0,1}^{N_0}`, define the boundary-driven maps

```text
(H_b z)_0 = b XOR(z_0 OR z_1),
(H_b z)_j = z_(j-1) XOR(z_j OR z_(j+1)),       j>=1.
```

The Markov kernel selecting `H_1` with probability `p` and `H_0`
with probability `1-p` is Feller. Its Cesaro iterates from the zero
row have a weak accumulation measure `pi`, by compactness. The
one-step change of those Cesaro averages tends weakly to zero, so
`pi` is stationary for the kernel.

There is a two-sided stationary driven realization `(R_t,xi_t)`,
`t in Z`, with

```text
R_(t+1)=H_(xi_t)(R_t),       xi_t iid Bernoulli(p).
```

For completeness, on any finite time interval `[a,b]`, sample `R_a`
from `pi`, independently sample the boundary bits `xi_a,...,xi_b`,
and perform the deterministic updates. These finite-interval laws are
consistent when either endpoint is removed, since `pi` is stationary.
They therefore define the asserted two-sided law, which is invariant
under time translation. With

```text
F_s=sigma(R_u:u<=s; xi_u:u<s),
```

the bit `xi_s` is independent of `F_s`. This construction permits a
remote stationary state; it does not assume that `R_s` is a deterministic
function of the preceding boundary noise.

**Full-line extension.** Set `X_i(t)=(R_t)_i` for `i>=0` and
`X_-1(t)=xi_t`. Inductively reconstruct all further left columns using

```text
X_(j-1)(t)=X_j(t+1) XOR(X_j(t) OR X_(j+1)(t)),       j<=-1.         (15)
```

Each coordinate uses finitely many coordinates of the driven process,
and the construction commutes with time translation. All Rule 30
equations hold: those at `i>=0` are the driven updates; those at
`i<=-1` are exactly the equations solved in (15). The time-zero row law
`mu_p` is therefore F-invariant. Its `-1` column has precisely the
prescribed iid temporal law. Future boundary bits are already encoded
in the infinite left half of the current row; after that row is chosen,
the full-line evolution is autonomous deterministic Rule 30.

**The fresh-bit lemma, including the whole right future.** For every
integer site `i` and time `t`, put `s=t-i-1`. Then

```text
X_i(t)=xi_s XOR V_i(t),
V_i(t) and (X_j(t))_(j>i) are F_s-measurable.                      (16)
```

For `i>=0`, evolve for exactly `i+1` steps from the right row `R_s`.
Boundary bit `xi_s` reaches site `i` along the unique fastest path
through leftmost inputs. Rule 30 is affine with coefficient one in
each such input, so it occurs once as the XOR summand in (16).
Every later boundary bit arrives too late. All other inputs in the
cone are determined by `R_s`; for every site `j>i`, the whole cone
lies in that initial right row, so the output depends only on `R_s`.

Equivalently, this finite-cone statement follows by induction: at the
last update of cell `i`, cell `i-1` supplies the affine `xi_s` term,
whereas the center and right-neighbor inputs have cones not yet meeting
the boundary. The base `i=0` is the displayed formula for `H_b`.
This proves (16) for the entire strict right tail, not just for a fixed
number of its coordinates.

For `i=-1`, (16) holds with `s=t`, `V=0`, and right tail `R_t`.
For each subsequent left column, (15) obtains its fresh term from the
already constructed column at time `t+1`. The other two terms, and
the remainder of that fresh term, belong to `F_s`; their latest
boundary bit has index at most `s-1`. The same is true of every column
to the right at time `t`. This inductively proves (16) for all negative
sites as well.

Since `xi_s` is independent of `F_s`, conditioning (16) on the entire
current strict right tail gives

```text
P(X_i(t)=1 | X_j(t):j>i)
 = p+(1-2p) P(V_i(t)=1 | X_j(t):j>i).
```

This lies between `min(p,1-p)` and `max(p,1-p)`, uniformly in `i`.
At `i=-1`, it is exactly `p`. Repeated reverse conditioning gives
probability at least `min(p,1-p)^m` to every length-`m` spatial word,
proving full support.

**Exact labels and nonstationarity.** Assume now `p!=1/2`. Section 7
applies, and all sitewise reverse conditional entropies equal
`e_-1=H_b(p)`. On the interval `[min(p,1-p),max(p,1-p)]`, binary
entropy is at least `H_b(p)`, with equality only at the endpoints
when `p!=1/2`. Therefore every `g_i` belongs to `{p,1-p}` almost
surely.

Let `b_*` be the more probable boundary symbol. Then
`L_-1(X(t))=1[xi_t=b_*]`. The almost-sure transport identity holds
simultaneously at every integer time and site, so

```text
L_i(X(t))=L_-1(X(t-i-1))=1[xi_(t-i-1)=b_*].
```

Thus the full label field is iid with parameter `max(p,1-p)`, which
proves (14). The zero-entropy premise of the criterion is genuinely
absent in these actual Rule 30 invariant examples.

Write `m=P(X_0=1)` and `r=P(X_0 OR X_1=1)`. Independence of `xi_t`
from `R_t` and time stationarity give

```text
m=p+(1-2p)r.
```

The proven nonnullness gives `r>=m>=min(p,1-p)>0`. Hence `m!=p`
when `p!=1/2`, whereas `P(X_-1=1)=p`. This proves that `mu_p` is
not spatially stationary; it is not only a failure to impose that
assumption in the construction.

**An exact obstruction to continuous kernels.** Suppose `g_0` had
a continuous version and put `h_0=1-2g_0`. Since `g_-1=p`, (13)
would give

```text
h_0(Gz)=(-1)^(z_0 OR z_1)*(1-2p)
```

almost surely under the right-row marginal `nu_0`. Full support and
continuity would extend this identity to every `z`. But the two
period-three tails

```text
z=(001)^infinity,       z'=(010)^infinity
```

both have `Gz=Gz'=1^infinity`, while their values of `z_0 OR z_1`
are respectively zero and one. The two required values of `h_0` are
opposite and nonzero. This is impossible when `p!=1/2`.

For `p=1/2`, (16) instead makes every reverse kernel one half and the
full law fair Bernoulli with every label zero. Spatial translation of
the nonfair construction places the iid Bernoulli(`p`) temporal trace
at the center rather than site `-1`. These are full-line invariant
laws with infinite spatial ancestry, not laws derived from the
singleton initial row. They refute uniform-nonnull rigidity without
spatial stationarity or a replacement assumption, while leaving P2
and the spatially stationary uniform-nonnull classification open.

**Reproduction.** The separate
[`verify_biased_boundary.py`](verify_biased_boundary.py) checks the
fresh-arrival identity, exact rational finite-time conditional fibers,
left reconstruction, the periodic collision, and the fair parameter
control. Unreached sites are retained as deterministic negative
controls, rather than being assigned the limiting nonnullness claim.
The saved receipt is
[`biased-boundary-verification.json`](biased-boundary-verification.json).

```sh
uv run --no-project python experiments/rule30/conditional-entropy-rigidity/verify_biased_boundary.py
```

These finite controls do not prove existence of the stationary law or
its limiting entropy. Those conclusions follow from the all-time
construction and entropy arguments above.
