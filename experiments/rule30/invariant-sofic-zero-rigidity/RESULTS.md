# A sofic extension when every zero cycle is a loop

The finite-type support theorem extends to a specified class of irreducible
sofic supports. The proof uses an almost-sure kernel identity on a cylinder
of positive measure; it does not assume that a hidden Markov kernel is
continuous at every eventually-zero tail. Longer zero cycles remain a
distinct unresolved case.

## 1. Comparison and claim card

**Exact statement and quantifiers.** Let a finite strongly connected
directed graph, with edges labelled in `{0,1}`, be left-resolving: for each
vertex and each label, there is at most one incoming edge with that label.
Let `X` be its full-line label shift. Assume `0^Z` belongs to `X` and every
directed cycle consisting only of zero edges is a self-loop. For every
`p>=1`, if ordinary Rule 30 satisfies `F^p(X) subseteq X`, then `X` is the
zero singleton or the full binary shift.

**Domain and retained information.** The zero-cycle condition is a
condition on the displayed left-resolving presentation. No assertion is
made that every irreducible sofic shift admits such a presentation. The
graph is irreducible, its labels are the physical binary cells, and
forward containment under the specified iterate is retained.

**Closest retained results.** The
[finite-type theorem](../invariant-sft-zero-rigidity/RESULTS.md) uses the
finite-memory reverse kernel of a Parry measure. Its support argument
applies to every binary SFT containing a nonzero finite row, even when
reducible. The new argument admits genuinely non-finite-type supports but
does not remove irreducibility for arbitrary sofic presentations. The
[continuous signed-cocycle zero anchor](../conditional-entropy-rigidity/RESULTS-BACKWARD-BASIN.md#81-the-zero-configuration-is-also-a-forced-zero-of-the-cocycle)
supplies the period-doubling mechanism, not a backward-basin density
premise. The
[entropy identity](../conditional-entropy-rigidity/RESULTS.md) supplies an
almost-sure cocycle. Finite temporal-pair graphs and the compact subsystem
in `RESULTS-r1-observable-fusion.md` concern a different encoding and do
not imply a spatial sofic presentation of an actual orbit closure.

**What is different.** A hidden Markov reverse kernel can retain a phase
through arbitrarily long zero runs. When all zero cycles are loops, its
probability of a preceding zero is nevertheless exactly constant on one
zero cylinder. This weaker local statement suffices: a finite return
cylinder propagates the almost-sure cocycle without evaluating it at an
exceptional eventually-zero point.

**Uncertainty resolved.** Proper invariant irreducible sofic supports with
such a presentation are excluded if they contain zero. A proper sofic
support outside this class may retain a zero cycle of length greater than
one. No general sofic rigidity theorem or singleton P1/P2 conclusion is
claimed.

**Decisive controls.** The even-length-one-run shift is irreducible and
sofic but not finite type, and has the required zero loop. It is not Rule
30 invariant. The duplicated-pair shift is Rule 90 invariant and has a
zero cycle of length two; its hidden phase survives every zero padding.
Rule 240 has a trivial characteristic map and fails the unbounded-period
step even on finite-type supports.

**Scaling gate.** All unbounded statements below have written proofs.
Finite checks audit graph orientation, local identities and stated
controls. No larger period or support census is needed.

## 2. Presentation and Parry measure

Write `V` for the vertex set and `A` for the adjacency matrix, counting
edges. Its Perron eigenvalue is `lambda`, with positive left and right
eigenvectors `l,r`. The edge Parry chain has transition probability
`r_v/(lambda r_u)` on an edge `u -> v` and stationary vertex weights
proportional to `l_u r_u`. Its reverse probability for that edge is

\[
 \frac{l_u}{\lambda l_v}.
\tag{1}
\]

The binary label measure `mu` has full support relative to `X` and is the
unique spatially stationary maximal-entropy measure on `X`, with entropy
`log_2(lambda)`. The following argument records the needed scope.

Given a label word and its terminal vertex, left resolution reconstructs
its entire edge word backwards. Thus the number of possible lifts of a
length-`N` label block is at most `|V|`, independently of `N`. Edge and
label block entropies differ by at most `log_2|V|`, so the factor preserves
entropy rate for every stationary edge measure.

Every stationary label measure has a stationary lift. To obtain a lift
first, choose one full lifted row for each nonempty length-`2n+1` label
cylinder and assign it that cylinder's measure. A subsequential weak
limit projects to the given measure. Spatial Cesaro averages and another
weak limit make the lift stationary, preserving its projection. Hence
the maximal entropy of the label shift equals that of the edge shift.
For the latter, comparing the conditional next-edge probabilities with
the Parry probabilities gives entropy
`log_2(lambda)` minus an expected nonnegative relative entropy. Equality
forces the Parry transition law; irreducibility gives its unique
stationary vertex distribution. This proves the stated uniqueness on
`X` as well. Every allowed finite path has positive Parry probability,
which proves full relative support.

For spatially stationary binary measures, left permutivity preserves
entropy rate under `F^p`: a length-`N` output block and the `2p` rightmost
input bits reconstruct the length-`N+2p` input block. Both entropy
inequalities have a boundary cost at most `2p`. If `F^p(X) subseteq X`,
the image of `mu` is consequently another maximal-entropy measure on
`X`, so

\[
 (F^p)_*\mu=\mu.
\tag{2}
\]

This uses forward containment, not an assumed surjectivity of the
restricted map.

## 3. A constant reverse probability on a zero cylinder

**Zero-cylinder kernel lemma.** Under the presentation assumptions, put
`m=|V|`. For `mu`-almost every right tail `z` beginning in `0^m`,

\[
 \Pr_\mu(X_{-1}=0\mid X_{[0,\infty)}=z)=\frac1\lambda.
\tag{3}
\]

Define the partial predecessor map `R_0(v)=u` when there is a zero edge
`u -> v`. It is a partial function precisely because the presentation is
left-resolving. A zero path of length `m` with terminal vertex `v_m` has
initial vertex `v_0=R_0^m(v_m)`. A partial functional orbit that lasts
`|V|` steps has by then reached a cycle. By hypothesis that cycle is a
self-loop, so `R_0(v_0)=v_0`.

Condition on this initial hidden vertex and on the full future labels.
The past of the Parry chain is independent of its future given the
vertex. The unique preceding zero edge is the loop at `v_0`; (1) gives
its probability as `1/lambda`. Averaging over all hidden initial vertices
compatible with the future labels leaves this value unchanged. This
proves (3). Uniqueness of the hidden state and synchronization by a zero
word are unnecessary.

In particular, for any version of the binary reverse kernel
`g(z)=Pr(X_-1=1 | X_[0,infinity)=z)`,

\[
 h(z):=1-2g(z)=\frac2\lambda-1
 \quad\hbox{almost surely on }[0^m].
\tag{4}
\]

No kernel value at the individual point `0^infinity` has been specified.

## 4. The almost-sure cocycle and a positive-measure return

Use the spatial-shift convention `(sigma x)_i=x_(i+1)` and put

\[
 G=\sigma F,\quad (Gz)_i=z_i\mathbin\oplus(z_{i+1}\lor z_{i+2}),
 \quad H=G^p.
\]

The right half evolves autonomously under `G`. For a bit `b` prepended to
the right tail `z`,

\[
 H(bz)=(b\oplus A_p(z))Hz,\qquad
 A_p(z)=\bigoplus_{j=0}^{p-1}((G^jz)_0\lor(G^jz)_1).
\tag{5}
\]

By stationarity and (2), `H_*mu=mu`. Let `U=(HX)_-1` and `Z=X_[0,infinity)`.
The conditioning fields generated by `HZ` and by `Z` are nested. Equation
(5), stationarity and invariance give

\[
 H(U\mid Z)=H(X_{-1}\mid Z)=h_\sigma(\mu)=H(U\mid HZ).
\tag{6}
\]

Equality for these nested conditioning fields makes the conditional
binary probabilities equal almost surely. Hence

\[
 h(Hz)=(-1)^{A_p(z)}h(z)
\tag{7}
\]

almost surely. Invariance permits iteration for any finite number of
steps. No continuity of `h` away from the cylinder in (4) is required.

Suppose `X` is nontrivial. A zero loop and irreducibility give a finite
path from that loop through an edge labelled one and back to the loop.
Padding with zero loops supplies a nonzero finite-support row in `X`.
After removing initial and final zeros from its finite word, write its
right tail as `w0^infinity`, with `w` beginning and ending in one. Spatial
translation gives

\[
 z_n=0^n w0^\infty\in X^+,\qquad n\ge0.
\]

The finite-prefix period and first-arrival lemmas of the
[finite-type report, Section 4](../invariant-sft-zero-rigidity/RESULTS.md#4-unbounded-pure-periods-of-the-finite-islands)
apply to these actual finite tails without any finite-type assumption.
Their pure `G` periods `P_n` are powers of two, are unbounded, and satisfy
`P_(n+1)/P_n` in `{1,2}`. Briefly, `G` is triangular with coefficient one
on the current bit on every finite right-zero prefix, so adjoining one
left bit either preserves or doubles its period. The first one reaches
site zero at `ceil(n/2)` for `n>=1`, by Rule 30's advancing left edge and
its permanent first two one bits after one update. Thus `P_n>ceil(n/2)`.

The `H` periods are `Q_n=P_n/gcd(P_n,p)`. They remain unbounded, with
`Q_(n+1)/Q_n` in `{1,2}`. At infinitely many indices `n`, therefore,

\[
 Q_{n+1}=2Q_n.
\]

By (5), such a doubling says that the accumulated sign around the
`Q_n`-cycle of the right tail `z_n` is odd:

\[
 \bigoplus_{j=0}^{Q_n-1}A_p(H^jz_n)=1.
\tag{8}
\]

Choose such an `n>=m`. At `z_n`, both the initial tail and its `H^(Q_n)`
image begin in `0^m`. These two finite-prefix conditions and (8) depend
on only finitely many coordinates. They consequently hold on a
relative cylinder `U` containing `z_n`. Full relative support gives
`mu^+(U)>0`.

For almost every `z` in `U`, both endpoint kernel values equal
`a=2/lambda-1` by (4), while iterating (7) gives `h(H^(Q_n)z)=-h(z)`.
The exceptional set for the endpoint value also has measure zero because
`H` preserves the tail measure. It follows that `a=-a`, hence

\[
 \lambda=2.
\tag{9}
\]

**Sofic support theorem with zero loops.** The claim in Section 1 follows.
Indeed `h_top(X)=log_2(lambda)=1`. Every proper binary subshift forbids
some length-`L` word and has at most `(2^L-1)^k` words of length `kL`.
Its entropy is strictly smaller than one. Thus `X` is the full shift.
The zero singleton supplies the other possibility.

## 5. A genuinely non-finite-type control

Consider the graph

```text
A --0--> A,    A --1--> B,    B --1--> A.
```

It is strongly connected and left-resolving. Its only zero cycle is the
loop at `A`. The binary label shift requires every finite run of ones
between two zeros to have even length. It contains `0^Z` and the finite
island `11`, and its adjacency Perron root satisfies
`lambda^2-lambda-1=0`.

This shift is not of finite type. The words `0 1^(2k+1) 0` are forbidden
for every `k>=0`, whereas every proper contiguous subword is allowed.
Their unbounded lengths exclude a finite forbidden-word description.
Thus the theorem covers a class strictly beyond finite type.

The invariance assumption fails: ordinary Rule 30 sends the allowed
finite row `{0,1}` to `{-1,0,2}`. The output contains `010` at sites
`1,2,3`, a forbidden odd one-run. The theorem excludes invariance under
every other positive iterate as well; the one-step check alone does not
establish that all-iterate conclusion.

## 6. Longer zero cycles: exact block identity and remaining target

**Zero-block probability lemma.** In any finite irreducible left-resolving
binary presentation containing a zero cycle, let `d` be a common multiple
of all zero-cycle lengths and let `m=|V|`. Its binary Parry measure obeys

\[
 \Pr(X_{[-d,-1]}=0^d\mid Z=z)=\lambda^{-d}
 \quad\hbox{almost surely on }[0^m].
\tag{10}
\]

The length-`m` zero future places the initial hidden state on a zero
cycle. Its preceding `d` zero edges return to that same state. Multiplying
the reverse probabilities (1) telescopes to `lambda^(-d)`, independent
of the hidden state. This proves (10) without a kernel-continuity premise.

For `H=G^p`, a fixed right tail determines a permutation `Phi_z` of the
`d` bits immediately to its left. The update is triangular with diagonal
coefficient one. The same nested-conditioning argument as (6), now for
the whole block, proves the almost-sure transport law

\[
 \pi_{Hz}=(\Phi_z)_*\pi_z,
\tag{11}
\]

where `pi_z` is the conditional distribution of that block given the
right tail. Its conditional entropy is `d h_sigma(mu)` by the spatial
chain rule. There is no assertion that `pi_z` is pointwise continuous.

**Sufficient block-return condition.** Suppose a periodic finite right
tail `z` begins in `0^m`, `H^qz=z`, and the induced `q`-step permutation
of the preceding `d` bits has the orbit of `0^d` of length `2^d`. Then
`lambda=2`, and the invariant support is the full shift.

For a proof, choose a finite cylinder about `z` on which the first
`2^d` returns start and finish in `[0^m]` and have this same block
permutation. These are finitely many cone conditions. On a set of
positive measure inside the cylinder, (10) and repeated (11) assign
probability `lambda^(-d)` to every block in that orbit. The orbit is the
whole block alphabet, so `2^d lambda^(-d)=1`.

More generally an orbit of length `L` gives the lower bound
`lambda>=L^(1/d)`. For the particular tails `z_n=0^n w0^infinity` above,
the orbit length of the all-zero preceding block under one full tail
return is exactly `Q_(n+d)/Q_n`. Thus

\[
 Q_{n+d}=2^d Q_n\quad\hbox{for some }n\ge m
\tag{12}
\]

is a concrete sufficient condition. The following exact obstruction shows
that it cannot occur for this finite-island family when `d>=3`.

**Three-prefix holonomy lemma.** Let a right-infinite tail `z` have least
pure period `Q` under `G`. Prepend bits successively, first `v` adjacent
to `z`, then `u`, then `w`. If the first two extensions have least periods
`2Q` and `4Q`, the third has least period `8Q` if and only if `Q` is odd.
When `Q` is even, its least period stays `4Q`. This conclusion holds for
every choice of the three initial prepended bits.

All sums in this proof are in `F_2`. Denote their time-dependent values
by `v_t,u_t,w_t`, and the first tail bit by `z_0(t)`. The first doubling
gives `v_(t+Q)=v_t+1`. Since

\[
 (v\lor b)+((v+1)\lor b)=1+b,
\tag{12a}
\]

the toggle of `u` over `2Q` steps is

\[
 \bigoplus_{t=0}^{2Q-1}(v_t\lor z_0(t))
 =\bigoplus_{t=0}^{Q-1}(1+z_0(t)).
\tag{12b}
\]

The assumed second doubling makes this parity one, and therefore
`u_(t+2Q)=u_t+1`. Meanwhile `v` has period `2Q`. Pairing terms `2Q`
apart gives the toggle of `w` over `4Q` steps:

\[
 \begin{aligned}
 \bigoplus_{t=0}^{4Q-1}(u_t\lor v_t)
 &=\bigoplus_{t=0}^{2Q-1}(1+v_t)\\
 &=\bigoplus_{t=0}^{Q-1}\bigl((1+v_t)+(1+v_t+1)\bigr)
 =Q\pmod2.
 \end{aligned}
\tag{12c}
\]

The full tail of `w` already has least period `4Q`, so its extension
has period exactly `4Q` or `8Q`, according to this toggle. This proves
the lemma. In particular, no periodic tail allows four consecutive
doublings: the last three would start with the even period `2Q`.

**Finite-tail obstruction for every iterate.** For a finite right tail,
every pure `G` period is a power of two. If that period is one, the fixed
tail must be `b0^infinity`: the fixed-point equations force every bit
strictly to the right of bit zero to vanish. The first prepend toggles
by `b`. If it doubles the period, then `b=1`, and (12b) for `Q=1` is
`1+b=0`; the next prepend cannot double. Thus three consecutive
doublings are impossible for every finite tail, including period-one
tails.

This remains true for `H=G^p`, for every fixed `p>=1`. Write its underlying
`G` prefix periods as `P_n=2^(k_n)` and put `s=v_2(p)`. Then

\[
 Q_n=2^{\max(k_n-s,0)},\qquad k_{n+1}-k_n\in\{0,1\}.
\tag{12d}
\]

Every doubling of `Q_n` requires a doubling of `P_n` at the same
prepend. Three consecutive `H` doublings would consequently give three
consecutive `G` doublings, which were just excluded. Hence (12) fails
for every `n` when `d>=3`, for every finite island `w`, every positive
iterate `p`, and every choice of initial prefix bits. More generally,
a single full return of a periodic finite tail cannot act transitively
on a block of three or more preceding bits. A return longer than the
least period is a power of the least-return permutation and cannot have
a larger orbit.

The minimal finite-tail control `z=0010^infinity` has period two. For
all eight choices of the three prepended bits its successive prefix
periods are exactly `2,4,8,8`. This confirms both the possibility of two
successive doublings and the forced failure of the third; it is not the
proof of the uniform restriction.

The catalog comparison distinguishes three different maps and domains.
The retained [backward-basin spacing theorem](../conditional-entropy-rigidity/RESULTS-BACKWARD-BASIN.md)
concerns spatial periods along inverse iterates of `G`. The
[triangular-core spacing theorem](../../../docs/rule30/RESULTS-p3/RESULTS-p3-triangular-core-power.md)
concerns temporal periods under the different reset map
`H_core(x)=(x>>2) XOR((x>>1) OR x)`. The
[Peel-lift spacing theorem](../p1-period2-invariant/RESULTS-PEEL-LIFT-MONOID.md)
concerns four-symbol inverse lifts. None is used as a temporal-prefix
doubling theorem for the permutation map `G` here.

Consequently the general longer-zero-cycle problem cannot be closed by
the single-return condition (12) for `d>=3`. The next two subsections
justify combining returns at different finite tails when their cylinders
force the same hidden vertex. The third gives an unrestricted two-tail
example whose return group is transitive at every depth. Realizing enough
such actions within one hidden-vertex class of an arbitrary invariant
sofic support remains unproved. Returns at just one periodic tail still
generate only powers of its single return permutation. For zero cycles
of lengths at most two, arbitrarily late pairs of consecutive prefix
doublings would suffice; no theorem forcing those pairs for every finite
island is established.

### 6.1 Synchronizing cylinders and finite islands at a zero vertex

Call an allowed word **reverse synchronizing to v** if every path carrying
that word has initial vertex v. This refers to finite labelled paths;
it does not assume almost-sure uniqueness of an entire hidden lift.

**Synchronizing quotient lemma.** Every finite strongly connected
left-resolving presentation has a strongly connected left-resolving
quotient presenting the same label shift and admitting a reverse
synchronizing word. If the shift contains a nonzero row, then at every
zero-cycle vertex v of this quotient there is a nonzero closed path
whose label w is reverse synchronizing to v. In particular, `w0^infinity`
and `0^(k ell)w0^infinity` are allowed finite right tails with reverse
synchronizing prefixes forcing v, for every `k>=0`, where ell is the
length of the zero cycle through v.

**Proof.** Identify vertices having the same language of finite paths
ending there. The partial predecessor maps `R_a` descend to these classes:
existence of an incoming a-edge agrees, and the incoming language at
`R_a(v)` consists exactly of the words u for which ua ends at v.
Use these descended partial maps as the quotient edges, merging parallel
copies. Consequently the quotient is left-resolving. A quotient path lifts
backwards from any representative of its terminal class, so the quotient
adds no finite label words and presents the same shift. Strong
connectivity descends as well.

In the quotient, choose a word s whose nonempty set of possible initial
vertices has minimum cardinality. If that set contained distinct vertices
v and v', some finite word a would end at one but not the other, since
their incoming languages differ. Prepending a to s gives a nonempty set
of possible initial vertices of strictly smaller cardinality: reverse
reading is a partial function and loses at least one of the old states.
This is a contradiction. Thus s is reverse synchronizing. If s is empty,
the quotient has one vertex and any allowed nonempty word suffices.

Suppose s starts at u, and choose one s-path ending at u'. Given a
zero-cycle vertex v, strong connectivity supplies a path from v to u and
a path from u' back to v through an edge labelled one. Concatenate their
labels as w. Every w-path must start its s-subpath at u; left resolution
then reconstructs the preceding path uniquely back to v. Hence w is
reverse synchronizing to v, and the selected path is closed at v and
contains a one. Zero-cycle padding supplies both infinite zero tails.
Prepending a multiple of ell zeros again forces initial vertex v. QED.

After this quotient, Section 2 supplies its Parry chain and the same
unique maximal-entropy label measure. Its Perron root is still determined
by the entropy of the unchanged label shift. No lifting of F or G to a
map on hidden paths is used.

### 6.2 Different islands can preserve one common conditional law

Assume `F^p(X) subseteq X` for a fixed `p>=1`, and put `H=G^p`. The
presentation may have zero cycles of arbitrary lengths. For a vertex v
let `nu_v^(r)` be the distribution of the r labels immediately preceding
v in the stationary Parry chain, for any `r>=1`. For a binary block b in
physical left-to-right order, left resolution gives at most one path
labelled b ending at v. If this path starts at u, telescoping (1) gives

\[
 \nu_v^{(r)}(b)=\frac{l_u}{\lambda^r l_v};
 \qquad \nu_v^{(r)}(b)=0\text{ if no such path exists}.
\tag{12e}
\]

On any relative right-tail cylinder C whose label prefix is reverse
synchronizing to v, the conditional block law `pi_z` equals `nu_v^(r)`
almost surely. Indeed every lift has initial hidden vertex v, and the
past and future of the Parry chain are independent conditional on that
vertex. This conclusion requires no value of the kernel at an individual
finite tail.

**Common-vertex return theorem.** Let C be such a cylinder, let
`z in C` be a finite right tail, and let `q>=1` satisfy `H^q z=z`.
Let `P_(z,q)^(r)` be the permutation of the preceding r bits induced by
`G^(pq)` with right tail z. Then

\[
 (P_{z,q}^{(r)})_*\nu_v^{(r)}=\nu_v^{(r)}.
\tag{12f}
\]

Thus, at every block length r, all such return permutations from any
collection of finite islands with reverse synchronizing prefixes forcing
the same vertex v generate a group preserving one common distribution
`nu_v^(r)`. The cylinders need not intersect. Finite right tails have pure
periods under H because G is a triangular permutation of every finite
right-zero word space, so return times exist for every such island.

**Proof.** Write `C=[w] intersect X^+`. Fix the first
`|w|+2pq` coordinates of z to form a relative cylinder U. Since G uses
only the current bit and the next two bits, `U subset C` and
`H^q(U) subset C`. Moreover the action on the preceding r bits depends
on the right tail only through its first `2pq` coordinates. It is a
permutation, triangular with coefficient one on each current bit, and
is the same permutation `P_(z,q)^(r)` throughout U.

Full relative support gives `mu^+(U)>0`. Equation (11) applies with
block length r and can be iterated q times. Its exceptional sets and
the exceptional sets for the endpoint cylinder laws remain null under
the required preimages, because H preserves `mu^+`. Consequently, for
almost every y in U,

```
nu_v^(r) = pi_(H^q y) = (P_(z,q)^(r))_* pi_y
         = (P_(z,q)^(r))_* nu_v^(r).
```

This proves (12f). Repeating the argument separately for each island
gives identities on the same finite probability vector. Products and
inverses of its preserving permutations also preserve it; neither a
common point of the cylinders nor a simultaneous hidden-path lift is
needed. QED.

**Conditional transitivity consequence.** Suppose v lies on a zero cycle
of length ell, r is any positive multiple of ell, and the group of the
common-vertex return permutations has the full `2^r`-element orbit of
`0^r`. Then `lambda=2`, so X is the full binary shift.

Indeed the unique r-step zero predecessor path returns to v, and (12e)
gives `nu_v^(r)(0^r)=lambda^(-r)`. Group invariance makes every block have
this probability. Summing gives `2^r lambda^(-r)=1`. Section 4's entropy
argument then gives the full shift. A common multiple of all zero-cycle
lengths is sufficient but not necessary once v is fixed. Existence of a
transitive common-vertex return group is not asserted.

### 6.3 Two nonzero finite-tail returns generate a transitive group

The single-return obstruction does not extend to arbitrary generated
return groups, even using only nonzero finite tails. This positive
control concerns `p=1` on the unrestricted binary shift.

Read the preceding bits nearest the right tail first. In the ordinary
composition convention, the rightmost map acts first. The literal G
update induces the following automorphisms on these past bits, according
to the first two right-tail bits:

```
00: A=(A,C),       01: B=swap(A,C),
10 or 11: C=swap(B,C).
```

Here `(g,h)` fixes the first bit and applies g or h to the remaining
bits according to that input bit; `swap(g,h)` also flips the first bit.
These recursions follow by writing the next past output as the old bit
XOR the OR of its two neighbours to the right.

The finite tail `z1=10^infinity` is G-fixed, with return action C.
The finite tail `z2=0010^infinity` has the exact two-cycle

```
0010^infinity  --G-->  1110^infinity  --G-->  0010^infinity.
```

The successive boundary pairs are 00 and 11, so its return action is
CA. These two return actions generate `K=<C,CA>=<A,C>`.

**All-depth transitivity.** The group K acts transitively on every
finite past-bit level.

**Proof.** Put `tau=swap(id,id)`. The recursions give `B=tau A` and

\[
 \sigma=CA^{-1}=\operatorname{swap}(\tau,\mathrm{id}),
 \qquad \sigma^2=(\tau,\tau).
\tag{12g}
\]

Thus sigma cycles the second level as `00,11,01,10,00`, and `sigma^2`
flips only the second bit. A fixes both 00 and 01, with respective
sections A and C. Therefore two elements of the stabilizer of 00 in K
have sections

\[
 A|_{00}=A,\qquad
 (\sigma^2 A\sigma^{-2})|_{00}=C.
\tag{12h}
\]

The section homomorphism from that stabilizer consequently has image
containing K. Levels one and two are transitive, by C and sigma.
If level n is transitive, bring the first two bits of each of two
level-`n+2` words to 00, then use the stabilizer sections to map their
remaining n bits, and undo the second prefix move. This proves
transitivity at level `n+2`. Induction covers every level. QED.

This proof uses complete automorphism identities, not finite orbit
extrapolation. Neither z1 nor z2 is asserted to belong to an arbitrary
proper sofic support, and their synchronizing cylinders are not asserted
to force the same hidden vertex there. For `H=G^p`, their least-return
actions are instead `C^p` and `(CA)^(p/gcd(p,2))`; when p is divisible
by four both fix the first past bit. Thus the displayed two-tail proof
supplies no transitivity theorem for every iterate p.

## 7. Rule 90 distinguishes the longer-cycle obstruction

Use the irreducible left-resolving graph

```text
A --0--> B0 --0--> A,
A --1--> B1 --1--> A.
```

Its label shift consists of duplicated-bit rows, allowing either pairing
phase. It has entropy `1/2`, Perron root `sqrt(2)`, contains the finite
row `{0,1}`, and has a zero cycle of length two.

**All-time Rule 90 control.** Let `x_(2i)=x_(2i+1)=a_i`. Under Rule 90,

\[
 (F_{90}x)_{2i-1}=(F_{90}x)_{2i}=a_{i-1}\oplus a_i.
\tag{13}
\]

Hence Rule 90 switches the pairing phase and preserves this proper
irreducible sofic support for every time. The assertion follows directly
from its local rule and does not extrapolate a finite trajectory.

Take left Perron weights `l_A=sqrt(2)`, `l_B0=l_B1=1`. A zero predecessor
has probability `1/2` at state `A` and probability `1` at state `B0`.
Thus (10) gives probability `1/2` for the preceding block `00`, not
`1/4`. On the tail `0^n 11 0^infinity`, the future forces the initial
state to be `A` when `n` is even and `B0` when `n` is odd. The binary
probability of a preceding one is accordingly `1/2` or zero. These tails
converge to zero while retaining two different kernel values.

The finite cylinders `[110]` and `[0110]` are already reverse
synchronizing to A and B0 respectively. Thus their conditional past laws
satisfy `nu_A^(1)(0)=1/2` and `nu_B0^(1)(0)=1`. Synchronization alone
does not make laws at different vertices equal. The common-vertex
restriction in (12f) is essential to the stated transport argument.

For completeness, `G_90=sigma F_90` is `I+S^2`, where `S` shifts the
right tail one place to the left. On `z_n=0^n11 0^infinity`, its exact
period is

\[
 P_n=2^{\lceil\log_2(\lfloor(n+1)/2\rfloor+1)\rceil}.
\tag{14}
\]

Indeed `(I+S^2)^(2^k)=I+S^(2^(k+1))`, which fixes this tail exactly when
`2^(k+1)>n+1`; triangularity makes the least period a power of two.
The doublings occur from an even index `n` to `n+1`. They force the
already-fair `A` phase and leave the deterministic `B0` phase untouched.
This gives a specific failure of the inference from infinitely many
one-bit doublings to fair probabilities for all `d`-bit prefixes.

For Rule 240, `G_240=sigma F_240` is the identity. Proper supports,
including the even-one-run shift, are invariant under its ordinary shift
dynamics, and characteristic finite-prefix periods stay one. Its failure
is the unbounded-period step, distinct from the Rule 90 phase control.

## 8. Consequence and unresolved scope

The theorem excludes a class of proper irreducible sofic spatial barriers
containing an actual nonzero finite row: any such invariant barrier must
lack a left-resolving presentation whose zero cycles are all loops. For a
fixed presentation, longer zero cycles can be checked directly and the
block-return target in Section 6 has explicit finite-dimensional content.
The synchronizing quotient and common-vertex return theorem now justify
combining different finite-island returns on one conditional law, for
arbitrary p and block length. The remaining group question is whether
returns available inside one such vertex class in every nontrivial
invariant support act transitively on a suitable zero-cycle block.
The unrestricted two-island control proves that this is algebraically
possible, but does not supply that support-dependent realization.

This does not show that the spatial orbit closure of the singleton is
sofic, irreducible, or in the specified presentation class. It does not
turn a periodic marked center into a finite-state spatial constraint.
The general sofic finite-origin extension remains open, and a proper
infinite-type nonsofic orbit closure is also possible. No actual
singleton limiting entropy, P1/P2 conclusion or P3 work bound is proved.

The reducible finite-type corollary does not automatically extend to
reducible sofic presentations: a finite labelled island can connect
distinct hidden zero components, rather than lie in one zero component.
Nor does full binary support classify an arbitrary invariant hidden
Markov measure as fair Bernoulli. The Parry measure used here is fair
once its support is full; identifying an actual limiting law with that
measure is an additional premise. The retained full-support Markov/Gibbs
classification requires its own finite-memory or Gibbs hypotheses.

### 8.1. The canonical marked orbit does not supply a finite-type bridge

**Marked-orbit obstruction.** For arbitrary `T>=0,p>=1`, let

\[
 Z_{T,p}=\overline{\{
  \sigma^a(F^{T+kp}\delta_0,\delta_0):a\in\mathbb Z,\ k\ge0
 \}}.
\tag{15}
\]

The second track marks the observer. This is a spatially shift-invariant
closed set, forward invariant under `(F^p,id)`. If the actual center has
period `p` from onset `T`, the marked physical bit is fixed along this
stroboscopic evolution. Thus the construction retains arbitrary onset,
the observer and actual singleton ancestry.

Every point has at most one mark, since two marks would already occur in
a finite cylinder and cannot appear as a limit. Nevertheless the set
contains the finite marked row `(F^T delta_0,delta_0)` against the common
background `(0,0)`. It is therefore not an SFT. If it had memory `m`,
periodically repeating that finite island with more than `m` zero
background symbols between copies would yield only length-`m+1` blocks
already present in the original row. The repeated row would belong to
the proposed SFT but would have infinitely many marks, a contradiction.
This conclusion does not require the periodic-center hypothesis.

Any spatially stationary probability measure on configurations with at
most one mark satisfies

\[
 (2N+1)\Pr(\hbox{mark at }0)\le1.
\]

Hence the probability of a mark anywhere is zero. Such a measure cannot
have full relative support on a set containing a marked row. Moreover,
in any finite labelled graph presenting a shift with at most one mark,
an edge whose label contains a mark cannot belong to a directed cycle:
repeating the cycle would give infinitely many marks. All marked edges
are transient. An auxiliary left/marker/right encoding can make a
finite-type cover but places its observer in a bridge between recurrent
components, which a stationary Parry measure does not observe.

Forgetting the observer does not repair this problem in the unrestricted
trace domain. For every prescribed center trace `C`, triangular
left-input reconstruction realizes `C` with every initial right half
whose center bit is `C_0`. Any finite binary word can consequently occur
arbitrarily far to the right of that observer. The spatial shift-closure
of the unrestricted trace fiber is the full binary shift. Restricting to
the actual finite-origin orbit retains a substantial condition, but no
finite-state spatial description of that restriction has been obtained.

## 9. Reproduction

```sh
uv run --no-project python experiments/rule30/invariant-sofic-zero-rigidity/verify.py
uv run --no-project python experiments/rule30/invariant-sofic-zero-rigidity/verify_return_groups.py
```

The [checker](verify.py) independently implements numbered Rules 30, 90
and 240. It verifies the graph orientation and zero cycles, the local
Rule 90 pairing identity, the exact Rule 30 even-run violation, the
reverse probabilities and finite controls for formula (14). The
[receipt](verification.json) fingerprints the report and checker.
The [return-group checker](verify_return_groups.py) independently compares
numbered-Rule-30 finite-tail returns with the Mealy actions through block
length ten, checks the section and composition orientations, and verifies
exact Rule 90 common-vertex probability transport through block length
eight. Its negative controls reject pooling different hidden vertices and
extending the displayed two-tail transitivity to every iterate. The
[return-group receipt](return_groups_verification.json) fingerprints both
its source and this report. These finite checks audit Sections 6.1–6.3;
the quotient, transport and all-depth transitivity conclusions use their
written proofs.
Sections 2–8 are written arguments, not a claim that finite controls
prove unbounded quantifiers or a Lean formalization.

## 10. Full exponential return growth replaces exact transitivity

**Claim card.** The domain remains a common hidden-vertex Parry past law
from Section 6.2, with arbitrary positive iterate and arbitrary zero-cycle
length. The question is whether the entropy conclusion requires a return
group transitive on every preceding-bit block. It does not. The entire
catalog comparison for finite index, power subgroups, orbit entropy and
root stabilizers located the common-vertex theorem and the
[locally-finite-by-cyclic structure](../../../docs/rule30/RESULTS-p3/RESULTS-p3-automaton-group-identification.md#2-a-direct-specialization-with-an-explicit-finite-localization).
The rooted word-ball growth criterion in the nonstationary entropy route
has a different metric: the present growth is over binary block depth,
with no bound on the length of a group word. The decisive positive control
is a subgroup fixing the first bit but reaching every extension of it.
The negative control retains a finite family of past laws and a positive
degree element, while lacking normality. No larger trajectory or group
census is needed for the uniform arguments below.

**Return-growth theorem.** Let the vertex `v` lie on a zero cycle of length
`ell`. Let `H` be any group of automorphisms of the binary past tree that
preserves its past law `nu_v` at every finite depth. In particular `H` may
be the group generated by the compatible returns of Section 6.2. Write
`O_r=H(0^r)`. Then

\[
 |O_r|\lambda^{-r}\le1\quad(r\in\ell\mathbb N),
 \qquad
 \log\lambda\ge
 \limsup_{\substack{r\to\infty\\\ell\mid r}}
 \frac{\log|O_r|}{r}.
\tag{20}
\]

Indeed, the preceding `r` zero edges return to `v`, so telescoping the
Parry weights gives `nu_v(0^r)=lambda^(-r)`. Every member of its orbit
has that same probability, and the corresponding cylinders are disjoint.
Their probabilities sum to at most one, proving (20). Consequently
`|O_r|=2^(r-o(r))` along an unbounded sequence of multiples of `ell`
forces `lambda=2` and hence the full shift. Transitivity at even one
depth is unnecessary. This strengthens the sufficient condition after
the common-vertex theorem; it does not assert the required growth in an
arbitrary support.

Put `K=<A,C>` as in Section 6.3, using ordinary composition. Its action is
transitive on every binary level.

**Finite-index criterion.** Every subgroup `H<=K` of finite index `d`
has `|H(0^r)|>=2^r/d` at every depth. Therefore, if such an `H` preserves
one zero-cycle past law, the conclusion of (20) is the full shift.

To prove the bound, choose left coset representatives with
`K=union_(j=1..d) k_j H`. Applying this union to `0^r` covers the entire
level by `d` translates of `H(0^r)`, each of the same cardinality.
Normality is not needed for this orbit bound.

**Normal-subgroup and power criterion.** Restrict the retained degree map
to `K`, so `chi(A)=chi(C)=1`. Its kernel `L` is a locally finite 2-group,
and `K=L semidirect <A>`. If `N` is normal in `K` and `chi(N)!=0`, then
`[K:N]` is finite. In particular, for every positive integer `p`, the
verbal power subgroup

\[
 K^{[p]}=\langle g^p:g\in K\rangle
\tag{21}
\]

has finite index and full exponential orbit growth in (20).

For the proof, write `chi(N)=a Z`, `a>=1`. The image of `L` in `K/N`
is locally finite and has cyclic quotient of order `a`. The group
`K/N` is finitely generated, and a subgroup of finite index in a finitely
generated group is finitely generated. Its locally finite subgroup is
therefore finite; thus `K/N` is finite. For (21), conjugation permutes
the generators `g^p`, and `chi(K^[p])=p Z`: all generating degrees are
multiples of `p`, and `A^p` attains `p`. The preceding proof applies.
The locally finite assertion follows by restricting the established
reset-group normal form, not from an assumption that the full carry
group is solvable.

When `p` is odd there is the sharper identity
`K^[p]=chi^(-1)(p Z)`, of index `p`. Every element of `L` has finite
2-power order, so is an odd `p`-th power within its own cyclic subgroup.
Thus `L<=K^[p]`; adjoining `A^p` proves the identity. Since `A` fixes
`0^infinity`, this subgroup is in fact level-transitive: multiply any
element of `K` on the right by a suitable power of `A` to make its degree
a multiple of `p` without changing its image of `0^r`.

For even `p`, by contrast, every `g^p` fixes the first bit, since the root
permutation has order at most two. Thus `K^[p]` is never level-transitive,
while the finite-index argument still gives full exponential growth.
This supplies a precise reason to drop exact transitivity from the
longer-zero-cycle target. It does not identify the verbal subgroup with
the subgroup generated by `A^p,C^p`, or by two selected tail returns.

**Odd-iterate return control.** For every odd `p`, the two unrestricted
tails of Section 6.3 already give level transitivity under `G^p`.
Their least return actions are `C^p` and `(CA)^p`. Every permutation of
a finite binary tree has 2-power order, so an odd power generates the
same finite cyclic group. These two actions therefore generate the same
permutation group at every finite level as `C,CA`. This is an all-depth
statement, not a finite-level extrapolation. It does not place either
tail in a specified constrained support or hidden-vertex class.

**Normality and compatibility controls.** Let
`r0=(01)^infinity`, `r1=(10)^infinity`, read in past-bit order. The exact
Mealy recursions give `A^2(r0)=r0`, `A^2(r1)=r1`, and `C` exchanges
the two rays. Hence `J=<A^2,C>` preserves this two-point set and has
infinite index in `K`. Otherwise a finite left-coset cover would make
the `K` orbit of `r0` finite, whereas its projections onto the binary
levels have cardinality `2^r`. In particular `chi(J)=Z` and a root
flip do not suffice without normality. This control has no zero ray;
it does not refute a zero-specific compatible-return theorem.

The remaining support obligation is now to prove the full growth in
(20), or to realize a finite-index subgroup among compatible returns.
Containment of `K^[p]` would suffice, but is not established. Available
partial transports between hidden laws cannot be conjugated freely:
the alternating Rule 30 shift has two Dirac past laws, with
`B(r1)=r0` but `B(r0)=111r0` outside that family. Passing between
vertices by conditioning is not an invertible action on all the laws.
Neither a compatible subgroup of finite index nor an actual-singleton
invariant sofic presentation follows. P1, P2 and P3 remain open.

The [return-growth checker](verify_return_growth.py) supplies independent
finite permutation controls and exact finite-state checks on the two
infinite periodic rays. Its [receipt](return_growth_verification.json)
distinguishes those controls from the written all-size arguments above.

```sh
uv run --no-project python experiments/rule30/invariant-sofic-zero-rigidity/verify_return_growth.py
```
