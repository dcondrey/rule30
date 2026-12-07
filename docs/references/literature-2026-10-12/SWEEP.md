# Literature sweep of 2026-10-12

Web search run on 2026-10-12 for the three 2026 claimants named in `docs/rule30/REFERENCE/PUBLICATION-VENUE.md`,
for the trace-subshift theorems of Cervelle, Formenti and Guillon, for results since 2019 on the Rule 30 centre
column, and for the Rule 18 precedent. Quotations are verbatim from pages opened that day; items marked unverified
were not opened. Entered into the catalog by `experiments/rule30/catalog_external_sweep_20261012.py` and the
register `docs/rule30/REFERENCE/EXTERNAL-THEOREMS.md`.

## 1. The 2026 claimants

**Fradkin, "Rule 30 Resolved: Synchronization, Uniform Cylinder Frequencies, and Unconditional Convergence from
First Principles"** (Zenodo only, concept DOI 10.5281/zenodo.17377539, seven versions from 2025-10-17 to
2026-03-23; not on arXiv, no journal, no comments). The version-1 description opens "This paper presents a
complete, self-contained resolution of three core problems"; the latest wraps the same claims in an energetic
framework said to be unnecessary. Claims P1 and P2 outright and a query-complexity statement for P3. The body
could not be opened on 2026-10-12 (Zenodo returned 503 and 504 on every file route). An earlier read of version 1
(2026-08-31, recorded in the researcher's notes, not re-verified) found a three-item bibliography and, in both main
theorems, a configuration agreeing with the seed on [-M, M] whose cells outside force the violation at a time
inside the light cone of the changed cells, followed by "Letting M -> oo and using locality": the quantifier never
transfers to the seed, and the argument uses only left-permutivity, so it applies verbatim to Rule 90, whose
lone-seed centre column is eventually constant with density 0. Part 9's own abstract says "This note does not
claim a proof of seed half-frequency." Status here: a claim under assessment, not a result; the Rule 90 control
objection stands until the body is re-read.

**Ikram, "Structural Reductions for Wolfram's Rule 30 Prize Problems. Aperiodicity, Sensitivity-Based Prediction
Cost, and a Finite-Radius Criterion for Center-Bit Balance"** (OSF preprint, DOI 10.17605/osf.io/eph94, dated
4 May 2026, later split into three OSF papers). Claims none of P1 to P3 outright: "They should be read as
conditional targets, not as completed proofs." Theorem 3.1 ("For every R >= 1, the window graph G_R contains the
self-loop" of the all-zero word, so no exact local coboundary exists) is the one unconditional statement, a
finite-graph fact. Proposition 6.3 and Theorems 7.4 and 8.3 are conditional on Target Lemmas 6.2 and 7.3, labelled
unproved; the P3 model is a decision-tree query model over predecessor cones, not the prize's computation model.

**Chan-Lopez and Martin-Ruiz, "Symmetric Nonlinear Cellular Automata as Algebraic References for Rule 30"**
(arXiv:2604.00165, v3 2026-09-06, 18 pages, no journal). Defines eps(m) = |S_m(30)| - |S_m(22)| with |S_m(30)|
the number of active cells in row m of Rule 30 from a single seed and |S_m(22)| in closed form
(|S_m| = 2^popcount(floor(m/2)) 3^(m mod 2) for Rule 22); the eps(m) power law is called empirical. The only
Rule 30 theorem is Theorem 2: "Let the initial configuration be i.i.d. Bernoulli(1/2). Then P(eta_t(0) = 1) = 1/2
for all t >= 1 under any left-permutive ECA", a one-time marginal under the product measure that follows from
left-permutivity and says nothing about the seed. Section 9: "left-permutivity constrains how periodicity could
propagate, but we obtain no non-periodicity result."

## 2. Trace subshifts (Cervelle, Formenti and Guillon 2007 and 2010; both read)

Every theorem concerns tau(F) = {(F^j(x)_0)_j : x in A^Z}, the column-0 trace over all two-sided configurations
(or over a shift-invariant SFT for partial automata), in the converse direction to this programme's: given a
subshift, build an automaton tracing it (2007 Theorem 3: any 2-SFT is traceable; 2010 Theorem 2.5: any SFT or
uncountable sofic subshift is polytraceable), or undecidability (2010 Theorem 5.6: a nontrivial property stable
under ultimate coincidence, soficness included, is undecidable for {0,1} automata). No theorem characterises when a
given automaton's trace is sofic. A half-line with a wall driven by a fixed periodic word is not an automaton on
A^Z, so these results neither imply nor contradict the non-finite-state result for the response language
(`r30-rxg-language-not-of-finite-type`, `r30-rr-strip-hierarchy-theorem`). The theorems that do bear on soficity of
a given automaton's trace are Kurka 1997 (shadowing implies every factor subshift sofic) and Blanchard-Maass and
Di Lena, not re-opened.

## 3. Results since 2019

