# One-site nonnullness and a sharp continuous-kernel corridor for Rule 30

## 1. Claim card and scope

Let \(F\) be Rule 30 on \(\{0,1\}^{\mathbb Z}\):
\[
(Fx)_i=x_{i-1}\mathbin{\mathrm{XOR}}(x_i\lor x_{i+1}).
\]
This report concerns invariant probability laws, without spatial stationarity.
One uniformly nonnull reverse conditional kernel forces the same bound at
every site. One finite-memory kernel, together with only
\(\lfloor M/2\rfloor+1\) continuous neighboring kernels, then forces fair
Bernoulli. The corridor length is sharp by a retained invariant counterlaw.

**Mechanism.** Rightward conditional averaging preserves a nonnullness
bound. Far-right inverse resets turn this into exact kernel transport.
The signed Rule 30 transfer increases every nonzero finite prefix memory
by exactly two. An indefinitely extendible finite-memory corridor is
therefore impossible. No common memory bound or continuity rate is used.

**Closest retained results.** The inverse-reset transport and biased
boundary construction are in experiments/rule30/conditional-entropy-rigidity/RESULTS.md.
Earlier common-modulus rigidity is in
experiments/rule30/nonstationary-entropy-rigidity/RESULTS.md; the finite-origin
bridge is in experiments/rule30/finite-origin-kernel-rigidity/RESULTS.md.
The proofs below are self-contained except for existence of the retained
measure used to demonstrate sharpness.

**Comparison with retained results.** The whole-catalog comparison includes
the all-order spatially stationary Markov/Gibbs theorem, the nonstationary
common-variation theorem, and finite-origin zero-tail rigidity. The present
theorem requires neither spatial stationarity nor a common variation rate:
it uses only one finite-memory kernel and a sharp finite continuous corridor.
Section 8 of the retained conditional-entropy report supplies exactly the
full-support biased law used below, including its constant kernel at site
-1 and discontinuity at site 0. The reset-and-innovation criterion in
section 6 drops full support and uniform nonnullness for its P1 implication.

**Scope.** No required kernel property has been established for the
singleton empirical limits. The theorems do not prove its P1 or P2.
The finite checks concern local identities and indices, not existence
or asymptotic properties of invariant measures.

## 2. One nonnull site controls every site

Let \(X\) have an \(F\)-invariant law \(\mu\), and write
\[
g_i(z)=\Pr_\mu(X_i=1\mid X_{i+1},X_{i+2},\ldots=z).
\]
Conditional statements initially hold almost surely.

**One-site propagation theorem.** If, for one \(j\) and
\(0<\epsilon\le1/2\),
\[
\epsilon\le g_j\le1-\epsilon\quad\text{almost surely},
\tag{1}
\]
then the same bound holds for every \(g_i\), with the same \(\epsilon\).
Every spatial word of length \(n\), at any location, has probability
at least \(\epsilon^n\). In particular \(\mu\) has full support.

### 2.1 Rightward averaging

Set \(Y=FX\), which also has law \(\mu\). Given \(X_{>i}\), the
probability of \(Y_{i+1}=1\) is either \(g_i(X_{>i})\) or its complement,
according as \(X_{i+1}\lor X_{i+2}\) is zero or one. The output tail
\(Y_{>i+1}\) is a function of \(X_{>i}\). Conditioning again on this
smaller sigma-field averages numbers in \([\epsilon,1-\epsilon]\).
Invariance therefore propagates the bound to \(g_{i+1}\).
Thus it first holds uniformly for all \(i\ge j\).
No exact cocycle is assumed in this argument.

### 2.2 Distant resets recover all input tails

Define
\[
(Gz)_r=z_r\mathbin{\mathrm{XOR}}(z_{r+1}\lor z_{r+2}),\quad r\ge0.
\]
Given an output bit \(y\) and right input pair \((b,c)\), inversion gives
\[
T_y(b,c)=(y\mathbin{\mathrm{XOR}}(b\lor c),b).
\]
With pair number \(2b+c\),
\[
T_0=(0,2,3,3),\qquad T_1=(2,0,1,1).
\]
The output word \(0010\), in spatial order, has backward composition
\(T_0\circ T_0\circ T_1\circ T_0\), constant at pair \(11\).

For any four-bit block entirely in the bounded half-line, its conditional
probability of being \(0010\), given the entire tail beyond it, is at
least \(\epsilon^4\). For \(n\) disjoint such blocks, condition
successively beyond the leftmost remaining block. The probability of
no reset is at most \((1-\epsilon^4)^n\).
Hence \(Y\) has resets arbitrarily far right almost surely.

