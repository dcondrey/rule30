# Zero-background rigidity for invariant finite-type supports

Date: 2026-09-27. **Written all-order, all-period theorem with independent
finite controls. P1, P2, and P3 remain open.**

An irreducible binary shift of finite type that contains the zero row and
is mapped into itself by a positive Rule 30 iterate is either the zero
singleton or the entire binary full shift. More generally, any binary
shift of finite type mapped into itself by a positive iterate and containing
a nonzero finite-support row is the full shift. Thus no proper finite-type
forward invariant can contain an actual finite nonzero seed. The theorem
also weakens the full-support assumption in the retained finite-order
Markov classification to irreducibility and membership of the zero row.

## 1. Claim card and comparison

**Exact statement and quantifiers.** For every integer `p>=1` and every
nonempty irreducible binary shift of finite type `X`, if `F^p(X) subseteq X`
and `0^Z` belongs to `X`, then `X={0^Z}` or `X={0,1}^Z`.
Without irreducibility, the presence
of one nonzero finite-support row still forces `X={0,1}^Z`.

**Domain and retained information.** `F` is ordinary full-line Rule 30,
`(Fx)_i=x_(i-1) XOR(x_i OR x_(i+1))`. Spatial shift invariance, finite
type, irreducibility, the zero background, and invariance under the
specified positive iterate are all retained. The intermediate measures
are spatially stationary; no singleton empirical-limit property is assumed.

