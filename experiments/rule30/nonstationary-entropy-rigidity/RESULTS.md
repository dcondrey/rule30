# Nonstationary invariant-measure rigidity from an entropy gradient

Date: 2026-09-27. **Complete written proof, with an independent finite
checker for the Rule 30 gates and quantitative elimination.**

Every Rule 30 invariant measure with uniformly nonnull reverse conditional
kernels of uniformly bounded memory is fair Bernoulli. Spatial stationarity
is not assumed. More generally, the same conclusion holds under the common
variation criterion below, including a common exponential rate
`rho<1/sqrt(5)`. This is a criterion on conditional kernels, not on Gibbs
potentials. Its rate is sufficient and is not claimed optimal.
Section 8 replaces uniform nonnullness by the existence of one full-support
weak limit of leftward spatial translates; for a spatially stationary
measure, full support itself suffices alongside the same kernel criterion.

No property of the singleton empirical measures is assumed proved. P1,
P2, and P3 remain open.

## 1. Claim card and comparison

**Exact statement.** Let `mu` be any probability measure on `{0,1}^Z`
invariant under Rule 30. For every integer i suppose the reverse conditional
probability `P_mu(X_i=1 | X_(i+1),X_(i+2),...)` has a continuous version
`g_i(z)` on `{0,1}^N`. Assume one common `epsilon>0` satisfies
`epsilon<=g_i(z)<=1-epsilon` for all i,z. Put `s_i=1-2g_i` and

    v_M=sup_i sup_(z_[0,M)=z'_[0,M)) |s_i(z)-s_i(z')|.

If

                 liminf_(M->infinity) 5^ceil(M/2) v_M=0,             (R)

then `mu` is fair Bernoulli. In particular this holds when all kernels
have memory at most one common finite m, or when `v_M<=C rho^M` with
`rho<1/sqrt(5)` and common C,rho.

**Domain and retained information.** The measure is invariant in time.
Its kernels may differ at every spatial site. There is no assumption of
spatial stationarity, a translation-invariant potential, characteristic
map ergodicity, or a fitted temporal Markov model.

**Closest results.** The [stationary finite-memory classification](../markov-gibbs-rigidity/RESULTS.md)
uses interaction-width growth and Gibbs pullback. The
[exponential-memory Gibbs theorem](../exponential-gibbs-rigidity/RESULTS.md)
already allows nonstationary measures but requires a Gibbs specification
from a translation-invariant potential. The
[conditional-entropy report](../conditional-entropy-rigidity/RESULTS.md)
obtains a stationary entropy equality and a characteristic-map cocycle;
its positive-entropy corollary assumes ergodicity in that direction.
Catalog-wide searches for nonstationary, inhomogeneous, entropy gradients,
reverse kernels, nonnullness, Doeblin and conditional KL did not locate
the uniform inhomogeneous-kernel theorem proved here. This is not a
literature-priority assertion.

**New mechanism.** Without spatial stationarity, the equality becomes a
nonnegative spatial entropy gradient with a finite total budget. A left
translation limit makes that gradient zero while retaining all kernels
and their common regularity. A two-coordinate elimination then forces
that entire inhomogeneous limit family to be fair. This raises the left
entropy limit to its maximum and forces fairness at every original site.

**Decisive controls.** The two-bit output images must overlap at the same
canonical pair. The m=1 case and constant-kernel base require separate
checks. A biased invariant fair-plus-zero mixture retains full support
but fails the common nonnull continuous-kernel premise. Rule 90 admits
the same kind of rigidity although its singleton center is eventually
zero, separating measure classification from actual empirical regularity.

**Scaling gate.** The proof must eliminate every finite width and control
the common infinite-memory tail. No trajectory sweep, finite entropy
estimate, or larger memory classification is used.

## 2. Exact entropy-gradient and conditional-KL identity

All entropies use logarithms to base two. Let `X` have law `mu`, set
`Y=F(X)`, and write

    e_i=H_mu(X_i | X_(i+1),X_(i+2),...),
    G(z)_j=z_j XOR (z_(j+1) OR z_(j+2)),
    a(z)=z_0 OR z_1,       chi(z)=(-1)^a(z).

Let `nu_i` be the law of `X_[i,infinity)`. Define

    q_i(z)=a(z)+(1-2a(z))*g_(i-1)(z).

For `A_i=sigma(X_j:j>=i)` and `B_i=sigma(Y_j:j>=i+1)`, locality gives
`B_i subseteq A_i`, and left permutivity gives

    P(Y_i=1 | A_i)=q_i(X_[i,infinity)),
    H(Y_i | A_i)=e_(i-1).

Time invariance, without any spatial invariance, gives

    H(Y_i | B_i)=e_i,
    P(Y_i=1 | B_i)=g_i(G(X_[i,infinity))).

The difference of these conditional entropies is exactly

    delta_i=e_i-e_(i-1)
      = integral D_KL(Bern(q_i(z)) || Bern(g_i(Gz))) dnu_i(z) >=0.   (1)

