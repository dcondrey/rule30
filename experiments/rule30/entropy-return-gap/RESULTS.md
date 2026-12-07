# Short ambiguity returns bound the Rule 30 entropy gradient

For every probability law \(\mu\) on binary rows invariant under Rule 30,
let
\[
 e_i=H_\mu(X_i\mid X_{>i}),\qquad
 e_-=\lim_{i\to-\infty}e_i,\qquad e_+=\lim_{i\to+\infty}e_i.
\]
All entropies are in bits. The limits exist because \(e_i\) is
nondecreasing. No spatial stationarity, ergodicity, conditional-kernel
continuity, or nonnullness is assumed.

**Entropy-gradient theorem.** Every such law satisfies
\[
 0\le e_+-e_-\le h,\qquad
 h=\log_2(7/5)=0.485426827170241\ldots<\tfrac12.
 \tag{1}
\]
The finite certificates below actually give a uniform bound strictly
smaller than \(h\); (1) is a convenient explicit bound.

**All-period consequence.** If one initial-prefix empirical limit of
the actual singleton orbit has \(e_+\ge1/2\), then P1 holds. More
generally, \(e_+>h\) suffices. The right-entropy hypothesis is not
proved for the singleton orbit. The theorem does not establish P2,
flatness of every invariant entropy profile, or any computational lower
bound.

## 1. Claim card and comparison with retained mechanisms

**Exact domain and target.** Bound the entire entropy increase
\(e_+-e_-\) for every time-invariant Rule 30 law. The target is a
quantitative information bound, not deterministic reconstruction from
temporally recurring inverse resets.