**Closest retained results and controls.** The
[Markov/Gibbs theorem](../markov-gibbs-rigidity/RESULTS.md) classifies
finite-order stationary Markov measures with full support. The
[travelling-wave report, Section 4](../travelling-wave-scope/RESULTS.md#4-consequence-for-the-finite-markov-support-route)
reduces removal of hard-zero transitions to an invariant irreducible
finite-type support problem. The
[continuous signed-cocycle zero anchor](../conditional-entropy-rigidity/RESULTS-BACKWARD-BASIN.md)
uses finite-prefix period doublings. The new argument constructs the
required finite island inside the constrained support and applies the
period-doubling mechanism to its Parry reverse kernel. Full-shift inverse
completions are not imposed on a proper support. The
[finite-origin kernel theorem](../finite-origin-kernel-rigidity/RESULTS.md)
instead uses an actual empirical-limit law and regularity to transport a
boundary value. Here the law is the Parry measure of a proposed constrained
support, is not assumed to be an actual empirical limit, and may have hard
zero transitions.

**What is different.** Generic synchronization does not repair the old
memory-growth proof: on the positive-entropy mixing shift forbidding `00`,
the signed transfer sends the constant function `1` to the constant `-1`,
since every allowed adjacent OR is one. Here invariance makes an exact
kernel cocycle available, and the zero loop converts its forced value
into the Perron eigenvalue of the whole support.

**Uncertainty resolved and consequence.** A nontrivial invariant
irreducible finite-type support containing zero cannot be a proper
hard-constrained candidate. The remaining proper-support question is
restricted to supports with uniformly bounded zero runs and uniformly
bounded one runs. A proper finite-type forward barrier for any actual
finite nonzero seed is excluded, even if reducible. This does not identify
any actual singleton limit.

**Smallest decisive tests and controls.** Literal Rule 30 cones check the
first-arrival indices; finite right-zero prefixes check the doubling and
cocycle orientation for several fixed lags. The full shift and the zero
singleton test the two conclusions. The golden-mean shift tests the
necessity of invariance. Rule 240 tests the necessity of Rule 30's
unbounded-period mechanism. These finite checks audit the proof and do
not establish its arbitrary-order or arbitrary-period quantifiers.

**Scaling gate.** The proof is uniform and requires no longer trajectory
or larger support census. No finite control is extrapolated.

## 2. Statement and conventions

Write `(sigma x)_i=x_(i+1)` and put

\[
G=\sigma F,\qquad (Gx)_i=x_i\oplus(x_{i+1}\lor x_{i+2}).
\tag{1}
\]

The same formula defines `G` on right-infinite rows. For a two-sided
subshift `X`, let `X^+` be its set of right-infinite tails. An irreducible
shift of finite type means that its recurrent higher-block presentation
is a strongly connected finite directed graph; aperiodicity is not
assumed.

**Zero-background support theorem.** If `X` is a nonempty irreducible
binary shift of finite type, `0^Z` belongs to `X`, and `F^p(X) subseteq X` for
some integer `p>=1`, then

\[
X=\{0^{\mathbb Z}\}\quad\hbox{or}\quad X=\{0,1\}^{\mathbb Z}.
\tag{2}
\]

The proof occupies Sections 3–7. No assumed temporal periodicity of an
actual Rule 30 center appears in its premises.

## 3. A finite island inside the support

**Finite-island lemma.** If an irreducible binary shift of finite type
contains `0^Z` and is not its singleton, it contains a nonzero
finite-support row.

Choose a memory `m>=1` presentation whose vertices are allowed length-`m`
words. The vertex `0^m` has its zero self-loop. Nontriviality supplies an
edge carrying a one. Strong connectivity gives a finite closed walk from
`0^m` through that edge and back to `0^m`. Pad the walk in both directions
with the zero self-loop. Its bi-infinite label row has finite, nonempty
support. Trim its finite nonzero part to a word `w` beginning and ending
with one. After a spatial translation the row is `0^infinity w 0^infinity`.

In particular, for every integer `n>=0`,

\[
z_n=0^n w0^\infty\in X^+,
\qquad Sz_n=z_{n-1}\quad(n\ge1),
\tag{3}
\]

where `S` removes the first bit of a one-sided row. Also `z_n` tends to
`0^infinity` as `n` tends to infinity. This constructs the approaching
points inside the actual support; it does not assume that an arbitrary
isolated singleton pattern is allowed there.

## 4. Unbounded pure periods of the finite islands

**Finite-prefix period lemma.** A right-infinite row that is zero beyond
position `N-1` has a pure `G` period that is a power of two.

The zero tail remains fixed. On the first `N` bits the map is triangular:
each bit is replaced by itself XOR a function of bits strictly to its
right. It is therefore a permutation. More explicitly, if the strict
right tail has least period `P`, the preceding bit is either unchanged
or flipped after `P` steps. Its joint period is exactly `P` or `2P`.
Starting with the zero suffix proves pure periodicity and the power-of-two
assertion by induction; there is no transient.

Let `P_n` be the least `G` period of `z_n` from (3).

**First-arrival lemma.** For every `n>=1`, the first time at which
`(G^t z_n)_0=1` is `ceil(n/2)`. Consequently

\[
P_n>\lceil n/2\rceil.
\tag{4}
\]

To prove the arrival time, view `z_n` as the nonnegative portion of the
finite full-line row with left support edge `n`. Before time `ceil(n/2)`,
the `G` cone at zero contains only initial zeros. Under ordinary Rule 30,
the left support edge moves one cell left at each step, and the first two
bits at that edge are both one after every positive step: the two relevant
local neighborhoods have left exterior zero and see the leading one.
As `G^t=sigma^t F^t`, the left edge in the `G` frame is `n-2t`. At
`t=ceil(n/2)`, site zero is the first or second bit of that edge, so it
is one. If `P_n<=ceil(n/2)`, pure periodicity would repeat this one at an
earlier nonnegative time, contradicting the first arrival. This proves (4).

Fix the iterate `p` in the theorem and write

\[
H=G^p,\qquad Q_n=P_n/\gcd(P_n,p).
\tag{5}
\]

Thus `Q_n` is the least pure `H` period of `z_n` and is unbounded.
Commutation with `S` and the triangular first-bit update show that

\[
Q_n\in\{Q_{n-1},2Q_{n-1}\}\quad(n\ge1).
\tag{6}
\]

There must therefore be infinitely many doublings in (6). This remains
true for every fixed positive integer `p`, including even `p`.

For the exact parity associated with a doubling, define

\[
a(z)=z_0\lor z_1,\qquad
A_p(z)=\bigoplus_{r=0}^{p-1}a(G^r z).
\tag{7}
\]

For a bit `b` prepended to a tail `z`,

\[
H(bz)=(b\oplus A_p(z))\,Hz.
\tag{8}
\]

If `z` has least `H` period `Q`, let

\[
\epsilon_p(z)=\bigoplus_{k=0}^{Q-1}A_p(H^kz).
\tag{9}
\]

Equation (8) gives `H^Q(bz)=(b XOR epsilon_p(z))z`. The prefix period
is `Q` when `epsilon_p(z)=0` and `2Q` when it is one. In particular,

\[
Q_n=2Q_{n-1}\quad\Longleftrightarrow\quad
\epsilon_p(z_{n-1})=1.
\tag{10}
\]

## 5. An invariant Parry measure and its reverse kernel

Let `lambda` be the Perron eigenvalue of the irreducible higher-block
adjacency matrix for `X`, and let `mu` be its Parry measure. This is the
unique spatially stationary maximal-entropy measure on `X`, has full
support relative to `X`, and has entropy `log_2(lambda)`. It is a
finite-order Markov measure in the binary coordinates. These assertions
hold for irreducible graphs even when their period exceeds one.

For clarity, if `l,r` are positive left and right Perron eigenvectors,
the transition probability on an edge from `u` to `v` is
`r_v/(lambda r_u)`, and the stationary state weights are proportional
to `l_u r_u`. The entropy bound and uniqueness follow by comparing an
arbitrary stationary edge process with these transitions: its entropy
is at most `log_2(lambda)`, with the deficit the expected conditional
relative entropy. Equality requires those Markov transitions. The
higher-block presentation is a conjugate presentation of `X`.

Rule 30 preserves spatial entropy of every stationary measure. Given a
length-`N` output block of `F^p` and the `2p` rightmost input bits, left
permutivity reconstructs the whole input block of length `N+2p`.
The two block entropies therefore differ by at most `2p` bits. Dividing
by `N` and taking entropy rates proves preservation. Since `F^p(X) subseteq X`,
the image `(F^p)_*mu` is another maximal-entropy measure supported on `X`.
Uniqueness gives

\[
(F^p)_*\mu=\mu,\qquad H_*\mu=\mu.
\tag{11}
\]

Define the reverse conditional kernel on `X^+` by

\[
g(z)=\Pr_\mu(X_{-1}=1\mid X_{[0,\infty)}=z),
\qquad h(z)=1-2g(z).
\tag{12}
\]

Use its finite-memory version supplied by the reverse Markov chain.
It is continuous on `X^+`, including at zero-probability individual
tails. No extension of this kernel to tails outside `X^+` is required.

**Iterate-kernel identity.** For every `z` in `X^+`,

\[
g(Hz)=A_p(z)+(1-2A_p(z))g(z),
\qquad h(Hz)=(-1)^{A_p(z)}h(z).
\tag{13}
\]

To prove it, take a full row `X` with law `mu`, put `Z=X_[0,infinity)`,
and let `U=(HX)_(-1)`. The conditioning fields
`B=sigma(HZ)` and `A=sigma(Z)` satisfy `B subseteq A`. By (8),
`U=X_(-1) XOR A_p(Z)`. Thus

\[
H(U\mid A)=H(X_{-1}\mid Z)=h_\sigma(\mu)
                 =H(U\mid B),
\tag{14}
\]

where spatial stationarity identifies reverse one-site conditional
entropy with spatial entropy rate, and the final equality uses (11).
The conditional-entropy difference for these nested fields is the
expected binary relative entropy between their conditional probabilities.
Equality makes those probabilities agree almost surely, including
deterministic endpoint probabilities. This proves (13) almost surely.
Both sides are continuous on `X^+`, whose tail law has full relative
support, so the identity holds everywhere on `X^+`.

## 6. Doublings force fairness at the zero tail

**Constrained zero-anchor lemma.** Under the preceding hypotheses,

\[
g(0^\infty)=\tfrac12.
\tag{15}
\]

For every doubling in (6), iterate (13) around the `Q_(n-1)`-cycle of
`z_(n-1)`. By (9) and (10) the accumulated sign is minus one. Hence
`h(z_(n-1))=-h(z_(n-1))`, so `g(z_(n-1))=1/2`. Doublings occur for
unbounded `n`, and `z_(n-1)` tends to `0^infinity`. Continuity proves
(15).

Equivalently, if the finite-memory kernel had a different value at zero,
then for all sufficiently large `n` its value at `z_n` would equal that
same nonfair value. Equation (13) would prohibit every further period
doubling. The resulting bounded `Q_n` would contradict (4) and (5).
This makes explicit the incompatible finite-memory and first-arrival
bounds.

## 7. The zero self-loop forces full entropy and full support

Let `v=0^m` be the zero state of the higher-block presentation. The
Parry reverse transition probability from `v` to its zero predecessor
is

\[
\Pr(\hbox{preceding symbol }0\mid 0^\infty)
=\frac{l_v}{\lambda l_v}=\frac1\lambda.
\tag{16}
\]

Indeed the reverse probability of an allowed edge `u -> v` is
`l_u/(lambda l_v)`, by the transition and stationary weights of
Section 5. Conditional on the current state, its infinite future adds
no information about its predecessor.

Combining (15) and (16) gives `1/lambda=1/2`, hence `lambda=2` and
`h_top(X)=1` bit per site. A proper binary subshift forbids some finite
word of length `L`; its words of length `kL` then number at most
`(2^L-1)^k`, by considering aligned blocks. Its entropy is at most
`log_2(2^L-1)/L<1`. Therefore `X` cannot be proper. This proves (2).

The zero singleton was excluded only when constructing the nonzero
finite island; it supplies the other alternative in the theorem.

## 8. Consequences and exact remaining scope

**Finite-seed barrier corollary.** Let `X` be any binary shift of finite
type, with no irreducibility assumption. If `F^p(X) subseteq X` for some
`p>=1` and `X` contains a nonzero finite-support row, then `X` is the full
shift.

Choose a memory-`m` graph for `X`. Its zero vertex exists because the
spatial translates of a finite-support row converge to `0^Z`. Let `X_0`
be the irreducible subshift given by the strongly connected component
of this zero vertex. Every finite-support row of `X` follows a path
that starts and ends at the zero vertex; every vertex of that path lies
in its strongly connected component. Thus every such row belongs to
`X_0`, and the given nonzero one makes `X_0` nontrivial.

Finite-support rows are dense in `X_0`: take any finite allowed path in
that component, join its ends from and to the zero vertex, and pad with
zero loops. Rule 30 preserves finite support. Therefore `F^p` maps every
finite-support row in `X_0` to a finite-support row in `X`, which is again
in `X_0`. Continuity gives `F^p(X_0) subseteq X_0`. The support theorem
forces `X_0`, and hence `X`, to be the full shift.

In particular, the closed spatial subshift generated by all time rows of
the singleton orbit is either the full shift or is not of finite type.
Any proper forward-invariant spatial constraint expressible by finitely
many forbidden words therefore excludes that orbit's initial seed. This
removes a finite-memory barrier formulation; it does not prove that the
orbit closure is the full shift or that its center is aperiodic.

**Invariant Markov corollary.** For every `p>=1`, an irreducible,
spatially stationary finite-order binary Markov law invariant under
`F^p`, whose support contains `0^Z`, is either `delta_(0^Z)` or fair
Bernoulli.

Its support is an irreducible shift of finite type mapped onto itself
by `F^p`. The support theorem makes it either the zero singleton or
the full shift. In the latter case apply the retained all-order
full-support Markov/Gibbs classification. The original measure need
not itself be the Parry measure used to prove the support theorem.

**Bounded-run corollary.** Every proper irreducible positive-entropy
binary shift of finite type satisfying `F^p(X) subseteq X` excludes both constant
rows. Consequently there are finite integers `M_0,M_1` such that
`0^(M_0)` and `1^(M_1)` never occur in any row of `X`.

The theorem excludes zero. If one belonged to `X`, then
`F^p(1^Z)=0^Z` would put zero in `X` as well. For a closed spatial
subshift, arbitrarily long runs of a symbol yield its constant row by
translation and compactness. This proves the uniform bounds. It is not
a claim that both bounds are independent of `X`.

The existence of a proper positive-entropy invariant irreducible
finite-type support with such bounded runs remains unresolved. No
uniform inverse-memory growth theorem on that class, and no
positive-entropy counterexample in that class, is established here.

For P2, the theorem removes full support as an independent assumption
once an actual empirical limit is known to be spatially stationary,
irreducible finite-order Markov, nontrivial, and to contain the zero
row in its support. None of those actual-limit regularity or support
premises is supplied by this report. Identifying every singleton
empirical limit as fair would imply P2. Fairness of an actual limit
also gives the retained temporal-word and lag-mismatch implications
toward P1; density one-half alone is not used to infer P1.

The arbitrary-period entropy-profile criterion remains a separate route.
This theorem does not prove the actual entropy lower bound, does not
exclude every positive-entropy periodic-wall law, and makes no P3 claim.

## 9. Controls and reproduction

The [independent checker](verify.py) uses a numbered-rule implementation
and a separately implemented packed characteristic update. It verifies
front positions and first-arrival times on four finite islands, exact
prefix periods and doubling parity for five fixed iterate values, and
the following scope controls:

* The fair full-shift Parry kernel has `lambda=2` and `g=1/2`.
* The zero singleton has no nonzero island; its kernel is deterministic.
* The irreducible positive-entropy shift forbidding `11` contains zero,
  but the allowed word `0010` maps to `11`. It is not invariant. Its
  Perron root satisfies `lambda^2-lambda-1=0`, so its zero-loop reverse
  probability is not one half.
* For Rule 240, `sigma F` is the identity. Finite islands have bounded
  characteristic periods, so the essential unbounded-period step fails.
  Proper positive-entropy shifts are indeed preserved by its ordinary
  shift dynamics.

```sh
uv run --no-project python experiments/rule30/invariant-sft-zero-rigidity/verify.py
```

The [receipt](verification.json) stores all finite controls and hashes of
this report and its checker. Sections 3–8 are written proofs, not finite
observations or Lean formalizations. The checker is not evidence for an
unproved extension to bounded-run supports or actual singleton limits.