Consequently the e_i are nondecreasing, their limits `e_-` and `e_+`
at the two spatial ends exist, and

                     sum_(i in Z) delta_i=e_+-e_-<=1.              (2)

If `delta_i=0`, strictness of conditional KL gives

                        s_i(Gz)=chi(z)*s_(i-1)(z)                 (3)

almost surely under nu_i. If mu has full support and the two kernels
are continuous, (3) holds at every z. Full support alone is not used to
assert equality before the entropy defect vanishes.

## 3. Quantitative elimination for an inhomogeneous cocycle

Consider any family of real functions `f_i` indexed by every integer i,
all depending on at most the first m bits, with a uniform defect bound

           |f_i(Gz)-chi(z)*f_(i-1)(z)|<=d for all i,z.              (4)

No measure is needed for this lemma.

**Two-coordinate peel.** If m>=2, there are functions f'_i of memory
at most m-2 such that

                    ||f_i-f'_i||_infinity<=2d,
       |f'_i(Gz)-chi(z)*f'_(i-1)(z)|<=5d.                          (5)

To prove it, fix a desired output prefix v of length m-2. Fix the last
two input bits of the old memory window as

                  z_(m-2)=b,       z_(m-1)=0,

and let the two exterior controls be `d_0=z_m`, `d_1=z_(m+1)`.
The final two output bits are exactly

                     (b XOR d_0, d_0 OR d_1).

Their images for b=0 and b=1 are respectively

                  {00,01,11}       and       {10,11,01}.           (6)

Both contain 01, and together they contain every binary pair. For each
choice of b, solve the earlier input bits backwards to produce v:
left permutivity makes `z_(m-3),...,z_0` uniquely determined. They do not
depend on the exterior controls.

Thus any pair eta and the canonical pair 01 can be produced in the same
fixed-first-m input fiber. Both `f_(i-1)(z)` and chi(z) are unchanged
between those two inputs; m>=2 ensures the sign uses only fixed bits.
Subtracting the two instances of (4) gives

                         |f_i(v,eta)-f_i(v,01)|<=2d.

Set `f'_i(v)=f_i(v,01)`. Changing the two functions in (4) costs at most
4d, yielding (5). The construction is simultaneous at every spatial site;
it does not identify functions at different sites.

For m=1, set z_1=0 and vary z_2. The first output bit flips while z_0,
chi(z), and the old one-bit right-hand side remain fixed. Setting
`f'_i=f_i(0)` gives the same error and defect bounds, now with memory zero.

For memory-zero constants c_i, test both signs chi=+1 and chi=-1 in (4):
`|c_i-c_(i-1)|<=d` and `|c_i+c_(i-1)|<=d`, whence `|c_i|<=d`.
After `N=ceil(m/2)` peels, adding the geometric error bounds gives

              sup_i ||f_i||_infinity <= ((3*5^N-1)/2)*d.           (7)

The m=0 formula is also valid.

**Infinite-memory corollary.** Suppose a bounded family s_i satisfies
(3) everywhere and has common variations v_M. Truncate by
`f_i(z)=s_i(z_0...z_(M-1)0^infinity)`. Then `||s_i-f_i||<=v_M`,
and its defect (4) is at most 2v_M. Equation (7) yields

                 sup_i ||s_i||_infinity <=3*5^ceil(M/2)*v_M.        (8)

Condition (R) forces every s_i to vanish. A common finite-memory bound
is the special case v_M=0 at all sufficiently large M. No finite-data
inference is involved.

## 4. Passing to the left translation limit

We now prove the theorem from section 1. Uniform nonnullness first implies
that every spatial cylinder of length k has probability at least
`epsilon^k`: condition its leftmost bit on its entire right future, apply
the lower bound, and repeat. This lower bound is uniform in the cylinder's
location. In particular mu, and every weak limit of its spatial translates,
has full support.

Condition (R) implies v_M tends to zero: variations are nonincreasing,
and a subsequence tends to zero under (R). The bounded kernels therefore
have a common modulus of continuity. Choose integers n tending to infinity
and consider the translated measure with coordinates `X'_j=X_(j-n)`.
Its kernel at j is `g_(j-n)`. Compactness of the space of probability
measures, Arzela-Ascoli, and a diagonal subsequence over the countably many
sites give simultaneously

    mu_n converges weakly to mu_*,
    g_(j-n) converges uniformly to g^*_j for every fixed j.

Every mu_n and hence mu_* is F-invariant, since translations commute with
F. The g^*_j are the actual reverse conditional kernels of mu_*.
Indeed, test the defining conditional expectation against every continuous
right-tail cylinder function; uniform kernel convergence and weak measure
convergence pass that identity to the limit. These cylinders generate the
right-tail sigma-algebra.

The entropy also passes to the limit. Its integrand is the continuous
bounded binary entropy of the kernel, so

           H_(mu_*)(X_j | X_(j+1),...)=lim_n e_(j-n)=e_-.

