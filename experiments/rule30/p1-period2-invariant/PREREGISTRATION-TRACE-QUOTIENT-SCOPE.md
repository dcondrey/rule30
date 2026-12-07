# Scope audit of the escaping-tail quotient

Date: 2026-09-24. Registered before the new controls.

The all-word certificate Q is sound, but it must be checked against the
actual same-orbit P1 comparison. A finite-state theorem can be irrelevant
to that comparison even when its quantifier is uniform.

Candidate structural facts to prove or refute:

1. With no coordinate guard, the inverse tail rewrites terminate exactly
   when the two cells immediately left of the rightmost one agree. Thus
   the irreducible tails are `001` and `111`.
2. Rule 30 interchanges these two right-edge tails. The unguarded normal
   forms therefore form a forward-invariant set, and normalization commutes
   with F with no further normalization needed on the normalized input.
3. Every singleton orbit already lies in this set. On such pairs Q is just
   finite-configuration injectivity of F, which follows from left permutivity
   and the zero right boundary without observing the center.
4. The guarded normalizer differs from the unguarded one only during a
   finite transient at any fixed observed column. Hence LE can be restricted
   to the invariant irreducible set, without making it a solved statement.

Use local symbolic identities as the proof. Exhaust all words of widths
at most 12 as controls of the closed-form normalizer, the commutation
identity, and the explicit escaping-defect cone. This is not an extension
of the frozen trace census. Retain a counterexample if any claim fails.

Do not infer trace injectivity, a bound on distinguishing time, or P1 from
forward invariance or finite-configuration injectivity.
