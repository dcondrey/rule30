# Literature check: P2 (density of the lone-seed centre column)

Search date: 2026-09-09. Method: six parallel web reviews plus direct fetches;
unsupported recall-only material was excluded. This is a finite historical
survey of the sources listed below, not an exhaustive account of the
literature. Scope correction: 2026-09-27. No new literature search is asserted
by that correction.

## 0. What the search established

The searched sources supplied no proof that the lone-seed centre column's
density converges, equals 1/2, or is bounded away from 0 and 1. No verified
solution or prize award was located in that search. These are findings
about the search, not nonexistence theorems about all public work.

Section 3 records hypotheses of several candidate techniques. A hypothesis
not yet proved for the singleton orbit is an open bridge, not evidence that
the whole technique is unavailable. P3 is itself an objective to prove or
refute and cannot be used as a premise excluding constructive approaches.

## 1. Bernoulli preservation and the missing orbit-specific bridge

Rule 30 is left-permutive, hence surjective. Verified directly here: its
table `00011110` is balanced (4 of 8 neighbourhoods map to 1), and flipping
the left input bit always flips the output.

By **Hedlund's Balance Theorem (1969)**, a surjective CA preserves the
uniform Bernoulli measure. So under the uniform measure the centre cell is
1 with probability exactly 1/2 at every time step.

The lone seed is a single orbit of Bernoulli measure zero. Preservation of
that measure alone does not determine the singleton time averages. This
does not rule out a measure-theoretic proof: an independently established
connection between singleton empirical limits and a suitable invariant
measure could supply the missing content. In particular, proving fairness
of the centre marginal of every singleton empirical accumulation measure
would suffice for P2; full Bernoulli convergence is a stronger possible
target. The retained [conditional-entropy work](../../../experiments/rule30/conditional-entropy-rigidity/RESULTS.md)
and [nonstationary entropy work](../../../experiments/rule30/nonstationary-entropy-rigidity/RESULTS.md)
state specific hypotheses and controls for such routes; their singleton
applicability remains to be proved.

Source: Kari, *Statistical Mechanics of Surjective Cellular Automata*,
arXiv:1311.2319.

## 2. Exact target, and what OEIS says

Write `c_t=x_0(t)` for the centre bit. P2 is
`lim_{T->inf} (sum_{0<=t<T} c_t)/T = 1/2`. Wolfram raises the
stronger "all 2^k blocks have equal limiting frequency" question separately
and explicitly does **not** make it the prize problem
(writings.stephenwolfram.com/2019/10/announcing-the-rule-30-prizes/).

- In the inspected version, **A051023** (the centre column) carried keywords
  `nonn` only. No inspected comment,
  formula, or link asserts anything about density, normality, or
  equidistribution.
- **A327982** (partial sums) is the key entry. Its inspected comment states P2
  verbatim: proving `Lim a(n)/n = 1/2` would solve Problem 2. OEIS itself
  flags it open and offers no bound and no conjecture beyond the
  restatement.
- MathWorld's Rule 30 page asserts only empirical facts (chaotic, used as
  the Wolfram Language RNG), citing no theorem.

## 3. Candidate hypotheses and the scope of the search

| Family | Representative work | Hypothesis or input used | What remains to be established for Rule 30 |
|---|---|---|---|
| Explicit construction | Champernowne; Copeland–Erdős 1946 | a digit construction with a proved counting law | No analogous construction was located. The Rule 30 recurrence already describes the sequence; another representation and its exact cost remain valid research targets. |
| Digit extraction | Bailey–Crandall hot-spot | a suitable formula and the theorem's additional hypotheses | No usable BBP-type formula was located. Formula existence, correctness, cost, and any conditional equidistribution premise must be checked separately. |
| Automaticity | Mauduit–Rivat, Drmota, Müllner; Drappeau–Müllner (Acta Arith. 185, arXiv:1710.01091) | the precise automatic-sequence and sampling hypotheses of the chosen theorem | Binary automaticity would give a uniform O(log n) digit algorithm and refute the repository's P3 formulation. That consequence is a valid possible outcome, not an exclusion. A failed restricted representation does not exclude all automatic descriptions. |
| Zero entropy | Sarnak / Möbius disjointness (arXiv:1710.04039) | the relevant zero-entropy and averaging hypotheses | A conjecturally random-looking trace does not prove positive entropy. Even if the hypotheses held, a Möbius-weighted conclusion would need an additional bridge to unweighted balance. |
| Averaging over seeds | Niederreiter–Winterhof exponential sums for nonlinear recurrences | bounds averaged over specified initial values | Such a bound alone does not single out the fixed seed. An exact transfer to the singleton or a separately justified orbit-specific estimate is required. |

The earlier universal claim that no density theorem exists for a specific
orbit of any nonlinear CA is withdrawn. The retained
[Rule 210 control](../../../experiments/rule30/additive-width-growth/CONTROL-210.md)
is nonlinear, yet its singleton orbit equals the Rule 90 singleton orbit
at every time; its centre trace is `1,0,0,...`, with proved density zero.
This is a counterexample to the universal claim, not a Rule 30 density
result. The linear-CA results located in the search (arXiv:2310.07167;
Rowland–Yassawi, Canad. J. Math 2020) supply useful models and controls, but
their presence does not establish the absence of other nonlinear methods.

The cited μ-limit set work (Kůrka–Maass;
Boyer–Delacourt–Poupet–Sablik–Theyssier, arXiv:1309.6730) studies specified
initial-measure ensembles. Any imported theorem must be checked against
its exact initial-measure hypotheses: a theorem for a shift-invariant
random ensemble cannot simply be applied to the singleton point mass.
This does not exclude other empirical-limit or orbit-closure arguments.