Every entropy defect of mu_* is therefore zero. Its full support and
continuous kernels upgrade (3) to an everywhere identity for the whole
family `s^*_j=1-2g^*_j`. Uniform convergence preserves the variation bound
v_M, so section 3 forces every s^*_j=0. It follows that e_-=1.

Finally, monotonicity and the entropy upper bound give `1=e_-<=e_i<=1`
for every site of the original measure. Binary entropy equals one only
at conditional probability one half, so every original g_i equals one
half almost surely. Repeated reverse conditioning gives probability
`2^-k` to every spatial word of length k. Thus the original mu is fair
Bernoulli. QED.

## 5. Controls and exact scope

For `0<theta<1`, the invariant measure
`theta*fair+(1-theta)*delta_zero` has full support and biased one-site
marginal theta/2. Its reverse conditional is one half when the future
contains a one and zero at the all-zero future, almost surely. There is
no continuous version and no positive common lower bound. This is an
actual invariant control, not merely a hypothetical exception.

The same proof structure also applies to Rule 90: its characteristic map
is `G90(z)_j=z_j XOR z_(j+2)` and its sign is `(-1)^z_1`. In a fixed-prefix
comparison the last two output bits vary bijectively with the two exterior
bits; the one-bit and constant bases also hold. Yet the singleton Rule 90
center equals zero for every positive time. Thus the invariant-measure
criterion does not supply its own singleton applicability: every singleton
empirical accumulation point then assigns X_0=0 almost surely and violates
uniform nonnullness.

Uniformity over all spatial sites is part of the theorem. Separate finite
memory bounds, separate positivity constants tending to zero at the left
end, or regularity checked only near the origin have not been substituted
for the common assumptions in its uniform-nonnull version. Section 8 gives
the sharper support condition. A common continuous modulus without (R) is
also not classified by this proof. The constant sqrt(5) is an elimination
bound, not a measured dynamical exponent or an optimal threshold.

## 6. Conditional consequence for the prize questions

Let `mu_T=(1/T)sum_(0<=t<T) delta_(F^t(delta_0))` be the actual singleton
time-empirical measures. Every weak accumulation point is F-invariant.
If each such accumulation point has reverse kernels satisfying the theorem,
all these limits are fair Bernoulli, and compactness makes mu_T converge
to that measure. This gives center density one-half, proving P2.

By the retained [fresh-left ensemble theorem](../../../docs/rule30/AUDIT/AUDIT-rule22-sparse-sector-and-ensemble.md),
each length-k temporal center word has fair-ensemble probability 2^-k.
Its indicator is a continuous finite-cone observable; the same convergence
therefore gives every such word its frequency 2^-k along the singleton
trace, implying P1 as well. The unproved premise is the stated common
reverse-kernel regularity of the actual empirical limits. The theorem
establishes neither that premise nor a singleton cancellation estimate.

## 7. Reproducible verification

The written proof supplies the arbitrary-space, arbitrary-memory and
infinite-limit quantifiers. The independent checker uses the numbered
Rule 30 truth table to verify the two-output fiber images, constructs all
short fixed-prefix comparisons, checks the separate one-bit and constant
bases, and tests exact rational inhomogeneous approximate families against
the elimination bounds. It includes failed canonical-anchor and sign-phase
controls; the Rule 90 gates provide the comparison above.

```sh
uv run --no-project python experiments/rule30/nonstationary-entropy-rigidity/verify.py
```

The saved receipt is [verification.json](verification.json). No sampled
space-time trajectory or numerical entropy limit is used as evidence for
the theorem.

## 8. Full-support left-limit refinement

**Sharper theorem.** Let mu be F-invariant and admit continuous reverse
conditional kernels `g_i:{0,1}^N->[0,1]` whose common signed variations
satisfy (R). Suppose there is a sequence `n_j->infinity` such that the
translated measures, with coordinates `X'_i=X_(i-n_j)`, converge weakly
to a full-support measure. Then mu is fair Bernoulli. No uniform
nonnullness is required.

**Proof.** In section 4, uniform nonnullness was used only to ensure full
support of the left translation limit. Start instead with the sequence
in this theorem. Arzela-Ascoli and the countable diagonal extraction
refine that sequence without changing its already fixed weak measure
limit. The conditional-expectation passage remains valid for kernels
valued in [0,1], and binary entropy is continuous also at zero and one.
Thus every limiting entropy equals e_-, the conditional-KL defects vanish,
and full support upgrades the cocycle to an everywhere identity. The
same quantitative peel gives e_-=1 and then fairness of the original
measure, exactly as before. QED.

In particular, if mu is also spatially stationary, its translates equal
mu. Full support plus the common kernel criterion (R) therefore suffices,
without a nonnullness or directional-ergodicity assumption. For singleton
empirical limits, the sufficient premise in section 6 may use this sharper
left-limit condition; neither that condition nor the common kernel
regularity has been established for the actual orbit.

