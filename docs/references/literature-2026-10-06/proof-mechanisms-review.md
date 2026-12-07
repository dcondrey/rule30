# Proof mechanisms from termination theory, hysteresis, dissipativity and integral cryptanalysis

Dated 2026-10-06. Two external reviews of 2026-10-06, recorded as reported: the theorem statements were read by
the reviewer in the sources named, and nothing below is re-derived or applied to Rule 30 in this tree. None of these
works proves a Rule 30 statement. Each entry names the mechanism and the Rule 30 theorem its use would still need.
The deeper third review of the same date, with 32 sources and an access ledger, is `DEEP_LITERATURE_REVIEW.md` and
`source_review_ledger.json` in this folder.

The target these reviews address is the right-half-line one (`r30-rr-response-periodicity-sufficient`,
`r30-rr-0111-return-widens-row`): eventual periodicity of the visible response under a periodic drive, or, at the
`0111` wall, finitely many first returns to H, while the row widens by at least eight cells per return.

## Relative termination: finitely many designated events amid unbounded background activity

| Source | Mechanism | Missing Rule 30 theorem |
|---|---|---|
| Iborra, Nishida, Vidal, Yamada, "Relative Termination via Dependency Pairs", J. Automated Reasoning 58 (2017) 391-411 | Termination of `B* R B*`: designated rules `R` fire finitely often while background rules `B` may run forever | An exact rewriting presentation of the driven half-line with an event marker at each H-visit |
| Kassing, Vartanyan, Giesl, "A Dependency Pair Framework for Relative Termination of Term Rewriting", IJCAR 2024, 360-380 | Annotated dependency pairs track background steps that create new event opportunities; Thm 23 is sound and complete for nonduplicating `B` | Control of the event producer: `R = {a -> b}`, `B = {f -> d(f, a)}` emits fresh events forever without reusing any, so charging each return to a unique consumed object is insufficient |
| Geser, Hofbauer, Waldmann, "Sparse Tiling Through Overlap Closures for Termination of String Rewriting", FSCD 2019 (LIPIcs 131, art. 21); "Match-Bounded String Rewriting Systems", AAECC 15 (2004) 149-171 | Labels on a single unbounded string, closed under the rewriting, prove relative termination with growing strings (example `{ababa -> e} / {ab -> bbaa}`, Thm 7.7) | A labelled language of driven rows that the exact update preserves, and a termination proof for its labelled H-transitions |
| Hyvernat, "The Size-Change Termination Principle for Constructor Based Languages", LMCS 10(1:11) (2014) | Size change tracked inside substructures, so a component can shrink while the whole grows | A dependency thread inside the row that carries the unresolved return obligation and provably shrinks, with the changed drive of any peeled child included |
| Afshari, Wehr, "Abstract Cyclic Proofs", MSCS 34(7) (2024) 552-577; Hyvernat, "The Size-Change Principle for Mixed Inductive and Coinductive Types", LMCS 21(3:20) (2025) | Finite proof graphs with back-links and a global trace condition; combined induction (reach a safe regime) and coinduction (stay there) | A finite cyclic proof whose back-links are justified obligations, not repeated states, with a progress thread on every infinite path. With `P = {y : y mod 2 = 0}`, `Safe = nu X. (P cap Pre(X))` and `Settles = mu Y. (Safe cup Pre(Y))`; the claim needed is that every finite row lies in `Settles` |

## Hysteresis, dissipativity and driven response classes

| Source | Mechanism | Missing Rule 30 theorem |
|---|---|---|
| Mungan, Terzi, "The Structure of State Transition Graphs in Systems with Return Point Memory: I. General Theory", Ann. Henri Poincare 20 (2019) 2819-2872 (Thms 5.8, 5.9); Terzi, Mungan, Phys. Rev. E 102 (2020) 012122 | Separates structure inside a hysteresis loop from transitions between loops; entrainment under marginal stability and no-passing; histories are structured, not erased | An order on return episodes such that leaving one cannot restore an earlier unresolved obligation. Rule 30's XOR is not monotone and no-passing cannot be assumed |
| Willems, "Dissipative Dynamical Systems, Part I", ARMA 45 (1972) 321-351; Willems, Takaba, IJRNC 17 (2007) 563-586; Bachmann, Dashkovskiy, Mironchenko, input-to-output stability (arXiv:2410.06013) | Storage and supply inequalities that compose across interfaces; output stability without state boundedness | An explicit storage `V >= 0` with `V_(k+1) - V_k <= -e_k` for the phase-slip indicator `e_k = b_(k+q) + b_k` of one orbit, built from interface supplies whose internal terms cancel and whose right-boundary supply is controlled |
| Hart, "Generalised Synchronisation for Continuous Time Reservoir Computers", SSRN 3987856 (2021); expanded in Physica D 458 (2024) 133956 | Several synchronisation manifolds under one drive; convergence within each invariant region | Entry into a response class plus periodicity within it, matching the seed-dependent periodic responses already observed under `0011` (`r30-rr-0011-seed-memory-periodic-response`); the differential stability hypothesis does not transfer to a discrete unbounded half-line |

## Integral cryptanalysis: exact cancellation and nonlinear invariants

| Source | Mechanism | Missing Rule 30 theorem |
|---|---|---|
| Beyne, Verbauwhede, "Ultrametric Integral Cryptanalysis", ASIACRYPT 2024 (ePrint 2024/722), Thm 5.1 | 2-adic lift: if every omitted trail contribution is divisible by `2^k`, the sum is congruent mod `2^k` to the retained trails, whatever their number | A Rule-30-specific divisibility bound eliminating unwanted histories, and the residue of the retained ones; 2-adic divisibility is not the same quantity as the order of vanishing at `u = 1` in the marked determinant |
| Beyne, Verbauwhede, "Integral Cryptanalysis Using Algebraic Transition Matrices", ToSC 2023 (ePrint 2023/1907); Beyne, "Block Cipher Invariants as Eigenvectors of Correlation Matrices", ASIACRYPT 2018 (ePrint 2018/763) | Monomial-trail propagation as matrices; nonlinear invariants as eigenvectors | A nonlinear observable preserved by exact composition that separates finite-origin histories from the bad behaviour. Linear algebra on coefficients of nonlinear observables is not excluded by the affine-hull obstruction (`r30-jh-affine-hull-loses-support-bound`), which concerns affine relations in the cell variables |
| Hu, Yap, "Perfect Monomial Prediction for Modular Addition", ToSC 2024 (ePrint 2024/1335) | Exact monomial occurrence for a whole carry operation, where gate-by-gate models introduce spurious trails | An exact theorem for the compound operation of the support recurrence (OR-convolution then increment); modular addition and support increment are different objects |
| Peyrin, Tan, Zhang, Zhou, "Trail-Estimator", ePrint 2025/396 | Detects algebraic constraints across rounds that make locally admissible trails jointly impossible | A tool for finding cross-return constraints of the kind the joint-history relaxations drop; finite depths alone repeat the census problem |
