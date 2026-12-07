# Which ML and physics connections have a proof obligation here?

Date: 2026-09-13. **Method assessment, not a new mortality result.** The
general cumulative count and repeat bounds remain unproved. This note
identifies exact mathematical interfaces for suggested methods and checks
them against previous failures. No model training, original census, or
paid/GPU computation was performed.

## 1. Graphical models give the exact counting object

Fix original length r and a chronological tape alpha of length N. Introduce
the two bits a_i^t,b_i^t of every cell on rows t=0,...,N, with row t having
length r+t. On each of the r+t original cells of an update, impose

```
b_i^(t+1) = b_(i-1)^(t+1) XOR (a_(i-1)^t OR b_i^t),
a_i^(t+1) = a_(i-1)^(t+1) XOR (b_i^(t+1) OR a_i^t).
```

All negative-index boundary bits are zero. Pin a_0^0=1. At row t's last
bulk output, require

```
a_(r+t-1)^(t+1) = b_(r+t-1)^(t+1) = alpha_(t+1),
```

and pin the appended cell to `(1,1-alpha_(t+1))`.

Let every constraint be a factor f taking value one when it holds and zero
otherwise. Then the exact partition function is

```
G = |C_r(alpha)| = SUM_(all row assignments) PRODUCT_f f.
```

**Reason.** The local scan and births determine each later row uniquely
from the original. Each successful original contributes exactly one complete
assignment. An original failing any guard or emitting another tape
contributes zero. Thus no latent multiplicity or independence assumption is
introduced.

For the probability version, only the 2r-1 original free bits receive
independent prior weight 1/2. Intermediate rows and born bits receive no
fresh random prior: they are deterministically constrained latent variables.
Dividing the displayed partition function by 2^(2r-1) gives the desired
probability. A fresh factor 1/2 per birth or per repeat would fabricate the
missing bound.

This is the useful connection to factor graphs, conditional graphical
models, hard-constraint energy models, and tensor contraction. The existing
guarded BDD and fixed-depth transfer constructions already perform exact
forms of this elimination. Merely calling them an energy model adds no
inequality.