An exact finite-time control prevents testing this premise in the wrong
order. Under each finite singleton empirical measure mu_T, the right tail
at sites 1,2,... identifies the sampled time: at time t>=1 its rightmost
one is at t, while time zero has the unique empty right tail. Thus X_0 is
determined by that tail and its conditional entropy is zero; even the
window [1,T-1] suffices. These deterministic finite-time kernels do not
determine the kernels of weak limits, because infinite-tail conditioning
is not continuous under weak convergence. The limiting-kernel question
requires taking the measure limit at a fixed conditioning window before
letting that window grow.

## 9. The entire finite-empirical entropy profile

**Finite-time profile theorem.** For every integer T>=1 let
`mu_T=T^(-1) sum_(0<=t<T) delta_(F^t(delta_0))`, and define
`e_i(T)=H_(mu_T)(X_i | X_(i+1),X_(i+2),...)`. Then, with binary entropy
`h_b` in base two,

    e_i(T) = ((i+1)/T) h_b(1/(i+1))    if 0<=i<T,
    e_i(T) = 0                         otherwise.                 (9)

Consequently

    sup_(i in Z) e_i(T)=h_b(1/T) -> 0,
    sum_(i in Z) e_i(T)=log_2 T.                                  (10)

The proof uses only singleton initialization, support contained in
`[-t,t]`, and the occupied right edge `x_t(t)=1`. In particular the same
formulas hold for the Rule 90 singleton, independently of the very
different behavior of its center trace.

**Proof.** Sample the time uniformly from `0,...,T-1`. If `t>i`, the
right future at sites greater than i has rightmost occupied site t and
therefore identifies the sampled time. Its conditional contribution is
zero. If `0<=i<T`, precisely the times `0,...,i` have empty right future.
On that one fiber, X_i is zero at its first i times and one at time i.
Its probability is `(i+1)/T`, giving (9). For i<0 every future identifies
the time; for i>=T the observed bit is always zero. This covers every
integer site.

Put `b_k=k h_b(1/k)=k log_2 k-(k-1) log_2(k-1)`, with `0 log 0=0`.
Convexity of `x log_2 x` makes these successive increments nondecreasing,
so the largest entropy in (9) occurs at i=T-1. Their sum telescopes to
`T log_2 T`, proving (10). The occupied-edge property follows by induction
from the two local gates `F(000)=0` and `F(100)=1` for both numbered
rules. QED.

**Order-of-limits obstruction.** For every choice of integer locations
`i(T)`, even with no restriction on their growth or sign,
`e_(i(T))(T)->0`. Thus moving the spatial observation point before taking
the measure limit cannot repair a direct use of the full-future
conditional entropy of mu_T. This conclusion concerns conditioning under
each finite empirical law; it supplies no upper bound on the corresponding
entropy of a weak accumulation measure. Infinite-future conditioning is
not continuous under weak convergence. The invariant-measure theorem
still requires justified kernels of the limiting measures, or a separate
argument at fixed finite conditioning windows before their widths grow.

This strengthens the site-zero control in section 8, without changing the
rigidity theorem or its open singleton hypotheses. It does not imply any
bias, absence of randomness, or failure of P2. The checker compares exact
conditional-fiber counts and rational entropy products for both rules;
the proof above, rather than a finite horizon, supplies all T and all i.

## 10. Signed graph stability and a conditional polynomial improvement

**Claim card and scope.** The two-coordinate peel above pays an exponential
constant for eliminating memory. A different mechanism represents its
signed comparisons as paths in a retained automaton group. The target is
an all-width polynomial bound for those paths, which would weaken the
reverse-kernel regularity premise. The domain is the entire family of
finite-memory functions with a common cocycle defect, including all site
indices; it is not an actual-singleton orbit assertion. The closest results
are the [binary reset-group identification](../../../docs/rule30/RESULTS-p3/RESULTS-p3-automaton-group-identification.md),
the [balanced defect normal form](../../../docs/rule30/RESULTS-p3/RESULTS-p3-balanced-defect-normal-form.md),
and the stationary cocycle in
[conditional-entropy rigidity](../conditional-entropy-rigidity/RESULTS.md).
Large group orders and exponential group growth do not establish growth
of the orbit of one boundary ray. Small exact controls below reject three
proposed ways to supply that missing premise. No larger diameter census
or orbital-growth conclusion is part of this result.

**Exact signed graph.** Put `chi(z)=(-1)^(z_0 OR z_1)`. For m>=1, give
vertices `(w,a)` with `w in {0,1}^m` and `a in {0,1}`. For every exterior
pair `(d,e)`, write `z=wde` and add the undirected edge

    (w,a) -- (G(z)[0:m], a XOR (z_0 OR z_1)).                   (11)

Reverse w and append a. Under this bijection, (11) is exactly the
level-(m+1) Schreier graph of the binary automaton

    A=(A,C),       B=swap(A,C),       C=swap(B,C).              (12)

