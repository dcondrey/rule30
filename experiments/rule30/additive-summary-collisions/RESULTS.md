# Equal-summary collisions exclude nonlinear additive-statistic closure

Date: 2026-09-26. Written uniform proof. P1, P2, and P3 remain open.

## 1. Comparison of mechanisms and the selected question

The following comparison concerns mathematical mechanisms, not the number
of catalog records. Catalog searches covered all prize routes, including
ancestry, equal traces, spectral measures, dyadic differences, generating
functions, automatic sequences, conservation laws, nonlinear closure,
separated blocks, and pattern counts.

| Mechanism | Established scope | Candidate argument and exact gap | Decisive next result |
|---|---|---|---|
| Actual-origin trace rigidity | Restricted formulation; sharp right-tail/ancestry fibers proved | Recover enough of the right tail from equal center traces, then invoke ancestry rigidity. An infinite mask difference remains uncontrolled. | A right-tail implication preserving the actual onset and fixed lag would reach all-period P1. More finite-prefix collisions do not supply it. |
| Arbitrary-period symbolic reconstruction | Deeply investigated, especially at period two; general periods remain open | A periodic center must force an adjacent periodic column. The driven half is not known to settle, and finite searches do not disprove settling. | A uniform compatible-tail theorem; a small-period test cannot remove arbitrary onset or period. |
| Temporal correlations | Analytic bridge developed; singleton estimate open | Signed aggregate cancellation over dyadic differences would imply P2. The retained finite correlation sweeps do not bound a limit. | A dynamical signed estimate; replacing the aggregate nonpositive bound by o(m^2) is an immediate weakening, not new cancellation. |
| Coupled potential and current | Exact identity developed; universal additive conservation excluded at all widths | Estimate the combined potential/current expression on the singleton orbit. A bounded-window conservation search cannot help: the all-width theorem already covers it. | An orbit-specific inequality using both terms, or an exact obstruction to a proposed closed summary. |
| Constructible binary-index summaries | Exact supplied-control operations developed; construction open | Retain ordered controls under binary extension with all work charged. Rise-only summaries collide; generic state counts do not give P3. | An all-n extension with a construction-cost bound, not another supplied-object shortcut. |
| Nonlinear dynamics of whole-row motif sums | Linear/affine closure excluded; arbitrary nonlinear update not located in the catalog in this general form | Convert the interaction-width witness into an actual equal-summary pair by separated copies. | The theorem below decides this universal representation class at arbitrary width and fixed ancestry. |
| Structural lower bounds | Restricted machines and finite residuals studied | Prove an infinite distinguishable family in a model that every permitted exact algorithm must use. The latter reduction is absent. | A valid model reduction; degree or width growth alone is insufficient. |

The selected proof question joins the retained interaction-width theorem
to separated-block assembly. It resolves a specific open escape from a
universal summary obstruction. It does not rule out the broader spatial
or constructive route: singleton-specific summaries need not admit
separated copies. The [claim card](SCOPE.md) states the controls and limits.

## 2. The collision theorem

Let Fin be the binary configurations of finite support on Z, including
the zero row. Let G be any abelian group. A local additive functional E
has its canonical, background-normalized expansion

    E(x) = sum_(i,S) c_(i,S) product_(s in S) x_(i+s),
    min S=0, S nonempty, max S < m.

Only finitely many summands are nonzero on each finite row. Assume that
the coefficients have a common finite period p>=1 in i. Write w(E) for
the largest interaction width with a nonzero coefficient. Equal terms
and spatial coboundaries are collected before assigning this width.

**Collision theorem.** If E is not identically zero, there are nonzero
finite rows y,z, with the same support endpoints if desired, such that

    E(y)=E(z),                 E(Fy) != E(Fz).                 (1)

Consequently there is no map H, of any regularity or computational
complexity, with E(Fx)=H(E(x)) for every finite x. This holds for vector
values, finite groups, real values, and complex values. Constants in
an encoding can be subtracted before applying the statement.

**Proof.** The retained [interaction-width theorem](../additive-width-growth/RESULTS.md)
provides four rows x_ab, a,b in {0,1}, that differ only at two selected
outer sites, such that

    E(x_11)+E(x_00)-E(x_10)-E(x_01)=0,
    E(Fx_11)+E(Fx_00)-E(Fx_10)-E(Fx_01)=g != 0.          (2)

