# Rule 30 prize: announcement, claimed solutions, computational records, OEIS and NKS pages

Snapshot 2026-10-04. Tags: read / abstract / unverified as in cx-prng-attacks.md. Prize problems as posed: P1 non-periodicity, P2 density 1/2, P3 no o(n) query. This file supersedes nothing; the 2026-08/09 registers in the file record remain the fuller account of Nersissian, Brunnbauer, Ikram, Fradkin and Topal. Only what was re-verified or newly found today is restated.

## A. The announcement (read)
S. Wolfram, "Announcing the Rule 30 Prizes", writings.stephenwolfram.com/2019/10/announcing-the-rule-30-prizes/, 2019-10-01. Three problems, USD 10,000 each: "Does the center column always remain non-periodic?"; "Does each color of cell occur on average equally often in the center column?"; "Does computing the nth cell of the center column require at least O(n) computational effort?" Numeric facts stated: after one billion steps 500,025,038 black and 499,974,962 white; the order/disorder boundary moves left "about 0.252 steps" per step over the first 100,000 or so steps with random fluctuations; no period found in the first 10^9 bits; Jen 1986 is cited for "no two adjacent columns can both become periodic". Prize site rule30prize.org/bibliography/ (read 2026-10-04): 29 entries, most recent year 2019, no entry 2020 or later, standing invitation "Send us suggestions for additional publications of Rule 30". No award, no committee names, no status section (file record, re-confirmed by absence of any such string on the bibliography page).

## B. NKS pages (read)
- p. 871 note (wolframscience.com/nks/notes-2-1--rule-30/, read): boundary speed "about 0.252 cells to the left at every step"; "Out of the first 100,000 cells, a total of 50,098 are black, and out of the first million 500,768 are"; no repeat within at least one million steps; "I would be amazed if it ever repeats, but as of now I know of no rigorous proof of this"; block probabilities approach 2^-n, first length-10 white block at step 67, first length-20 at step 515; left-edge period doubling 2@3, 4@8, 8@29, 16@400, 32@87,867 (the 64 @ 2,107,985,255 figure is in the file record from the same note).
- Cryptographic properties note (notes-10-10--cryptographic-properties-of-rule-30/, read): 2.25^t pairs of adjacent columns of length t; two adjacent columns determine all columns to the left; "almost exactly n" column cells determine a width-n initial condition; p. 1087 argument that the centre column plus occasional neighbours cannot repeat.
- Periods in rules 30 and 45 (notes-6-4--periods-in-rules-30-and-45/, read): maximal periods "are often achieved with initial conditions consisting of a single black cell" with exceptions, "For n = 13, for example, the maximum period is 832 but the period with a single black cell is 260."
- Intractability in limited size (notes-12-8, read): "even in a case like rule 30 I suspect that the period cannot be found much faster than by tracing nearly 2^n steps of evolution."
- Algebraic forms (notes-3-2--algebraic-forms-for-cellular-automaton-rules-2/, read): rule 30 = Mod[p + q + r + q r, 2].

## C. Computational records (read)
- Centre column, longest public: X. Wen, "A Billion Bits of the Center Column of the Rule 30 Cellular Automaton", Wolfram Data Repository, 2019-09-23 (page read): "The center column of the rule 30 cellular automaton over a billion steps of evolution"; ~125 MB byte array, 8 bits per byte, "The highest-order bit in each byte representing the value that appears first". No method or hardware stated. Second: S. Wolfram, "A Million Bits of the Center Column ...", WDR 2017-04-07 (read): source credited to NKS p. 871; examples include the longest run of identical values, 34, within 10^6 bits.
- Largest independent run: OEIS b-file for A051023, 100,001 terms (A. Karttunen) (A051023 %H, read).
- Period search bound: no certificate published anywhere; the binding statement is "no period in 10^9 bits" from the announcement (read) and NKS's 10^6 (read). The TheJustinSunPrize issue (section D) reports a period falsification over 100,000 rows for candidate periods 1, 2, 3, 7, 11, 13, 17, 31, 127, 255, 1000, 4096 only.
- Density numerics: 50,098/100,000; 500,768/10^6; 500,025,038/10^9 (NKS note and announcement, read).
- Finite cyclic widths: Gage-Laub-McGarry 2005 Table 2 (read; see cx-prng-attacks.md lead 4) gives maximal cycle lengths for N = 4..36 and corrects Wolfram AAM 1986 at N = 22, 27, 30; NKS note gives period 260 from a single seed at N = 13 against a maximum of 832 (Gage agrees: 832).
- Boundary speed: 0.252 (order/disorder) and 0.2428 (difference pattern, NKS p. 949) remain measured only (file record).