A Schreier graph here records the action of one generator, or its inverse,
on a finite binary word. Its complete infinite-stream action is the one
in the retained group report; it is not a new coordinate on the singleton.

To verify the identification at every m, process the reversed input from
its first bit. Exterior pairs 00, 01 and 1* select states A, B and C,
respectively. These give exactly the first two local OR updates; thereafter
the state carries the two preceding input bits. At the appended bit the
update is `a XOR(z_0 OR z_1)`. When m=1, `z_1=d`, so the same assertion
covers that endpoint. This proves the identity for arbitrary width.

**The required degree constraint.** The retained group Gamma has a
homomorphism `deg:Gamma->Z` sending each of A,B,C to 1; every binary
section preserves degree. Degree belongs to the infinite-stream group,
not to a permutation of one finite level. A finite-level path is assigned
the signed generator count of its word, even when that word happens to
act trivially at that level.

Let `D_n^0` be the largest, over pairs of level-n vertices, of the shortest
length of a path whose signed generator count is zero; it is infinity
if some pair cannot be joined. Suppose a family f_i has memory m and
uniform defect at most delta:

    |f_i(Gz)-chi(z)f_(i-1)(z)| <= delta    for every i,z.

On a lifted vertex define `V_i(w,a)=(-1)^a f_i(w)`. A positive edge in
(11) compares V at site i-1 with V at site i, with error at most delta.
An inverse edge decrements the site index. A degree-zero path therefore
returns to the original index. Joining `(w,0)` to `(w,1)` and telescoping
its errors proves

    sup_i ||f_i||_infinity <= (D_(m+1)^0 / 2) delta.           (13)

Only the maximum degree-zero distance between opposite-sign copies of
the same w is needed here; the full diameter is a stronger sufficient bound.
Ordinary graph diameter suffices for a stationary function, but cannot
replace degree-zero paths for an arbitrary site-dependent family.
For an exact continuous family h_i with common variation v_m, truncate
at the zero tail. The approximation error is at most v_m and its cocycle
defect is at most 2v_m. Hence, whenever the distance is finite,

    sup_i ||h_i||_infinity <= (D_(m+1)^0+1) v_m.              (14)

**Conditional polynomial criterion.** Assume there are c,alpha>0 such
that the constant-ray orbit ball, for the signed alphabet
`{A,B,C,A^-1,B^-1,C^-1}`, satisfies

    |B_Gamma(0^infinity,r)| >= exp(c r^alpha)

for every sufficiently large r. Then

    D_n^0 = O(n^(1+1/alpha)).                                (15)

