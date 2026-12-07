# Finite-memory measure rigidity from interaction-width growth

Date: 2026-09-27. **Written all-order theorem, using a published Gibbs
pullback theorem. P1 and P2 remain open.**

The fair Bernoulli measure is the only full-support, spatially stationary
finite-order Markov measure invariant under Rule 30, or under any positive
iterate of Rule 30. This closes the arbitrary-memory classification left
open after the memory-one and memory-two computations in
[the earlier ergodic report](../../../docs/rule30/overnight/RESULTS-ergodic.md).
It does not identify the empirical measures of the singleton orbit.

A stronger statement determines exactly how finite memory can persist:
if a nonuniform full-support stationary Markov measure and its image after
`t` steps both have finite minimal Markov orders, those orders differ by
exactly `2t`, with the input having the larger order. Thus finite memory
cannot persist indefinitely, or reappear at arbitrarily late times, for
any such nonuniform initial measure.

## 1. Comparison and claim card

The P2 mechanisms relevant to the new boundary results have different
unresolved steps:

| Mechanism | Retained scope | Decisive issue |
| --- | --- | --- |
| Temporal energy and sparse ordinary correlations | Developed reductions and finite measurements; the singleton cancellation estimate is open | A uniform signed estimate on the actual center word |
| Coupled spatial potential and current | Exact identity; universal local additive corrections have obstructions | Cancellation of the combined expression on the actual orbit |
| Periodic-boundary reset and synchronization | Uniform theorems for four word families | Reset need not balance signed time sums; the [biased reset control](../p2-reset-current-scope/RESULTS.md) retains the boundary charge |
| Stationary finite-memory measures | Exact classification through memory two; larger memory left open in the retained report | Join the all-width conservation obstruction to Gibbs pullback, rather than extend polynomial elimination |
| Fixed diagonal averages | Exact periodic averages at fixed depth | The center changes depth with time; fixed-depth averaging has no proved uniform transfer |

The finite-memory mechanism is selected here because the retained
interaction-width theorem supplies an all-size hypothesis of an external
theorem. Neither a longer trajectory nor a larger finite rank computation
is needed.

**Exact statement and quantifiers.** For every integer `t>=1` and every
full-support shift-invariant finite-order Markov measure `mu`, if
`nu=(F^t)_*mu` is finite-order Markov, then either both measures are fair
Bernoulli, or their minimal orders satisfy `m(mu)=m(nu)+2t`.

**Domain and retained information.** Measures on the entire binary spatial
full shift; finite memory is spatial Markov memory, not a temporal model
fitted to the singleton center. All transition probabilities are positive.

**Closest results and mathematical difference.** The prior classification
used finite polynomial systems for memory at most two. The
[all-width theorem](../additive-width-growth/RESULTS.md) concerns local
additive functionals on finite configurations. The new interface converts
positive Markov specifications into finite-range Hamiltonians, and Gibbs
pullback into equality of canonical additive functionals.

**Uncertainty and consequences.** The required check is whether the
finite-configuration width theorem controls the entire Hamiltonian of a
Markov measure. Sections 2–4 establish that passage. Success resolves all
finite memory orders but leaves singleton empirical-measure regularity
unproved. Failure would identify a domain mismatch in this interface.

**Smallest decisive tests and controls.** An explicit nonuniform
order-two measure maps to a biased independent measure, testing the
direction and sharpness of the order change. Fair Bernoulli is preserved.
A full-support biased invariant mixture tests the finite-memory assumption;
the identity automaton tests the Rule 30 width hypothesis.

**Scaling condition.** The proof must handle arbitrary order and time;
finite block calculations only audit formulas. No further memory census
is a substitute for the proof.

## 2. Local energies and minimal Markov order

Let `X={0,1}^Z`, let `sigma` be spatial translation, and let `F` be Rule 30.
For a real local function `phi`, define, on finite-support configurations,

```
E_phi(x) = sum_i (phi(sigma^i x)-phi(0)).                 (1)
```

For configurations `x,y` differing at finitely many sites, write

```
H_phi(x,y) = sum_i (phi(sigma^i x)-phi(sigma^i y)).        (2)
```

Both sums are finite. The sign convention in (2) only chooses which
configuration's energy is subtracted. Conditional Gibbs weights are
proportional to the exponential of minus the local energy.

