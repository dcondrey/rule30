# Wolfram Community and linked threads: leads on Rule 30

Dated 2026-10-04. Source: an external note summarising a search of community.wolfram.com and the discussions it links; the originals were then read directly and corrections are folded in (`wolfram-community-threads.md`, `wolfram-community-downloads.md`). Community's internal search endpoint was unavailable, so coverage is indexed threads and their references, not exhaustive. Statements below are as reported in the note; none has been re-derived in this tree except where a catalog record is named. Tags: **abstract** = thread or abstract page only; **note** = reported by the external note.

## Leads, ranked

### 1. Nersissian, "Rule 30 exact binomial-Lucas lifting: boolean logic to integer coefficients, Stirling & support sets" (2026-03-02)

Community thread t/3647733; the algebra continues on Mathematica Stack Exchange question 318912 ("Rule 30: finding a closed formula for the S_m subset recurrence"). Tag: abstract + note. Node: p3_total_cost, p3_construction_bound, trace_left_edge.

A rotated Rule 30 cell is `b(m,n) = XOR_{r in S_m} binom(n,r) mod 2` with finite support sets `S_1 = {0}`, `S_2 = {1}`, `S_m = Inc((S_(m-1) * S_(m-2)) triangle S_(m-1) triangle S_(m-2))`, where `triangle` is symmetric difference, `Inc` adds one to every index and `A * B` counts, modulo two, pairs whose bitwise OR equals a given index. The centre is `b(t+1, t)`, and by Lucas's theorem `c(t) = |{r in S_(t+1) : r is a binary submask of t}| mod 2`. The external note reports an implementation agreeing with direct truth-table evolution on 16,384 diagonal coordinates; that figure appears in none of the pages read directly (`wolfram-community-threads.md`), whose nearest evidence is a 128-wide, m <= 10 identity check in a Stack Exchange answer. Re-checked 2026-10-05 in this tree: the recurrence reproduces the centre column for every t < 256 (support sets truncated at 512, which is exact because OR and Inc only increase indices and r must be a submask of t), with |S_m| = 1, 1, 1, 1, 3, 3, 3, 7 for m = 1..8; a finite check, not an asymptotic claim. The maximum index of S_m is F_(m+1) - 1 (proof by yarchik in the Stack Exchange thread), so dense tables are impossible beyond small m.

Scope: the author states in the contest thread that support generation is still recursive, so the query bound excludes construction cost and does not resolve P3. A fast algorithm would need only the submask parity, not all of `S_(t+1)`; no such algorithm is known. Related in-tree work: `r30-aut-rowland-yassawi-nontransfer`, the binomial-Lucas lifting entry in `docs/references/literature-2026-09-17/cryptanalysis-algebra.md` (lead 8).

### 2. Chan-López, Martín-Ruiz, "Symmetric Nonlinear Cellular Automata as Algebraic References for Rule 30", arXiv:2604.00165 (v3, 2026-09-06)

Tag: abstract + note (v3 read by the note's author, not the older version search returns). Node: energy, matching (P2 comparison); controls.

Main exact result: single-seed evolution of Rule 22 as a comparison system. Theorem 2's first proof uses "a fair bit XOR another bit is fair even when the two are dependent", which is false (`X` fair, `Y = X` gives `X xor Y = 0`); the random-initial-condition theorem itself is true and Proposition 4 gives a valid proof through the extreme left input of the causal cone. The paper states it does not settle the deterministic singleton centre, and that its continuum equations are formal approximations, not rigorous scaling limits. Use: exact discrete comparisons only; the probabilistic and differential-equation explanations are not a transfer argument to the singleton column. Compare the dependency trap with the catalogued random-source nulls (`r30-po-left-half-random-source-on-zero-set`).

### 3. Brunnbauer, "Diagonals in elementary cellular automaton 30" (2019-12-09)

Linked from Todd Rowland's contest thread t/14814; site brunni.de/findings30. Tag: abstract + note. Node: r1_zero_set, finite_all_periods.

Integer-valued polynomial descriptions of the right diagonals, relations between left and right diagonal coordinates, and a period-doubling analysis. Mechanism: for periodic `f` of period `p`, the cumulative parity `g(n) = XOR_{j<=n} f(j)` satisfies `g(n+p) xor g(n) = XOR_{j<=p} f(j)`, so odd period parity makes the next block complementary and even parity repeats it, applied to coupled diagonals. Gap already audited in the tree: properties of each fixed diagonal do not control the centre, which selects across the diagonal family (the left-diagonal reset law, `r30-ldf-left-diagonal-reset-law`).

### 4. Nersissian, "Classifying Cellular Automaton Rules by Diagonal Period Mod[p]" (2026-07-17)

Community thread t/27338. Tag: abstract + note. Node: p3_summary, p3_extension.

Expresses one rule's diagonal behaviour in another rule's basis and tracks coefficient counts, residual rank and stability as the window grows. The external note attributes to this post the criterion that a finite-window decomposition can exist only because an underdetermined linear system has freedom, and that a representation is informative when it keeps working as the window grows; that wording is not in the text of the post read directly (an image plus a notebook) and is unverified. As a criterion for auditing P3 candidates it stands on its own: the description must not grow with the computation it replaces. A failure to compress in one additive-basis family is a limitation of that family, not a lower bound.

## Dead ends and cautions

- No complete prize-solving proof was found in the threads reviewed.
- Treating a supplied support set as free computation (lead 1): construction cost is the whole question.
- Transferring a random-seed or continuum statement (lead 2) to the deterministic centre without an exact transfer argument.
- Community search endpoint failed: threads not indexed by the external search engines remain unread.