A sufficiently distant reset determines an input pair; the intervening
output bits reconstruct backwards to any specified coordinate. Applying
this to countably many coordinates gives
\[
\sigma(X_{\ge i})=\sigma(Y_{\ge i+1})
\quad\text{modulo null sets, for every }i\in\mathbb Z.
\tag{2}
\]
The reverse inclusion is locality. Resets need only be far to the
right of the bounded half-line's endpoint, not near site \(i\).

### 2.3 Backward propagation and flat conditional entropy

From (2) and the Rule 30 update,
\[
g_i(Gz)=
\begin{cases}
g_{i-1}(z),&z_0\lor z_1=0,\\
1-g_{i-1}(z),&z_0\lor z_1=1,
\end{cases}
\tag{3}
\]
almost surely in the input tail. A bound on \(g_i\) now propagates to
\(g_{i-1}\), completing (1) at every site. Successive reverse conditioning
gives the cylinder lower bound \(\epsilon^n\).
Also, with base-two entropy,
\[
e_i=H_\mu(X_i\mid X_{>i})=e_{i-1}\quad\text{for every }i.
\tag{4}
\]
For invariant laws, a one-site uniform bound and a common all-site
uniform bound are therefore equivalent. The theorem localizes the test;
it does not claim a larger class after invariance has been used.

### 2.4 Exact finite-cylinder formulation

For fixed \(j\), condition (1) is equivalent to requiring, for every
finite right word \(w\) with positive probability,
\[
\epsilon\le
\frac{\mu[X_j=1,\ X_{j+1}\cdots X_{j+|w|}=w]}
     {\mu[X_{j+1}\cdots X_{j+|w|}=w]}
\le1-\epsilon.
\tag{5}
\]
Include the empty word. One direction is conditional averaging; the
other is bounded martingale convergence as the conditioning window
increases. Full support is not assumed for this equivalence.
Along a weak empirical limit, each fixed positive-denominator ratio
passes to the limit. That limit must precede the requirement over
all word lengths; deterministic full-future finite-empirical kernels
do not certify or refute (5) in a weak limit.

## 3. Exact prefix-memory growth

The prefix memory of \(h\) is the least \(M\ge0\) such that \(h(z)\)
depends only on \(z_0,\ldots,z_{M-1}\), if such \(M\) exists.
Constants have memory zero. Put
\[
\chi(z)=(-1)^{z_0\lor z_1},\qquad \mathcal Lh(z)=\chi(z)h(Gz).
\]

**Exact memory lemma.** Every nonzero finite-memory function satisfies
\[
\operatorname{mem}(\mathcal Lh)=\operatorname{mem}(h)+2.
\tag{6}
\]
The upper bound follows from the formula. For minimal \(M\ge1\), choose
two output \(M\)-prefixes agreeing except in their last bit, with
different \(h\)-values. Set \(z_M=z_{M+1}=0\), and solve backwards for
\(z_{M-1},\ldots,z_0\) to realize the first prefix. Toggling only
\(z_{M+1}\) changes exactly its last output bit, because \(z_M=0\).
Earlier outputs and \(\chi\) are unchanged, including at \(M=1\),
where the toggled index is two. Thus input coordinate \(M+1\) is
essential. A nonzero constant \(c\) gives \(c\chi\), of exact memory
two, proving the remaining case.

The map \(G\) is surjective. Choose two right boundary bits and backsolve
to realize each finite output prefix; compactness supplies an infinite
preimage of every output.

**Finite-corridor lemma.** Suppose, pointwise,
\[
h_i(Gz)=\chi(z)h_{i-1}(z),\qquad 1\le i\le q,
\tag{7}
\]
where \(h_0\) has memory at most \(M\), all successors are continuous,
and \(q=\lfloor M/2\rfloor+1\). Then every \(h_i\) is zero.

Surjectivity implies
\(\operatorname{range}(h_i)\subseteq
\operatorname{range}(h_{i-1})\cup-\operatorname{range}(h_{i-1})\).
Thus all images are finite. Continuous finite-image functions on
the compact one-sided shift have finite memory: their clopen level
sets admit a common finite cylinder refinement.

If \(h_0\ne0\), none of its successors is zero. Since (7) is equivalent
to \(h_{i-1}=\mathcal Lh_i\), equation (6) gives
\[
\operatorname{mem}(h_0)=\operatorname{mem}(h_q)+2q\ge2q>M,
\]
a contradiction. Zero propagates throughout the corridor by (7)
and surjectivity.

## 4. A sharp finite continuous-kernel corridor

**Corridor theorem.** Let \(\mu\) be a full-support \(F\)-invariant
law. Suppose \(g_j\) has prefix memory at most \(M\), and
\(g_{j+1},\ldots,g_{j+q}\) have continuous versions, where
\[
q=\lfloor M/2\rfloor+1.
\]
Then \(\mu\) is fair Bernoulli.

Each of the finitely many contexts of \(g_j\) has positive probability,
as do its extensions with \(X_j=0\) and \(X_j=1\). Their conditional
probabilities therefore have a common bound (1). Section 2 supplies
(3) and (4). No continuity outside the corridor is used.

