# Six downloaded Wolfram Community and arXiv-submission files

Dated 2026-10-05. Five Wolfram notebooks (`DOWNLOAD-DESKTOP-NOTEBOOK.nb` to `-5`, Wolfram 14.1 and 15.0) and one PDF, read directly from the files. Tags: **read** = text of the file read; **not re-derived** = statements as written, no independent check beyond what is stated.

## 1. `rule30_wolfram.pdf`: Nersissian, "Rule 30 Exact Binomial-Lucas Lifting: From Boolean Logic to Integer Coefficients, Stirling Transfer, and Support-Set Algebra"

arXiv submission 7289701 [nlin.CG], 22 Feb 2026, 25 pages (LaTeX). Tag: read (abstract, contents, Sections 11, 13, 14). Node: p3_total_cost, p3_construction_bound.

Contents as stated: a rotated coordinate system giving a one-sided ANF recursion; the lift from F_2 to Z by prefix sums with a Stirling transfer to the binomial basis; Fibonacci degree growth; the support-set recursion over OR-convolution; the "Speed of Light" identity `min S_m = floor(m/2)` and a Fibonacci ceiling; dyadic masked blocks; a "Zeta-Floor Reduction" with Matsui's piling-up lemma for the prize problems.

Claims that matter: the abstract states an algorithmic evaluation of "strictly bounded O(log n) time". Theorem 11.2 is conditional on a predetermined row (the compressed block set of `S_m` is supplied), and Theorem 13.1 bounds generating the blocks of `S_m` from `S_(m-1)`, `S_(m-2)` by `O(K_max^2 4^W)`. The Zeta-floor section reduces the centre at `t = 2^k - 1` to the parity sum `c(2^k - 1) = sum over y in [2^(k-1), 2^k - 2] of Y_(2^k-1)(y) Y_(2^k-2)(y)` (Eq. 35) and then states that evaluating it still requires computing the support set `S_m`.

Status in the tree: the `O(log n)` inference is audited and refuted as a center-bit query in `docs/rule30/REFUTATION/REFUTATION-nersissian-log-query.md` (2026-09-03) and `r30-bco-nersissian-no-log-center-bit`; the audit used the Zenodo version of 2026-03-09 (DOI 10.5281/zenodo.18921456) and this submission of 2026-02-22 was not diffed against it. The coordinate rotation, the support-set recurrence, the speed-of-light identity and the Fibonacci ceiling are not refuted there and are not independently re-derived in this note.

## 2. Notebook 1: Nersissian, "Rule 30 Exact Binomial Lucas Lifting" (Community post notebook, 138 text cells)

Tag: read, not re-derived. Theorem 2.1 (a discrete partial difference equation for the generating polynomials `P_m(x)`), Theorem 3.1 (factored form through the `Q_m = P_m + 1` substitution), Theorem 3.2 (Fibonacci degree growth `D_m = D_(m-1) + D_(m-2)`, `D_m = deg Q_m + 1`), Theorem 4.1 (a continuous PDE limit, with a remark that the limit drops a term and is an approximation), Theorems 5.1 and 5.2 (solution along characteristics, a logarithmic trajectory), and a Rule 135 variant: Theorem 6.1 (its DPDE), Proposition 6.1 (`d_m = F_(m+1) - 2`, one below Rule 30's `F_(m+1) - 1`), Theorem 6.2 (`S_m = Inc((S_(m-1) * S_(m-2)) triangle {0})`), Theorem 6.3 (its continuous PDE). The continuum equations are formal approximations, as the September revision of Chan-Lopez and Martin-Ruiz also states for their own.

## 3. Notebook 2: Nersissian, "Rule 30 algebraic pipeline (part III): the universal framework from elementary to general cellular automata via ANF source extraction"

Tag: read, not re-derived. ANF coefficients by a fast Moebius transform for any neighbourhood size M; a generalised DPDE and degree recurrence; a universal support-set algebra recovering Part I for Rule 30 (monomials `{2}`, `{3}`, `{2,3}` giving `S_(m-1)`, `S_(m-2)`, `S_(m-1) * S_(m-2)`); the "self-variable" (minimum index present in the ANF) and a conjectured self-referential dichotomy: rules whose source depends on the self-variable need iterative point-by-point computation and have no closed form. A conjecture, not a theorem.

## 4. Notebook 3: Chan-Lopez, "The abc eraser: algebraic filtration and the emergence of universality" (sequel to Community thread t/3673620)

Tag: read, not re-derived. A scan of all 256 elementary rules' ANF with permutivity, symmetry degree and equivalence class; Theorem 3.1 (only Rules 110 and 230 have the OR-XOR switch, with opposite polarity; 230 is Class 2); Proposition 4.1 (Rule 110's equivalence class has four rules, all with the cubic monomial `abc`); the "abc eraser" definition and statistics (128 rules contain `abc`, 64 also contain `bc`); Conjecture 7.1 (an algebraic fingerprint of Class 4); a four-variable analogue singling out Rule 38654 (Theorem 9.1, Conjecture 9.3) with a measured ones-density of 0.70 to 0.75 under random initial conditions. Heuristic classification of Class 4 rules; Rule 30 enters only as a non-member, so it is a control for what ANF features separate rule classes, not a statement about the centre column.

## 5. Notebook 4: Terpsiadou, "Classifying Defects in Cellular Automata"

Tag: read. Perturbation size is defined as the XOR of the perturbed and unperturbed evolutions; perturbations are produced either by poking a periodic background or by clashing two periodic backgrounds so their boundary acts as the perturbation; backgrounds that die out are filtered through the nest graph of the evolution (backgrounds on cycles, including self-loops, are retained); behaviours are then classified by perturbation length over time, with exhaustive enumeration up to size 4. Bears on defect and background methods (compare the tree's defect-mask flux and periodic-background work); no Rule 30 centre-column result.

## 6. Notebook 5: Renza, "Observer Theory in Cellular Automata"

Tag: read. Periodicity analysis of a whole evolution into transient length and cycle period (an example rule: transient 2, period 50), treated as a coarse-graining observer; an adaptive search over rules for longer detectable periods (100 independent runs of 4000 iterations from a common start, trajectories heterogeneous); a robustness study with paired clean and perturbed evolutions measuring structural divergence. A rule-search exercise within finite observation windows; no Rule 30 centre-column result, and its "observer" is a reduction of a finite evolution, unrelated to the tree's observability of the singleton secant.

## What changes

Nothing changes a status in the catalog. The one item already carried is the refuted logarithmic-query claim. The notebooks add context on the OR-XOR switch (notebook 3: Rule 30 is not Class 4 by that fingerprint), on formal continuum limits (notebooks 1 and 3), and on perturbation methods (notebook 4). The self-referential dichotomy conjecture (notebook 2) is a classification heuristic and is open.