The general framework is described in
[Kschischang, Frey and Loeliger, Factor Graphs and the Sum-Product Algorithm](https://www.isiweb.ee.ethz.ch/papers/arch/aloe-2001-1.pdf).
The displayed Rule 30 factorization is an application of the supplied exact
Z rule, not a result claimed in that paper.

## 2. The useful inference output is a certified bound

Ordinary approximate messages need not bound G in the required direction.
[Expectation propagation](https://tminka.github.io/papers/ep/) approximates
beliefs; it is not by itself an upper certificate for this count.
[Wainwright, Jaakkola and Willsky](https://people.csail.mit.edu/tommi/papers/WaiJaaWil05_Upper.pdf)
provide a relevant alternative: variational upper bounds on log partition
functions. Applying such a method to this hard-constraint, growing graph
and obtaining a uniform repeat rate remain separate tasks. Its published
guarantee is not a theorem about Rule 30.

A direct exact certificate is possible in principle. Choose an elimination
tree, retaining every shared variable in the corresponding separator.
For each separator assignment, require a proposed nonnegative parent
message to dominate the exact local sum of factor times child-message
products. Induction up the tree then bounds the true partition function.
If the certified root value is at most

```
c * 2^(2r-1-epsilon*D),
```

it proves the target for that instance. A general result requires a finite
parametrized message family whose inequalities and final bound are proved
for arbitrary lengths and depths. Rational or rigorously bounded arithmetic
must validate the proposed inequalities. A numerical fit or rounded message
table does not supply that proof.

For a lower ancestor bound, there is a different exact variational identity:

```
log2(G) = max H(Q), over distributions Q supported inside C_r(alpha).
```

It follows because the uniform distribution maximizes entropy on a finite
set. A valid, explicitly supported distribution with sufficiently large
entropy would therefore help the lower route. The recent
[three-update block family](../RESULTS-other/RESULTS-split-encoder-obstruction.md) is an
example of a certified support construction. Approximate validity of its
support would not suffice.

## 3. A stationary spatial energy is obstructed

The established [spatial transition graph](../RESULTS-other/RESULTS-history-transfer-mixing.md)
at each fixed temporal depth is finite, strongly connected and regular in
both directions. Its normalized transition matrix P is irreducible and
doubly stochastic.

Consequently any real h satisfying Ph<=h pointwise is constant. Indeed,
summing the inequalities gives equality because P preserves the sum of
coordinates. Every coordinate inequality must therefore be an equality.
A harmonic function on a finite irreducible chain is constant: at a maximum
its positive-probability successors must also be maxima, and reachability
propagates this to every state.

Likewise Ph<=lambda*h is impossible for strictly positive h and lambda<1,
by summing. A stationary superharmonic majorant of a nonempty acceptance
indicator therefore gives only the trivial upper probability bound one.

This is a short consequence of the already proved graph theorem, not a new
finite search. A useful inference certificate must retain boundary/horizon
information or actual guarded restrictions. The existing
[synchronization result](../RESULTS-other/RESULTS-weighted-history-endpoints.md) adds a
different limitation: original G stops changing along a surviving tail,
so a statistic of G alone cannot pay for further repeats.

## 4. Learning a potential requires a richer, exactly checked class

An energy encoding which assignments are valid is not automatically a
Lyapunov potential bounding their future. A sufficient repeat potential
would satisfy, on actual guarded edges Z(w)=(w',s),

```
Phi_q(w) >= 0,
Phi_q(w)-Phi_s(w') >= [q=s].
```

Here q is the preceding scalar. After the first success, telescoping bounds
all subsequent repeats by the initial finite potential. A bound linear in
the initial length would give a quantitative repeat budget. Existence of
such a potential remains unproved.

Some natural implementations have already been excluded. The
[phase-reset report, section 3](../RESULTS-other/RESULTS-repeat-budget-phase-reset.md)
contains exact Farkas certificates against arbitrary phase-dependent
additive weights on the three-bit scan memory, even on actual second images.
The [program-search report](../RESULTS-other/RESULTS-openevolve-p1-cocycle.md) also retains a
finite-perfect learned expression falsified by a later plateau. Repeating
these feature classes with a new optimizer would not change their status.

A larger candidate class is a weighted finite automaton reading the full
ordered frontier, with finite control states retaining information such as
parity, whether a boundary defect has been crossed, and ordered pattern
context. Its feature states can depend on arbitrarily distant input cells;
this is not the previously excluded sum of fixed local scan weights.
No claim is made that this larger class contains a successful potential.

For a fixed candidate automaton, compose its input and output runs with the
exact Z transducer and the required image-language recognizer. Include
terminal guards, terminal weights, and the appended birth. Nonnegativity
and descent become nonnegative accepted-path-cost conditions in finite
weighted graphs. Rational shortest-path certificates can prove them for
all accepted word lengths; a negative accepted path refutes the candidate.
Reachable negative cycles with accepted exits likewise generate finite
counterexamples. This offers an exact interface for learning candidate
feature states and weights.

The learn-then-verify separation has precedents in
[Giacobbe, Kroening and Parsert, Neural Termination Analysis](https://arxiv.org/abs/2102.03824).
Those program-verification results do not establish a Rule 30 potential.

## 5. Where the other suggestions fit

| Suggestions | Concrete possible role here | Limitation |
|---|---|---|
| Multiplicative weights, multi-armed bandits, Bayesian optimization, Bradley-Terry ranking, fitness approximation | Allocate search effort among candidate invariants, messages, features or counterexamples | Their search performance does not establish an all-state dynamical inequality |
| Hashing | Cache exact frontier/certificate states and detect duplicate work | Equality must still be checked; a hash is not an injective ancestry proof |
| Hidden layers, linear predictors, embeddings, ELMo | Propose features or candidate formulas | Predictions must be converted into exact statements over variable-length words |
| Manifolds, tomography, coupled patterns | Suggest a structured representation of the reconstruction boundary or cross-cell dependence | The representation must retain the information needed for every future guard; a learned embedding has no automatic such guarantee |
| Bias-variance analysis, double descent, confusion matrices, case-control sampling | Diagnose a learned search heuristic or enrich samples with rare survivors | Sampled generalization and biased sampling do not prove the uniform original counting bound |
| Differentially private SGD | No identified requirement in this public synthetic-state proof task | A privacy guarantee does not imply correctness of a mathematical invariant |
| Mountain Car | An analogy for using search to discover a useful value function | Z has no control actions after an original is chosen; an approximate value function is not a mortality certificate |
| Edge inference | If graph edges are meant, exact local relations are useful; if device-side inference is meant, it concerns execution | Neither interpretation alone supplies the missing cumulative bound |
| M-theory, isotropy, astrostatistics | No specific reduction to the current guarded counting problem has been identified | Any proposed symmetry, geometric limit or statistical model must be derived from the directional Boolean dynamics |
| Named people, systems and broad frameworks, including Bengio, BioSerenity and The Master Algorithm | A particular underlying algorithm may be assessed by the preceding criteria | Naming a framework does not specify an invariant, encoder or count certificate |

[Multiplicative weights](https://theoryofcomputing.org/articles/v008a006/v008a006.pdf)
has rigorous optimization applications, but using it as a solver does not
make the supplied constraint family complete. The application assessments
in this table are judgments about this research problem, not impossibility
theorems about these methods in general.

## 6. Recommended priority and verification scope

The most direct counting connection is a certified graphical-model upper
bound with exact local factors and preserved boundary information. A learned
weighted-automaton potential is another precisely checkable candidate class.
Both need an explicit all-length certificate; no success is asserted for
either. Search-selection methods can support such attempts once their proof
objects are fixed.

This note records literature assessment and elementary exact formulations.
Its local constraints are the same ones independently checked in the
[temporal operator audit](../RESULTS-other/RESULTS-temporal-operator-audit.md); the stationary
potential obstruction follows from the existing all-depth graph theorem.
No new numerical test, counting bound, or period exclusion is claimed.

**Implemented follow-up, 2026-09-13.** The
[guarded-message certificate report](../RESULTS-other/RESULTS-guarded-message-certificates.md)
now gives an exact checker, overlapping-message comparisons, and proofs
excluding specified simpler compression families. Coupled bags and exact
origin contractions certify the saved plateau examples. A uniform repeat
rate and mortality remain unproved.

The subsequent [all-length depth audit](../RESULTS-other/RESULTS-coupled-message-depth-audit.md)
proves that the tested contiguous-window families through width three cannot
produce a uniform positive repeat rate. This is a proved limitation of those
message classes, including their optimal stepwise tables, rather than a
training or numerical-precision issue.
