# Ergodic biased boundary laws and the scope of two proposed bridges

Date: 2026-09-27. Written proofs; the finite controls are separate from
the existence and entropy arguments.

The biased invariant family can be chosen ergodic for ordinary Rule 30.
This strengthens the counterexample to nonstationary uniform-nonnull
rigidity. It does not prove uniqueness of the driven stationary law,
mixing, or an isomorphism with its iid boundary process. An exact
singleton calculation also shows why finite empirical majority labels
cannot be passed directly to the labels of a nonnull limiting law.

## 1. Claim card and retained inputs

**Exact target.** Strengthen the full-line counterfamily of
[the main report, Section 8](RESULTS.md#8-uniform-nonnullness-alone-does-not-classify-nonstationary-invariant-laws)
to ordinary F-ergodicity, while retaining the common reverse nonnullness,
full support, and biased iid temporal column. The parameter is every
`0<p<1`; the nonfair examples require `p!=1/2`.

**Mechanism and distinction.** Choose an extreme invariant law of the
boundary-driven Markov kernel, then transfer path ergodicity through the
exact left reconstruction. The stationary-state existence proof and the
fresh-bit lemma are already retained. This uses no asymptotic coalescence
of different right rows. The closest independent input is the
[constant-one capture theorem](../one-way-rise-wave/RESULTS-PERIODIC-DRIVE-INVASION.md#2-uniform-capture-by-a-constant-one-wall);
Section 3 explains precisely why its direct coupling-from-the-past
application is insufficient.

**Duplicate and scope audit.** Catalog-wide searches for coupling from
the past, finitary coding, Bernoulli isomorphism, boundary uniqueness,
and mixing did not locate this ergodic choice of the boundary family.
The Markov extremality theorem is standard and attributed below. The
empirical-label calculation reuses the exact right-edge conditioning
profile in
[the nonstationary entropy report, Section 9](../nonstationary-entropy-rigidity/RESULTS.md#9-the-entire-finite-empirical-entropy-profile);
it tests a new proposed passage from those empirical labels to limiting
labels, rather than asserting new finite empirical entropy growth.

**Decisive checks.** The augmented kernel must have exactly the expected
product invariant laws; otherwise an extreme right-row law would not
automatically make the driven path ergodic. The empirical calculation
must retain the `T=2`, `i=1` tie. The past-run estimate must include the
time between capture and observation. No larger trajectory census is
needed for any of these claims.

## 2. An ordinary-ergodic choice of the nonfair family

**Theorem.** For every `0<p<1`, the construction in the main report can
be made with a law `mu_p` that is ergodic under ordinary Rule 30 `F`.
It retains full support and, at every integer site,

```text
min(p,1-p) <= P(X_i=1 | X_j:j>i) <= max(p,1-p)   almost surely.
```

Its temporal column at `-1` is iid Bernoulli(`p`). Spatial translation
places that column at the center if desired. For `p!=1/2`, the law is
nonfair and spatially nonstationary; its reverse kernel immediately
right of the prescribed column has no continuous version. Its
transported label field is iid Bernoulli(`max(p,1-p)`), as before.
Thus ordinary F-ergodicity does not repair the nonstationary
uniform-nonnull rigidity claim.

**Proof.** Let `Omega_+={0,1}^{N_0}` and retain the continuous maps
`H_0,H_1` of the main report. The right-row Markov kernel is

```text
K(r,dr')=(1-p) delta_(H_0(r))(dr') + p delta_(H_1(r))(dr').
```

Its invariant probability measures form a nonempty compact convex set:
existence follows from the retained Cesaro construction, and the Feller
property makes the invariance condition closed under weak convergence.
Choose an extreme point `pi` of that set. Existence of an extreme point
uses only compact convexity. Concretely, one may successively maximize
the integrals of a countable list of cylinder functions separating
probability measures. The nested maximizing faces have a nonempty
intersection consisting of one measure, which is extreme.

Keep the fresh boundary bit as part of the state. On the compact Polish
space `Omega_+ x {0,1}`, use the augmented transition kernel

```text
P((r,b),dr' db')=delta_(H_b(r))(dr') Bern_p(db').          (1)
```

After every transition the new bit `b'` is independent of the new row
`r'`. Consequently the invariant laws of (1) are exactly
`pi' x Bern_p`, where `pi'` is invariant for `K`. The correspondence is
affine and preserves extreme points. In particular `pi x Bern_p` is
extreme for (1).

For Markov kernels on Polish spaces, extremal invariant probabilities
are precisely the ergodic invariant probabilities; see
[Hairer, Definition 4.1 and Theorem 5.1](https://www.hairer.org/notes/Imperial.pdf#page=8),
where ergodicity is explicitly defined for the stationary path shift
and Section 5 treats two-sided discrete-time paths.
All hypotheses have been matched here: the state space is compact
Polish, (1) is a Borel Feller kernel, and the selected probability is
invariant and extreme.

The corresponding two-sided stationary Markov path is ergodic under
time shift. A direct verification records the path-level implication.
Let `A` be a shift-invariant path event. By approximating its indicator
with finite-coordinate functions and translating those functions far
into the future, `A` is measurable, modulo null sets, from the future
after every time `n`. If `Y_n` denotes the augmented state, the Markov
property therefore gives

```text
E[1_A | Y_j:j<=n]=f(Y_n),
f(y)=P(A | Y_0=y).
```

The left-hand side is a bounded martingale in `n`, while stationarity
makes its second moment constant. Its successive increments therefore
have zero squared expectation. Martingale convergence as `n` tends
to infinity yields `1_A=f(Y_0)`. A nontrivial event `A` would split
the invariant state law into its two normalized restrictions, each
still invariant, contradicting extremality. Hence `P(A)` is zero or
one.

Indeed, `A` is measurable from `Y_0`, so conditioning on it does not
alter the conditional transition kernel given `Y_0`. For every bounded
test function `phi`, time invariance of `A` gives
`E[1_A phi(Y_1)]=E[1_A phi(Y_0)]`, which is the invariance identity
for the restricted state law.

The left-column reconstruction in the main report is a measurable
factor of this two-sided path and commutes with time translation.
Therefore its time-zero full-line law is F-ergodic. The earlier
fresh-noise proof works for every stationary `pi`, including the
chosen extreme one, so all stated nonnullness, support, label, and
bias conclusions are retained. No conditional independence is being
assumed to survive an arbitrary ergodic decomposition of full-line
measures: the extreme law was selected before constructing the fresh
Markov innovations.

The iid temporal column is a factor of the resulting F-system, so
its Kolmogorov-Sinai entropy is at least `H_b(p)`. An equality with
`H_b(p)` has not been proved for the full F-system. In particular,
ergodicity here does not stand for mixing, a unique driven stationary
law, finitary coding from boundary noise alone, or a Bernoulli
isomorphism. At `p=1/2` the construction gives the fair law, whose
majority labels are all zero. None of these measures is identified
with a singleton empirical limit.

## 3. The age requirement in a one-run coupling certificate

The retained capture theorem forces the first `2k` right cells to
`(01)^k` after `9k` consecutive boundary ones, uniformly over the
initial infinite right row. A known prefix of length `D` determines
at least the first `D-a` cells after a further `a` updates with any
specified common boundary drive, by the radius-one light cone.

Fix a target width `m>=1` at time zero. A one-run ending `a>=0`
updates before time zero supplies this particular sufficient
certificate if its length is at least

```text
ell_m(a)=9 ceil((m+a)/2).                               (2)
```

The ending update uses boundary bit `xi_(-a-1)`; the required block
is `xi_(-a-ell_m(a)),...,xi_(-a-1)`. For iid Bernoulli(`p`) drive, the
probability that at least one such certificate occurs is at most

```text
sum_(a>=0) p^(9 ceil((m+a)/2))
 = p^(9k)(1+p^9)/(1-p^9),       m=2k,
 = 2p^(9(k+1))/(1-p^9),         m=2k+1.                (3)
```

These bounds tend to zero with `m` for every fixed `p<1`. For example,
at `p=1/2`, `m=1`, the bound is `2/511`, strictly below one. Although
iid drive almost surely has arbitrarily long one-runs in its infinite
past, their existence alone does not satisfy the age-dependent
requirement (2).

This calculation concerns only the stated constant-run-plus-light-cone
certificate. Absence of this certificate is not a pair of uncoalesced
Rule 30 trajectories and does not disprove a different coupling,
uniqueness theorem, or finitary representation. Those stronger
statements remain unresolved by this argument. They are unnecessary
for the ergodic counterfamily in Section 2.

## 4. Singleton empirical labels do not pass to limiting labels

Let `x(t)=F^t(delta_0)` and
`mu_T=T^(-1) sum_(0<=t<T) delta_(x(t))`. Define its full-right-future
conditional kernels `g_i^(T)` on the fibers that actually occur, then
define the selected-symbol probabilities and majority labels
`L_i^(T)` exactly as in the main report. Values on null fibers play
no role. These are the kernels of `mu_T`, not finite-window
approximations to a different law's kernels.

**Exact label law.** For `T>=2`, the label row of the sample at time
`t<T` is all ones except for one zero at

```text
i=max(t,1).                                             (4)
```

For `T=1` every label is one. In particular, if `W` is any fixed finite
set of spatial sites and `T>=2`,

```text
P_(mu_T)(some label in W differs from one)
 = ( |W intersect {2,...,T-1}| + 2*1_{1 in W} )/T.       (5)
```

**Proof.** The rightmost occupied site of `x(t)` is exactly `t`.
If the strict future to the right of site `i` contains a one, that
rightmost one identifies the sample time uniquely. The selected
conditional probability is then one. If `0<=i<T` and the strict
future is all zero, its possible times are exactly `0,...,i`.
Among these samples the bit at `i` is one only at `t=i`. Thus

```text
g_i^(T)(0^infinity)=1/(i+1).
```

At `i=0` the selected symbol still has probability one. At `i=1`,
both possible samples have selected probability `1/2`, so both have
zero label. For `i>=2`, only the sample `t=i` has selected probability
less than `1/2`; earlier samples select probability `i/(i+1)>1/2`.
Sites `i<0` always identify time from the right edge, while sites
`i>=T` are deterministically zero. These cases prove (4) and (5).
The calculation also holds for the Rule 90 singleton as a scope
control: only the occupied ballistic right edge is used.

Consequently the laws of the empirical label fields converge weakly
to the all-one point mass. But for any law `mu` whose own reverse
kernels obey `epsilon<=g_i<=1-epsilon`, its own labels satisfy

```text
P_mu(L_i=0 | X_j:j>i)
 = min(g_i,1-g_i)                 if g_i!=1/2,
 = 1                             if g_i=1/2,
P_mu(L_i=0)>=epsilon.                                  (6)
```

Thus, if a subsequence of the singleton empirical measures converges
to such a `mu`, its empirical label laws cannot converge to the
kernel-defined label law of `mu`, even at one fixed site. Strict
nonnullness without a common epsilon likewise makes the right-hand
side's expectation positive. In the fair case, the limiting law's
own labels are all zero, opposite to the limit of the empirical
labels.

This proves a precise failure of the proposed finite-ancestry label
passage. It supplies no conclusion about whether the actual limits
are nonnull or fair. Finite-window labels with limits taken in the
correct order remain a different question, subject to the retained
[conditioning-scale barrier](../nonstationary-entropy-rigidity/RESULTS.md#12-a-logarithmic-conditioning-barrier-for-finite-empirical-measures).

## 5. Reproduction and proof scope

The independent finite controls are
[`verify_boundary_scope.py`](verify_boundary_scope.py), with saved
receipt [`boundary-scope-verification.json`](boundary-scope-verification.json).
They group actual singleton rows by their full right futures to check
(4)--(5), include the fair special case of (6) and Rule 90 controls, and evaluate
the exact geometric sums in (3). They do not construct the extreme
invariant measure or certify infinite mixing or entropy from finite
samples. The ergodic existence theorem uses the written Markov proof;
the empirical and certificate bounds have all-length proofs above.

```sh
uv run --no-project python experiments/rule30/conditional-entropy-rigidity/verify_boundary_scope.py
```