## 4. Barriers: none apply to this instance

No undecidability or independence result bearing on Rule 30 specifically was
found. **The Σ⁰₃-hardness results for μ-limit sets are existence statements
over the class of all CAs** and must not be cited as evidence that P2 is
undecidable, nor do they rule out a method tailored to this instance.

## 5. Published implications among the three problems

From Wolfram's prize announcement (his framing, not theorems):
- ¬P1 ⟹ ¬P3.
- **¬P2 does NOT imply ¬P3**, stated explicitly: small statistical
  regularities "wouldn't on their own give one a way to do more than perhaps
  slightly improve a constant multiplier."
- Known 2D-pattern facts already reduce centre-column computation below
  O(n²), but not below O(n).

Under the [repository operational model](P3-SCOPE-AUDIT.md), a correct
uniform exact o(n)-work algorithm for the actual bit `c_n` would refute P3.
Binary automaticity would provide such an algorithm. This remains a valid
constructive route: a conjectured lower bound cannot block a potential
counterexample. An explicit formula by itself says nothing about the
charged work needed to evaluate it, and automaticity by itself does not
imply density one-half. Every deduction must retain both distinctions.

## 6. One algebraic route (bears on P1, not directly on P2)

From this repo's own audit of the Topal claim: the **strategy is sound**,
and only one computation in it fails (a Cartier-versus-Frobenius confusion,
flagged there as a reusable check). The route, via Christol's theorem:

```text
not 2-automatic => not algebraic over F_2(y) => not rational
                => not eventually periodic => P1
```

This route would establish P1 by proving nonautomaticity; the displayed
implications do not supply that premise. It is one possible route, not a
reason to reject a constructive automaticity or fast-algorithm attempt.

## 7. Seed-specific results identified in the historical search

- **Jen (1990):** from a single black cell, the sequence of colours in any
  **two adjacent cells** is not periodic. Proved, lone-seed-specific.
- **Kopra**, generalizing Jen to rapidly-left-expansive CAs. Published in
  *Theoretical Computer Science* (S0304397522007502), arXiv:2202.13809.
- **Rowland**, *Local Nested Structure in Rule 30* (Complex Systems 16,
  2006): right diagonals periodic with period 2^n; left-diagonal period
  doubling. Proved, seed-specific, silent on density.
- **Jen (1986)**, *Global properties of cellular automata*: conditions for
  arbitrary finite initial conditions, not the lone seed. Silent on density.

## 8. Two useful ideas salvaged from failed claims

- **Nersissian**, relevant to any Walsh attack: a valid cancellation
  argument "must keep overlaps rather than invoke independence."
- **Deva**: a three-row filter pinning which input model a complexity claim
  is about — `G_t` on 2t+1 arbitrary cells / `f_k(r)=a(2^k+r)` on k
  time-index bits / `a(n)` on binary n. Only the latter two retain the fixed
  seed. Ready-made screen for future claims.

## 9. Leads not followed in the 2026-09-09 search

- **Wen, "A Billion Bits of the Center Column"** (Wolfram Data Repository) —
  a possible additional dataset; this historical note does not inventory
  the repository's current computed prefixes.
- **Brunnbauer, "Diagonals in elementary cellular automaton 30"** (2019,
  brunni.de/findings30/), cited by OEIS A363343/A364238 with archived PDFs.
- **Rowland, "The Hidden Structure of Rule 30"**, video, 14 Aug 2026. Recent,
  serious author, uninspected.
- **Hecht**, *PQC: R-Propping a Chaotic Cellular Automata* (ia.cr/2021/672),
  linked from A051023 but absent from the prize bibliography.
- arXiv:2604.00165 reports its symmetry-breaking deviation is non-positive
  **exactly at Mersenne indices 2^k − 1**, the same index set as Rule 90's
  zero-set kill condition. Probably coincidence; minutes to test.

## 10. Status of claimed solutions

The historical search verified no solution and located no award.
arXiv:2207.13237 (Das) targets P1, preprint
only. arXiv:2604.00165 (Chan-López & Martín-Ruiz) **explicitly disclaims**
resolving any prize problem and was mischaracterized upstream as a claim; it
is a comparative algebraic framework, not prior art but not a crank claim.
A ResearchGate "Bas–Zeta" item is the only one claiming P2 and is
conditional on hypotheses of its own devising. Fradkin, Nersissian, Deva and
Topal are already refuted in-repo on substantive grounds (see the
CLAIM-AUDIT and REFUTATION docs).

## 10a. One near-miss that must not be misread as evidence of bias

Wikipedia cites **Sipper & Tomassini (1996)** for Rule 30 showing poor
chi-squared behaviour. The article's talk page records the methodological
correction: they tested **N sequences generated in parallel across all rule
columns**, not the single centre column Wolfram uses, and the authors
themselves flagged the caveat ("may be due to the fact that we considered N
random sequences generated in parallel, rather than the single one
considered by Wolfram"). **This is not evidence about the centre column's
density** and is easy to cite in error.

Separately, Rule 30 is proved to satisfy Devaney's three criteria for chaos
(cited on that talk page). Chaos is not density; this bears on neither P2
nor P1.

At the search date the Wolfram Community prize thread (t/1802242) returned
HTTP 503. Wayback had
snapshots (2021-03-05, and several through 2025-08-09) but they did not
yield extractable discussion text. An independent search of other community
threads located no further substantive public partial progress on P2;
that finite search does not certify that none exists.

## 11. Scope

This is a dated literature check, not a completeness theorem or a new
mathematical result. It records inspected sources and their apparent
interfaces with the fixed-seed questions. It does not establish that all
possible methods have been surveyed or that any unlocated representation
is impossible. The retained program leaves P1, P2 and P3 open.
