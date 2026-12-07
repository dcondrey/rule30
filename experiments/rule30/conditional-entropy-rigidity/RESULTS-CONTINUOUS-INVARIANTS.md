# Continuous invariants of every characteristic Rule 30 iterate are constant

## 1. Claim and relation to the existing criteria

Let `G` act on the one-sided binary full shift by

\[
 (Gz)_i=z_i\oplus(z_{i+1}\lor z_{i+2}),\qquad i\ge0.
\tag{1}
\]

**Theorem.** For every integer `p>=1`, every continuous real function
`H` satisfying `H(G^p z)=H(z)` for all z is constant. Consequently every
continuous real solution of

\[
 h(G^p z)=(-1)^{a_p(z)}h(z),\qquad
 a_p(z)=\bigoplus_{t=0}^{p-1}
       \bigl((G^t z)_0\lor(G^t z)_1\bigr),
\tag{2}
\]

vanishes identically.

**Measure corollary.** Let `p,q>=1`. Let mu be a probability measure
on the two-sided binary shift, invariant under ordinary `F^p` and the
q-step spatial shift, with full support. If its reverse conditional
kernels at the q spatial phases have continuous versions, then mu is
fair Bernoulli. In particular one continuous reverse kernel suffices
when mu is spatially stationary. No variation rate, nonnullness
assumption, or directional ergodicity is required.

**Finite-island support corollary.** Let mu be spatially stationary
and `F^p`-invariant, for any `p>=1`. Suppose its reverse conditional
kernel has a continuous version on the relative right-tail support.
If `supp(mu)` contains one nonzero finite-support full row, then mu is
fair Bernoulli. Full support is a conclusion here, not an assumption;
no finite-origin or empirical-limit hypothesis on mu is imposed.