The canonical expansion and width `w(E)` are those in the retained
interaction-width theorem: collect translated Boolean monomials in the
total functional before measuring the largest interaction diameter plus
one. Constants and spatial coboundaries disappear in (1).

**Finite-row to Hamiltonian lemma.** If `E_phi=E_psi` on every finite row,
then `H_phi=H_psi` on every finite-difference pair of infinite rows.

To prove this, put `h=phi-psi` and let `D` contain the sites at which `x`
and `y` differ. Only windows intersecting `D` contribute to `H_h(x,y)`.
Their union is finite. Copy `x,y` on that union into finite rows `x',y'`
and set both rows to zero elsewhere. Then
`H_h(x,y)=H_h(x',y')=E_h(x')-E_h(y')=0`. In particular, `E_phi=0`
is equivalent to a trivial Hamiltonian. This is a locality argument, not
an assumption that the random configurations themselves have finite support.

For a full-support stationary Markov measure of order at most `m`, let
`q(b|a_1...a_m)>0` be its transition probabilities. It is Gibbs for

```
phi(x_0,...,x_m) = -log q(x_m|x_0...x_(m-1)).            (3)
```

Indeed, conditional probabilities inside a finite interval are products
of the transition probabilities whose windows intersect that interval;
the remaining factors cancel. The case `m=0` is an independent measure.
Finite real potentials on the one-dimensional full shift have unique
Gibbs measures, which are positive finite-order Markov measures.

For completeness, the finite-range order bound follows by the transfer
matrix on words of length `w-1`. Give the edge `a_1...a_(w-1)` to
`a_2...a_(w-1)b` weight `exp(-rho(a_1...a_(w-1)b))`, where `rho`
is a density of width `w`. The matrix is primitive. If its positive
right eigenvector is `r` and its Perron eigenvalue is `lambda`, the
transition probability is the edge weight times
`r(next)/(lambda*r(current))`. The positive left and right eigenvectors
give its stationary distribution. Products telescope to the prescribed
Gibbs conditional weights; Perron convergence removes finite boundary
conditions. This also proves uniqueness and an order bound of `w-1`.

**Minimal-order lemma.** For a nonuniform full-support stationary
finite-order Markov measure `mu`, the canonical functional of any local
Gibbs potential is nonzero and

```
m(mu) = w(E_phi)-1.                                     (4)
```

Here nonuniform means different from fair Bernoulli. A potential (3) for
minimal order `m` has canonical width at most `m+1`. Conversely the
canonical interaction expansion of width `w` can be collected into a
translation-invariant density `rho` of literal width `w`, with
`E_rho=E_phi`. The preceding locality lemma gives the same Hamiltonian,
hence the same Gibbs measure, and the transfer matrix gives order at
most `w-1`. These two inequalities prove (4). The zero functional gives
the trivial Hamiltonian, whose conditional distributions on every finite
set are uniform; its unique Gibbs measure is fair Bernoulli.

## 3. The imported theorem and its hypotheses

