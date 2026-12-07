# An entropy-profile bound and an all-period Rule 30 criterion

Date: 2026-09-27. **Complete written proof.** No empirical entropy
estimate, kernel regularity, spatial stationarity or ergodicity is assumed.
The singleton applicability premise remains open.

Let \(\mu\) be any probability law on \(\{0,1\}^{\mathbb Z}\) invariant
under Rule 30,
\[
 (Fx)_i=x_{i-1}\oplus(x_i\lor x_{i+1}).
\]
Use base-two entropy and write
\[
 e_i=H_\mu(X_i\mid X_{>i}),\qquad
 e_-=\lim_{i\to-\infty}e_i,\qquad
 e_+=\lim_{i\to+\infty}e_i.
 \tag{1}
\]
The limits exist because \(0\le e_{i-1}\le e_i\le1\).
Let \(\lambda\) be the positive root greater than one of
\[
 \lambda^3-\lambda^2-2=0,\qquad
 h_*=\log_2\lambda=0.7618135431012459\ldots .
 \tag{2}
\]

**Entropy-profile theorem.** Every such invariant law satisfies
\[
 \boxed{\quad e_+\le h_*+(1-h_*)e_-.\quad}
 \tag{3}
\]
The inequality is strict unless \(\mu\) is fair Bernoulli, as proved
in section 11. In particular, \(e_-=0\) implies \(e_+<h_*\), while
\(e_+=1\) forces \(\mu\) to be fair Bernoulli. Strictness for each
nonfair law does not provide a uniform numerical gap.

**All-period consequence.** Put
\[
 \beta=\max\!\left\{0,\frac{e_+-h_*}{1-h_*}\right\},\qquad
 \eta=H_b^{-1}(\beta)\in[0,1/2],
 \tag{4}
\]
where \(H_b^{-1}\) is the inverse of binary entropy on \([0,1/2]\).
The stationary center process has temporal entropy rate at least
\(\beta\). For every integer \(p\ge1\),
\[
 \eta\le
 \mu\bigl((F^pX)_0\ne X_0\bigr)
 \le1-\eta.
 \tag{5}
\]
Consequently one singleton time-empirical accumulation law with
\(e_+\ge h_*\) would prove full P1, including arbitrary periods and
onsets. At equality, section 11 gives \(e_->0\), so the lower bound
\(H_b^{-1}(e_-)\) is positive, although the explicit \(\beta\) in
(4) is zero. No uniform positive lower bound at equality is claimed.
The existence of such a singleton accumulation law is not proved here.

## 1. Claim card and retained dependencies

**Exact question.** Can a finite left cutoff of zero reverse conditional
entropy coexist with maximal right entropy under an invariant Rule 30
law? More generally, how large can the entropy increase between the two
spatial ends be? Equation (3) answers this without conditional-kernel
regularity and yields the uniform all-period bound (5).

**Domain and information retained.** The original law is invariant in
time; it need not be invariant under spatial shifts. Auxiliary laws
conditioned on a first hitting time need not be invariant. Their whole
right tails, their finite-to-one images, and their conditioning labels
are retained throughout the entropy calculation.