The input is the retained
[arbitrary-island cutoff theorem](../invariant-sofic-zero-rigidity/RESULTS-ALL-ITERATE-RETURNS.md#6-every-nonzero-island-supplies-transitivity-after-any-padding-cutoff).
At each fixed prefix depth there are only finitely many return
permutations. Those recurring at arbitrarily large padding still
generate a transitive group; continuity makes them exact symmetries on
the zero-tail fiber. This closes the continuous-invariant and stationary
continuous-kernel targets in
[Section 3 of the entropy report](RESULTS.md#3-removing-directional-ergodicity-an-exact-open-target).
It does not prove topological transitivity of G, density of its
[backward-zero basin](RESULTS-BACKWARD-BASIN.md#6-verification-and-the-exact-remaining-task), or
density of the odd-parity periodic tails.

The whole catalog was searched for continuous invariants and first
integrals, recurrent or accumulating return permutations, padding
cutoffs, and rate-free stationary kernels. The closest existing results
are the cutoff theorem, the conditional entropy identity, and
[finite-origin continuous-kernel rigidity](../finite-origin-kernel-rigidity/RESULTS.md).
The last result's stationary corollary assumes an empirical accumulation
measure of one fixed left-finite origin. The corollary here classifies
arbitrary invariant laws under its stated finite-spatial-period,
full-support, and continuity hypotheses. The full-support corollary does
not supply a new weaker criterion for actual singleton limits: the retained finite-origin
argument already yields the stationary criterion, and its finite-phase
adaptation gives the same finite-spatial-period empirical-limit
criterion. Applicability of any of these regularity and spatial-invariance
hypotheses to actual singleton empirical limits remains unproved.

Section 5 proves the stronger support corollary by transporting the
entire finite past probability vector. It replaces full support by a
nonzero finite row in the support, rather than presupposing that every
finite prefix can accompany each island. The catalog search for relative
continuity, finite-island kernel rigidity, and conditional past vectors
found no equivalent support theorem. Actual singleton empirical limits
have not been shown to satisfy its spatial stationarity, relative
continuity, or nonzero finite-row support premise.

## 2. Actual return identities and recurrent permutations

Fix a nonzero finite binary word w, put
`z_n=0^n w0^infinity`, and let q_n be its least positive period under
`G^p`. Such a period exists: G is a triangular permutation on the
finite space of rows zero beyond the last coordinate of `0^n w`.

For each prefix length r, the return acts by a permutation R_n of
`{0,1}^r`:

\[
 G^{p q_n}(u z_n)=R_n(u)z_n
 \qquad(u\in\{0,1\}^r).
\tag{3}
\]

This is an identity of actual one-sided configurations. The dependence
of G only on a site and its right neighbors makes the prefix action
independent of sites to its left. Left permutivity makes that finite
prefix action bijective. The cutoff theorem uses past bits read from
the tail outwards; R_n is that permutation conjugated by reversal of
the r prefix bits. Therefore, for every `N>=0`,

\[
 \langle R_n:n\ge N\rangle
 \quad\hbox{is transitive on }\{0,1\}^r.
\tag{4}
\]

**Recurrent-permutation lemma.** Let permutations R_n of a finite set V
satisfy (4) with V in place of `{0,1}^r`. The permutations occurring
for infinitely many n generate a transitive group on V.

**Proof.** There are finitely many permutations of V. Choose N larger
than the last occurrence of each permutation occurring only finitely
often. Every R_n with `n>=N` then belongs to the recurrent collection.
Their group is transitive by (4). QED.

Now let H be continuous and `G^p`-invariant. Equation (3) gives

\[
 H(u z_n)=H(R_n(u)z_n).
\tag{5}
\]

If a permutation R recurs infinitely often, pass to that subsequence
as `n->infinity`. Both tails tend to zero, so

\[
 H(u0^\infty)=H(R(u)0^\infty)
 \qquad(u\in\{0,1\}^r).
\tag{6}
\]

The recurrent-permutation lemma and (4) show that H has one value on
all r-bit prefixes followed by zeros. The value is `H(0^infinity)`.
This holds for every r, and these right-eventually-zero points are
dense. Continuity proves that H is constant everywhere. QED.

For an equivalent estimate, let omega_H(M) be the maximal oscillation
of H on any length-M cylinder. The undirected graph with edges
`u--R_n(u)`, `n>=N`, is connected. A simple path between any two of
its vertices uses at most `2^r-1` edges. Equation (5) therefore gives

\[
 |H(u0^\infty)-H(v0^\infty)|
 \le 2(2^r-1)\,\omega_H(r+N).
\tag{7}
\]

Here r stays fixed while N tends to infinity. No estimate of the
elementary return durations or their growth is used. Every edge is one
realized return of one actual tail. The proof does not concatenate
independently chosen boundary histories into a single G-orbit.

## 3. Odd return anchors for every iterate

Apply (4) at prefix depth one. Its permutation group has only two
elements, so for every cutoff N some `n>=N` has a least return R_n
that exchanges 0 and 1. During that actual return, the prepended bit
accumulates exactly the XOR of the gates a_p. Hence

\[
 \bigoplus_{j=0}^{q_n-1}a_p(G^{pj}z_n)=1.
\tag{8}
\]

Iterating (2) over this return gives `h(z_n)=-h(z_n)`, hence
`h(z_n)=0`. But `|h|` is a continuous `G^p`-invariant function and is
constant by Section 2. Therefore h vanishes everywhere. QED.

This argument applies to every p, including even p. The six explicit
singleton controls in Section 6 also check (8) by complete temporal
cycles and the usual prepended-bit period-doubling identity. No basin
density or density of the odd-return anchors is required.

## 4. Finite spatial period and continuous kernels force fairness

Let mu satisfy the measure corollary. Write

\[
 g_i(z)=P_\mu(X_i=1\mid X_{(i,\infty)}=z),\qquad
 e_i=H_\mu(X_i\mid X_{(i,\infty)}),\qquad h_i=1-2g_i.
\tag{9}
\]

Choose the continuous versions periodically, `g_(i+q)=g_i`.
Invariance under the q-step shift makes this a valid choice, and
`e_(i+q)=e_i`. For `X~mu`, put `Y=F^p X`. At each integer i, set
`Z=X_(i,infinity)` and let A and B be the sigma-algebras generated
by Z and `Y_(i+p,infinity)`, respectively. Then `B subseteq A` and

\[
 Y_{i+p}=X_i\oplus a_p(Z),\qquad
 Y_{(i+p,\infty)}=G^p Z.
\tag{10}
\]

Because Y has law mu, and the known XOR does not change conditional
entropy,

\[
 e_{i+p}=H(Y_{i+p}\mid B)
 \ge H(Y_{i+p}\mid A)=e_i.
\tag{11}
\]

Let `L=q/gcd(p,q)`. Iterating (11) L times returns to the same
spatial phase and hence the same entropy. Every inequality is equality.
The conditional KL identity for the nested sigma-algebras therefore
gives

\[
 h_{i+p}(G^p z)=(-1)^{a_p(z)}h_i(z)
 \quad\hbox{almost surely under the tail law at i}.
\tag{12}
\]

This is the [retained conditional-entropy proof](RESULTS.md#1-domain-direction-and-the-exact-conditional-equation)
applied at each phase to the triangular iterate. Full support and
continuity extend (12) to every z. Iterating it L times and using
`h_(i+pL)=h_i` yields

\[
 h_i(G^{pL}z)=(-1)^{a_{pL}(z)}h_i(z).
\tag{13}
\]

Section 3, with iterate pL, forces every h_i to vanish. Thus every
reverse conditional bit is fair given its entire right future.
Repeated reverse conditioning assigns probability `2^(-r)` to every
length-r word at every site. Therefore mu is fair Bernoulli. QED.

The argument does not classify continuous kernel families without a
finite spatial period. The scalar argument of Section 2 cannot simply
be restricted to a proper support that omits some `u z_n`; Section 5
instead transports conditional vectors with zero entries for forbidden
prefixes. Pooling different hidden zero-cycle phases remains an issue
for the support-specific sofic return theorem. For
singleton P1/P2, the required finite spatial period, full support, and
continuous reverse kernels of actual empirical limits are still absent.

Two exact controls retain the hypotheses. The measure
`(1-alpha) mu_fair + alpha delta_(0^Z)`, `0<alpha<1`, has full support
and is spatially stationary and F-invariant, but its reverse kernel
equals one half off the zero tail and zero at that tail; no continuous
version exists, as shown in
[the entropy report](RESULTS.md#5-controls-verification-and-the-p2-gap).
The point mass on the alternating row is F-invariant and invariant
under the two-step spatial shift. Its two phase kernels have constant
continuous versions 0 and 1, but its support is proper. Thus continuity
and full support cannot simply be removed from this classification.

## 5. A finite island and relative continuity force full support

Let mu satisfy the finite-island support corollary. Put `X=supp(mu)`
and let `X^+` be the support of its one-sided tail law nu. This is the
projection of the compact, spatially shift-invariant set X. Let g be
the assumed continuous version on `X^+`, and let xi be a random row
with law mu.

**Continuous finite-past vectors.** For each `r>=1`, the conditional
distribution of `xi_[-r,-1]` given the right tail has a unique continuous
version

\[
 \Pi_z^r\in\operatorname{Prob}(\{0,1\}^r),\qquad z\in X^+.
\tag{14}
\]

Moreover,

\[
 \Pi_z^r(u)>0\quad\Longrightarrow\quad uz\in X^+.
\tag{15}
\]

To prove this, extend g continuously from the closed set `X^+` to a
function `g_tilde` on the full tail space with values in `[0,1]`, by
the continuous extension theorem and clipping to this interval. Put
`c(1,y)=g_tilde(y)` and `c(0,y)=1-g_tilde(y)`. For the spatially
ordered word `u=u_1...u_r`, define

\[
 \Pi_z^r(u)=\prod_{j=1}^r c(u_j,u_{j+1}\cdots u_r z).
\tag{16}
\]

The product is continuous and its sum over u is one. Spatial
stationarity and repeated conditional probability give the actual
finite-past distribution for nu-almost every z. Thus its restriction
to `X^+` is independent of the chosen extension: any two such
continuous versions agree almost surely under a measure of full
relative support, so agree everywhere.

For (15), if `uz` is outside `X^+`, a relative neighborhood U of z
has `uU` disjoint from `X^+`. The joint event
`{xi_[-r,-1]=u, xi_[0,infinity) in U}` then has zero probability.
Continuity, nonnegativity, and full relative support of nu force
`Pi_z^r(u)=0`. This also shows why the extension in (16) does not
introduce unsupported positive-probability pasts.

**Block transport.** Since mu is spatially stationary and
`F^p`-invariant, it is invariant under `G^p=sigma^p F^p` on full
rows. Given a right tail z, `G^p` acts on the preceding r bits by a
permutation `P_z^r`, locally constant as a function of z. If
`Y=G^p xi`, the input right-tail sigma-algebra A contains the output
right-tail sigma-algebra B, and

\[
 H(Y_{[-r,-1]}\mid B)=r h_\sigma(\mu)
 =H(\xi_{[-r,-1]}\mid A)
 =H(Y_{[-r,-1]}\mid A).
\tag{17}
\]

Here the first two equalities use stationarity and the conditional
entropy chain rule; the last uses the known permutation `P_Z^r`.
The categorical conditional KL identity therefore implies

\[
 \Pi_{G^p z}^r=(P_z^r)_*\Pi_z^r
 \qquad\hbox{for nu-almost every }z.
\tag{18}
\]

Both sides are continuous on `X^+`, and `G^p(X^+) subseteq X^+`.
Full relative support extends (18) to every point of `X^+`.

**Return limit and support expansion.** Translate the assumed finite
nonzero row so its nonzero coordinates are contained in a word w.
Shift invariance gives `z_n=0^n w0^infinity in X^+` for every
`n>=0`, and closure gives `0^infinity in X^+`. At a least `G^p`
return of z_n, repeated use of (18) gives

\[
 (R_n)_*\Pi_{z_n}^r=\Pi_{z_n}^r,
\tag{19}
\]

where R_n is exactly the actual return permutation of Section 2.
Pass to the subsequence for each recurrent R_n. Continuity gives
`R_*Pi_0^r=Pi_0^r`. The recurrent permutations generate a transitive
group, so the probability vector is uniform:

\[
 \Pi_{0^\infty}^r(u)=2^{-r}
 \qquad(u\in\{0,1\}^r).
\tag{20}
\]

By (15), every `u0^infinity` lies in `X^+`. Hence every finite binary
word occurs in X. A closed spatial subshift with this language is the
full binary shift, so mu has full support. Its kernel g is now
continuous on the full tail space. Section 4 with `q=1` proves that
mu is fair Bernoulli. QED.

Only spatial stationarity (`q=1`) is used in this support corollary:
it supplies every padding n and one common conditional past vector.
Invariance under a larger spatial period alone does not supply this
argument. Relative continuity without the finite-island assumption
is insufficient: the zero point mass and the alternating-row orbit
measure are stationary and F-invariant, with continuous kernels on
their finite relative supports, but their supports contain no nonzero
finite row. The full-support biased mixture in Section 4 shows that
the continuity hypothesis also cannot be dropped. None of these
arguments proves the stated support or continuity premises for an
actual singleton empirical limit.

**P1 needs less under a spatial-period hypothesis.** Suppose one
initial-prefix temporal empirical accumulation law of the actual
singleton is invariant under `sigma^q`, for some `q>=1`, and its
support contains a nonzero left-finite row y. Then the center is not
eventually periodic. This implication does not require a continuous
kernel or a finite right edge.

Indeed, eventual center period p, with any onset, forces every such
accumulation law to be supported on the closed set
`E={(F^p x)_0=x_0}`. The law is F-invariant. Its F-invariance and
`sigma^q`-invariance extend this equality throughout its support to

\[
 (F^{t+p}x)_{kq}=(F^t x)_{kq}
 \qquad(t\ge0,\ k\in\mathbb Z).
\tag{21}
\]

Let a be the leftmost one of y and choose `kq<a-p`. At this grid
site the first p temporal bits are zero, by the light cone. Equation
(21) would make all its temporal bits zero. But Rule 30's leftmost
one moves left by exactly one site each step, so that bit is one at
time `a-kq`, a contradiction. Neither this spatial invariance nor
the left-finite support witness has been established for an actual
singleton empirical limit. The fairness theorem above still uses a
fully finite island; the left-finite witness alone is not substituted
into its return argument.

## 6. Reproduction and verification scope

Run

```sh
uv run --offline --no-project python experiments/rule30/conditional-entropy-rigidity/verify_continuous_invariants.py
```

The checker independently computes numbered Rule 30 finite-row
updates and verifies their least-return permutations against the
three-state Mealy action, retaining bit reversal and complete temporal
periods. Four fixed island/iterate/cutoff cases exercise (3) and a
connected finite return graph through prefix depth three. Six selected
iterates exercise the singleton period-doubling and odd-return sign
identity (8). The controls certify these finite identities; the
recurrent-permutation argument, continuity limit, and measure
classifications, including the relative-support block transport, are
supplied by the written proofs, not extrapolated from the controls.
The receipt records the exact cases and hashes of this source and the
checker.