For width m>=2, the outer sites are separated by m+1. The zero input
mixed difference follows from width m, and back-solving the interior
makes the output mixed difference a nonzero widest coefficient or its
negative. At width one, the retained two branches give g=-2c_i when
some 2c_i is nonzero, and g=-c_i when all coefficients have order at
most two. Thus (2) covers every abelian group, including torsion.

Choose an interval [A,B] containing all four supports. Both E and E o F
have bounded interaction width, at most w(E)+2. Choose L divisible by p
such that

    L-(B-A) >= w(E)+2.

No monomial in either functional can meet both [A,B] and its translate
by L. Coefficient periodicity gives E(tau_L x)=E(x), and F commutes
with translation. Hence the two rows

    y = x_11 union tau_L(x_00),
    z = x_10 union tau_L(x_01)

have input difference zero and output difference g, by (2). The unions
are disjoint. This proves (1) without supposing that H is additive.

If common support endpoints or nonzero rows are required, add the same
two singleton blocks to y and z, one beyond each end, at distance at
least w(E)+2 from their existing supports. Locality makes their
contributions to E and E o F identical on both sides. These added cells
are the common support endpoints. QED.

The proof is constructive from the canonical coefficients. It does not
assume that the image of E is a vector space or that an arbitrary H is
continuous, measurable, linear, or affine. For vector statistics choose
a widest nonzero coefficient in the product group; the mixed input
difference vanishes in every coordinate.

## 3. Fixed finite history and finite ancestry do not repair it

**History theorem.** Let E be as above and nonzero. For every T>=0 and
q>=1 there are nonzero finite seeds u,v such that

    E(F^(T+j)u)=E(F^(T+j)v)       for 0<=j<q,
    E(F^(T+q)u) != E(F^(T+q)v).                         (3)

The seeds can have the same support endpoints. Consequently the two
rows at time T also have equal endpoints and at least T finite
predecessor steps. There is no universal next-value predictor from q
successive E-values, even after a fixed warm-up or when restricted to
rows with any fixed minimum finite ancestry.

**Proof.** Form the product-group functional

    V(x)=(E(F^T x),...,E(F^(T+q-1)x)).

Each component is local additive with period p. The interaction-width
theorem implies E o F^T is nonzero, so V is nonzero. Apply (1) to V.
Then V(u)=V(v), but V(Fu) != V(Fv). The first q-1 components of the
latter comparison already agree by V(u)=V(v). Only the last can
differ, giving (3). Common endpoints are supplied by the last paragraph
of the collision proof. Under Rule 30 each endpoint expands by one
at every step, so they still agree at time T. QED.

For fixed-time sampling replace F by F^k, k>=1. Width strictly increases
under F^k. A widest nonzero mixed endpoint difference of E o F^k, at
distance greater than w(E)-1, has zero input mixed difference for E.
Separated assembly gives the same collision, and the product-history
argument applies. A fixed phase clock cannot distinguish the two
histories: they are compared at the same times.

This is a universal finite-origin statement with arbitrarily deep fixed
ancestry, not a singleton-origin statement. The construction does not
make the ancestral-core deficit zero. It does not contradict the
[right-half rigidity theorem](../finite-ancestry-tail/RESULTS.md), whose
hypotheses include the complete actual right half and an ancestry depth
that scales with the prescribed support width.

## 4. Exponentially many distinguishable temporal words

**Temporal distinguishability theorem.** For every N>=0, the words

    (E(x),E(Fx),...,E(F^N x)),       x in Fin,

take at least 2^(N+1) distinct values. A universal autonomous model
emitting E therefore requires at least 2^(N+1) initial states to cover
that horizon. No finite-state model can emit a nonzero periodic local
additive functional on all finite seeds, even with a nonlinear,
nonlocal state encoding.

**Proof.** Choose A_0,B_0 with E(A_0) != E(B_0). For j=1,...,N,
apply (3) with T=0,q=j to obtain A_j,B_j whose observations agree
before j and differ at j. Put one choice from each pair into its own
spatial slot. Make every slot displacement divisible by p, and separate
all possible slot supports by at least w(E)+2N. Then E o F^t is
additive across slots for 0<=t<=N.

Two distinct choice strings have a first differing index j. Earlier
slots are equal. Later slots contribute equal values at time j. The
j-th slot contributes a nonzero difference. Thus the 2^(N+1) choices
have pairwise distinct temporal words. The state-count conclusion
follows because one deterministic state has only one future output
word. QED.