This is a degree-preserving adaptation of the argument in
[Malyshev--Pak, Theorem 8.1](https://arxiv.org/pdf/1407.4600).
Their cyclic-alphabet hypothesis holds for every binary invertible Mealy
automaton. Reversibility of the state transitions is not required by that
theorem. The additional degree condition is justified as follows.

Choose `r=O((n+1)^(1/alpha))` large enough that the orbit ball contains
more than `(2r+1)2^n` points, and choose a representing word of length at
most r for each point. Two distinct images have both the same first n
bits and the same degree. If their words are v,w, the element
`v^-1 composed with w` has degree zero, length at most 2r, fixes `0^n`,
and moves `0^infinity`. Suppose its first changed bit has zero-based index
k>=n. Its section at `0^(k-n)` fixes `0^n` and flips the next bit.
Sections preserve degree and do not increase signed word length.

For each n this gives a degree-zero correction of length
`O((n+1)^(1/alpha))` fixing the first n zero bits and flipping the next.
Starting with any finite input word, use these corrections successively
at its nonzero bits, after the earlier bits have been made zero. The
binary action also flips 1 to 0, and later corrections preserve those
earlier zeroes. The total length is
`O(sum_(j<n)(j+1)^(1/alpha))=O(n^(1+1/alpha))`.
Joining two words through the zero word proves (15). The constant can
absorb the finitely many small n. QED.

Thus, **if the orbit-growth premise is proved**, the regularity condition
in sections 3, 4 and 8 can be replaced by

    liminf_(m->infinity) m^(1+1/alpha) v_m = 0.               (16)

The entropy-gradient, compactness and support arguments are unchanged;
only their final coercivity estimate uses (14). In particular exponential
orbital growth would give a quadratic modulus criterion. Neither that
growth premise nor a polynomial path construction has been established
here. A group-growth theorem cannot be substituted for the stated orbit
ball. Even a proof of (15) would still leave the limiting-kernel hypotheses
for the actual singleton unresolved.

**Exact controls against three attempted growth proofs.** Interpret a
word chronologically with digits 0=A, 1=B and 2=C, and let S(w) be its
value at the integer zero. The integer formulas are

    A(x)=x XOR((x<<1) OR(x<<2)),
    B(x)=A(x) XOR 1,
    C(x)=A(x) XOR 1 XOR (2(1-(x mod 2))).

Positive binary words do not give an injective orbit code:

    S(11001)=S(11100)=443.

Nor does each conjugated root flip necessarily add a fresh high bit:
with `tau(x)=x XOR 1`,

    (A^2 composed with tau composed with A^-2)(2)=3.

This exact infinite-stream equality follows from its five-bit check:
conjugating a one-bit change by two radius-two A steps changes no bit
at index 5 or beyond, and every map respects finite prefixes.
Finally, the positive zero orbit does not have distinct-parent indegree
at most two:

    S(2100)=204,    S(2110)=203,    S(2111)=202,
    B(204)=A(203)=C(202)=885.

These counterexamples refute the proposed codes or counting bounds;
they do not refute exponential orbital growth or polynomial diameter.

**A linear lower control for every stability bound.** Let
`P_0(z)=1`, `P_t(z)=product_(0<=s<t) chi(G^s z)`, and for n>=1 set

    f_n(z)=(1/n) sum_(0<=t<n) P_t(z).

It has memory at most `2n-2`, has supremum norm one (attained at the zero
stream), and satisfies the exact telescoping identity

    f_n(Gz)-chi(z)f_n(z)=chi(z)(P_n(z)-1)/n.                  (17)

Its signed defect is therefore at most 2/n. Any uniform stationary
coercivity estimate `||f||<=C_m ||f composed with G-chi f||` for all
functions of memory at most m must have `C_(2n-2)>=n/2`.
Consequently no memory-independent constant can replace the exponential
factor above; polynomial growth would be a substantive improvement, with
a necessary growth cost already visible in this exact family.

The checker compares numbered scalar Rule 30 gates with independent Mealy
scans for all memory widths 1 through 5, checks the displayed exact integer
controls, and verifies (17) in rational arithmetic on all input cones for
n=1,...,5. These finite checks audit the formulas. The all-width graph
identity, conditional path construction and lower bound are written
proofs, not extrapolations from finite graph measurements.

## 11. A literal section-lift resource does not have additive growth

This tests a direct construction for the degree-zero paths in section 10.
The exact target was a prescribed-bit lift whose length increases by
`O(B(w)+1)` and whose incompatibility count increases by an absolute
constant. Here B is defined below. Such an invariant, if preserved under
iteration, would give polynomial rather than exponential word lengths.
The domain in this test is literal signed words with their complete
sections retained; it is not a lower bound on group elements or on
paths to a single finite endpoint. The closest retained results are the
[reset-group identification and section-degree law](../../../docs/rule30/RESULTS-p3/RESULTS-p3-automaton-group-identification.md)
and the degree-zero path criterion above. The following exact local test
refutes this particular all-word invariant without measuring deeper
Schreier graphs.

Use chronological signed words in A,B,C,a,b,c, with a,b,c the respective
inverses. For a required section letter, the incoming and outgoing root
bits of a single parent letter have the following possibilities. Every
combination in a row is realizable.

| Required section | Incoming root bit | Outgoing root bit |
| --- | --- | --- |
| A | 0 | either |
| B | 0 | 1 |
| C | 1 | either |
| a | either | 0 |
| b | 1 | 0 |
| c | either | 1 |

Let B(w) count adjacent pairs in

    {aC, ab, bC, bb, BA, BB, cA, cB}.

The exact root flip is `tau=aB=bA`. Its two sections freely reduce to
the empty word. A literal lift emits one parent generator for each
required letter, with copies of either spelling of tau inserted between
parent generators or at the ends. Thus its complete section represents
the required word, after deleting the inserted inverse pairs; its raw
section need not be literally the same string. The resulting lift fixes
the prescribed root bit r.

**Exact local cost.** In this class the least raw length for a nonempty
required word w is

    |w| + 2(B(w)+initial_deficit+final_deficit).              (18)

The initial deficit is one exactly when the first letter requires the
bit opposite to r. The final deficit is one exactly when the last letter
forces the bit opposite to r. Each listed incompatible pair requires an
intervening root flip. Conversely, the table allows all other junctions
and both endpoints to be matched independently, so these flips suffice.
Each parent generator has the same sign as its section, and tau has
degree zero. Consequently every such lift preserves integer degree.

**All-length counterfamilies.** For `w_n=(aB)^n`, n>=1, one has
`B(w_n)=0` and degree zero. A required a always exits at bit 0 and emits
either a or b; a required B enters at bit 0 and emits C. Unless a tau
is inserted between these two parent letters, their junction is aC or
bC, hence contributes one to the output B. If a lift has q inserted
copies of tau, its raw length is `2n+2q`, and at most q of these n
distinguished junctions can be interrupted. Therefore

    B(lift) >= n-q.                                         (19)

In particular `|lift|<=2n+K`, for fixed K, cannot imply a uniform bound
on B(lift). For the usual scheme allowing at most one tau at a junction,
no insertion is possible between the required a and B: it would change
the matching root bit 0 to 1. Every one of the n bad output pairs then
remains. Exact minimum-length lifts are

    r=1: (bC)^n,
    r=0: aC(bC)^(n-1)aB,

and both have output incompatibility n. Even n already gives root-even,
degree-zero input words. However, `tau^2=1`, so this first family is
removed by a known group relation. It is not a group-theoretic lower
bound.

The same raw-resource failure occurs for the root-fixing, degree-zero,
freely reduced words

    v_n=(aBC)^n a^n.

They have `B(v_n)=0`, degree zero, even root action, and compatible
endpoints for r=0. Equation (18) gives minimum raw lift length 4n, with
no inserted tau. Each of their n aB pairs forces the same bad junction.
The explicit lift `(aCC)^n a^n` fixes root 0, has section v_n, and has
exactly n bad pairs. Thus this minimum-length bound is attained. Allowing
any bounded additional length still gives (19), with raw base length 4n.
No claim is made that v_n occurs in the recursively constructed marked
lift family, or that group relations cannot shorten it.

**Free cancellation is a separate resource.** The raw quantity B need
not decrease under free reduction: `B(aaAC)=0`, but `aaAC` reduces to
`aC`, for which B is 1. Deleting one inverse pair can create only one
new adjacency, while removing two letters. Hence the coupled quantity

    |reduce(w)|+2B(reduce(w)) <= |w|+2B(w)                    (20)

does hold for every signed word. This inequality does not turn (18) into
a polynomial iterative bound: the next lift still depends on a resource
which may refill. A repair must use additional information, such as
group relations or the actual marked-section ancestry. Neither the
polynomial path criterion nor the P2 regularity hypothesis is settled
by this counterexample.

The verifier derives the signed root/section table from the independent
Mealy recursion, checks the local flip and degree laws, audits (18) on
all one- and two-letter words at both roots, and checks the displayed
counterfamilies for n=1,...,4. It also checks every local free-cancellation
context for (20). These are finite controls for the written all-length
proofs, with no lift-depth or graph-distance census.

## 12. A logarithmic conditioning barrier for finite empirical measures

**Claim card.** A possible direct P2 argument replaces the regularity
assumptions by a nonnegative conditional-variance defect measured on the
actual singleton trajectory. The test is whether finite ancestry and local
information propagation force this defect to control center bias. Section 2
already supplies the infinite-tail entropy gradient; section 9 shows why a
finite empirical measure can have deterministic full-tail conditionals.
The squared-loss identity below alone is not a new dynamical bridge. Its
uniform finite-time error, however, yields an additional scale restriction:
conditioning at widths much larger than logarithmic already forces almost
complete predictability, even well before the entire right edge is visible.
The proof retains the actual empirical measure and every conditioning
length. Small exact rational controls test the projection identity, its
time-boundary error, and the first nonconstant singleton sample; no larger
trajectory or correlation census is used to infer an asymptotic result.

Let `mu_T=T^(-1) sum_(0<=t<T) delta_(F^t delta_0)`. For any row law nu and
integers i and `M>=0`, define its squared conditional bias by

\[
 Q_{i,M}(\nu)=\mathbb E_\nu
 \left[\mathbb E_\nu[(-1)^{X_i}\mid X_{i+1},\ldots,X_{i+M}]^2\right].
\]

For M=0 the conditioning is empty. This quantity lies in [0,1] and
increases when more right coordinates are observed. No conditional-kernel
continuity, nonnullness, or full-support assumption is needed.

**Exact finite-window loss.** Set `Y=F(X)`, and let

\[
\begin{split}
\mathcal A&=\sigma(X_i,\ldots,X_{i+M+1}),\qquad
\mathcal B=\sigma(Y_{i+1},\ldots,Y_{i+M}),\\
U&=\mathbb E[(-1)^{Y_i}\mid\mathcal A],\qquad
V=\mathbb E[(-1)^{Y_i}\mid\mathcal B].
\end{split}
\]

Locality gives `B subseteq A`. Left permutivity gives

\[
U=(-1)^{X_i\lor X_{i+1}}
       \mathbb E[(-1)^{X_{i-1}}\mid\mathcal A].
\]

Conditional orthogonality therefore proves

\[
 Q_{i-1,M+2}(\nu)-Q_{i,M}(F_*\nu)
 =D_{i,M}(\nu),\qquad
 D_{i,M}(\nu)=\mathbb E[(U-V)^2]\ge0.                 \tag{21}
\]

This is an identity for every nu, including a nonstationary empirical
measure. The conditional expectation in V is taken under the output law.

**Time-boundary error independent of window size.** Use total variation
`TV(nu,eta)=sup_A |nu(A)-eta(A)|`. Each Q is 4-Lipschitz in this distance.
Indeed, for the joint law of a sign S and a conditioning word Z,

\[
 Q=1-\inf_{f:Z\to[-1,1]}\mathbb E[(S-f(Z))^2].
\]

Every loss in the infimum takes values in [0,4], so its expectation
changes by at most `4 TV`, and the same holds for the infimum. Since
`TV(F_*mu_T,mu_T)<=1/T`, equation (21) gives

\[
 Q_{i,M}(\mu_T)\le Q_{i-1,M+2}(\mu_T)+\frac4T.
\]

Writing `b_T=T^(-1) sum_(t<T)(-1)^(c_t)` and iterating yields

\[
 \boxed{b_T^2\le Q_{-L,2L}(\mu_T)+\frac{4L}{T}}
 \qquad(L\ge1).                                      \tag{22}
\]

Thus an upper bound driving this one finite-cylinder statistic to zero
at a scale `L=o(T)` would suffice for P2. Such a bound is not supplied by
the nonnegative loss identity.

**Conditioning-scale theorem.** For every `T,L>=1` on the actual
singleton trajectory,

\[
 \boxed{Q_{-L,2L}(\mu_T)
       \ge1-\frac{\log_2 T}{L+1}-\frac{2L}{T}.}        \tag{23}
\]

To prove it, put `a=-L` and `q=Q_(a,2L)(mu_T)`. Repeated use of the
finite-time inequality gives

\[
 Q_{a+j,\,2(L-j)}(\mu_T)\le q+\frac{4j}{T}
 \quad(0\le j\le L).
\]

Let r_j be the squared conditional bias of `X_(a+j)` when conditioned
only on `X_(a+j+1),...,X_0`. This is a smaller sigma-algebra, so
`r_j<=q+4j/T`. The binary entropy inequality
`H_b(p)>=4p(1-p)` and the entropy chain rule imply

\[
 \sum_{j=0}^L r_j
 \ge L+1-H_{\mu_T}(X_a,\ldots,X_0)
 \ge L+1-\log_2 T.
\]

The last bound uses only that the empirical measure has at most T
atoms. Conversely,

\[
 \sum_{j=0}^L r_j
 \le (L+1)q+\frac4T\sum_{j=0}^L j
 =(L+1)q+\frac{2L(L+1)}T.
\]

Combining proves (23). One elementary proof of the binary entropy
inequality writes
`1-H_b((1+s)/2)=sum_(n>=1) a_n s^(2n)`, where
`a_n=1/(2 ln(2) n(2n-1))>0` and `sum_n a_n=1`; then
`s^(2n)<=s^2` for `|s|<=1`.

Consequently, if `L/log(T)->infinity` and `L/T->0`, then
`Q_(-L,2L)(mu_T)->1`. Sublinearity alone therefore does not make
(22) useful. If `L=o(T)` and this Q tends to zero, then
necessarily `limsup L/log_2(T)<=1`. This is a necessary scale restriction,
not an upper bound on Q at any logarithmic or smaller scale.

**Exact actual-orbit failure of direct coercivity.** At T=3 the center
samples are `1,1,0`, so `b_T^2=1/9`. Nevertheless `D_(0,2)(mu_3)=0`.
The output right prefixes at times 1,2,3 are `10,01,11`, identifying the
sampled time; both conditional energies in (21) equal one. The positive
control at M=0 has `D_(0,0)(mu_3)=8/9`. Hence no inequality
`D_(0,M)(mu_T)>=c b_T^2` with `c>0` holds at every finite empirical
scale merely because the rows have singleton ancestry. This does not
refute every estimate with an explicit finite-time error.

More generally, for `M>=T`, the output right prefix sees the rightmost
one at each time `1,...,T`, so it identifies the sampled time and
`D_(0,M)(mu_T)=0`. The analogous input prefixes give
`Q_(0,M)(mu_T)=1`. This is the full-tail information issue from section 9;
equation (23) is stronger in that it already applies to finite windows
between logarithmic and linear size.

The same transfer and scale proof hold for Rule 90: replace the sign
factor by `(-1)^(X_(i+1))`. Its singleton center is zero for every t>=1,
so these information identities cannot themselves supply the missing
Rule-30-specific cancellation. Fair iid input gives zero projection
loss, whereas biased iid input can give a positive loss; time invariance
is never silently imposed on either finite input law.

The remaining positive task is an actual-singleton upper estimate on Q
at a logarithmic or smaller conditioning scale, or a different
information quantity that avoids this predictability obstruction.
Neither has been proved. This result constrains the finite-data entropy
route; it does not establish P2.

The independent rational checker and receipt are
`verify_conditioning_scale.py` and `conditioning-scale-verification.json`.
They verify (21), the exact time-error telescope, the T=3 controls, one
nonvacuous power-of-two instance of (23), the fair/biased iid controls,
and the Rule 90 scope control. A nonpermutive constant rule rejects
extension of (21), and an exact two-point law rejects a proposed
2-Lipschitz replacement for the bounded-loss constant 4. Reproduce with:

```sh
uv run --no-project python experiments/rule30/nonstationary-entropy-rigidity/verify_conditioning_scale.py
```