- **Nersissian, "Diagonal Periods and Newton Supports of Rules 30, 86 and 135"** (arXiv:2609.25077v1,
  2026-09-18, 40 pages, read). Theorem 8 (Unbounded Diagonal Periods): "For Rule 30 from delta_0, the diagonal
  D_{m-1}^{30} is purely periodic with minimal period 2^ceil(log2(max S_m + 1)) >= floor(m/2) + 1. Hence the period
  grows at least linearly in m"; every strict increase of the running maximum period is a doubling and there are
  infinitely many. Theorem 7: max S_m <= F_{m+1} - 1 (Fibonacci). Section 3.5: "The representations above do not
  answer those questions" (the prize questions). Diagonals only; no column result. The same author posted on the
  Wolfram Community thread on 2026-02-12 that a solution paper was submitted to the prize around 2026-01-17; no
  result has appeared.
- **Natal and Al-saadi, "Fast Simulation of Cellular Automata by Self-Composition"** (Complex Systems 34(3), 2025,
  doi 10.25088/ComplexSystems.34.3.259; arXiv:2409.07065): the time to compute the whole configuration of
  generation n "is reduced from O(n^2)-time to O(n^2 / log n)", with Rule 30 experiments. A whole-row bound; no
  single-cell statement and nothing on a linear lower bound.
- **Hellouin de Menibus, Salo and Torma, "Symbol Frequencies in Surjective Cellular Automata"** (arXiv:2504.06058,
  AUTOMATA 2025): the question whether full support is preserved in the limit of a surjective automaton is
  answered in the negative by a non-product measure; the product case stays open; no Rule 30 content. General P2
  machinery, negative.
- Kopra 2023 (already registered) remains the strongest external column theorem; its Problem 3.10 asks exactly
  whether the width-1 trace of the lone seed is eventually periodic.
- Nothing since 2019 on the regularity of the trace subshift W30, on the linear complexity or Hankel rank of the
  column beyond an unreviewed Zenodo deposit, or on a P or NC classification of Rule 30 prediction. The Journal of
  Cellular Automata's last Rule 30 item is 2018.

## 4. The Rule 18 precedent

- Eloranta and Nummelin, "The kink of cellular automaton rule 18 performs a random walk", J. Stat. Phys. 69
  (1992) 1131-1136 (abstract read): "It is a random walk with independent increments as well as independent delay
  times", an exact characterisation of a single kink's motion, confirming Grassberger's 1983 simulations.
- Nummelin, J. Stat. Phys. 75 (1994) 879-889 (abstract read): under a Bernoulli initial condition two kinks
  annihilate with probability one.
- Sabrie and Torma, "Limit dynamics of elementary cellular automaton 18", Ergodic Theory Dynam. Systems 46(9)
  (2026) 2293-2312; arXiv:2308.12744v2 (read). Theorem 13: "Let x be a configuration with a finite number of
  1-symbols. Then there exists n such that f^n(x) contains at most one kink." The Grassberger-Lind density-decay
  conjecture (particle density falling like that of annihilating random walks, diffusion constant about 1/2)
  remains a conjecture there.
- Proved: the single-kink law, pairwise annihilation under Bernoulli, finite configurations reaching at most one
  kink. Measured or conjectural: the diffusion constant and the t^(-1/2) decay. The transfer to Rule 30 still
  needs an invariant background, which its doubling ordered region is not (`RESULTS-spacetime-tiling.md`).

## 5. Searches that returned nothing

Linear complexity, Hankel rank or Berlekamp-Massey of the Rule 30 column, 2023 to 2026; computational
irreducibility, P-completeness or prediction of Rule 30, 2024 to 2026; the Wolfram Community prize thread after
2026-02; Complex Systems and the Journal of Cellular Automata for Rule 30 after 2019 beyond Natal and Al-saadi;
the arXiv abstract search "rule 30" (15 results) for column periodicity, trace soficity or Hankel rank after 2019.

## 6. Follow-up on Nersissian 2026 (2026-10-13)

Definitions behind Theorem 8, quoted from the HTML version: b_R(m, n) = A_R(n, n - m + 1), the cell at time n and
position n + 1 - m, with D^30_{m-1} = b_30(m, .), so D^30_{m-1}(t) = x(t + 1 - m, t), the right-edge diagonal
family; S_m is the Newton support of n -> b_30(m, n) in the binomial basis, S_1 = {0}, S_2 = {1}, with the
recurrence S_m = Inc(S_{m-1} + S_{m-2} + S_{m-1} * S_{m-2}) (symmetric difference and OR-convolution), and the
initial maxima are "0, 1, 1, 2, 4, 7, 8, 16, 25, 32, 58" for m = 1 to 11. The left-edge family enters through the
reflection to Rule 86 (Section 4.1, D_m(t) = A_86(t, t - m)): Theorem 12, every D_m is ultimately periodic with a
power-of-two least period; Theorem 13, Q_m >= (1/2) log2(m + 2), so the periods are unbounded; Remark 3, "The first
record depths in the D_m convention are 0, 3, 8, 29, 400." Checked here by direct simulation
(`experiments/rule30/cross-experiment-links/diagonal_periods_check.py`, lone seed to time 2,600): the right-edge
least periods for j = 1 to 11 are 1, 2, 2, 4, 8, 8, 16, 32, 32, 64, 64, equal to 2^ceil(log2(max S_j + 1)) from the
listed maxima at every j, and the left-edge record depths are exactly (0, 1), (3, 2), (8, 4), (29, 8), (400, 16).