This generalizes the separation argument behind the retained parity
word theorem; it does not repeat or improve that theorem's sharper
prescription of every binary parity word with at most 2N+1 ones.
The present result covers arbitrary nonzero E and does not claim that
every G-valued word is realizable. In particular population counts
are nonnegative, despite G=Z allowing negative elements.

## 5. Exact controls and consequences for the prize routes

**Periodic weights are essential.** E(x)=sum_i 2^i x_i on finite rows
is a width-one, nonperiodically weighted real-valued functional. It is
injective: the largest differing bit outweighs the sum of the finitely
many smaller differing bits. Thus H(E(x))=E(Fx) is well-defined on
its image. The theorem cannot be extended to arbitrary spatial weights
by citing the stronger weight scope of the interaction-width theorem.

**An additive encoding is essential.** The predicate that a row is
nonempty is a nonlinear function of its population and is invariant
under Rule 30, since nonzero finite rows have expanding endpoints.
It is a nontrivial finite-state factor. The theorem excludes nonlinear
updates of a nonzero additive encoding; it does not exclude every
nonlinear function of additive statistics.

**The local rule is essential.** Rule 150 conserves total population
modulo two, so E(Fx)=E(x) for that nonzero additive E. This is the
width-one torsion control. The Rule 210 control in the retained report
has strict width growth and hence also satisfies the collision theorem,
while its singleton center is eventually zero. The new theorem, like
its premise, cannot alone establish singleton aperiodicity.

The result rules out repairing a universal fixed-width motif-count
summary merely by making its update nonlinear, retaining finitely many
past values, or requiring any fixed finite ancestry. This applies to
the universal summary subproblem appearing in constructive P3 and to
autonomous closures proposed for the P2 spatial current. Actual
ordered controls, nonadditive encodings, growing windows, and
singleton-specific identities remain distinct possibilities.

The surviving positive obligation is precise: construct a summary on
actual singleton iterates that preserves the ordered boundary data,
prove both binary-index extensions, and charge its construction. The
disjoint-union argument is unavailable on that orbit. No computational
work lower bound, singleton correlation estimate, or period exclusion
follows from the universal collision theorem.

## 6. Verification

The unbounded statements are the written proofs above, using the retained
all-width interaction theorem. Finite construction controls and their
scope are specified in [SCOPE.md](SCOPE.md). They are not an exhaustive
certificate over widths or seeds.

[`build_collisions.py`](build_collisions.py) reuses the retained four-row
witness constructor, assembles separated blocks, and writes
[`collisions.json`](collisions.json). For the history controls it derives
the pulled-back local densities by an exact Boolean-cube expansion.
[`verify_collisions.py`](verify_collisions.py) imports no constructor:
it independently evaluates the supplied observables and evolves the rows
with the packed integer Rule 30 identity. It checks the history examples
against direct trajectories of the original observable, rather than only
against the expanded densities.

The [verification receipt](verification.json) records nine equal-summary
collision cases: integer population, parity, order-two coefficients in
Z/4Z, a canceled leading interaction, all seven nonempty width-three
monomial counts together, a vector with period-three weights, a width-37
density, and two finite-history examples. The largest seed span among
these fixed cases is 194. For the integer population history the two
trajectories are

    4,12,12,24,16,34
    4,12,12,24,16,36.

They have the same endpoints and agree over the three observations at
times 2,3,4, while their next values differ. The parity history gives
`000001` and `000000`. These are witnesses, not singleton trajectories.
The separate adjacent-pair-parity construction gives 32 distinct words
through time four, testing the triangular temporal-word assembly on an
observable different from total row parity.

The checker also verifies zero spatial-coboundary values, equal
successors under the Rule 150 parity control, different initial values
under nonperiodic place-value weights, preservation of the nonempty-row
predicate, and rejection of an altered purported successor value.
Source and artifact fingerprints are recorded in the receipt. No Lean
formalization of the collision, history, or word-count theorems is claimed.

    uv run --no-project python experiments/rule30/additive-summary-collisions/build_collisions.py
    uv run --no-project python experiments/rule30/additive-summary-collisions/verify_collisions.py

The exact remaining prize-facing quantifier is the restriction to
`F^n({0})`: no collision constructed here lies in that specified family
by proof. A next investigation should retain actual ordered boundary
controls and the cost of their construction; increasing the number of
motif counts or past samples cannot repair the universal class just
excluded.