The external input is Kari and Taati,
[*Statistical Mechanics of Surjective Cellular Automata*, J. Stat. Phys.
160 (2015), 1198–1243](https://doi.org/10.1007/s10955-015-1281-2).
Their Corollary 7 identifies equilibrium measures for a potential pulled
back through a pre-injective onto factor map with preimages of its
equilibrium measures. Their Proposition 8 identifies the Hamiltonians of
summable-variation potentials sharing an equilibrium measure. Local
potentials have summable variations, and here their equilibrium and Gibbs
descriptions coincide. Corollary 10 separately gives conservation of a
Hamiltonian from invariance of a Gibbs measure.

All hypotheses hold here. The binary full shift is a strongly irreducible
shift of finite type. Rule 30 is onto: every prescribed finite output
word has four input preimages, one for each choice of the two rightmost
input bits, by leftward back-solving. Compactness gives surjectivity on
the infinite full shift. It is pre-injective: if two rows differ at
finitely many sites and `j` is their rightmost difference, their images
differ at `j+1`, because the other two inputs there agree and Rule 30 is
permutive in the left input. These properties hold for every `F^t`.
All potentials used below are real and local. Reversibility,
bipermutivity, and strong transitivity are not assumed.

The equilibrium pullback also has a direct check in this setting. Under
any spatially stationary input measure, a length-`n` output block and
two extra input bits reconstruct the length-`n+2` input block. Thus its
conditional entropy is at most two bits, and input and output spatial
entropy rates agree. Surjectivity gives a stationary preimage of every
stationary measure, by first lifting the measure and then averaging
its spatial translates. Consequently the variational pressures of `g`
and `g o F^t` agree, and
`h(mu)-mu(g o F^t)=h((F^t)_*mu)-((F^t)_*mu)(g)`.
Attainment of the pressure on either side is equivalent. This checks
the specialized pullback used here without an assumption of mixing or
convergence under Rule 30.

## 4. Exact order change and all-order invariant classification

**Markov order theorem.** Suppose `mu` and `nu=(F^t)_*mu` are full-support
shift-invariant finite-order Markov measures, with `t>=1`. If either is
fair Bernoulli, both are. Otherwise

```
m(mu) = m(nu)+2t.                                       (5)
```

Choose local Gibbs potentials `phi` for `mu` and `psi` for `nu`.
Gibbs pullback makes `mu` an equilibrium measure for `psi o F^t` as
well as for `phi`. Equality of Hamiltonians therefore gives

```
E_phi(x) = E_(psi o F^t)(x) = E_psi(F^t x).              (6)
```

The second equality uses `F(0)=0` and spatial translation covariance.
The retained width theorem over the real numbers says, for every
nonzero such functional,

```
w(E o F^t) = w(E)+2t.                                   (7)
```

Its width-one exception for coefficients of order two is absent over
the reals. Equations (4), (6), and (7) prove (5). If `nu` is fair,
choose `psi` constant; (6) gives `E_phi=0`, so `mu` is fair. Fair
Bernoulli is preserved by `F`: each output word of length `n` has four
preimages of length `n+2`, each of probability `2^(-n-2)`. This also
settles the case in which `mu` is fair.

**All-order invariant corollary.** For every `t>=1`, the only
full-support spatially stationary finite-order Markov measure invariant
under `F^t` is fair Bernoulli. In particular there is no nonuniform
finite cycle of such measures under `F`.

An invariant nonuniform measure would make (5) read `m=m+2t`. A cycle
would make any of its members invariant under a positive iterate. This
resolves all memory orders simultaneously, including the previously
unresolved memory-three target; it is not an extension of its numerical
or symbolic census.

**Finite-memory escape corollary.** If `mu` is nonuniform with minimal
order `m`, then `(F^t)_*mu` is not a finite-order Markov measure for any
integer `t>m/2`. More generally, at any time at which an image is
finite-order Markov, its minimal order is exactly `m-2t`.

The claim permits non-Markov images before this bound. It does not
assert that a finite-order image exists at every earlier time. Full
support and spatial stationarity of every image are automatic from
surjectivity, continuity, and translation covariance.

**Unique stationary preimage theorem.** Every full-support stationary
finite-order Markov measure `nu` has exactly one spatially stationary
preimage under `F^t`. If `nu` is nonfair of minimal order `m`, that
preimage is full-support Markov of minimal order `m+2t`. If `nu` is
fair, its only stationary preimage is fair.

To see both existence and uniqueness, choose a local Gibbs potential
`psi` for `nu`. The unique equilibrium measure for the local potential
`psi o F^t` is a positive finite-order Markov measure. Pullback makes
its image the unique equilibrium measure for `psi`, namely `nu`.
Conversely every stationary preimage, whether initially assumed
Markov or not, is an equilibrium measure for `psi o F^t`, and so is
this same measure. The order formula follows from (4) and (7). This
statement classifies preimages among stationary probability measures;
it does not assert injectivity on individual configurations.

## 5. Sharp positive control: order two becomes independent

**Biased-image control.** Fix `0<p<1`, `p!=1/2`. Define an order-two
Markov measure by

```
q(1|00)=p,    q(1|01)=q(1|10)=q(1|11)=1-p,
pi(00)=pi(01)=pi(10)=p/(1+2p),
pi(11)=(1-p)/(1+2p).                                    (8)
```

Its Rule 30 image is exactly the independent Bernoulli measure with
one probability `p`. Thus the order drop by two can occur.

Here is an all-length verification independent of the Gibbs pullback
theorem. Put `r(00)=r(01)=r(10)=p`, `r(11)=1-p`, and
`b_p(0)=1-p`, `b_p(1)=p`. The eight local cases give

```
q(c|ab) = b_p(f(a,b,c))*r(bc)/r(ab).                     (9)
```

The displayed `pi=r/(1+2p)` is stationary, since for each pair `bc`
the sum over `a` of `b_p(f(a,b,c))` is one. A preimage word of length
`n+2` producing output word `y` has probability

```
r(last pair)/(1+2p) * product_(i<n) b_p(y_i).            (10)
```

There is exactly one such preimage for each last pair. Summing (10)
over the four pairs proves the product distribution for every `n`.
The input has minimal order two: contexts `00` and `10` have the same
last symbol but different next-one probabilities. Its one density is
`1/(1+2p)`, while the output one density is `p`.

The persistence bound is sharp at every even order. Given this biased
independent measure with single-site potential `psi`, the unique Gibbs
measure for `psi o F^t` has minimal order `2t` by (7) and (4), and
its time-`t` image is the given independent measure by Gibbs pullback.
At time `t+1` its image has no finite Markov order by the escape theorem.

## 6. Essential controls and the exact remaining P2 obligation

**Full-support invariant control.** For any `0<theta<1`, let

```
mu_theta = theta*Bernoulli(1/2) + (1-theta)*delta_(all zero).
```

This measure is invariant under Rule 30 and spatial translation, has
full support, and has one density `theta/2`, which is not one-half.
It has no finite Markov order. Indeed

```
mu_theta(X_k=1 | X_0...X_(k-1)=0^k)
  = theta*2^(-k-1)/(1-theta+theta*2^(-k)),                (11)
```

which strictly decreases with `k`. For a stationary Markov measure of
finite order `m`, these conditionals would be constant for `k>=m`.
Thus full support cannot replace finite memory in the invariant
corollary. This mixture is not claimed to be a singleton empirical
limit or spatially ergodic.

The equal mixture of the two fixed checkerboards is an invariant
spatially stationary order-one measure without full support. The
identity automaton preserves every biased independent measure and
does not have strict interaction-width growth. Rule 210 satisfies
the retained width theorem too, so the same finite-memory rigidity
holds for it, while its singleton center has density zero by the
[proved Rule 210 control](../additive-width-growth/CONTROL-210.md).
These controls prevent an inference from this classification alone to
singleton density.

For the actual singleton rows `y_t=F^t(delta_0)`, set

```
eta_N = (1/N)*sum_(t<N) delta_(y_t).                     (12)
```

Every weak limit is `F`-invariant: for every continuous `g`,
`eta_N(g o F-g)=(g(y_N)-g(y_0))/N`. P2 asks whether all such limit
measures assign probability one-half to `x_0=1`. The new corollary
would imply this if each limit were a full-support spatially stationary
finite-order Markov measure. None of spatial stationarity, full support,
or finite Markov order is supplied by temporal averaging alone. Memory
need not have one common finite bound across limits for the corollary
to apply, but it must be finite at each limit. Establishing that
regularity would be a stronger seed statement than P2 requires.

The proved consequence is closure of the invariant finite-memory
classification and an exact obstruction to persistent finite-memory
models. It supplies no bound on the singleton discrepancy
`sum_(t<N)(c_t-1/2)`, no seed genericity theorem, and no P1 conclusion.
The next seed-level question is a property of the actual empirical
limits or a direct signed-cancellation estimate, not another finite
memory elimination.

## 7. Verification and reproduction

The proof is written mathematics using the explicitly stated published
results and the retained all-width theorem; no new Lean claim is made.
The independent [checker](verify_controls.py) uses exact rational
arithmetic and numbered Rule 30 truth-table evaluation. It verifies the
eight telescoping identities, stationary pair probabilities, all image
cylinders through length eight for three biased rational parameters,
fair Bernoulli, the full-support mixture conditionals, and the identity
and checkerboard controls. It rejects the incorrect assertion that the
order-two input of (8) is already independent. Those finite checks do
not establish (5); its arbitrary-order proof is in sections 2–4.

```
uv run --no-project python experiments/rule30/markov-gibbs-rigidity/verify_controls.py
```

The saved [receipt](verification.json) fingerprints the report, checker,
and retained width proof. No singleton trajectory horizon was extended.
