# Continuous reverse kernels on finite-origin empirical limits

Date: 2026-09-27. **P2 remains open.**

An empirical accumulation measure of a fixed left-finite Rule 30 row is
fair under the continuity hypotheses below. No continuity rate is needed.
The proof uses the actual initial row after extending an almost-sure
conditional identity to every configuration. It does not classify all
invariant measures with continuous kernels.

## 1. Claim card and comparison

- **Exact target:** replace exponential reverse-kernel variation decay by
  continuity for temporal empirical limits from a fixed left-finite row.
  The main theorem does not assume spatial stationarity.
- **Retained ingredients:** [inverse resets and selected-probability
  transport](../conditional-entropy-rigidity/RESULTS.md#7-inverse-resets-and-a-binary-factor-criterion-without-spatial-stationarity)
  and the [stationary conditional entropy identity](../conditional-entropy-rigidity/RESULTS.md#1-domain-direction-and-the-exact-conditional-equation).
  Their proofs are reproduced where needed.
- **Difference:** the [prior regularity theorem](../nonstationary-entropy-rigidity/RESULTS.md)
  classifies invariant laws under a quantitative kernel-variation bound.
  Here full support and continuity extend the transport identity to the
  actual finite-origin orbit. Its left-going initial tails converge to
  zero. This supplies the missing boundary value, without estimating
  propagation of an approximate cocycle.
- **Duplicate audit:** catalog-wide searches covered empirical limits,
  spatial stationarity, characteristic entropy, continuity, zero-tail
  kernels, finite-origin transport, and selected-symbol probabilities.
  The retained zero-entropy-label criterion does not supply the argument
  below; its label-entropy premise is not assumed.
- **Controls and stopping rule:** the biased invariant boundary laws
  fail continuity; finite empirical kernels cannot replace limiting
  kernels; sitewise continuity alone does not give a common modulus at
  zero. The written proof covers all widths and times, so no new census
  or correlation sweep is needed.

Let \(X=\{0,1\}^{\mathbb Z}\), with the product topology, and let

\[
 (Fx)_i=x_{i-1}\oplus(x_i\lor x_{i+1}).
\]

Fix an initial row \(a\) with \(a_i=0\) for every \(i<A\), for some integer
\(A\). Its right half may be infinite. Write

\[
 \mu_T=\frac1T\sum_{t=0}^{T-1}\delta_{F^t a}.
 \tag{1}
\]

An empirical accumulation measure means a weak limit of (1) along
\(T_n\to\infty\), with this one initial row and time origin fixed.
Such a measure is \(F\)-invariant by endpoint telescoping. Spatial
translates, freely chosen late windows, and the other invariant measures
on the orbit closure are not added to this domain.

For an invariant law \(\mu\), write

\[
 g_i(z)=\Pr_\mu(X_i=1\mid X_{[i+1,\infty)}=z),\qquad
 k_i(x)=
 \begin{cases}
 g_i(x_{[i+1,\infty)}),&x_i=1,\\
 1-g_i(x_{[i+1,\infty)}),&x_i=0.
 \end{cases}
 \tag{2}
\]

The one-sided argument \(z\) starts at index zero. The functions in (2)
are kernels of the limiting law \(\mu\), held fixed throughout the
proof, not kernels recomputed from \(\mu_T\).

## 2. Main theorem: nonstationary limits and continuity at the zero tail

**Finite-origin rigidity theorem.** Let \(\mu\) be an empirical
accumulation measure in (1). Suppose:

1. Every reverse kernel \(g_i\) has a continuous version on the entire
   one-sided binary space.
2. One \(0<\epsilon\le1/2\) satisfies
   \(\epsilon\le g_i\le1-\epsilon\) almost surely at every integer site.
3. The left-going kernel family is uniformly continuous at the zero tail:

\[
 \omega_M=
 \sup_{\substack{i\le0\\z_0=\cdots=z_{M-1}=0}}
 |g_i(z)-g_i(0^\infty)|
 \longrightarrow0.
 \tag{3}
\]

Then \(\mu\) is fair Bernoulli on \(X\).

A common continuity modulus on all pairs of tails implies (3); no
exponential, summable, or polynomial rate is required. Condition (3)
asks for uniformity only at one tail and only along nonpositive sites.
Sitewise continuity elsewhere is still retained.

### 2.1 Inverse resets give exact transport

Uniform nonnullness implies full support: repeated reverse conditioning
gives probability at least \(\epsilon^m\) to every prescribed contiguous
\(m\)-bit word. It also guarantees inverse resets arbitrarily far right.

For output bit \(y\), the inverse pair map is

\[
 T_y(b,c)=(y\oplus(b\lor c),b).
\]

In the pair order \(00,01,10,11\), the maps have tables

\[
 T_0=[0,2,3,3],\qquad T_1=[2,0,1,1],\qquad
 T_0T_0T_1T_0=[3,3,3,3].
 \tag{4}
\]

The rightmost map acts first. Thus the spatial output word \(0010\)
fixes the input pair at its left endpoint independently of the remote
input tail. Each prescribed four-bit output word has conditional
probability at least \(\epsilon^4\), even after conditioning on its
entire strict right future. Successive conditioning therefore bounds
the probability of avoiding \(0010\) in \(N\) disjoint consecutive
blocks by \((1-\epsilon^4)^N\). After a countable intersection,
reset blocks occur arbitrarily far right almost surely.

Let \(Y=F(X)\). Since \(Y\) also has law \(\mu\), the reset property
holds in its row. A reset to the right, followed by finitely many
inverse pair steps, reconstructs each input bit from the output tail.
Consequently, with completed sigma-algebras under the joint law,

\[
 \sigma(X_j:j\ge i)=\sigma(Y_j:j\ge i+1).
 \tag{5}
\]

The reverse inclusion without reconstruction is just locality.
Given this common future, \(Y_i\) is \(X_{i-1}\) XOR the known bit
\(X_i\lor X_{i+1}\). If this bit is one, both the observed symbol and
its conditional probability are complemented. Hence

\[
 k_i(Fx)=k_{i-1}(x)\qquad\mu\text{-almost surely}.
 \tag{6}
\]

This derives (6) from inverse resets directly; no unproved vanishing
entropy defect or spatial stationarity is assumed.

### 2.2 Full support extends transport to the actual orbit

Each \(k_i\) is continuous, and \(F\) is continuous. A continuous
function zero almost surely under a full-support law is zero everywhere.
Thus (6) holds for every \(x\in X\), at every integer site. In particular,
the fixed zero row gives

\[
 g_i(0^\infty)=g_{i-1}(0^\infty)=p
 \quad\text{for one }p\in[\epsilon,1-\epsilon].
 \tag{7}
\]

Iterating the now pointwise identity gives the essential finite-origin
formula

\[
 k_i(F^t a)=k_{i-t}(a)\qquad(t\ge0).
 \tag{8}
\]

Fix \(i\). For every \(M\), all sufficiently large \(t\) have
\(j=i-t\le0\) and \(j+M<A\). Thus \(a_j=0\) and the first \(M\) bits of
its strict right future are zero. By (3), (7), and (8),

\[
 |k_i(F^t a)-(1-p)|\le\omega_M.
\]

Letting first \(t\) and then \(M\) tend to infinity proves

\[
 k_i(F^t a)\longrightarrow1-p.
 \tag{9}
\]

The initial tails, rather than the current row tails at time \(t\),
are used here. Finite left support is exactly what makes those initial
tails approach the zero tail.

### 2.3 The empirical limit forces fair fibers

The continuous nonnegative function \((k_i-(1-p))^2\) has time average
tending to zero by (9). Pass along the subsequence defining \(\mu\):

\[
 \int (k_i-(1-p))^2\,d\mu=0.
 \tag{10}
\]

Full support and continuity again make \(k_i(x)=1-p\) for every row.
For any fixed right tail \(z\), compare rows with that same tail and
with bit \(i\) respectively zero and one. Equation (2) gives

\[
 1-g_i(z)=1-p,\qquad g_i(z)=1-p.
\]

Therefore \(p=1/2\) and \(g_i(z)=1/2\) for every \(i,z\). Repeated
reverse conditioning assigns probability \(2^{-m}\) to every length
\(m\) word. Hence \(\mu\) is fair Bernoulli. \(\square\)

## 3. Stationary corollary without nonnullness or a continuity rate

**Corollary.** Suppose an accumulation measure \(\mu\) in (1) is
spatially stationary, has full support, and has a continuous version
of its reverse one-site kernel \(g\). Then \(\mu\) is fair Bernoulli.
No nonnullness, directional ergodicity, or continuity rate is required.

Here there is a different justification of transport, so reset
recurrence need not be assumed. Put \(Y=F(X)\),
\(\mathcal A=\sigma(X_j:j\ge i)\), and
\(\mathcal B=\sigma(Y_j:j\ge i+1)\subseteq\mathcal A\).
Stationarity and \(F\)-invariance give

\[
 H(Y_i\mid\mathcal B)=h_\sigma(\mu)
 =H(X_{i-1}\mid\mathcal A)=H(Y_i\mid\mathcal A).
 \tag{11}
\]

The last equality uses the known XOR gate. The entropy difference for
nested conditioning is the expected conditional Bernoulli relative
entropy. Its vanishing makes the two conditional probabilities equal
almost surely, including endpoint probabilities zero and one. This
again proves (6), as in the retained stationary conditional equation.

Choose \(g_i=g\) at every site. Continuity at \(0^\infty\) supplies (3);
full support extends (6) pointwise. Sections 2.2–2.3 apply unchanged.
The interval restriction on \(p\) in (7) is unused in those steps.
\(\square\)

The main theorem also remains true if uniform nonnullness is replaced
by **full support plus almost-sure occurrence of inverse-reset blocks
arbitrarily far right**. Those are exactly its two uses in §2.1. All
continuity and empirical-origin hypotheses remain in this variant.

## 4. Controls and precise remaining hypotheses

**The invariant biased boundary family is excluded by continuity.**
The [retained laws \(\mu_p\)](../conditional-entropy-rigidity/RESULTS.md#8-uniform-nonnullness-alone-does-not-classify-nonstationary-invariant-laws)
are full-support, uniformly nonnull, \(F\)-invariant, and nonfair for
\(0<p<1,\ p\ne1/2\). Their kernel \(g_0\) has no continuous version.
Indeed the retained conditional identity would force

\[
 (1-2g_0)(Gz)=(-1)^{z_0\lor z_1}(1-2p),
 \quad
 (Gz)_j=z_j\oplus(z_{j+1}\lor z_{j+2}).
\]

The tails \((001)^\infty\) and \((010)^\infty\) have the same image
\(1^\infty\), but opposite gate signs. Full support would extend this
identity everywhere if \(g_0\) were continuous, a contradiction.
Ordinary time ergodicity, available for this family, does not repair
that failure. The new theorem does not assert that these laws are
empirical limits of any left-finite row.

**Uniformity in (3) cannot be inferred from separate continuity.**
For \(t\ge1\), the functions
\(q_{-t}(z)=\epsilon+(1-2\epsilon)z_{t-1}\), with
\(0<\epsilon<1/2\), are separately continuous and uniformly nonnull.
But the strict future of the singleton viewed from site \(-t\) has
its one at position \(t-1\), so its value differs from
\(q_{-t}(0^\infty)\) by \(1-2\epsilon\) at every \(t\).
This is a control on the continuity inference, not a proposed
\(F\)-invariant kernel family: it is not claimed to satisfy (6).

**The order of limits is essential.** The
[finite empirical-label control](../conditional-entropy-rigidity/RESULTS-BOUNDARY-COUPLING.md#4-singleton-empirical-labels-do-not-pass-to-limiting-labels)
shows that the kernels of finite singleton empirical measures identify
time from the ballistic right edge. Their label laws tend to all ones,
whereas the fair law's own labels are all zero. This does not conflict
with (8): that formula uses one fixed limiting kernel, extended to all
rows by continuity and full support, never finite empirical kernels.
No continuity of conditioning under weak convergence is assumed.

**Rule 90 control.** The singleton Rule 90 center is eventually zero.
Its temporal empirical accumulation measures therefore give the origin
bit probability zero and cannot have full support or uniformly nonnull
reverse kernels. Rule 90 also lacks the particular inverse reset (4).
Thus finite origin alone does not imply any of the added measure
hypotheses.

### 4.1 An equivalent finite-cylinder target

Under full support, define, for each finite future word \(w\),

\[
 q_i(w)=
 \frac{\mu(X_i=1,\ X_{[i+1,i+|w|]}=w)}
      {\mu(X_{[i+1,i+|w|]}=w)},\qquad
 D_M=\sup_{i\le0}\ \sup_{w,w'\succeq0^M}|q_i(w)-q_i(w')|.
 \tag{12}
\]

The two words may have different finite lengths. With continuous kernel
versions,

\[
 D_M=\sup_{i\le0}\operatorname{osc}_{[0^M]}g_i,\qquad
 \omega_M\le D_M\le2\omega_M.
 \tag{13}
\]

For the upper bound in the equality, each \(q_i(w)\) is an average of
\(g_i\) on \([w]\subseteq[0^M]\). For the reverse bound, the continuous
function \(g_i\) attains its minimum and maximum on the compact cylinder
\([0^M]\). Nested positive-measure cylinders about those extremizers
have conditional averages tending to the respective extremal values.
Taking the site supremum proves the equality. The inequalities follow
because \(0^\infty\) belongs to the same cylinder. Thus \(D_M\to0\)
is precisely the qualitative zero-tail premise in a finite-cylinder
formulation, still for the limiting law.

Along \(\mu_{T_n}\to\mu\), every **fixed** site and word ratio in (12)
converges, with eventually positive denominator. That limit must precede
the unbounded site and word suprema. Indeed, for the singleton finite
empirical measure and \(i\le-T-M\), its entire sampled block is vacuum,
so \(q_{i,T}(0^M)=0\). A limiting law satisfying the main theorem's
nonnullness hypothesis has \(q_i(0^M)\ge\epsilon\). Uniform-in-site
convergence of these empirical conditional ratios therefore fails.

### 4.2 Why transport alone has not supplied that target

Write \(\omega_i(M)=\sup_{z\in[0^M]}|g_i(z)-g_i(0^\infty)|\).
The pointwise transport identity, evaluated with the preceding bit
zero, gives \(g_{i-1}(z)=g_i(Gz)\) whenever \(z\) starts with \(00\).
Since \(G\) removes two guaranteed zero-prefix bits, it yields only

\[
 \omega_{i-1}(M)\le\omega_i(M-2)\qquad(M\ge2).
 \tag{14}
\]

Iterating this estimate \(t\) sites requires an initial zero prefix
longer by \(2t\); the singleton's initial tails viewed \(t\) sites left
supply only \(t+O(1)\) zero bits. Thus this estimate does not establish
(3) from separate continuity. Also, a long zero output block is not
itself an inverse reset: \(T_0\) fixes both pair states \(00\) and \(11\).
The resetting word \(0010\) cannot simply be replaced by zero blocks
in an attempted proof of (12)–(13).

## 5. Prize quantifiers

For the actual singleton, if **every** temporal empirical accumulation
measure satisfies either the main theorem's hypotheses or the stationary
corollary's hypotheses, every accumulation measure is fair. Compactness
then gives \(\mu_T\to\mu_{\mathrm{fair}}\), and in particular P2.
The versions, nonnullness constant, and continuity modulus may depend on
the accumulation measure. None of these actual-limit hypotheses has
been proved here. One fair subsequential limit alone proves only a
balanced subsequence of initial-prefix averages, not P2.

A single full-support empirical accumulation measure already implies
P1, independently of the new continuity argument. For each \(p\ge1\),
the set

\[
 A_p=\{x:(F^p x)_0=x_0\}
\]

is closed and proper: \((F^p x)_0\) is permutive in the input at \(-p\),
whereas \(x_0\) is unchanged when that input flips. An eventually
\(p\)-periodic center makes every sufficiently late orbit row belong
to \(A_p\), so every empirical limit is supported there, contradicting
full support. This uses an entire row measure, not density one-half.
The new theorem removes a regularity-rate obstacle for P2; it does not
supply the already sufficient full-support premise for P1.

## 6. Verification

The all-time, all-site and weak-limit statements are written proofs.
The independent checker audits the numbered Rule 30 inverse gates,
both reset words and a nonreset control, selected-probability transport
with exact rational values, the three-periodic-tail collision, finite
left-origin tail geometry, and the separate-continuity control.
It does not test or certify any singleton limiting kernel.

    uv run --no-project python experiments/rule30/finite-origin-kernel-rigidity/verify.py
