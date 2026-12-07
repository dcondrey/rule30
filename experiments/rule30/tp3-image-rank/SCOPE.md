# Claim card: one-step-ancestry restriction of the TP3 running-action rank

Exact target: Find a nonnegative rational rank in the retained branch/SFT/running-three-bit-action additive class that strictly decreases from u to D(u) whenever u belongs to X1=D(L_P) and both D(u),D^2(u) exist. Quantifiers cover every finite word, not a bounded census. X1 is forward invariant because D(L_P) is contained in L_P.

Information retained: exact raw-word image DFA, mandatory 200/202 prefix, both zero-output guards, branch bits, input and output SFT states, and the running actions. DFA ancestry state constrains the domain only; rank weights remain exactly the previously tested class.

Closest results: all-L_P rank infeasibility with 1658 variables; new unconditional image closure and branch universality. Catalog and source searches located no one-step-image-restricted rank synthesis. Existing certificate cannot be transferred without checking its witness against the smaller domain.

Difference: restrict the rank inequalities to the exact one-step image language, not a larger finite window or a new weighting vocabulary.

Decisive experiment: product the exact 27-state X1 DFA with the retained two-transition rank graph, then solve its full finite linear inequality system. SAT must be checked in exact rational arithmetic; UNSAT must carry exact nonnegative Farkas multipliers. Validate the image DFA via its exact NFA construction and small membership controls, with planted errors rejected.

Consequences: a feasible rank proves mortality on forward-invariant X1 and therefore all finite dual words after the immediate-entry reduction. Infeasibility says one-step ancestry does not repair this particular rank class, not that ancestry or mortality fails.

Controls: identical framework without the X1 filter must reproduce the retained model digest; the X1 DFA must accept every independently generated one-step image in a small complete source range and reject a planted nonimage. No deeper ancestry, larger action blocks, or new rank class will be run following UNSAT.

## Amendment: signed coefficients with nonnegative rank values

Exact target: On the same raw-word X1=D(L_P) and the same branch/SFT/running-three-bit rank formula, allow arbitrary rational coefficients. Require R_d(u)>=0 only when u is in X1 and its next two zero-output transitions exist. Keep every previous descent inequality. This is sufficient for wordwise mortality because an immortal orbit would stay in X1 and satisfy both requirements forever.

Difference: Coefficientwise nonnegativity is dropped. Exact all-word lower bounds on rank values are imposed by a second set of graph potentials for the negative input-rank path costs. No extra argument enters the rank coefficients and no deeper image is used.

Duplicate gate: Catalog searches for signed ranks, lower-bounded ranks, coefficientwise positivity, and gauge/reweighting located no equivalence theorem on this domain. Ordinary graph reweighting may depend on the full image/product state, which the fixed rank observer does not retain, so it does not establish equivalence with nonnegative original coefficients.

Decision: Exact feasible rational coefficients would supply a mortality rank. An exact Farkas certificate would exclude this strictly less restrictive bounded-below formulation. After UNSAT, no additional image depth, observer, or rank variant will be tested in this turn.

A solver timeout alone is unresolved evidence. A different exact elimination may decide the same unchanged model; it must not be confused with a deeper image, larger observer, or different rank class.

## Exact elimination of graph potentials in the existing signed-value rank model

The authoritative model is experiments/rule30/tp3-image-rank/build_signed_rank.py, digest 83ea838678e8273654b8079896d18cfbfcc855b8ba1eaa48a018e9ca7c3e2512. The domain X1, observer, rank formula, two zero guards, and signed coefficient/value conditions do not change.

There are 118 rank coefficients and 19488 graph-potential variables. Eliminate potentials exactly: on each useful descent graph require every accepted path cost <= -1 and every directed-cycle cost <= 0; on each lower-bound graph use path bound 0 and cycle bound 0. These conditions are equivalent to the potential system by the finite longest-path theorem. Simple paths and simple cycles suffice, so separation concerns a finite (possibly large) inequality family covering all word lengths.

Each generated inequality is recorded as a nonnegative sum of original matrix rows. Its potential terms cancel. A reduced Farkas witness therefore lifts to an exact witness for the frozen original matrix. A feasible rank candidate is checked by exact longest-path separation and lifted to rational potentials satisfying every original row.

A rational candidate is scaled by a common denominator, making separation entirely integer-valued. A detected positive predecessor cycle yields a cycle cut; an excessive accepted-path cost yields a path cut. Every cut is checked against the full original matrix before admission. Wrong cuts/changed multipliers must be rejected by exact verification. No numerical solver status alone establishes either outcome.

The computation changes elimination and separation, not mathematical scope. Gate: bounded small LP rounds with an overall 600-second exploration limit; report unresolved if no exact lifted certificate or feasible full-matrix assignment is obtained. No deeper image, added observer state, or weakening of guards is permitted.
