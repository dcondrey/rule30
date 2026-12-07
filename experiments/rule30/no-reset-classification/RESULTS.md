# Five-row avoidance of 010 and invariant laws on eventually avoiding tails

This is a complete finite certificate with an all-length reduction. The
retained [inverse-ambiguity automaton](../../../docs/rule30/RESULTS-r1/RESULTS-r1-inverse-ambiguity.md)
already classifies ambiguous driven preimages and gives nonperiodic examples.
The present result instead constrains five consecutive autonomous forward
rows and classifies invariant laws supported on eventually avoiding tails.
The period-five invariant law itself is a retained control in
[defect-frequency bounds](../../../docs/rule30/RESULTS-other/RESULTS-defect-frequency-polytope.md).

## 1. Claim and purpose

Let F be Rule 30, and let E consist of rows with only finitely many occurrences
of 010 to the right. The question is whether lack of distant inverse resets
can support spatial conditional entropy. The following theorem closes the case
where an invariant law gives E full measure. It does not handle positive but
nonunit mass on E. E itself is not invariant, as the [exact eight-cycle
control](../no-reset-survivors/PAIR-AMBIGUITY-CONTROL.md#1-the-attempted-bridge-and-its-exact-gap) shows.

**Five-row theorem.** If x,Fx,F^2x,F^3x,F^4x each belong to E, then x is
eventually periodic to the right, with tail equal to a constant or a phase of
the period-five word 00111.

**Invariant-law corollary.** Every F-invariant probability law with mu(E)=1 is
a convex combination of the point mass at the all-zero row and the uniform
law on the five spatial phases of (00111)^Z. All its reverse spatial
conditional entropies are zero.

The smallest decisive calculation enumerates the 2^11 possible input windows,
then deletes edges with no possible predecessor or successor. Scaling beyond
this certificate is unnecessary. The period-five phases and both constant rows
are positive controls; the temporal eight-cycle in the accompanying ambiguity
report is the negative control against assuming E invariant.

## 2. Local certificate

For an eleven-bit word, repeatedly apply the numbered Rule 30 table, deleting
one boundary bit at each end per step. Admit the word exactly when none of its
five rows, at times zero through four, contains 010. There are 48 admitted
words. They form a directed de Bruijn graph: an edge is an admitted word,
with its ten-bit prefix and suffix as source and target.

Repeatedly remove any edge whose source has no incoming edge or whose target
has no outgoing edge. The final graph consists of exactly these seven edges:

```
00000000000
00111001110
01110011100
10011100111
11001110011
11100111001
11111111111
```

They form three disjoint directed cycles: two constant loops and the five
phases of 00111. The checker enumerates every input word, performs the stated
deletions, and compares the entire final edge set with this explicit list.
It independently checks the cycle structure.

## 3. Reduction covering all right tails

Choose a spatial cutoff beyond every occurrence of 010 in each of the five
specified rows. Every eleven-bit initial window sufficiently far to the right
is admitted: its successive interior rows agree with the corresponding
interiors of the actual forward rows. The initial right tail therefore gives
an infinite directed path in the admitted graph.

After r pruning rounds, all edges of this path after its first r edges remain.
This follows inductively: each such edge has its previous and next path edges
still present in the preceding round. In particular an infinite path cannot
remain on the edges deleted by the finite pruning process. Its tail lies in
the final graph and hence follows one of the three disjoint cycles forever.
This proves the five-row theorem, independently of the original tail length
or its cutoff.

## 4. Proof of the invariant-law corollary

Invariance and mu(E)=1 imply that all five specified rows belong to E almost
surely. The theorem gives a unique periodic background b(x) agreeing with x
sufficiently far right. Its possible values are the two constants and the
five period-five phases. Locality gives b(Fx)=F b(x).

The background dynamics sends the all-one row to the all-zero row, fixes zero,
and rotates the five period-five phases by two positions. Thus an invariant
distribution on backgrounds gives the all-one background probability zero.

Let D(x) be the rightmost coordinate where x differs from b(x), or minus
infinity if there is no difference. On the finite-valued event, left
permutivity gives D(Fx)=D(x)+1: all output sites beyond D+1 agree with the
background, and the site D+1 must disagree. This remains valid at arbitrary
negative D. An invariant probability distribution cannot give positive mass
to finite integers translated by one, since all their masses would be equal.
Hence D=-infinity almost surely and x=b(x).

The five backgrounds are one temporal cycle, so their invariant weights are
equal. This proves the claimed convex combination. In either component, the
strict right tail identifies the entire row, so each reverse conditional bit
is deterministic and every reverse conditional entropy is zero.

## 5. Exact remaining gap

Positive reverse conditional entropy in an invariant law implies mu(E)<1.
This does not imply mu(E)=0, which is the almost-sure recurrence premise used
by the reset-and-positive-entropy P1 criterion. The uniform eight-cycle law
has mu(E)=1/2 while E alternates in time. The two-loop ambiguity construction
also shows that nonperiodic 010-free outputs can have two recurrent-reset
preimages. No invariant positive-entropy counterexample or universal
zero-defect theorem is established here.

Sections 6 and 7 sharpen this gap: every invariant law decomposes into the
classified part and a part with reset-bearing times at gaps at most five.
A periodic center confines reverse conditional entropy to a finite spatial
interface. Excluding such an interface under the bounded temporal reset gaps
remains open. No empirical singleton limit has been proved to satisfy the
positive-entropy premise, and no P1 or P2 conclusion follows here.

## 6. Invariant decomposition and bounded temporal reset gaps

Put
\[
A=\bigcap_{k=0}^{4}F^{-k}E.
\]
These are measurable events: eventual right-tail avoidance is a countable
union of countable intersections of cylinder conditions.

**Bounded-gap decomposition theorem.** For every F-invariant probability
law, A is invariant modulo null sets. Its normalized restriction, when
nonzero, is a convex combination of the zero and five-phase laws from
section 4. On its complement, every five consecutive forward times contain
a row with arbitrarily distant right occurrences of 010, almost surely.
The normalized complementary restriction is also F-invariant.

For x in A, the five-row theorem gives an eventual constant or period-five
right background. Locality preserves eventual agreement with that
background, and every forward background avoids 010. Consequently every
forward iterate of x belongs to E, proving F(A) is contained in A, or
equivalently A is contained in F^{-1}A. Invariance gives both events the
same measure, so they differ by a null set. Restrictions to A and its
complement are therefore invariant. The restriction to A gives E full
measure and is classified by section 4.

After discarding the countable union of all forward preimages of the null
difference, a row in the complementary component never enters A. Thus no
five consecutive forward rows belong to E. Equivalently each time interval
of five rows contains a row in E's complement. Every such row has infinitely
many 010's arbitrarily far right; their preceding bits complete one of the
two inverse-reset words 0010 or 1010. Consecutive reset-bearing times have
separation at most five, and the initial waiting time is at most four.

This decomposition uses A, not E: E need not be invariant, and its
probability on the complementary component need not be zero. The exact
eight-cycle in the accompanying control lies entirely outside A while
alternating E and its complement. Its reverse conditional entropy is zero.
No independence of reset times, spatial rate of reset occurrences, or
nonnullness of reverse kernels is asserted.

The component label A is measurable from the strict spatial right tail at
every site. Each F^{-k}E depends only on the eventual right tail of the
input, by finite propagation; deleting any finite initial portion of a
right half-row does not affect it. Consequently conditional entropy splits
across this decomposition:
\[
e_i(\mu)=\mu(A)e_i(\mu\mid A)
          +\mu(A^c)e_i(\mu\mid A^c),
\]
omitting terms of zero mass. The first term is zero by section 4. In
particular positive e_0 must persist in the complementary restricted law,
rather than arise solely from uncertainty about which component was chosen.

**Quantitative consequence.** At every spatial site,
\[
e_i(\mu)\le1-\mu(A)\le5\mu(E^c).                 \tag{3}
\]
The first inequality uses the zero entropy on A and the one-bit upper bound
on its complement. On the complementary component,
\(\sum_{k=0}^4 1_{E^c}(F^k x)\ge1\) almost surely.
Taking expectations and using invariance gives
\(5\mu(E^c)\ge1-\mu(A)\), proving (3), including the zero-mass
case. Positive reverse entropy therefore forces positive probability of
reset-bearing times. Under the invariant law, the bounded-gap statement is
stronger than an average-frequency assertion on the complementary component.
This does not show that positive conditional innovation occurs on the same
event as a reset-bearing output, or that mu(E^c)=1.

## 7. Periodic centers have an exact finite entropy interface

For a row law mu, let
\[
e_i=H_\mu(X_i\mid X_{>i}),\qquad
W=((F^tX)_0)_{0\le t<p}.
\]
Entropy is in bits. Here p is any positive integer; it need not be the
least period. Assume the center trace is p-periodic for all nonnegative
times, mu-almost surely. Invariance is not needed for the next theorem.

**Finite-interface theorem.** Under this assumption,
\[
e_i=0\quad(i\le-p),\qquad
H_\mu(X_{\le0}\mid X_{>0})
=H_\mu(W\mid X_{>0})
=\sum_{i=-p+1}^{0}e_i\le p.                 \tag{1}
\]
The entropy of the infinite left row means the increasing limit of
finite-block conditional entropies. If W ranges over the phases of one
fixed word of least period q dividing p, the last upper bound improves
to log_2(q).

Write R=X_{>0}. Given R and W, extend W periodically to prescribe the
whole future center column. Rule 30 then computes every positive-site
future value from its actual finite right cone and this boundary column.
The left-input identity
\[
X_{j-1}(t)=X_j(t+1)\mathbin{\mathrm{XOR}}
                (X_j(t)\lor X_{j+1}(t))       \tag{2}
\]
successively reconstructs every negative column, starting with j=0.
Each reconstructed coordinate uses finitely many entries of R and W.
Thus (R,W) determines the entire row; conversely the row determines W.
Their conditional information given R is identical.

For each t<p, the original center cone lies in [-t,t]. Therefore W is
already measurable from X_[-p+1,infinity), including when p=1, for which
W=X_0. For i<=-p, that determining half-row lies in X_>i. It determines W
and R, and hence X_i by (2). This proves the exact zero entropy statement,
not merely decay as i tends to minus infinity.

The block X_[-p+1,0] together with R determines W, while W and R determine
that block and all further left coordinates. These conditional sigma-fields
coincide modulo null sets. The finite reverse chain rule gives (1).
The improved fixed-word bound is H(W)<=log_2(q), since there are only q
distinct phases. No uniform positivity bound on individual conditional
probabilities follows from the finite cardinality of the phase set.

**Invariant-law and P1 scope.** For an invariant law the retained
conditional-entropy inequality e_i>=e_(i-1) makes (1) a nondecreasing
profile with an exactly zero left half. The conditional information in
X_<=0 given X_>0 is confined to the p sites -p+1 through zero. This gives
no zero-entropy or plateau conclusion at sites i>0; monotonicity instead
gives e_i>=e_0 there.
The decomposition in section 6 is valid simultaneously, and the restricted
laws retain the periodic-center property. Excluding a positive finite
interface on the complementary component with reset-time gaps at most five
would supply the missing invariant-law implication. That exclusion is not
proved here. A positive entropy value alone does not establish the needed
transport identity on times when the output tail lacks inverse resets.

The [Rule 90 mirror law](../continuous-kernel-corridor/RESULTS.md#7-rule-90-separates-nonnullness-propagation-from-left-permutivity)
has a constant random center, e_0=1 and e_i=0 for i<0. It satisfies the
p=1 finite-interface conclusion and shows why that conclusion plus left
permutivity alone is insufficient. Rule 90 lacks the Rule 30 inverse resets;
the bounded-gap theorem above is specific to the Rule 30 certificate.

**Two-phase bounded-recovery control.** Even bounded gaps between perfect
right-tail inverse steps, together with left permutivity of every data
update, do not by themselves exclude a positive finite entropy interface.
Consider a global clock taking values zero and one and alternating the data
updates
\[
(F_0x)_i=x_{i-1},\qquad
(F_1x)_i=x_{i-1}\mathbin{\mathrm{XOR}}x_{i+1}.
\]
Let B and R_1,R_2,... be independent fair bits. Under nu_0, set
X_i=0 for i<-1, X_-1=1-B, X_0=B and X_i=R_i for i>=1.
Let nu_1=(F_0)_*nu_0, so X_i=0 for i<0, X_0=1-B, X_1=B,
and X_i=R_(i-1) for i>=2. Then (F_1)_*nu_1=nu_0. Indeed,
\[
(F_1F_0x)_i=x_{i-2}\mathbin{\mathrm{XOR}}x_i.
\]
This preserves X_-1=1-B, X_0=B and the zeros farther left. Conditional on B,
every finite positive-site output block is an affine triangular map of the
corresponding independent R bits, with diagonal coefficient one. The output
right half is therefore again independent fair bits independent of B.
Thus the phase-averaged law assigning mass one half to (clock=0,nu_0) and
(clock=1,nu_1) is invariant.

Each strict right tail includes the global clock. The data conditional
entropy is one at site zero in phase zero. In phase one its value is zero,
since right site one reveals B and the center is 1-B. In phase zero the
negative-site bit X_-1=1-B is determined by X_0, while farther negative
bits vanish; all negative bits vanish in phase one. The stationary extended law
therefore has e_0=1/2 and e_i=0 for i<0. This is also the conditional entropy
of the full clock-data symbol, since the clock is already known from its
strict right tail.

Every F_0 step has exact right-tail inversion:
\(\sigma(X_{\ge i})=\sigma((F_0X)_{\ge i+1})\).
Such steps occur every other time. The displayed two-step identity preserves
the center bit B, so its data trace is B,1-B,B,1-B,... in phase zero,
and the phase-one trace is its shift. Every data trace is a phase of the
same fixed primitive word 01. Thus even fixing the eventual binary word
does not remove this control: e_0 is positive and recovery-step gaps are two.
The finite-interface theorem is consistent with the control.

This is a stationary two-phase extension of two different data rules,
not a Rule 30 law and not a claim that a four-symbol update is left-permutive
in an arbitrary clock symbol. Both binary data rules are left-permutive
with their clock phase fixed. The control refutes an argument using only
that shared property and bounded gaps of inverse recovery. A Rule 30
finite-interface exclusion must use further compatibility between its
reset-bearing and nonreset steps.

For an actual singleton trajectory with eventual center period p, every
initial-prefix empirical accumulation law is invariant and supported on
forward p-periodic center traces: each fixed violation cylinder has only
finitely many visits before the onset. Its W ranges over phases of the same
eventual word, so the log_2(q) bound applies. Establishing an actual limit
with positive e_0 and proving the finite-interface exclusion would then
contradict every onset and period. Neither missing assertion follows from
the current results. For a fixed constant eventual word q=1, its marginal
X_0 is already deterministic and e_0=0; this does not establish positive
entropy of a singleton limit or independently exclude constant tails.

Every actual finite singleton row belongs to A, and every finite empirical
law therefore gives A probability one. The bounded reset-time gaps above
concern trajectories distributed according to a limiting invariant law,
not literal finite singleton rows. The event A is not closed: finite-support
rows lie in A and are dense in the full shift, while rows with infinitely
many right occurrences of 010 lie outside A. Consequently weak convergence
does not preserve the finite empirical equalities mu_T(A)=1. No transfer of
this non-cylinder event through the empirical limit is used.

The whole-catalog comparison includes inverse ambiguity, the nonstationary
conditional-entropy profile, periodic-drive invasion, and the finite-origin
kernel theorem. The new statements concern an invariant event decomposition
and an exact entropy cutoff under a periodic center, not additional
periodic-wall capture or another finite nonperiodicity census.

## 8. Verification

Run `uv run --no-project python verify.py`. The default is read-only.
`--write-receipt` writes a fingerprinted finite certificate after source review.
The finite enumeration proves only the graph statement; sections 3, 4 and 6
provide the required all-length and invariant-law reductions. Independent
finite-cone controls for both Rules 30 and 90 check reconstruction from a
periodic center word, recovery of that word from the stated p-cell block,
the zero-entropy cutoff as equality of finite fibers, and the one-site
off-by-one negative control. The two-phase control checks its triangular
finite-block laws, periodic center, and exact conditional fibers. These
checks verify indices; section 7 supplies the
arbitrary-period conditional-entropy proof. The finite cone ensembles are
not claimed invariant or singleton-derived.