**Retained inputs.** The
[exact inverse-pair graph and triple-fiber classification](../../../docs/rule30/RESULTS-r1/RESULTS-r1-inverse-ambiguity.md#3-sharp-finite-fiber-bounds)
identify the exceptional right-tail language. The
[reverse-block conservation theorem](../conditional-entropy-rigidity/RESULTS-ENTROPY-PROFILE.md#2-reverse-block-entropy-and-conservation-under-arbitrary-laws)
and [tail first-hit partition](../conditional-entropy-rigidity/RESULTS-ENTROPY-PROFILE.md#4-the-invariant-ever-hit-component-and-its-countable-tail-partition)
transfer a language entropy cap to an invariant component. The earlier
profile bound uses the entropy of the whole exceptional language,
\(h_*=0.7618135431012459\ldots\), rather than its short temporal returns.

**Different mechanisms.** Bounded temporal gaps of reset-bearing rows
do not reconstruct an intervening hidden predecessor phase; the
[opposite alternating histories](../no-reset-survivors/PAIR-AMBIGUITY-CONTROL.md#6-opposite-alternating-two-update-histories-retain-a-free-block-language)
are an exact control. The
[five-row avoidance theorem](../no-reset-classification/RESULTS.md#6-invariant-decomposition-and-bounded-temporal-reset-gaps)
classifies persistent reset avoidance, but does not supply the entropy
flux estimate used here. The present argument combines a one-bit inverse
fiber budget with a dichotomy: short ambiguity returns have a restricted
spatial language, while the absence of short returns limits their time
frequency.

**Duplicate gate.** Catalog-wide searches for return frequency, entropy
flux, fiber budget, short return, visit spacing, first-hit partitions and
inverse ambiguity locate the retained results just cited. The new join is
the one-bit flux bound together with certified first- and second-return
languages. This is a scope comparison, not a literature-priority claim.

**Decisive finite question and controls.** The required finite question is
whether both return languages have path growth below \(\sqrt2\). Complete
graphs at lags one and two, with positive integer weights, answer it
without extrapolating a finite word census. The retained second-return
language has an entropy-\(1/3\) subfamily, so a zero-entropy assertion
would be false. Rule 90 has no corresponding strict ambiguity-language
cap. No higher-return computation is needed for (1).

## 2. A one-bit inverse-fiber budget

Write \(F\) for Rule 30 and
\[
 (Gz)_j=z_j\oplus(z_{j+1}\lor z_{j+2})
 \tag{2}
\]
for its characteristic map on one-sided tails. Given an output bit \(a\)
and a right input pair \((b,c)\), inverse propagation is
\(T_a(b,c)=(a\oplus(b\lor c),b)\). Numbering pairs by \(2b+c\),
\[
 T_0=(0,2,3,3),\qquad T_1=(2,0,1,1).
 \tag{3}
\]
Two distinct infinite preimages eventually follow the off-diagonal
recurrent pair core. With states
\(A=(0,1), B=(0,2), C=(0,3), D=(1,2)\), its complete edge list is

| Source | Label | Target |
|---|---|---|
| \(A\) | \(1\) | \(D\) |
| \(B\) | \(0\) or \(1\) | \(A\) |
| \(C\) | \(0\) | \(B\) or \(C\) |
| \(D\) | \(1\) | \(B\) or \(C\) |

Let \(L\) be its one-sided infinite label language, and define
\[
 E=\{x:\text{some right tail of }x\text{ belongs to }L\}.
 \tag{4}
\]
Thus an output tail outside \(E\) has at most one \(G\)-preimage.
Membership in \(E\) is measurable from every strict right tail.

The same inverse maps give a sharper bound than the four-preimage bound
needed for reverse-block conservation. Four distinct predecessor tracks
would eventually have four distinct pair states; neither map in (3)
can preserve four distinct states. For three tracks, the only productive
three-element subsets and transitions are
\[
 \{0,2,3\}\xrightarrow{0}\{0,1,2\}
 \xrightarrow{1}\{0,1,2\}\xrightarrow{1}\cdots.
\]
Consequently \(G\) has at most three preimages of any tail, and three
preimages require an eventually-one output. This bulk argument does not
assume a prescribed first predecessor bit; it applies to (2), as well
as the fixed-boundary map in the retained source.

Let \(Q_a\) be the event that the row is eventually constant \(a\) to
the right. Both \(Q_0\) and \(Q_1\) map into \(Q_0\), and they are
disjoint. Since \(Q_0\subseteq F^{-1}Q_0\), invariance gives
\[
 \mu(Q_1)=0.
 \tag{5}
\]
Therefore, for an invariant law, the characteristic input tail over an
output tail has at most two possibilities almost surely, and at most
one outside \(E\).

**One-bit flux lemma.** For every invariant law,
\[
 e_+-e_-\le\mu(E).
 \tag{6}
\]
Indeed, take \(X\sim\mu\), \(Y=FX\), and integers \(j\le i\).
The output tail \(Y_{>i}\) is \(G(X_{\ge i})\). Given
\(X_{\ge i}\), left permutivity bijects
\(X_{[j-1,i-1]}\) with \(Y_{[j,i]}\). The entropy chain rule and
invariance give the exact identity
\[
\begin{aligned}
 e_i-e_{j-1}
 &=H(Y_{[j,i]}\mid Y_{>i})
   -H(Y_{[j,i]}\mid X_{\ge i})\\
 &=I(Y_{[j,i]};X_{\ge i}\mid Y_{>i})\le\mu(E).
\end{aligned}
\tag{7}
\]
For a finite formulation of the last bound, every finite input-tail
prefix has conditional entropy at most one on \(E\) and zero outside
\(E\), by (5) and the fiber classification. Increase that prefix to
the full input tail in conditional mutual information. Finally let
\(j\to-\infty\), then \(i\to+\infty\), proving (6).

## 3. Complete graphs for the first two ambiguity returns

Put \(J_m=E\cap F^{-m}E\). A finite graph recognizes tails that
eventually lie in \(J_m\). Its state is \((P,Q,w)\), where \(P,Q\)
are core states for the input and its \(m\)-step image, and \(w\) is
a buffer of \(2m\) consecutive input bits in left-to-right order.
Thus there are \(16\cdot2^{2m}\) states.

For each input core edge \(P\xrightarrow{b}P'\), append \(b\) to
\(w\). Let \(a=f_m(wb)\) be the middle output after \(m\) Rule 30
updates of this length-\(2m+1\) word. For each matching output core
edge \(Q\xrightarrow{a}Q'\), add an edge
\[
 (P,Q,w)\longrightarrow(P',Q',\operatorname{suffix}_{2m}(wb)).
 \tag{8}
\]
The edge's input label is \(b\). To evaluate \(f_m\) independently,
shrink the word \(m\) times using the numbered local table
\[
 f(a,b,c)=(30\mathbin{\gg}(4a+2b+c))\mathbin{\&}1.
 \tag{9}
\]
When the newly appended input is at site \(i\), the emitted output
is at site \(i-m\). This fixed offset aligns the two core paths.
Every row in \(J_m\) has a sufficiently far-right tail represented by
the graph: choose both core entry points and then start beyond them
and the required input buffer. Conversely an infinite graph path
supplies compatible input and output core paths with this offset.
The implication into the graph suffices for the upper bound.

Let \(A_m\) be the edge-count adjacency matrix, including parallel
edges. The [exact certificate](certificate.json) contains positive
integer vectors \(v_m\) satisfying
\[
 5A_mv_m<7v_m
 \quad\text{in every coordinate},\qquad m=1,2.
 \tag{10}
\]

| Lag | States | Edges | Construction \(v_m=(I+A_m)^k\mathbf1\) | Largest weight bits |
|---|---:|---:|---:|---:|
| 1 | 64 | 98 | \(k=19\) | 28 |
| 2 | 256 | 392 | \(k=490\) | 627 |

The construction method is not a proof by iteration length: positivity
and all the final inequalities (10) are checked exactly. Comparing
\(\mathbf1\) with a multiple of \(v_m\) gives, for every \(n\ge0\),
\[
 \mathbf1^{\mathsf T}A_m^n\mathbf1
 \le C_m(7/5)^n.
 \tag{11}
\]
Input label counts are at most path counts, so no assertion about
unique graph presentations is needed.

For an arbitrary law \(\nu\), set
\[
 b_N(\nu)=H_\nu(X_{[1,N]}\mid X_{>N}),\qquad
 r(\nu)=\limsup_{N\to\infty}b_N(\nu)/N.
 \tag{12}
\]
**Short-return language cap.** If \(\nu(J_m)=1\), for \(m=1\) or
\(2\), then
\[
 r(\nu)\le h.
 \tag{13}
\]
To see this, for any \(\varepsilon>0\) choose a fixed entrance
position \(K\) such that graph membership after \(K\) holds with
probability at least \(1-\varepsilon\). On that event the first
\(N\) bits have at most \(2^K C_m(7/5)^{N-K}\) possibilities.
Splitting off the complementary event costs at most one bit and
\(\varepsilon N\) further bits. Bound \(b_N\) by the unconditioned
block entropy, divide by \(N\), and let \(N\to\infty\), then
\(\varepsilon\downarrow0\). No expected entrance-position bound is
assumed.

## 4. Return frequency and the invariant first-hit decomposition

**Short-return gap lemma.** Suppose arbitrary-law caps
\(r(\nu)\le h_m\) hold whenever \(\nu(J_m)=1\), for
\(1\le m\le K\). Then every invariant Rule 30 law satisfies
\[
 e_+-e_-\le
 \max\left\{\max_{1\le m\le K}h_m,\frac1{K+1}\right\}.
 \tag{14}
\]

Write \(J=\bigcup_{m=1}^KJ_m\),
\(U=\bigcup_{t\ge0}F^{-t}J\), and \(V=U^c\). These events are
measurable from every strict right tail, since \(E\) is and \(F\)
has finite propagation. A disjoint partition of \(J\) according to
its first qualifying lag is also tail-measurable; hence conditioning
introduces no label entropy into (12). It follows that
\(\nu(J)=1\) implies \(r(\nu)\le\max_m h_m\).

For completeness, the retained conservation and first-hit argument
applies without a stationary spatial process. For every row law \(\nu\),
\[
 b_N(F_*\nu)-b_N(\nu)
 =d_N+e_0(\nu)-e_N(\nu),\qquad 0\le d_N\le2,
 \tag{15}
\]
by the at-most-four characteristic fiber bound and left permutivity.
Thus \(r(F_*^t\nu)=r(\nu)\) for every fixed \(t\). The stronger
almost-sure binary-fiber result used in (7) is unnecessary for (15).

The inclusion \(F^{-1}U\subseteq U\) is equality modulo an invariant
law, so its positive-mass normalized restrictions \(\mu_U,\mu_V\)
are invariant. Partition \(U\) by its first hitting time \(t\) of
\(J\), and denote the conditional laws and weights by \(\nu_t,w_t\).
Each \(F_*^t\nu_t\) is supported on \(J\). Conservation (15)
therefore gives \(r(\nu_t)\le\max_mh_m\). Since the first-hit
label is known from the conditioning tail,
\[
 b_N(\mu_U)=\sum_{t\ge0}w_t b_N(\nu_t).
 \tag{16}
\]
The normalized summands lie in \([0,1]\), so reverse Fatou, or finite
truncation of the sum, yields
\(e_+(\mu_U)=r(\mu_U)\le\max_mh_m\). In particular its entropy
gradient is bounded by that number.

Under \(\mu_V\), two visits to \(E\) cannot be separated by any
of the times \(1,\ldots,K\). The events \(F^{-j}E\),
\(0\le j\le K\), are pairwise disjoint modulo \(\mu_V\).
Invariance gives \(\mu_V(E)\le1/(K+1)\); apply (6) to \(\mu_V\).
Finally, the \(U,V\) label is known from every strict right tail, so
all \(e_i\), and their two limits, split exactly with the same
component weights. Combining the two bounds proves (14).

Take \(K=2\) and use (13). Since \(1/3<h\), (14) proves (1).
This proof needs neither ergodic decomposition nor a claim that a
future reset resolves every intermediate hidden phase.

## 5. Temporal entropy, every lag, and the actual-orbit premise

Let \(C_t=(F^tX)_0\) for \(X\sim\mu\), and let \(H_b\) be binary
entropy. Given \(X_{>0}\), the first \(N\) center bits biject the
initial bits \(X_{[-N+1,0]}\), by successive left-permutive
reconstruction. Hence
\[
 H(C_0,\ldots,C_{N-1}\mid X_{>0})
 =\sum_{i=-N+1}^0e_i\ge Ne_-.
 \tag{17}
\]
The stationary center process therefore has temporal entropy rate at
least \(e_-\). Equation (1) supplies the explicit lower bound
\[
 \beta=\max\{0,e_+-h\}\le e_-.
 \tag{18}
\]
For every \(p\ge1\), writing
\(d_p=\mu(C_p\ne C_0)\), stationarity and conditioning give
\[
 \beta\le h(C)\le H(C_p\mid C_0)\le H_b(d_p).
\]
Thus \(d_p\ge H_b^{-1}(\beta)\), where the inverse takes values in
\([0,1/2]\). In particular \(e_+\ge1/2\) gives the uniform positive
quantity
\[
 \beta_0=\tfrac12-\log_2(7/5)=0.014573172829758\ldots
 \tag{19}
\]
for temporal entropy and the corresponding mismatch bound at every
lag. The mismatch assertion concerns an invariant law, not an
unproved density estimate for the singleton trace.

Let \(x^t=F^t\mathbf1_{\{0\}}\), and let \(\mu\) be a weak limit
of \(T^{-1}\sum_{t<T}\delta_{x^t}\). It is invariant. If the actual
center has any eventual period \(p\), every such limit is supported
on rows whose future center sequence has period \(p\). That center
process has at most \(2^p\) possible infinite traces and temporal
entropy zero; equivalently (17) forces \(e_-=0\). Consequently one
actual empirical limit with \(e_+>h\), in particular with
\(e_+\ge1/2\), contradicts every eventual period and every onset.

The entropy here conditions on the full infinite right tail after
taking an empirical weak limit. Finite empirical laws and finite-window
measurements do not prove (18) positive for such a limit. Establishing
that singleton-specific lower bound remains the identified missing
premise. The earlier maximal-right-entropy theorem, which forces
fairness at \(e_+=1\), remains stronger for that P2 application; (1)
does not replace it.

**Strictness available from the same certificate.** Set
\[
 \rho=\max_{m\in\{1,2\},s}
          \frac{(A_mv_m)_s}{(v_m)_s}<7/5,
 \qquad a=\max\{\rho,2^{1/3}\}<7/5.
\]
Repeat (11)–(14) with \(\rho\) instead of \(7/5\). This yields
the uniform refinement \(e_+-e_-\le\log_2a<h\). Therefore
\(e_+\ge h\) also suffices for P1. This strictness comes from the
finite certificate's positive slack, not a spectral approximation or
an unproved entropy nonattainment assertion. The simpler half-bit
criterion retains the explicit bound (19).

## 6. Verification and exact limits of the result

The [certificate generator](build_certificate.py) constructs the two
complete graphs and their integer vectors; [certificate.json](certificate.json)
stores every edge and every weight. Its SHA256 is
`bffceefe02ffa282104118d4fa7eb5da3fb4233ffba3d7526d3e707806457c75`.
Run the independent check from the repository root:

```sh
uv run python experiments/rule30/entropy-return-gap/verify_certificate.py
```

The [verifier](verify_certificate.py) reconstructs both graphs with
the numbered Rule 30 table, checks all 320 states and 490 edges, and
verifies every strict integer inequality and both vector constructions.
It independently constructs the inverse pair and triple graphs,
checks sixteen periodic instances of the second-return control, and
rejects a corrupted edge, unit weights, and the Rule 150 local table.
A Rule 90 inverse-rank control distinguishes the triple-fiber argument.
The [verification receipt](verification.json) records these checks and
the frozen source and artifact hashes.

The graph construction and inequalities are finite certificates;
Sections 2–5 provide the all-size, arbitrary-law reduction. The graph
bound is not inferred from the observed Perron roots or a finite
prefix-growth slope.

The retained entropy-\(1/3\)
[second-return control](../conditional-entropy-rigidity/RESULTS-ENTROPY-PROFILE.md#9-controls-and-scope)
lies below (13), and prevents interpreting the cap as zero entropy.
The Rule 90 mirror law has \(e_-=0,e_+=1\); for that rule the inverse
maps are permutations and its ambiguity-return languages have full
entropy, so (13) fails. Biased invariant Rule 30 laws with flat profiles
also satisfy (1). None of these controls asserts that the singleton
orbit realizes an invariant law with the right entropy required in
Section 5.

## 7. Full right-word growth does not supply the empirical entropy premise

The set of rows with any prescribed center trace has every finite right
word available. Even this maximal word count does not force positive
reverse entropy in an invariant law on that set. The constant-one trace
gives an exact Rule 30 control: its right-word language is full, but every
trajectory converges locally to one alternating row, which supports its
unique invariant law.

**Full-projection lemma.** For any prescribed binary sequence
\(C=(C_t)_{t\ge0}\), put
\[
 Y_C=\{x:(F^t x)_0=C_t\text{ for every }t\ge0\}.
 \tag{20}
\]
Projection from \(Y_C\) onto the strict right row \(x_{>0}\) is a
bijection onto \(\{0,1\}^{\mathbb N_{\ge1}}\), with continuous inverse.
In particular, every binary word of length \(n\) occurs at sites
\(1,\ldots,n\) in some row of \(Y_C\).

**Proof.** Fix an arbitrary, possibly infinite, right row \(P\), and
evolve it at positive sites with the prescribed wall \(C\). Write its
first-neighbor trace as \(R\), and set
\(Z_t=(1-C_t)R_t\). The retained
[mask coding and two-sided gluing theorem](../local-manifold-coordinates/RESULTS-MASK-FIBERS.md#1-a-triangular-bijection-between-masks-and-initial-left-rows)
constructs the negative columns recursively:
\[
 A_0(t)=C_t,\qquad
 A_1(t)=C_{t+1}\oplus C_t\oplus Z_t,
 \qquad
 A_{j+1}(t)=A_j(t+1)\oplus\bigl(A_j(t)\lor A_{j-1}(t)\bigr).
 \tag{21}
\]
Here \(A_j\) is the column at site \(-j\). The recursion is the
left-input inverse of Rule 30, so the negative-site updates hold.
The definition of \(A_1\) makes the center update hold, while the
positive-site updates hold by construction. The initial row consisting
of \(A_j(0)\), \(C_0\), and \(P\) therefore belongs to \(Y_C\), by
forward uniqueness. Conversely, the prescribed center trace and right
row determine the driven positive half and then every negative column
by (21), proving uniqueness. This is the
[gluing argument](../local-manifold-coordinates/RESULTS-MASK-FIBERS.md#2-finite-origin-masks-are-an-intersection-of-two-driven-images)
with arbitrary left rows permitted, rather than its additional
finite-origin restriction.

For each fixed \(j\), \(A_j(0)\) uses only the first \(j\) mask bits.
Radius-one causality makes those bits depend only on the first \(j\)
cells of \(P\), with \(C\) fixed. Thus the inverse projection is
continuous. The set \(Y_C\) is closed, since each defining trace
coordinate in (20) is continuous. If \(C\) has period \(p\), then
\(F^p(Y_C)\subseteq Y_C\); for a constant trace it is already
\(F\)-invariant. No finite-origin property is asserted by this
construction. \(\square\)

**Constant-one countercontrol.** Let \(C=1^\infty\), and let
\(a_i=1\) for even \(i\) and \(a_i=0\) for odd \(i\). Equation
(21) first forces \(A_1=0\), then \(A_2=1\), and thereafter forces
the same alternating constants. Hence
\[
 Y_{1^\infty}=\{x:x_i=a_i\text{ for all }i\le0\},
 \tag{22}
\]
with no restriction on the positive sites. The row \(a\) is fixed
by Rule 30. The retained
[uniform arbitrary-tail capture theorem, Section 2](../one-way-rise-wave/RESULTS-PERIODIC-DRIVE-INVASION.md#2-uniform-capture-by-a-constant-one-wall)
gives, for every \(x\in Y_{1^\infty}\), every \(k\ge0\), and every
\(t\ge9k\),
\[
 (F^t x)_{[1,2k]}=(01)^k=a_{[1,2k]}.
 \tag{23}
\]
The negative coordinates in (22) remain fixed. Therefore
\(F^t x\to a\) locally, uniformly over this entire fiber, and every
initial-prefix empirical law of a trajectory in the fiber converges
weakly to \(\delta_a\).

If an \(F\)-invariant law \(\mu\) gives this fiber full measure,
invariance and (23) imply
\(\mu(X_{[1,2k]}=(01)^k)=1\) for every \(k\). Equation (22) then
gives \(\mu=\delta_a\). Thus the fiber has exactly \(2^n\) allowed
right words of length \(n\), while its only invariant law has
\(e_i=e_+=0\) at every site.

**Single-orbit strengthening.** Let \(P\) concatenate, in lexicographic
order, all binary words of length one, then all of length two, and so
on, and let \(x\in Y_{1^\infty}\) be its unique glued row. Every
finite word \(v\) occurs arbitrarily far right in \(P\): for each
larger length, the corresponding list contains \(v\) followed by
zeros. For every fixed \(t\ge0\), the right half of the single row
\(F^t x\) still contains every finite binary word, arbitrarily far
right.

To prove this last claim, fix a target word \(w\) of length \(n\).
By induction, the radius-\(t\) local rule of \(F^t\) is permutive
in its leftmost input. Choose the rightmost \(2t\) symbols of a
preimage word arbitrarily, then solve for its remaining \(n\)
symbols from right to left. This gives a word \(v\) of length
\(n+2t\) whose central \(n\)-cell image under \(F^t\) is \(w\).
Occurrences of \(v\) arbitrarily far right in \(P\) realize
\(w\) at time \(t\), with their entire dependency cones inside
the positive initial half. Thus every row on this one exact Rule 30
orbit has all \(2^n\) right words of every length \(n\), yet
\(F^t x\to a\) and its empirical laws converge to \(\delta_a\),
with \(e_+=0\). The full language persists at positions escaping
every fixed window, so it does not conflict with local convergence.

This refutes an inference from mere right-word language growth, even
full growth at every time on a single prescribed periodic-center orbit,
to the entropy premise in Section 5. These are counts of available
words, not bounds on their probabilities under an actual empirical law.
Every row in (22) has an infinite alternating left tail, and the
single-orbit construction also has an infinite right row. This control
therefore does not refute a probability or recurrence argument retaining
the singleton's width-one origin. It supplies no new P1 exclusion.

This section is a written consequence of the cited reconstruction and
uniform capture proofs. The finite graph verifier in Section 6 does
not verify this separate argument; no additional computation is used.

## 8. Periodic drives cap empirical entropy without proving settling

**Claim card and comparison.** The domain is a right half-row driven by
a fixed periodic center word, with an arbitrary finite or infinite initial
right row. The question is whether nonsettling could instead be certified
by the high-entropy empirical alternative used in Section 5. The
full-projection lemma, the retained finite entropy interface, and the
strict gradient bound already decide this question: every ordinary-time
invariant driven law has right reverse entropy below that threshold.
This is a consequence of those theorems, rather than a new ambiguity
certificate. The constant-one capture control in Section 7 is consistent
with the conclusion but is not used to assume settling for other walls.

### 8.1 Invariant laws of the phase-extended driven map

Fix \(p\ge1\) and a word \(C=(C_q)_{q\in\mathbb Z/p\mathbb Z}\).
For a right row \(P=(P_i)_{i\ge1}\), define
\[
 (T_qP)_1=C_q\oplus(P_1\lor P_2),\qquad
 (T_qP)_i=P_{i-1}\oplus(P_i\lor P_{i+1})\quad(i\ge2),
 \qquad S(q,P)=(q+1,T_qP).
 \tag{24}
\]
The phase in \(S\) is read modulo \(p\). Let \(\eta\) be any
\(S\)-invariant probability law, and let \(\nu\) be its right-row
marginal, with the phase discarded. Put
\[
 e_i(\nu)=H_\nu(P_i\mid P_{>i}),\qquad
 b_N(\nu)=H_\nu(P_{[1,N]}\mid P_{>N})
         =\sum_{i=1}^N e_i(\nu).
 \tag{25}
\]
Use the exact positive vectors from Section 5 to set
\[
 h_{\rm cert}=\log_2\max\{\rho,2^{1/3}\}
 <h=\log_2(7/5)<\tfrac12.
 \tag{26}
\]

**Periodic-drive entropy corollary.** For every such invariant law,
the sequence \(e_i(\nu)\), \(i\ge1\), is nondecreasing, and
\[
 e_i(\nu)\le e_+(\nu):=\lim_{j\to\infty}e_j(\nu)
 \le h_{\rm cert},\qquad b_N(\nu)\le Nh_{\rm cert}
 \quad(i,N\ge1).
 \tag{27}
\]
No finite-origin, spatial-stationarity, ergodicity, conditional-kernel
continuity, or coordinatewise-settling assumption is required.

**Proof.** Apply the full-projection lemma in Section 7 separately to
each phase. It gives a continuous map \(\iota(q,P)\) to the unique
full row with strict right row \(P\) and future center
\((C_{q+t})_{t\ge0}\). Uniqueness and the driven update imply
\[
 F\iota(q,P)=\iota(S(q,P)).
 \tag{28}
\]
Therefore \(\mu=\iota_*\eta\) is \(F\)-invariant, has right-row
marginal \(\nu\), and has a \(p\)-periodic future center almost
surely. The retained
[finite-interface theorem](../no-reset-classification/RESULTS.md#7-periodic-centers-have-an-exact-finite-entropy-interface)
gives \(e_i(\mu)=0\) for \(i\le-p\), hence \(e_-(\mu)=0\).
The strict refinement in Section 5 now gives
\(e_+(\mu)\le h_{\rm cert}\). Invariant profile monotonicity and
\(e_i(\nu)=e_i(\mu)\) for \(i\ge1\) prove (27). \(\square\)

These are ordinary-time assertions with the finite clock averaged out.
Adding the clock to the conditioning in (25) can only decrease the
displayed entropies, so the upper bounds still hold. A law obtained by
sampling only one phase every \(p\) steps need not be \(S\)-invariant;
the sitewise monotonicity and bound in (27) are not asserted for that
different law merely from its \(p\)-step invariance.

### 8.2 Initial-prefix empirical limits and the settling alternative

**Empirical corollary.** For any deterministic right initial row and
any eventually periodic prescribed wall, every weak accumulation law
of the ordinary-time initial-prefix empirical measures of the right
orbit satisfies (27).

To prove this, discard the finite preperiod of the wall, which changes
empirical averages by a quantity tending to zero. Along a subsequence
giving a specified right-row limit, take a further convergent subsequence
of the joint phase-and-row empirical measures. The phase space is finite,
the row space is compact, and \(S\) is continuous. The telescoping
invariance identity for empirical averages makes the joint limit
\(S\)-invariant, with the specified right-row marginal. Apply (27).
The full-row lift can have an infinite left tail; no finite-left ancestry
is silently supplied by this construction.

In particular, a proposed dichotomy saying that a periodically driven
orbit either settles coordinatewise or has one such empirical limit
with \(e_+\ge h\) is equivalent to the settling assertion alone:
the entropy alternative is excluded for every initial right row by
(26)–(27). The same holds with the threshold \(1/2\). This corollary
does not prove settling, and supplies no time-uniform convergence rate.
It does not exclude an argument using the singleton's additional finite
left ancestry to force high entropy under a hypothetical periodic center;
that actual-orbit lower bound remains unproved. P1 and P2 remain open.

### 8.3 Finite-time reverse rates and the order of limits

There is no per-cycle reverse-entropy contraction hidden in (27).
For any right-row law \(\lambda\), any fixed phase \(q\), and every
\(N\ge1\), one has the finite-time identity and bounds
\[
 b_N((T_q)_*\lambda)-b_N(\lambda)
 =d_N-e_N(\lambda)\in[-1,2],\qquad 0\le d_N\le2.
 \tag{29}
\]

Indeed, write \(Y=T_qP\),
\(\mathcal A=\sigma(P_{\ge N})\), and
\(\mathcal B=\sigma(Y_{>N})\). The output tail is
\(Y_{>N}=G(P_{\ge N})\), so \(\mathcal B\subseteq\mathcal A\).
The arbitrary-tail finite-fiber bound in Section 2 is at most three,
and in particular at most four. Thus
\[
 d_N=H(Y_{[1,N]}\mid\mathcal B)
       -H(Y_{[1,N]}\mid\mathcal A)
     =I(Y_{[1,N]};\mathcal A\mid\mathcal B)\in[0,2].
\]
Given \(\mathcal A\), left permutivity bijects the preceding
input block \(X_{[0,N-1]}\) and the output block \(Y_{[1,N]}\),
where \(X_0=C_q\) is a known boundary bit and \(X_i=P_i\) for
\(i\ge1\). Restricting \(X_0\) to either of its prescribed values
retains a bijection onto the corresponding image. Consequently
\[
 H(Y_{[1,N]}\mid\mathcal A)
 =H(P_{[1,N-1]}\mid P_{\ge N})
 =b_N(\lambda)-e_N(\lambda),
\]
including \(N=1\), when the empty input block has entropy zero.
This proves (29). The full-tail conditional-information bound can
equivalently be obtained by increasing finite input-tail prefixes,
as in the proof of the one-bit flux lemma.

It follows that
\[
 r(\lambda):=\limsup_{N\to\infty}\frac{b_N(\lambda)}N
\]
is preserved by every fixed finite sequence of driven updates, even
without a periodic wall. For the fair product initial right law
\(\lambda_0\), \(r(\lambda_0)=1\), and each finite-time image
\(\lambda_t\) satisfies \(N-t\le b_N(\lambda_t)\le N\), so
its normalized block entropies converge to one. For every fixed \(T\),
so do those of
\(\overline\lambda_T=T^{-1}\sum_{t<T}\lambda_t\): the conditional
entropy of a finite mixture lies between the average conditional
entropy and that average plus \(\log_2T\).

For a periodic wall, the corresponding joint clock-and-row Cesàro
laws have invariant weak accumulation laws. Every right-row marginal
\(\nu\) of such a limit has \(r(\nu)=e_+(\nu)\le h_{\rm cert}\)
by (27), whereas \(r(\overline\lambda_T)=1\) for every finite \(T\).
Thus taking a weak limit and taking the reverse spatial entropy rate
cannot be interchanged here. The statement concerns Cesàro limits;
arbitrary weak limits of the individual \(\lambda_t\) are not
asserted invariant. The fair initial law is a random infinite right
row, not a deterministic finite seed. Finite atomic laws have
\(b_N\le H(\text{atom label})\) and rate zero, so the contrast does
not assign positive finite-time rate to singleton empirical laws.

Section 8 is a written deduction from the retained gluing, finite-fiber,
finite-interface, and entropy-gradient proofs. The graph verifier in
Section 6 checks the certificate used in (26), not this separate
measure-theoretic deduction; no new finite graph computation is needed.

## 9. Three equally spaced ambiguity visits retain positive entropy

### 9.1 Claim card and exact counterexample

The [retained two-visit control](../conditional-entropy-rigidity/RESULTS-ENTROPY-PROFILE.md#9-controls-and-scope)
places a free block language in \(E\cap F^{-2}E\). A proposed stronger
multiple-recurrence argument would require zero ordinary spatial language
entropy for every three-visit intersection
\(E\cap F^{-d}E\cap F^{-2d}E\), \(d\ge1\). The following
counterexample retains the exact inverse-pair core from Section 2,
all three time layers, and arbitrary spatial concatenations. It does
not replace core membership by avoidance of \(010\). Two return loops
with different equal-length concatenations are a complete finite
certificate for the required all-length lower bound; no increasing
time-horizon census is needed.

**Triple-return counterexample.** Every bi-infinite concatenation of
the two words
\[
 w_0=101110110111011,\qquad
 w_1=101101110111011
 \tag{30}
\]
belongs to \(E\cap F^{-2}E\cap F^{-4}E\). Consequently this
intersection contains a spatially stationary law of ordinary spatial
entropy \(1/15\) bits per site. That law is not \(F^2\)-invariant,
and therefore is not \(F\)-invariant.

### 9.2 A finite return certificate covering every concatenation

Use the four core states
\(A=(0,1),B=(0,2),C=(0,3),D=(1,2)\) and the edge table in
Section 2. A certificate state consists of three core states and an
eight-bit input buffer. At input coordinate \(k\), append bit \(a\)
to that buffer. Let \(b\) be the twice-iterated Rule 30 output of
the final five bits, and \(c\) the four-times-iterated output of all
nine bits. Thus the three labels are
\[
 a=x_k,\qquad b=(F^2x)_{k-2},\qquad c=(F^4x)_{k-4}.
 \tag{31}
\]
Each core state advances on its corresponding label, and the buffer
drops its first bit and appends \(a\).

The following two paths return to the same state
\((D,A,B;10111011)\). Each table row gives the state before its
edge. Its successor is the next row of that path, or the common base
after its last row. The three-bit label column is \(abc\).

| Path | Core states | Input buffer | Labels |
|---|---|---|---|
| \(u\) | DAB | 10111011 | 111 |
| | CDA | 01110111 | 011 |
| | BCD | 11101110 | 101 |
| | ABC | 11011101 | 110 |
| \(v\) | DAB | 10111011 | 111 |
| | BDA | 01110111 | 011 |
| | ACD | 11101110 | 101 |
| | DBC | 11011101 | 110 |
| | CAB | 10111011 | 011 |
| | BDA | 01110110 | 111 |
| | ABD | 11101101 | 111 |
| | DAC | 11011011 | 110 |
| | CDC | 10110111 | 010 |
| | BCC | 01101110 | 100 |
| | ABC | 11011101 | 110 |

The input label words are \(u=1011\) and \(v=10110111011\).
Their time-two and time-four label words are respectively
\[
 \begin{array}{c|cc}
 &u&v\\ \hline
 F^2\text{ labels}&1101&11011111101\\
 F^4\text{ labels}&1110&11101110000.
 \end{array}
 \tag{32}
\]
Every core transition in the table follows from the inverse maps (3),
and every temporal label from the numbered Rule 30 local table.
The [independent checker](verify_triple_return.py) verifies these
finite identities without importing the return-graph generator.

Both \(uv\) and \(vu\) return all three core states and the entire
buffer. They are the distinct length-15 words (30). Concatenating
their certificate paths in either direction therefore preserves all
local cones, including every seam. Equation (31) identifies the
three resulting bi-infinite core label paths with spatial translates
of \(x,F^2x,F^4x\). Membership in \(E\) is invariant under finite
spatial shifts, so all three rows belong to \(E\). This proves the
assertion for arbitrary bi-infinite code sequences.

There are exactly \(2^n\) distinct aligned concatenations of \(n\)
codewords. More explicitly, choose the code bits independently and
fairly on \(\mathbb Z\), then choose a uniform spatial phase among
the fifteen possible alignments. This defines a spatially stationary
law supported on the triple intersection. Conditional on its phase,
an interval of length \(N\) determines all of its complete code
blocks and depends on at most two additional blocks. Its entropy is
therefore \(N/15+O(1)\). Removing the phase conditioning changes
entropy by at most \(\log_2 15\), proving rate \(1/15\).

### 9.3 Noninvariance, scope, and verification

**The coded law is not time invariant.** Each codeword has eleven
ones, while each aligned time-two codeword output, obtained by
concatenating the entries in (32), has twelve ones.
The spatially stationary law just constructed has one-site marginal
\(11/15\), whereas its \(F^2\)-image has marginal \(12/15\).
Spatial phase averaging therefore does not repair temporal invariance.

**Every coded row fails the fourth equally spaced visit.** The
time-four label words in (32) are \(a=1110\) and
\(b=11101110000\). After each \(b\), the next five symbols are
\(11101\): if the next token is \(a\), its four symbols are
followed by the initial \(1\) of the following token; if it is
\(b\), these are its first five symbols. The last two zeros of
\(b\) therefore give the seven-bit word \(0011101\) across
that seam. Its exact two-step Rule 30 cone is
\[
 0011101\longmapsto11000\longmapsto010.
 \tag{33}
\]
Every codeword contains a \(v\) token, so these cones occur
arbitrarily far right. Spatial offsets in (31) commute with Rule 30.
Consequently \(F^6x\) contains infinitely many \(010\)'s and
does not belong to \(E\), for every coded row \(x\).

This refutes the proposed zero-language-entropy premise with a fixed
three visits and every spacing: spacing two already fails. It does
not refute a corresponding premise with some larger fixed number of
visits, classify infinite return schedules, construct an invariant
law with positive folding entropy, or settle any prize problem.
The entropy-gradient theorem in Sections 1–5 remains unchanged.

Run the checker read-only with

```sh
uv run --no-project python experiments/rule30/entropy-return-gap/verify_triple_return.py
```

The [receipt](triple_return_verification.json) records all thirty
edges of the two code returns, all four ordered seams, 360 numbered-rule
output comparisons at times zero, two, and four, all four following-token
seams for (33), eight time-six reset cones, and rejection of
corrupted temporal labels, seam buffers, and input labels. The all-length
conclusion follows from the written return-path concatenation argument;
no spectral estimate or larger graph classification is claimed.
Receipt writing additionally requires `--write --report-sha HASH`.
