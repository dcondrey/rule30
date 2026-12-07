# Claim card: branch universality of the residual dual

**Exact statement and quantifiers.** For every finite branch word
`v in {0,1}^H`, seek a finite dual word beginning `200`, avoiding `01`, `11`,
and `220`, whose next `H` transitions all emit zero and have branch sequence
exactly `v`. A constructive bound on initial word length is part of the
target. Residual membership of all output words must be proved; an extra
accepted transition supplies a conservative control through the retained
factor theorem, while direct absorption is a separate stronger candidate.

**Domain and retained information.** Three-bit generator actions, their
sections, ordered branch prefixes `200` and `202`, actual zero-digit guards,
and every branch are retained. The domain is all residual dual words with
the mandatory prefix, not only words arising from singleton ancestry.

**Closest results and counterexamples.** The eleven-factor theorem reduces
an immortal dual orbit to the residual language. Phase-aware and running
three-bit additive ranks have exact obstructions. The explicit internal-run
refill family has sharp lifetime six. Whole-catalog searches for TP3,
regular covers, loop actions, level transitivity, Schreier graphs, branch
universality, and finite dual quotients located no retained theorem giving
all finite branch words in this domain. General finite-state and
automaticity obstructions elsewhere have different observables and domains.

**What is mathematically different.** Instead of fitting a larger local
rank or extending a word census, the argument uses level transitivity of
two tree automorphisms and an exact branch-coding conjugacy. The positive
blocks `0` and `20` preserve the residual language while generating the
needed finite permutation actions.

**Uncertainty and consequence.** The orientation of the branch coding and
the positive-word realization must both be proved. If valid, arbitrary
finite residual lifetimes and arbitrary finite branch histories rule out
uniform extinction and every finite exact deterministic quotient carrying
branch and transition domain. They do not refute mortality of each fixed
finite word. A mortality proof must retain unbounded information or impose
a genuinely smaller ancestry domain.

**Smallest decisive checks.** Derive the branch-coding identity symbolically.
Check generator sections and the child-swap element on finite binary
levels. Construct each branch word through length three by shortest paths
in the finite permutation graph, then replay the actual dual. Append a
branch-zero step for a separate control of all intermediate residual words.
The finite controls validate the implementation; the written induction
and finite-group argument establish every length.

**Controls and stopping rule.** Compare the table action with the retained
recursive bit action; test both branch prefixes; check the defining coding
equivalence on all short arbitrary words; reject wrong branch ordering and
forbidden residual factors. No larger horizon census or increasing graph
cap is needed if the all-level argument succeeds. A finite witness must not
be labeled an immortal word, and the finite-state conclusion must not be
reported as a P3 work lower bound.

An exact terminal refinement prescribes the next zero-preimage digit to
belong to `{1,...,6}`, forcing the next branch guard to fail. Its proof
uses one additional three-bit precision block. This tests whether the
universality supplies arbitrarily long finite lifetimes as well as finite
histories, which would rule out an exact finite deterministic domain factor
even without branch readout. Residual membership of the final raw iterate
requires proof and must not be inferred from terminal rejection. A terminal
digit 0 or 7 is a negative control because it permits the next transition
instead.

**Immediate absorption candidate.** For every word and either branch,
including a nonaccepting branch, the prefixed section belongs to `L_P`.
The proposed complete certificate is the map
`sigma=(1,1,1,1,3,2,2,2)` from the eight running action states to the
three live residual-language states. Its 24 generator edges and both
prefixed starts must preserve the language automaton. Verify the edge
sections independently using finite-level permutations; no larger word
census can substitute for closure. If valid, this removes the stabilization
premise, makes `L_P` forward invariant, and proves that exact terminal
constructions have identical raw and residual lifetimes. Normalization
requires separate treatment: the first nonzero input on branch zero emits
2, while all-zero words accept once and then fail. The eight-state spatial
certificate must not be confused with a finite autonomous temporal quotient.
