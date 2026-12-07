# Literature sweep 2026-10-04: index

Twenty-two files in four parallel sweeps searched beyond the works listed in RULE30-STATE-OF-KNOWLEDGE.md (lines
257-531 as of 2026-10-04). Format follows literature-2026-09-17/: ranked leads with
citation, verbatim statement where obtained, node mapping, verification tag, and a
dead-ends list per file. Tags: **read** = statement seen in the source; **abstract** =
abstract, Crossref or index page; **unverified** = listing or secondary source only.

| File | Field | Works found | Verified (read or abstract) |
|---|---|---|---|
| hankel-determinants.md | Hankel determinants, number walls, linear complexity of automatic sequences | 16 | 15 (1 unverified journal DOI) |
| ca-columns-periodicity.md | Eventually periodic CA columns after Kopra 2023; Kopra citation census (2) | 9 | 8 (1 author list unverified) |
| rule30-2019-2026.md | Every arXiv work naming Rule 30, 2019-2026 (16 listed, 7 assessed) | 8 | 7 (0902.2203 unverified) |
| surjective-ca-ergodic-theory.md | Randomisation, measure rigidity, symbol frequencies | 7 | 7 (2 journal refs unverified) |
| prediction-complexity.md | Communication complexity of PRED, traced CC, sublinear-time CA | 6 | 5 (1909.05828 unverified) |
| termination-wqo.md | WSTS, freezing/convergent decidability, pointwise periodicity | 5 | 4 (Bulking II unverified) |
| path-determinants.md | Stembridge, Zeilberger, Rote, Ayyer, Smith form | 7 | 5 (2 unverified) |
| linear-plus-source-decompositions.md | Green function / Duhamel over GF(2), NFSR cascades | 6 | 2 (4 listings unverified) |
| nt-transcendence.md | Irrationality and transcendence criteria over finite fields; expansion complexity | 7 | 7 (1 read, 6 abstract) |
| nt-pq-powers.md | Digits of (p/q)^n, Mahler Z-numbers, Kopra's p/q bridge | 6 | 6 (Stephan read) |
| nt-two-adic.md | 2-adic and profinite dynamics, Vuillemin circuits, Anashin | 5 | 4 (abstract) |
| nt-hankel-smith.md | Smith forms of Hankel matrices, linear-complexity profiles of automatic sequences | 7 | 6 (Merai-Winterhof read) |
| nt-moment-bases.md | Chebyshev-basis moment matrices, Toeplitz-plus-Hankel, Hankel-transform invariance | 5 | 4 (AKZ read) |
| cx-prng-attacks.md | Every cryptanalysis of Rule 30 as keystream/PRNG, NKS notes verbatim | 13 | 12 (6 read) |
| cx-boolean-networks.md | BCN/STP observability, Koopman for ECA, communication complexity | 7 | 7 (3 read) |
| cx-records-and-claims.md | Prize announcement numbers, claimed solutions, OEIS entries, computational records | 13 | 13 |
| cx-degree-and-circuits.md | ANF degree growth, circuits, Hashlife, Goles et al. classifications | 8 | 8 (1 read in full) |
| dy-trace-subshifts.md | Soficity of trace subshifts; Kopra Problem 3.1.13; Jalonen-Kari | 9 | 9 (1 read) |
| dy-permutive-expansive.md | Permutive, expansive and pre-expansive CA theory 1992-2026 | 14 | 14 (2 read) |
| dy-settling-and-tilings.md | Finite-seed certification, immortality, WQO termination, bisimulation up-to | 12 | 12 (4 read) |
| dy-density-measures.md | Randomisation, symbol frequencies, Rule 30 density numerics | 13 | 13 (4 read) |
| dy-defects-and-physics.md | Rule 18 kinks, particle catalogues, Rule 30 in physics journals | 15 | 15 (5 read) |

Totals: the first eight files record 64 works (58 distinct), 50 verified at a primary page; the
fourteen `nt-`, `cx-` and `dy-` files record 134 further leads, 130 verified at a primary page
(arXiv abstract, Crossref record, DOI landing page, or read pages). Each file carries a
"Dead ends checked (do not recheck)" list.

Most consequential leads: hankel-determinants.md 1-2 (number-wall windows as the P1
certificate statistic), path-determinants.md 1 (Stembridge pfaffian for the free-endpoint
marked minor), prediction-complexity.md 1-2 (CC(PRED) and traced CC as the only per-rule
lower-bound frameworks), surjective-ca-ergodic-theory.md 1 (symbol-frequency counterexample
closes the ensemble route to P2), ca-columns-periodicity.md 1 (Kopra 2023 has two citing
works, both 2026, neither extending the width-two theorem).

Most consequential leads from the other three sweeps: nt-hankel-smith.md 1 (Merai-Winterhof
2018: non-periodic q-automatic sequences have Nth linear complexity of order N with jumps
bounded by the degree of the algebraic equation, a testable non-automaticity signature for
the measured Rule 30 profile); nt-transcendence.md 2 (Diem's expansion complexity is bounded
iff the sequence is automatic and is a finite nullspace computation); nt-moment-bases.md 1
(Heinig 2001: the Chebyshev-basis moment matrix is a Toeplitz-plus-Hankel matrix related to
the Hankel matrix by a unimodular change, so the source basis carries no rank information the
centre lacks); cx-degree-and-circuits.md 1 (Goles-Meunier-Rapaport-Theyssier 2009 name Rule 30
as a candidate for high one-round communication complexity with low prediction-matrix rank,
untested); cx-prng-attacks.md (no linear-complexity profile and no NIST/Diehard/TestU01 run on
the lone-seed column exists in print); dy-trace-subshifts.md 1 (Jalonen-Kari 2018: one-sided
expansivity does not force a sofic trace, and the left-extension property is a finitary test
never run on Rule 30; a width-2 non-soficity proof already answers Kopra Problem 3.1.13);
dy-density-measures.md 1 (Hellouin de Menibus-Salo-Törmä 2025 on symbol frequencies under
surjective CA, measure-level only); dy-defects-and-physics.md 1 (Sfairopoulos et al.
arXiv:2503.19572, the only physics paper since 2015 with Rule 30 dynamics as subject, whose
local defect variables are the project's energy functional in spin language); dy-settling-and-
tilings.md (Kari lecture notes 2026 Example 24: the nilpotency transient bound is uncomputable
in the rule, so no rule-uniform settling bound can be inherited).

Corrections recorded by the sweeps: pre-expansivity is Gajardo-Nesme-Theyssier (TCS 816, 2020),
not Gajardo-Kari-Moreira; the prize essay's "0.9999998064 in 40 trillion digits" figure is
about pi; the million-bit Wolfram Data Repository deposit (501,066 ones) and the essay's count
at 10^6 (500,768) disagree by 298, unresolved; A226463 is Rule 135, not Rule 30; two fetched
summaries (arXiv:2604.00165 density sentences, arXiv:1102.3522 "linear traced communication
complexity") were unreliable, do not match the sources, and are not cited anywhere.