**Closest retained results.** The
[nonstationary entropy identity](../nonstationary-entropy-rigidity/RESULTS.md#2-exact-entropy-gradient-and-conditional-kl-identity)
gives \(e_i\ge e_{i-1}\). The
[inverse-reset transport](../continuous-kernel-corridor/RESULTS.md#22-distant-resets-recover-all-input-tails)
gives a flat entropy profile when the input tail is recovered from its
output, in particular when resets occur arbitrarily far right almost
surely. The
[five-row classification and periodic-center interface](../no-reset-classification/RESULTS.md)
identify a distinct invariant decomposition and the zero left cutoff
under a periodic center. The
[ambiguous-predecessor control](../no-reset-survivors/PAIR-AMBIGUITY-CONTROL.md)
shows that reset-free outputs may have multiple reset-bearing
predecessors, even after two opposite alternating boundary histories.
The [exact inverse ambiguity graph](../../../docs/rule30/RESULTS-r1/RESULTS-r1-inverse-ambiguity.md)
also gives a smaller exceptional language than eventual reset avoidance.
The present argument uses a spatial entropy-rate budget instead of
asserting that temporal reset recurrence recovers a hidden phase.

**Mathematical difference.** A reverse block entropy rate is preserved
under every fixed number of Rule 30 updates, even for a noninvariant
law. The event of ever encountering the eventual inverse-ambiguity
language has a
countable first-hit partition measurable from every strict right tail.
This makes conditional entropy exactly affine over that partition.
The complementary invariant law has exact inverse-tail recovery.

**Duplicate gate.** Catalog-wide searches for entropy flux, reverse block
rates, eventual reset avoidance, first-hit tail partitions and maximal
right entropy did not locate an equivalent rate-transfer theorem.
The recorded entropy bounds for the driven temporal right-trace
language concern a different observable and domain. This is not a
literature-priority assertion.

**Decisive proof checks.** The finite-fiber loss is bounded independently
of block length; the first-hit mixture has no missing label entropy;
entry positions need no integrability bound; and the inverse-recovery component
retains time invariance. The proof below supplies all four checks.
No finite-depth image census is needed.

## 2. Reverse block entropy and conservation under arbitrary laws

For any row law \(\nu\), without invariance assumptions, define
\[
 e_i(\nu)=H_\nu(X_i\mid X_{>i}),\qquad
 b_N(\nu)=H_\nu(X_{[1,N]}\mid X_{>N})
         =\sum_{i=1}^N e_i(\nu),
 \qquad
 r(\nu)=\limsup_{N\to\infty}\frac{b_N(\nu)}N.
 \tag{6}
\]
Thus \(0\le b_N(\nu)/N\le1\).

**Finite-fiber rate conservation.** For every law \(\nu\) and every
integer \(t\ge0\),
\[
 r(F_*^t\nu)=r(\nu).
 \tag{7}
\]

To prove this, first consider the one-sided characteristic map
\[
 (Gz)_j=z_j\oplus(z_{j+1}\lor z_{j+2}),\qquad j\ge0.
 \tag{8}
\]
Each output word of length \(m\) has exactly four input words of length
\(m+2\): choose the last two input bits, then solve uniquely to the
left. Hence each complete infinite output has at most four infinite
preimages. Indeed, five distinct infinite preimages would have five
distinct sufficiently long prefixes, contradicting the finite-word
bound. This is the retained characteristic-map fiber bound in
[the conditional-entropy report](RESULTS.md#2-what-directional-ergodicity-proves).

Let \(X\sim\nu\), \(Y=FX\), and fix \(N\ge1\). Put
\[
 \mathcal A=\sigma(X_{\ge N}),\qquad
 \mathcal B=\sigma(Y_{>N})\subseteq\mathcal A.
\]
The output tail is \(G(X_{\ge N})\), so the conditional law of the
whole input tail over that output tail has at most four points.
Consequently
\[
 0\le H(Y_{[1,N]}\mid\mathcal B)
       -H(Y_{[1,N]}\mid\mathcal A)\le2.
 \tag{9}
\]
The upper bound can be formulated using only finite-valued variables:
every finite input-tail prefix has at most four conditional possibilities
over \(\mathcal B\), so its conditional entropy is at most two. Conditional
mutual information with increasing input-tail prefixes converges to
the difference in (9).

Given \(X_{\ge N}\), left permutivity makes the correspondence between
\(X_{[0,N-1]}\) and \(Y_{[1,N]}\) bijective. Recover \(X_{N-1}\)
from \(Y_N\), then work successively to the left. It follows that
\[
 H(Y_{[1,N]}\mid\mathcal A)
 =H(X_{[0,N-1]}\mid X_{\ge N})
 =b_N(\nu)+e_0(\nu)-e_N(\nu).
 \tag{10}
\]
Combining (9) and (10), for some \(d_N\in[0,2]\),
\[
 b_N(F_*\nu)-b_N(\nu)
 =d_N+e_0(\nu)-e_N(\nu)\in[-1,3].
 \tag{11}
\]
Division by \(N\) proves (7) for one step and iteration proves it for
every fixed \(t\). Neither a spatial-stationarity assumption nor an
entropy-continuity assertion is used.

For an invariant law, the same nested-conditioning argument at one site
gives
\[
 e_i-e_{i-1}
 =H(Y_i\mid Y_{>i})-H(Y_i\mid X_{\ge i})\ge0.
 \tag{12}
\]
The two limits in (1) therefore exist, and the Cesaro identity in (6)
gives
\[
 r(\mu)=e_+(\mu)
 \quad\text{for every invariant }\mu.
 \tag{13}
\]

## 3. The entropy cap of the inverse-ambiguity language

Given an output bit \(y\) and a right input pair \((b,c)\), inversion
uses
\[
 T_y(b,c)=(y\oplus(b\lor c),b).
\]
Number pairs by \(2b+c\). The two maps are
\[
 T_0=(0,2,3,3),\qquad T_1=(2,0,1,1).
\]
For two distinct preimages, track the unordered pair of their input
pair states as the spatial coordinate increases. An edge \(u\to v\)
has label \(y\) precisely when applying \(T_y\) to both entries of
\(v\) gives \(u\).

Once an off-diagonal pair is reached, the two tracks cannot merge
again: equality of a later input pair would force equality at every
earlier position by deterministic inversion. Of the six off-diagonal
states, \((1,3)\) has no productive continuation and \((2,3)\) is
transient, with its only productive edge labeled zero to \((1,2)\).
The four-state recurrent core is
\[
 A=(0,1),\quad B=(0,2),\quad C=(0,3),\quad D=(1,2),
\]
with all its edges given by

| Source | Label | Target |
|---|---|---|
| \(A\) | \(1\) | \(D\) |
| \(B\) | \(0\) or \(1\) | \(A\) |
| \(C\) | \(0\) | \(B\) or \(C\) |
| \(D\) | \(1\) | \(B\) or \(C\) |

These are the retained exact pair-automaton transitions. They are bulk
transitions and do not require that the two initial boundary bits agree.
Let \(L_{\mathcal A}\) be the compact set of one-sided label sequences
of infinite paths in this core, with any initial core state, and set
\[
 E=\{x:\text{some right tail of }x\text{ belongs to }L_{\mathcal A}\}.
 \tag{14}
\]

**Ambiguity implication.** If a complete characteristic output tail has
two distinct infinite \(G\)-preimages, its label sequence eventually
follows the core, hence it belongs to \(E\). Indeed, the two preimages
have a first differing finite coordinate, after which their pair path
is off-diagonal forever. The productive-state classification then puts
that path in the core after at most one further transient edge.
The converse implication is not needed.

Let \(A_n\) count length-\(n\) label words of core paths. The edge
adjacency matrix, counting the two differently labeled \(B\to A\)
edges separately, is
\[
 M=
 \begin{pmatrix}
 0&0&0&1\\
 2&0&0&0\\
 0&1&1&0\\
 0&1&1&0
 \end{pmatrix}.
 \tag{15}
\]
The total number of length-\(n\) paths is
\(\mathbf1^{\mathsf T}M^n\mathbf1\).
Each label word has at most four such paths: its terminal core state
and its labels uniquely determine the path backwards by \(T_y\).
Therefore label counts and path counts differ by a factor of at most
four.

For \(\lambda\) in (2), the vector
\[
 v=\left(1,\frac2\lambda,
       \frac2{\lambda(\lambda-1)},\lambda\right)^{\mathsf T}
\]
is strictly positive and satisfies \(Mv=\lambda v\).
Comparing \(\mathbf1\) with positive scalar multiples of \(v\) gives
\[
 c\lambda^n\le A_n\le C\lambda^n,\qquad
 \lim_{n\to\infty}\frac{\log_2 A_n}{n}=h_*,
 \tag{16}
\]
for fixed positive \(c,C\). The polynomial in (2) is strictly increasing
above one and changes sign between one and two, so the specified root
is unique.

**Exceptional-language entropy lemma.** If an arbitrary law \(\nu\)
satisfies \(\nu(E)=1\), then
\[
 r(\nu)\le h_*.
 \tag{17}
\]

For any \(\varepsilon>0\), choose a fixed \(K\) so that with probability
at least \(1-\varepsilon\), the tail after position \(K\) follows
the core. Such a \(K\) exists by (14); no mean bound on the random
entry position is required. On this event, the first \(N\) bits have at most
\(2^K A_{N-K}\) possibilities, for \(N>K\). Splitting into this event
and its complement costs at most one bit. Therefore
\[
 b_N(\nu)\le H_\nu(X_{[1,N]})
 \le1+K+\log_2 A_{N-K}+\varepsilon N.
 \tag{18}
\]
Take a limsup after division by \(N\), then let
\(\varepsilon\downarrow0\), proving (17).

The constant \(h_*\) is sharp for this lemma about arbitrary laws on
\(E\). Assign to each edge from \(i\) to \(j\) probability
\(v_j/(\lambda v_i)\), and use the stationary state distribution.
The resulting stationary edge-process entropy rate is
\(\log_2\lambda\), since the terms \(\log_2 v_i-\log_2 v_j\)
cancel in the stationary mean. A label word determines its edge path
given the terminal state, so the conditional path entropy costs at
most two bits. Hence the label entropy rate is the same.
For a stationary process, the reverse conditional entropy rate in
(6) equals this entropy rate. Sharpness of the invariant-law bound
(3), or of the P1 threshold \(h_*\), is not claimed.

As a weaker check, every core path avoids \(010\). Using all
\(010\)-avoiding tails instead gives the larger cap
\(\log_2\lambda_0=0.811370462751649\ldots\), where
\(\lambda_0^3-2\lambda_0^2+\lambda_0-1=0\). The smaller core cap
uses the exact inverse ambiguity language rather than that necessary
forbidden-word condition alone.

## 4. The invariant ever-hit component and its countable tail partition

Write
\[
 \mathcal T=\bigcap_{m\in\mathbb Z}\sigma(X_{>m}),\qquad
 U=\bigcup_{t\ge0}F^{-t}E,\qquad V=U^c.
 \tag{19}
\]
The event \(E\) is measurable from every strict right tail. Finite
propagation gives \(F^{-1}\mathcal T\subseteq\mathcal T\); hence
\(U,V\in\mathcal T\).

Although \(E\) itself need not be invariant,
\[
 F^{-1}U\subseteq U.
 \tag{20}
\]
For an invariant \(\mu\), both events in (20) have the same measure,
so \(F^{-1}U=U\) modulo \(\mu\)-null sets. The normalized restrictions
\(\mu_U,\mu_V\), whenever they have positive mass, are consequently
invariant.

Partition \(U\) by its first hitting time:
\[
 E_t=F^{-t}E\setminus\bigcup_{s<t}F^{-s}E,\qquad t\ge0.
 \tag{21}
\]
Every \(E_t\) belongs to \(\mathcal T\). For every positive-mass part,
put \(\nu_t=\mu(\,\cdot\mid E_t)\). Its image \(F_*^t\nu_t\)
is supported on \(E\). Equations (7) and (17) give
\[
 r(\nu_t)\le h_*.
 \tag{22}
\]
There is no requirement that \(\nu_t\) itself be invariant.

**Exact countable mixture.** If \(a=\mu(U)>0\) and
\(w_t=\mu(E_t)/a\), then for every \(N\)
\[
 b_N(\mu_U)=\sum_{t\ge0}w_t b_N(\nu_t).
 \tag{23}
\]
Indeed, the conditioning tail \(X_{>N}\) already determines the
partition label \(t\), because \(E_t\in\mathcal T\).
Thus (23) introduces no extra label entropy. The summands divided by
\(N\) lie in \([0,1]\); reverse Fatou, or finite truncation of the
probability weights, now gives
\[
 e_+(\mu_U)=r(\mu_U)
 \le\sum_{t\ge0}w_t r(\nu_t)\le h_*.
 \tag{24}
\]
This step does not exchange an unbounded first hitting time with a
time-uniform version of (7). That conservation law is applied separately
at each fixed \(t\), before using the bounded mixture in (23).

## 5. Unique inverse transport on the complementary component

Under \(\mu_V\), whenever it is defined, rows and their images lie
outside \(E\). Fix \(i\), set \(Y=FX\), and assume \(X\sim\mu_V\).
The output tail \(Y_{>i}=G(X_{\ge i})\) has an actual preimage.
The ambiguity implication in section 3 says it has at most one,
so \(X_{\ge i}\) is its unique preimage.

This uniqueness gives measurable recovery, with a finite coding
statement at every individual output. If \(Gz=y\) uniquely, fix any
finite prefix of \(z\). The set of input tails with a different prefix
is compact, and its image under continuous \(G\) is compact and excludes
\(y\). Some finite prefix neighborhood of \(y\) therefore excludes
that image. All preimages of outputs in that neighborhood agree on
the specified input prefix. This provides a finite-prefix decoder
at \(y\), with no uniform coding-length bound asserted.

Apply this to every requested input coordinate. The countable family
of decoders gives
\[
 \sigma(X_{\ge i})=\sigma(Y_{>i})
 \quad\text{modulo }\mu_V\text{-null sets}.
 \tag{25}
\]
The reverse inclusion is locality. Invariance and left permutivity now
give
\[
 e_i(\mu_V)
 =H(Y_i\mid Y_{>i})
 =H(Y_i\mid X_{\ge i})
 =H(X_{i-1}\mid X_{\ge i})
 =e_{i-1}(\mu_V).
 \tag{26}
\]
Write this common entropy as \(v\in[0,1]\).
Only invariant unique-tail recovery is used here; no full support,
nonnullness, continuity or ergodicity hypothesis is required.
The retained distant-reset argument is one sufficient way to obtain
this recovery. The core classification also handles outputs lacking
those particular reset words.

## 6. Proof of the entropy-profile theorem

The label \(U\) versus \(V\) is measurable from every conditioning tail.
Thus, with \(a=\mu(U)\),
\[
 e_i(\mu)=a e_i(\mu_U)+(1-a)e_i(\mu_V).
 \tag{29}
\]
Zero-weight terms are omitted. Taking the two spatial limits and using
(24) and (26), put \(b=(1-a)v\). Then
\[
 e_+\le a h_*+b,\qquad
 e_-\ge b,\qquad
 b\le1-a.
 \tag{30}
\]
Therefore
\[
 e_+\le h_*(1-b)+b
       =h_*+(1-h_*)b
       \le h_*+(1-h_*)e_-,
\]
which is (3).

**Maximal right entropy.** If \(e_+=1\), (3) forces \(e_-=1\).
Monotonicity then gives \(e_i=1\) for every site. Each bit is
conditionally fair given its entire strict right tail. Repeated reverse
conditioning assigns probability \(2^{-n}\) to every specified
length-\(n\) word, so the full law is fair Bernoulli.

**Periodic-center obstruction.** Suppose additionally that
\[
 (F^{t+p}X)_0=(F^tX)_0
 \quad\text{for every }t\ge0,\quad\mu\text{-almost surely},
 \tag{31}
\]
for some fixed \(p\ge1\). Then \(e_i=0\) for \(i\le-p\), as proved in
[the finite-interface reconstruction](../no-reset-classification/RESULTS.md).
For completeness, the first \(p\) center bits \(W\), together with the
present strict right tail \(R\), determine the future right half-plane
and then every negative column by left inversion. The word \(W\) is
already determined by the present row on \([-p+1,p-1]\).
For \(i\le-p\), the strict right tail \(X_{>i}\) contains both this cone
and \(R\), so it determines \(X_i\). Thus \(e_-=0\), and the strict
form of (3), established in section 11, gives
\[
 e_+<h_*.
 \tag{32}
\]
This includes nonergodic mixtures of \(p\)-periodic center words.
No hypothesis fixing one phase word is needed.

## 7. Quantitative temporal entropy and mismatch at every lag

Equation (3), together with \(e_-\ge0\), gives \(e_-\ge\beta\)
for the \(\beta\) in (4). Write \(C_t=(F^tX)_0\).
For every \(N\ge1\), left permutivity gives the exact conditional
entropy identity
\[
 H(C_0,\ldots,C_{N-1}\mid X_{>0})
 =H(X_{[-N+1,0]}\mid X_{>0})
 =\sum_{i=-N+1}^0e_i
 \ge N\beta.
 \tag{33}
\]
Indeed, for fixed \(X_{>0}\), the temporal center word and the indicated
initial left block determine each other: \(C_t\) contains the fresh
bit \(X_{-t}\) with XOR coefficient one, while its remaining arguments
have already been recovered or lie in \(X_{>0}\).
The temporal process is stationary because \(\mu\) is invariant.
Removing the conditioning and taking entropy rates proves
\[
 h_\mu(C)\ge e_-\ge\beta.
 \tag{34}
\]
In particular \(e_+\ge h_*\) forces positive center temporal entropy,
using \(e_->0\) from section 11 at equality. The explicit lower bound
\(\beta\) is positive only when \(e_+>h_*\).

For any invariant law let
\[
 g_i=P(X_i=1\mid X_{>i}),\qquad q_i=\min(g_i,1-g_i).
\]
Since \(H_b(g_i)=H_b(q_i)\), concavity gives
\[
 e_i=\mathbb E H_b(q_i)
 \le H_b(\mathbb E q_i),\qquad
 \mathbb E q_i\ge H_b^{-1}(e_i).
 \tag{35}
\]
Left permutivity iterates to the exact identity
\[
 (F^pX)_0=X_{-p}\oplus
 \Phi_p(X_{-p+1},\ldots,X_p).
 \tag{36}
\]
For \(p\ge1\), the bit \(X_0\) and every argument of \(\Phi_p\)
are known given \(X_{>-p}\). The conditional mismatch probability is
therefore either \(g_{-p}\) or \(1-g_{-p}\), so
\[
 H_b^{-1}(e_-)\le
 \mu((F^pX)_0\ne X_0)
 \le1-H_b^{-1}(e_-).
 \tag{37}
\]
Since \(e_-\ge\beta\), (37) proves (5) with
\(\eta=H_b^{-1}(\beta)\). If \(e_+>h_*\), this is the same positive
\(\eta\) for every lag \(p\). No convergence rate in \(p\) is required.

## 8. Actual-orbit consequences and the unresolved premise

Let \(x^{(0)}\) be the singleton row and
\[
 \mu_N=\frac1N\sum_{t=0}^{N-1}\delta_{F^t x^{(0)}}.
 \tag{38}
\]
Every weak accumulation law is invariant, by continuity of \(F\).
For each fixed \(p\), the mismatch in (5) is a finite cylinder event.
If \(\mu_{N_j}\to\mu\), then
\[
 \frac1{N_j}\sum_{t=0}^{N_j-1}
 \mathbf1_{\{c_{t+p}\ne c_t\}}
 \longrightarrow\mu((F^pX)_0\ne X_0).
 \tag{39}
\]
If this one limit has \(e_+\ge h_*\), the right side is at least
\(H_b^{-1}(e_-)>0\), for every \(p\). When \(e_+>h_*\), it is also
bounded below by the explicit positive \(\eta\) in (4). At equality,
the positive value of \(e_-\) is law-dependent and is not quantified
by (4).
Any eventual period, at any finite onset, would instead make the
left side tend to zero for its period. This proves the stated
conditional route to full P1.

If every accumulation law in (38) has \(e_+=1\), all are fair Bernoulli
by section 6, so \(N^{-1}\sum_{t<N}c_t\to1/2\) and P2 follows.
One such accumulation law only establishes a balanced subsequence,
as well as P1 through (5). The weaker threshold \(e_+\ge h_*\) by itself
does not force a balanced origin marginal.

No lower bound \(e_+\ge h_*\), and no maximal-right-entropy hypothesis,
is established here for singleton accumulation laws. The measure
limit in (38) precedes the infinite-tail conditioning in (1).
The [finite empirical-tail calculation](RESULTS-BOUNDARY-COUPLING.md#4-singleton-empirical-labels-do-not-pass-to-limiting-labels)
gives, for the singleton laws in (38),
\[
 e_i(\mu_N)=
 \begin{cases}
 \dfrac{i+1}{N}H_b\!\left(\dfrac1{i+1}\right),&0\le i<N,\\
 0,&\text{otherwise}.
 \end{cases}
\]
The nonzero right edge identifies each sample whose strict right tail
contains a one. An all-zero tail at \(0\le i<N\) instead groups the
times \(0,\ldots,i\); only the sample at time \(i\) has its bit at
\(i\) equal to one. In particular \(e_0(\mu_N)=0\) and
\(\sup_i e_i(\mu_N)\to0\), while positive-site entropies need not
vanish at each finite \(N\).

Nor does a fair weak limit of spatial translates by itself establish
\(e_+=1\). Infinite-tail conditional entropy is an infimum of
finite-window conditional entropies and is upper semicontinuous:
it may jump upward in a weak limit. The profile theorem supplies a
valid consequence of a lower bound on the original law's \(e_+\);
it does not replace that lower bound with an unproved continuity claim.

## 9. Controls and scope

The [Rule 90 mirror law](../continuous-kernel-corridor/RESULTS.md#7-rule-90-separates-nonnullness-propagation-from-left-permutivity)
has \(e_-=0,e_+=1\) and a periodic center. Its inverse-pair maps are
permutations; every characteristic output tail has multiple preimages,
and there are no Rule 30-type reset words. Its exceptional
language is the entire row space, giving the exceptional
entropy cap one, and no strict inequality follows. The finite-fiber
rate-conservation step alone does not imply (3).

The [biased invariant Rule 30 laws](RESULTS.md#8-uniform-nonnullness-alone-does-not-classify-nonstationary-invariant-laws)
have reverse kernels in \(\{p,1-p\}\) and a flat profile
\(e_-=e_+=H_b(p)\). They satisfy (3) and show that a positive flat
profile need not be fair. The theorem only forces fairness at maximal
right entropy.

The invariant mixture
\(\alpha\,\mathrm{Bernoulli}(1/2)+(1-\alpha)\delta_0\)
has \(e_-=e_+=\alpha\), since its component label is measurable from
every strict right tail. It also satisfies (3). This control keeps the
distinction between positive entropy and maximal entropy explicit.

Time invariance is essential. A law with fixed zero bits on \(i<0\)
and independent fair bits on \(i\ge0\) has \(e_-=0,e_+=1\), but Rule 30
does not preserve it: the output at \(-1\) equals the formerly fair
bit at zero. This law therefore supplies no counterexample to (3).

**A second visit does not force zero spatial entropy.** For arbitrary
bi-infinite bits \(\varepsilon_n\), put
\[
 y_{3n}=y_{3n+1}=1,\qquad y_{3n+2}=\varepsilon_n,\qquad
 d_n=1-\varepsilon_{n-1}.
\]
Then \(Fy\) has blocks \((d_n,0,0)\) and \(F^2y\) has blocks
\((d_n,d_n,d_{n+1})\). The original row follows the core loops
\(110,111\) at \(A\). Its second image is a shift of triple repetitions
of the bits \(d_n\). These are also core label sequences: use the loop
\(0\) at \(C\), the loop \(111\) at \(B\), and the return \(0111\)
at \(C\) to traverse arbitrary zero-separated one-runs whose lengths
are multiples of three. Hence \(y,F^2y\in E\).
Fair independent data bits, with a uniformly randomized spatial phase,
give a spatially stationary law of entropy \(1/3\) supported on
\(E\cap F^{-2}E\). This is not a time-invariant-law construction or
an assertion of recurrent membership at every later even time.

The weak bound (3) uses only the finite-to-one characteristic map, left
permutivity, the strict entropy cap of the eventual ambiguity language,
and unique inverse tails outside that event. The five-row classification,
the two-update common-image counterconstruction, and conditional-kernel
regularity are not additional premises. The identified prize-facing
obstacle is now the actual singleton lower bound on \(e_+\), with the
explicit threshold (2).

## 10. Reproducible finite controls

Run from the repository root:

```sh
uv run python experiments/rule30/conditional-entropy-rigidity/verify_entropy_profile.py --write
```

The [checker](verify_entropy_profile.py) uses the numbered Rule 30 table
independently of the symbolic inverse formula. It checks 32,760 finite
preimages through output length twelve, fifteen finite conditional-entropy
identities, the complete recurrent ambiguity graph and its positive
eigenvector, label multiplicities through length twelve, the weaker
010-avoidance language through length fourteen, 1,020 Rule 90 mirror
blocks, and eight seams of the two-step return control. The additional
nonattainment controls verify the left eigenvector modulo
\(\lambda^3-\lambda^2-2\), the four reverse edge-label probabilities,
the possible core states on cylinders \([0]\) and \([110]\), the two
numbered-rule gates \(0011d\mapsto110\), and the positive-cylinder
core path used in section 11.4. The
[saved receipt](entropy_profile_verification.json) records the results and
dependency hashes. These are finite controls; sections 2–7 and 11
provide the proofs covering arbitrary lengths, laws and temporal lags.

## 11. Strict nonattainment and exclusion of every maximal-entropy return

**Strict-cap theorem.** If an \(F\)-invariant probability law is
supported on the ever-hit event \(U\) in (19), then
\[
 e_+<h_* .                                             \tag{40}
\]
Consequently (3) is strict for every invariant law other than fair
Bernoulli. This is a strict inequality for each law, not a uniform
numerical improvement of \(h_*\). The language entropy in (16) remains
exactly \(h_*\). No optimal invariant-law threshold is identified.

The argument uses temporal recurrence only to obtain one positive-mass
return event, at an unspecified finite return time. It excludes every
such return for the unique maximal-entropy core measure by a single
local calculation valid at all times. The positive-entropy two-step
return control in section 9 remains valid: its entropy is \(1/3\),
and it is not a maximal-entropy measure.

### 11.1 Maximal-rate conditioning and a positive-mass return

The proof of (24) has the following stronger domain:
\[
 \nu(U)=1\quad\Longrightarrow\quad r(\nu)\le h_*
 \quad\text{for every row law }\nu.                    \tag{41}
\]
Indeed, the first-hit partition (21) is measurable from every strict
right tail under any law. Each conditional image at its own fixed
hitting time is supported on \(E\), so (7), (17), the exact mixture
(23), and bounded reverse Fatou apply without time invariance.

Suppose, for a contradiction, that \(\mu\) is invariant,
\(\mu(U)=1\), and \(e_+(\mu)=h_*\). Then
\(b_N(\mu)/N\to h_*\). For any event \(B\in\mathcal T\) with
\(p=\mu(B)>0\), exact conditioning gives
\[
 \frac{b_N(\mu)}N
 =p\frac{b_N(\mu\mid B)}N
  +(1-p)\frac{b_N(\mu\mid B^c)}N.                     \tag{42}
\]
Omit the last term when \(p=1\). Both conditional laws are supported
on \(U\), so (41) bounds their limsup rates by \(h_*\). Taking a
liminf in (42) therefore gives
\[
 \frac{b_N(\mu\mid B)}N\longrightarrow h_* .           \tag{43}
\]
There is no entropy cost for learning \(B\), because every conditioning
tail already determines it.

The event \(E\) has positive \(\mu\)-mass. Otherwise invariance and
the countable union defining \(U\) would give \(\mu(U)=0\).
There is some integer \(m\ge1\) such that
\[
 B=E\cap F^{-m}E,\qquad \mu(B)>0.                     \tag{44}
\]
If all these intersections were null, the events \(F^{-j}E\),
\(j\ge0\), would be pairwise disjoint modulo null sets, since
invariance transfers each pair intersection to one in (44). Their
equal positive masses cannot sum to at most one. This proves (44)
without a return-time bound. Its event belongs to \(\mathcal T\).
Thus \(\nu=\mu(\,\cdot\mid B)\) satisfies
\[
 \nu(E\cap F^{-m}E)=1,\qquad
 \frac{b_N(\nu)}N\longrightarrow h_* .                \tag{45}
\]

### 11.2 Spatial averaging extracts a maximal-entropy return

Let \(X_{\mathcal A}\subseteq\{0,1\}^{\mathbb Z}\) be the compact
space of labels of bi-infinite core paths. Write
\((Sx)_i=x_{i+1}\), and form
\[
 \overline\nu_N=\frac1N\sum_{j=1}^N(S^{j-1})_*\nu.
\]
For each fixed \(k\ge1\), entropy subadditivity gives
\[
 k H_\nu(X_{[1,N]})
 \le\sum_{j=1}^{N}H_\nu(X_{[j,j+k-1]})+2k^2.
\]
To see the bound, partition \([1,N]\) into disjoint length-\(k\)
blocks at each of the \(k\) starting offsets. Each partition leaves
fewer than \(2k\) uncovered bits. Summing the resulting inequalities
counts every fully contained length-\(k\) block once; adjoining the
remaining nonnegative block entropies gives the displayed bound.
Concavity of entropy now yields
\[
 \frac{b_N(\nu)}N
 \le\frac{H_\nu(X_{[1,N]})}N
 \le\frac1k H_{\overline\nu_N}(X_{[1,k]})+\frac{2k}N.
                                                               \tag{46}
\]

Choose a weakly convergent subsequence of \(\overline\nu_N\), with
limit \(\xi\). The difference between \(S_*\overline\nu_N\) and
\(\overline\nu_N\) tends to zero, so \(\xi\) is spatially
stationary. Finite-block entropy is continuous under weak convergence.
Equations (45) and (46) therefore give
\[
 \frac1kH_\xi(X_{[1,k]})\ge h_*
 \quad\text{for every }k,\qquad h(\xi)\ge h_* .         \tag{47}
\]
Here \(h\) denotes the entropy rate under the spatial shift.

Both \(\xi\) and \(F_*^m\xi\) are supported on
\(X_{\mathcal A}\). Indeed, any finite word absent from the core
language has no occurrences sufficiently far right in a sample from
\(E\). Its spatial frequency therefore tends to zero for each such
sample. Bounded convergence shows that its probability under
\(\overline\nu_N\) tends to zero. Apply the same argument to
\(F_*^m\nu\), which is supported on \(E\) by (45), and use the
commutation of \(F\) with \(S\). There are only countably many
forbidden finite words. Excluding all of them characterizes the
compact core-label shift, by compactness of the finite path spaces.

Every spatially stationary law \(\zeta\) satisfies
\[
 h(F_*^m\zeta)=h(\zeta).                              \tag{48}
\]
For completeness, an output block of length \(N\) depends on an
input block of length \(N+2m\), giving the upper entropy bound with
an error at most \(2m\). Conversely, the output block together with
the \(2m\) rightmost input boundary bits determines the remaining
length-\(N\) input block by successive left-permutive inversion.
Spatial stationarity identifies the entropy of that shifted input
block with the usual length-\(N\) entropy. The reverse bound also
costs at most \(2m\). Divide by \(N\) to obtain (48).

By (16), a stationary law on \(X_{\mathcal A}\) has entropy at most
\(h_*\). Thus (47) and (48) make \(\xi\) and \(F_*^m\xi\)
both maximal-entropy measures on this same core-label shift.

### 11.3 The core has a unique maximal-entropy label measure

Let \(v\) be the positive right eigenvector used in section 3. Give
each individual core edge \(e:u\to w\) transition probability
\[
 Q(e\mid u)=\frac{v_w}{\lambda v_u}.
\]
The graph is irreducible, so this transition rule has a unique
stationary state distribution. Denote its stationary edge-path law
by \(\widehat\eta\), and its label law by \(\eta_{\mathcal A}\).

Every spatially stationary label law on \(X_{\mathcal A}\) has
a spatially stationary graph lift. An elementary construction avoids
a choice of an infinite measurable inverse: for each central word of
length \(2n+1\), choose one bi-infinite graph path extending it and
weight that path by the word's probability. A weak limit of these
finite mixtures projects to the prescribed label law. Spatial Cesaro
averaging of that lift then has an invariant accumulation law, with
the same projection.

Each length-\(n\) label word has at most four edge paths, by the
terminal-state argument in section 3. Hence the block entropy of any
graph lift exceeds that of its labels by at most two bits. The two
spatial entropy rates are equal.

The graph itself has only one stationary law of entropy \(h_*\).
For a stationary edge process, let \(P(\,\cdot\mid\text{past})\)
be the conditional distribution of the next edge given the infinite
edge past. The past determines its current state \(u\).
Stationarity cancels the terms \(\log_2v_u-\log_2v_w\), giving
\[
 h(\text{edge process})
 =\log_2\lambda-
   \mathbb E D_2\!\left(
     P(\,\cdot\mid\text{past})\,\Vert\,Q(\,\cdot\mid u)
   \right).                                          \tag{49}
\]
The divergence is nonnegative, and vanishes only when the conditional
edge distribution is \(Q\) almost surely. Equality therefore forces
the stationary Markov law \(\widehat\eta\). Since maximal label
entropy forces maximal lift entropy, \(\eta_{\mathcal A}\) is the
unique maximal-entropy law on \(X_{\mathcal A}\).

It follows from section 11.2 that the assumed equality in (40) would
force
\[
 \xi=\eta_{\mathcal A},\qquad
 F_*^m\eta_{\mathcal A}=\eta_{\mathcal A}.              \tag{50}
\]

### 11.4 A uniform cylinder obstruction to every temporal return

**Maximal-measure no-return theorem.** For every integer \(m\ge1\),
\[
 (F_*^m\eta_{\mathcal A})(E)=0.                       \tag{51}
\]
First exclude (50), uniformly in \(m\).

A positive left eigenvector of \(M\), in the order \(A,B,C,D\), is
\[
 \ell=(2/\lambda,1,1,\lambda-1).
\]
For the stationary edge law, the conditional probability of a specific
incoming edge \(u\to w\), given its target \(w\), is
\(\ell_u/(\lambda\ell_w)\). The probabilities that its label is
one, for target states \(A,B,C,D\), are respectively
\[
 \frac12,\quad q,\quad q,\quad1,\qquad
 q=\frac{\lambda-1}{\lambda}\ne\frac12.                \tag{52}
\]
The identity \(\lambda^2(\lambda-1)=2\) verifies these values.

Write the reverse label kernel as
\[
 g(z)=\Pr_{\eta_{\mathcal A}}(X_{-1}=1\mid X_{\ge0}=z).
\]
Given the current hidden state, the previous edge and all future
labels are independent by the Markov property. A label tail beginning
with zero permits only current states \(B,C\), and a tail beginning
with \(110\) forces state \(A\), directly from the seven core edges.
Thus (52) gives the exact almost-sure cylinder values
\[
 g(z)=q\text{ on }[0],\qquad
 g(z)=\frac12\text{ on }[110].                         \tag{53}
\]
No claim that the hidden state is determined by every label tail is
needed for (53).

Use the formula (8) for \(G\) on full rows as well as right tails;
then \(G=SF\). For every \(m\ge1\),
\[
 G^m[0^{2m}111]\subseteq[110].                         \tag{54}
\]
The cylinder on the left has positive \(\eta_{\mathcal A}\)-mass:
follow zero loops at \(C\), use the last zero to move to \(B\), and
follow \(B\to A\to D\to C\) with labels \(111\).
For the uniform dynamical identity, a zero prefix followed by \(11\)
advances two sites to the left under \(G\), acquiring the leading
word \(110\). The only required gates are
\[
 0011d\longmapsto110\quad(d=0,1).
\]
The all-zero part remains zero. Induction moves the initial front
from position \(2m\) to zero in exactly \(m\) updates, proving (54)
independently of the unspecified right continuation.

If (50) held, spatial stationarity would also give
\(G_*^m\eta_{\mathcal A}=\eta_{\mathcal A}\).
For \(X\sim\eta_{\mathcal A}\), let \(Z=X_{\ge0}\) and
\(Y=G^mX\). Leftmost permutivity gives
\[
 Y_{-1}=X_{-1}\oplus a_m(Z),\qquad Y_{\ge0}=G^mZ,
\]
with a finite-coordinate Boolean function \(a_m\).
Conditioning on \(Z\) instead of \(G^mZ\) cannot increase entropy.
Under the assumed invariance the two entropies are equal, since
\[
 H(Y_{-1}\mid G^mZ)
 =H(X_{-1}\mid Z)
 =H(Y_{-1}\mid Z).
\]
Equality in conditional binary entropy therefore forces
\[
 g(G^mz)=a_m(z)+(1-2a_m(z))g(z),
 \qquad |1-2g(G^mz)|=|1-2g(z)|                         \tag{55}
\]
almost surely. On the positive-mass cylinder in (54), equations
(53) and (54) instead change the absolute bias from
\(|1-2q|>0\) to zero. This contradicts (55), for every \(m\).
In particular (50) is impossible.

To obtain the stronger no-return formulation (51), if
\(F_*^m\eta_{\mathcal A}\) were supported on
\(X_{\mathcal A}\), entropy conservation (48) and uniqueness in
section 11.3 would force (50). Hence it is not so supported.
The irreducible stationary Markov law and its label factor are
spatially ergodic; the shift-commuting image \(F_*^m\eta_{\mathcal A}\)
is also spatially ergodic. The shift-invariant set
\(X_{\mathcal A}\) consequently has probability zero under that
image law.

For any spatially stationary law, \(E\) and
\(X_{\mathcal A}\) agree modulo null sets. A forbidden finite word
cannot occur with a finite rightmost occurrence of positive probability:
the events specifying its rightmost occurrence at each integer are
disjoint and have equal probability by stationarity. Their probabilities
are therefore zero. On \(E\), every forbidden word has only finitely
many occurrences sufficiently far right, so any occurrence would have
a rightmost one. Exclude these null events for the countably many
forbidden words. The resulting row has no forbidden word anywhere
and belongs to \(X_{\mathcal A}\). This proves (51).

### 11.5 Strict profile inequality and the inclusive P1 threshold

Equation (50), which followed from equality in the proposed cap,
contradicts section 11.4. This proves (40).

For an arbitrary invariant law, retain \(a=\mu(U)\) and
\(b=(1-a)v\) from section 6. If \(a>0\), (40) makes the first
inequality in (30) strict, giving
\[
 e_+<h_*+(1-h_*)e_- .                                 \tag{56}
\]
If \(a=0\), the profile is flat, with common value \(v\).
The difference between the right side of (3) and its left side is
then \(h_*(1-v)\), positive unless \(v=1\). Section 6 shows that
\(v=1\) forces fair Bernoulli, which does attain equality in (3).
Thus (56) holds for every nonfair invariant law, with precisely that
one equality case for (3).

In particular \(e_-=0\) forces \(e_+<h_*\). Therefore
\[
 e_+\ge h_*\quad\Longrightarrow\quad e_->0.            \tag{57}
\]
Equations (34) and (37) now give positive center temporal entropy and
one positive mismatch lower bound for all lags, even at the endpoint
\(e_+=h_*\). The value \(H_b^{-1}(e_-)\) depends on the invariant
law. When \(e_+>h_*\), the explicit positive lower bound in (4)
still applies. At equality (4) gives zero, and no uniform positive
replacement is established. The contradiction with any eventual
singleton period in section 8 therefore applies at the inclusive
threshold, while the actual singleton entropy premise remains open.