Put \(h_i=1-2g_i\). In each required corridor step, both sides of (3)
are continuous. The input-tail marginal has full support, so the
almost-sure identity extends to every one-sided input. The finite-
corridor lemma gives \(g_j=1/2\). Thus \(e_j=1\); equation (4) implies
every \(e_i=1\), hence every \(g_i=1/2\) almost surely.
Reverse conditioning gives probability \(2^{-|w|}\) to every finite
spatial word, precisely the fair Bernoulli law.

Full support can equivalently be replaced by the assumption that the
finite-memory kernel at \(j\) is uniformly nonnull: section 2 proves
full support. There is no spatial-stationarity, common-memory or
continuity-rate assumption.

### 4.1 Measure-level sharpness

The retained biased iid-boundary construction supplies, for
\(p\in(0,1)\setminus\{1/2\}\), a full-support uniformly nonnull
nonfair invariant law with \(g_{-1}=p\) and no continuous version
of \(g_0\). Its transport gives continuous versions
\[
h_{-1-r}=\mathcal L^r(1-2p),\qquad r\ge0.
\tag{8}
\]
Their exact memories are \(2r\) by (6). At \(j=-1-r\), the next
\(r\) kernels are continuous, ending at site \(-1\); the following
kernel is discontinuous. Thus \(r\) neighbors do not suffice when
\(M=2r\), or when the stated upper bound is \(M=2r+1\).
The theorem's \(r+1\) requirement is sharp for genuine invariant laws.

The endpoint discontinuity has a direct control:
\[
G((001)^\infty)=G((010)^\infty)=1^\infty,
\]
but their \(\chi\) signs are opposite. A continuous successor of
the nonzero constant \(1-2p\) would have to take both opposite values
at the same output, after full support extends the transport identity.