## D. Claimed solutions and partial results since 2019 (status 2026-10-04)
Peer-reviewed partial results relevant to the prize: none new since the file record (Kopra TCS 946 (2023) remains the only journal theorem near P1; Rowland 2006 for diagonals). Everything below is unreviewed.
1. T. Nersissian, "Rule 30 Exact Binomial-Lucas Lifting ...", Wolfram Cloud obj/b04b6551-fecf-465d-b02d-63d95abd751c; Wolfram Community 3647733; submitted to the prize form "around January 17, 2026" (community thread 1802242, read today: posts by tigrannersissian 2026-02-02, 02-04, 02-12). Claims an integer lift and support-set algebra; prize problems declared future work. Not peer reviewed; no public refutation; no acknowledgement from the Wolfram Foundation reported.
2. Y. Fradkin, "Rule 30 Resolved ...", Zenodo concept DOI 10.5281/zenodo.17377539, seven versions 2025-10-17 to 2026-03-23. Claims all three problems. Not peer reviewed. Refuted in the file record (the quantifier transfer in Thm 6.1/3.1 fails; the same argument "proves" density 1/2 for rule 90's lone seed, whose centre column is 1,0,0,0,...).
3. "Transcendence of the Center Column Generating Function of Rule 30 and the Resolution of the Prize Problems" (Topal, Zenodo 10.5281/zenodo.21780750, 2026). Claims P1 via transcendence. Refuted in the file record (Frobenius substituted for the Cartier operator).
4. C. A. H. Ikram, OSF nodes eph94/kybmz/z7wnp/k8t2e (2026-05): reductions, no proofs; "bloxberg certificates" are hash timestamps.
5. M. Brunnbauer, brunni.de/findings30/ (2019-12-09): diagonal period-doubling conditions; self-disclaims novelty; subsumed by Rowland 2006.
6. S. Das, "Rule 30: Solving the Chaos", arXiv:2207.13237 (2022): discussion only, no theorem.
7. Chan-Lopez and Martin-Ruiz, arXiv:2604.00165 v3 (2026): Rule 22 as reference; Thm 2 is for i.i.d. initial conditions; explicitly not a prize claim.
8. D. L. Condrey, "Finite Configurations Cannot Generate a Constant Trace in Rule 30", arXiv:2609.09431 (2026-09-08): eventual-period-one excluded for every nonzero finite configuration; explicitly leaves period two open. Pith (pith.science/paper/2609.09431, read): automated "T0 machine review" dated 2026-09-10 by a external-model model, "No signed human review yet"; not peer review.
9. GitHub woahwhattheheck/commons issues #15314, #15523, #15679 and PRs #15318, #15531, #15682 (2026-09): bounded searches and a note that the P3 prose ("less than O(n)") and the displayed predicate (finite limsup time(n)/n) are different targets; issue #15679 (read) carries `prizeTheorem=false, submission=false`. Not claims.
10. GitHub TheJustinSunPrize/awards issue #774 (chejey12, 2026-09-17, read): a third-party "problem contract" (vibemathing/problem-rule30-1) restating P1 and pointing at rule30prize.org for the USD 10,000; evidence offered is the 100,000-row period falsification above. Not a claim and not an independent prize.
11. Wolfram Community thread 1802242 "Wolfram's Rule 30 contest" (read): posters rowland (Todd Rowland), brunni, grahammedland, honour42 (David Gallimore), tigrannersissian, Hubbard; newest post Hubbard 2026-09-14 ("I have not used Wolfram products to explore the Rule 30 challenges"); nothing technical since Nersissian 2026-02-12.
12. Zenodo "rule30 OR rule 30", 25 newest (read): no new claimed solution since the file record; only the batara-guru simulator (Herho-Napitupulu, 10.5281/zenodo.17656054) and Kulik essays.
13. E. Rowland, "The Hidden Structure of Rule 30", YouTube HcGjCcLEgN4 (2026), newly linked from OEIS A094605 (%H read): exposition of the 2006 diagonal result; not a new claim (video not watched).
Public refutations exist only in this project's own records (items 2 and 3); no third party has published a refutation of any item.

## E. OEIS entries (all %N lines read from raw oeisdata)
- A051023 "Middle column of rule-30 1-D cellular automaton, from a lone 1 cell." (E. W. Weisstein). Comments: A092539 gives the binary prefix value; also the middle column of rule 86. Links: Karttunen b-file 0..100000; Hecht 2021 ePrint; Jen 1986 JSP 43:219-242; Wen 2019; Wolfram 2017, 2019. Cross-refs A070950, A269160, A071032, A269161, A000035, A092539, A226474, A327974, A327982-85, A328100-102, A365254.
- A070952 "Number of 1's in n-th generation of 1-D CA using Rule 30, started with a single 1." (Sloane); a(n) = 2n+1 - A070951(n); b-file to 10000; links Sloane arXiv:1503.01168. Not a centre-column object; a row-weight record.
- A070951 "Number of 0's in n-th row of triangle in A070950." (Sloane).
- A070950: the triangle of rows (named via A070952's comment).
- A110240 "Decimal form of binary integer produced by the ON cells at n-th generation following Wolfram's Rule 30 cellular automaton starting from a single ON-cell represented as 1." (Wajnberg, Angelini); comments: 3 < a(n+1)/a(n) < 5 (Zumkeller); iterates of A269160 (Karttunen); also rule 66847740 (Tsvetkov); links Jen 1986 and the 2019 announcement. Rows as integers, i.e. the whole-row record.
- A226463 "Triangle read by rows giving successive states of cellular automaton generated by 'Rule 135' within range n from the origin." (Zumkeller, 2013-06-08). Rule 135 is the complement of rule 30; the entry links the MathWorld Rule 30 page. Not rule 30 itself.
- A226474 "Central terms of triangles A226463 and A226464": centre column of rules 135 and 149, i.e. the complement of A051023 shifted.
- A094605 "a(n) is the period of the n-th diagonal, from the right, of Rule 30 (begun from an initial black cell)." (Rowland, 2004); comment "One 64 term is missing in Wolfram 2002 (p. 871). (There are six.)"; terms 1, 2, 2, 4, 8, 8, 16, 32, 32, 64, 64, 64; links Rowland 2006 and the 2026 video.
- A327974 "a(n) = A051023(n) XOR A051023(n-1)" (Karttunen); A327983 = first differences of the positions of 1s in it.
- A328100 "Column which is two positions right of the middle column of rule-30 ..." (Karttunen); A328101/A328102 are neighbouring columns by the same pattern (not fetched).
- A365254 "Decimal expansion of the central column (converted to base 10) of rule-30 ..." (Xausa): 0.862389783947...; "This constant is mentioned in Wolfram (2019 and 2022)."
- A092539: binary prefix of A051023 as an integer (from A051023's comment; not fetched).
The October 4 search did not identify an OEIS entry for the linear complexity or period-search bound of the centre column. Correction, October 18: the original assertion about run-length statistics was too broad. A327983 records the exact lengths of constant runs in the center column; this supplies no proved asymptotic run-length law. See the [dated source audit](../../../experiments/rule30/oeis-research-audit-20261018/RESULTS.md).

## Dead ends checked (do not recheck)
- rule30prize.org/bibliography: unchanged since the 2026-08-30 fetch; still 2019.
- Wolfram Community 1802242: no technical content after 2026-02-12.
- Zenodo 25-newest: nothing new; the 2026-03 claimed-solution cluster is already registered.
- GitHub woahwhattheheck/commons and TheJustinSunPrize/awards: bounded computations and problem restatements only.
- Pith review of 2609.09431: automated, not a review of record.
- arXiv:2603.15617, 2605.13171, 2607.09474 (language-model benchmark papers listing Rule 30 among open problems): benchmarks, no result on Rule 30.
- Hacker News 21130098: announcement discussion only (file record).
- ResearchGate/viXra: the search returned no new Rule-30-centre-column deposit beyond the 2025 "BHLM-Bas-Zeta" item already in the file record; viXra coverage remains unverifiable through WebSearch.