Existence of this measure is the retained theorem in
[conditional-entropy rigidity, section 8](../conditional-entropy-rigidity/RESULTS.md#8-uniform-nonnullness-alone-does-not-classify-nonstationary-invariant-laws),
whose full-line construction and kernel properties supply the hypotheses
used here. The present finite checker does not establish measure existence.

## 5. Absolute-range gaps and countable images

Suppose continuous \(h_i\), \(i\ge0\), satisfy (7) for every \(i\ge1\).
Surjectivity makes their compact absolute-value ranges identical:
\[
K=\{|h_i(z)|:z\in\{0,1\}^{\mathbb N}\},\qquad A=\max K.
\]

**Range-gap corollary.** Either all functions vanish, or
\[
K=[0,A],\qquad A>0.
\tag{9}
\]
In particular a countable image at one site forces every function
to vanish.

If \(A>0\) and \(r\in[0,A)\setminus K\), take the odd threshold
\(\psi_r(t)=0\) for \(|t|<r\) and
\(\psi_r(t)=\operatorname{sign}(t)\) for \(|t|>r\).
At \(r=0\) the zero branch is unused. Compactness separates the
attained magnitudes from \(r\), so \(\psi_r\circ h_i\) is continuous.
This asserts continuity only on the attained ranges, not a globally
continuous finite-valued threshold on the real line.

Oddness preserves (7). The resulting nonzero functions have finite
images in \(\{-1,0,1\}\), so the first has finite prefix memory.
A sufficiently long finite corridor contradicts section 3.
No missing \(r\) is possible, proving (9). A nondegenerate interval
is uncountable, proving the countable-image assertion.

For a spatially stationary full-support invariant law, equal spatial
conditional entropies give the usual signed cocycle for its common
continuous reverse kernel. A countable image of that kernel therefore
forces fair Bernoulli. Nonzero continuous solutions with a full
interval of absolute bias values remain unresolved; no arbitrary
continuous-kernel rigidity is claimed.

## 6. Marginal consequences and the actual-orbit gap

For any invariant law, conditional entropy gives \(e_i\ge e_{i-1}\):
condition \(Y_i\) first on \(X_{\ge i}\), then on its smaller output-
tail sigma-field. Equality is the zero conditional-Jensen defect
that gives (3) almost surely. For a full-support invariant law, an
abstract center-only interface uses just the finite plateau \(e_q=e_0\), finite memory at zero and
the next \(q\) continuous kernels. It forces \(g_0=1/2\).
The main theorem is stronger in this setting, since it derives the
plateau instead of assuming it.

For a finite-origin temporal empirical limit, one-site nonnullness
alone gives a quantitative P1 consequence. Left permutivity implies,
for every \(p\ge1\),
\[
(F^p x)_0=x_{-p}\mathbin{\mathrm{XOR}}
 \Phi_p(x_{-p+1},\ldots,x_p).
\]
Given \(X_{>-p}\), the mismatch with \(X_0\) is \(X_{-p}\) XOR a
known bit. The propagated kernel bound therefore gives
\[
\epsilon\le\mu((F^pX)_0\ne X_0)\le1-\epsilon
\quad\text{for every }p\ge1.
\tag{10}
\]
The mismatch indicator is a finite cylinder function. Along any
empirical subsequence converging to this law, its temporal average
converges to the quantity in (10), for each fixed \(p\). An eventual
period would instead give zero after a finite onset. Thus one such
empirical limit suffices for P1, with all periods and onsets retained.
If every accumulation law has a one-site bound with the same
\(\epsilon\), each fixed-lag mismatch frequency has limit inferior
at least \(\epsilon\).

**Weaker reset-and-innovation corollary.** Suppose only that an invariant
law almost surely has arbitrarily distant right occurrences of the
reset words \(0010\) or \(1010\). The latter also synchronizes, with
composition \(T_1\circ T_0\circ T_1\circ T_0\) constant at pair \(01\).
Then (2) and (3) still hold, without any nonnullness or support assumption.
Consequently
\[
a_i=\mathbb E_\mu\min(g_i,1-g_i)=a_0
\quad\text{for every }i.
\tag{11}
\]
The same conditional mismatch argument gives
\(\mu((F^pX)_0\ne X_0)\ge a_0\) for every \(p\ge1\).
Moreover \(a_0>0\) is equivalent to \(e_0>0\): both nonnegative
integrands vanish exactly when the kernel is in \(\{0,1\}\).
Thus a single actual empirical limit with distant-reset recurrence
and positive reverse conditional entropy would suffice for P1.
Neither premise is established here for such a limit. No full-support,
continuity or uniform pointwise kernel bound is used in this corollary.

For P2, every empirical accumulation law must have origin marginal
one-half. If every such law satisfies the corridor theorem, with
parameters allowed to depend on the law, all are fair and P2 follows.
A single qualifying limit only gives a balanced subsequence, not P2.

Nonnullness alone does not force a fair center among invariant laws:
translate the retained biased boundary law so its site \(-1\), whose
marginal is \(p\ne1/2\), becomes the observation origin. Spatial shifts
commute with \(F\) and preserve nonnullness. This is an invariant-law
control, not a finite-origin singleton counterexample.
No singleton limit is known here to possess a one-site uniform bound,
a finite-memory reverse kernel, or the required continuous corridor.
At finite empirical time, full right tails identify sampled times,
so the conditional kernels are deterministic on their atoms.
The limit in empirical time must come before unbounded refinement
of the conditioning window. Growing finite windows cannot replace
a fixed finite-memory assertion about a weak limit.

## 7. Rule 90 separates nonnullness propagation from left permutivity

The distant-reset step cannot be replaced by left permutivity alone.
Let \(B,R_1,R_2,\ldots\) be independent fair bits, and define
\[
X_0=B,\quad X_i=R_i\ (i\ge1),\quad
X_{-i}=R_i\mathbin{\mathrm{XOR}}d_iB,\qquad
d_i=\begin{cases}0,&3\mid i,\\1,&3\nmid i.\end{cases}
\tag{12}
\]
Under Rule 90, \(Y_i=X_{i-1}\mathbin{\mathrm{XOR}}X_{i+1}\).
Then \(Y_0=B\),
\[
Y_1=B\mathbin{\mathrm{XOR}}R_2,\qquad
Y_i=R_{i-1}\mathbin{\mathrm{XOR}}R_{i+1}\quad(i\ge2).
\]
Every finite right-output block is uniform independently of \(B\):
its rightmost input variables \(R_2,R_3,\ldots\) give a triangular
full-rank map, conditional on the remaining input. Also
\(d_{i-1}\mathbin{\mathrm{XOR}}d_{i+1}=d_i\), with \(d_0=0\),
so \(Y_{-i}=Y_i\mathbin{\mathrm{XOR}}d_iB\), including \(i=1\).
The law in (12) is therefore invariant.

Here \(g_0=1/2\), but each left-site conditional bit is determined
by its strict future through the mirror relation. The center trace
is the constant \(B\). Thus one-site nonnullness does not propagate
globally under Rule 90, and this law does not have full support.
Its inverse-pair maps are permutations, so the Rule 30 reset argument
correctly does not apply. This is an invariant-law control, not a
claim about a finite-origin realization.

## 8. Verification

The proof is written mathematics, not Lean. The [checker](verify.py)
uses the numbered Rule 30 truth table independently to check the
conditional probabilities and opposite-sign periodic collision.
It checks inverse resets, every sign-valued input table through
three bits, additional tables containing zero, and short sharp
finite corridors. These verify indices and finite controls only.

    uv run --no-project python verify.py

The default is read-only. After source review, --write-receipt saves
[verification.json](verification.json), fingerprinting this report
and checker only.
