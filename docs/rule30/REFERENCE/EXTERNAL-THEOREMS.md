# External theorems the proof tracks rest on

Dated 2026-10-12. A register of the published results that catalog records and ladder nodes cite, one entry per
result, generated from the load-bearing table of `RULE30-STATE-OF-KNOWLEDGE.md` by
`experiments/rule30/catalog_external_theorems.py --write-doc`. Each entry is a catalog record with status proved,
because the result is published, and a verification level recording how this programme checked the statement it
uses: `primary_read` (the primary source was read), `confirmed_via_secondary` (checked against an abstract or a
secondary source), `abstract_only`, or `catalog_statement` (quoted from memory or as a standard fact). The
statement given is the statement as used here, which may be narrower than the source's. Entries are not reproved
here; they are the ground the ladders stand on, and every catalog record the table lists as resting on an entry
depends on it.

## 1. Jen 1986, Theorem 4

**Jen 1986, Theorem 4 (columns of a one-sided-range automaton from a rightful row are eventually periodic).** Thm 4: columns of a range [-d,0] CA from a rightful row are eventually periodic; so Rule 30's left diagonals are eventually periodic with power-of-two period.

Citation: E. Jen, "Global Properties of Cellular Automata", J. Stat. Phys. 43(1-2):219-242 (1986), doi 10.1007/BF01010579

Verification: `primary_read`. PDF on disk; attribution confirmed via Rowland 2006 p.256. "Silent on density."

Ladder node: `r1_zero_set`. Resting records: `r30-ldf-left-diagonal-reset-law`, `269928fd7f63d4c8`, `0c546ee4186754be`

## 2. Jen 1990, Proposition 3

**Jen 1990, Proposition 3 (no two adjacent columns of the lone-seed orbit are both periodic).** Prop. 3: from a single black cell, no two adjacent cells have a periodic colour sequence.

Citation: E. Jen, "Aperiodicity in One-Dimensional Cellular Automata", Physica D 45(1-3):3-18 (1990), doi 10.1016/0167-2789(90)90169-P

Verification: `primary_read`. Read; in all three bibliographies.

Ladder node: `two_column`. Resting records: `269928fd7f63d4c8`, `1e94f4a19d667bd1`, `12196b62c8d5d083`, `c6667219e870b37c`, `b73d29804e858707`

## 3. Kopra 2023, Theorem 3.5

**Kopra 2023, Theorem 3.5 (rapid left expansivity forbids eventually periodic width-w traces).** Thm 3.5: "If F is rapidly left expansive with width w and x in L_0(Sigma), then Tr_[i,i+w-1](x) is not eventually periodic for any i." Cor. 3.7 = Jen 1990 Prop. 3. Problem 3.10: width 1. Lemma 4.2: a column repetition past a linear threshold forces eventual periodicity.

Citation: J. Kopra, "Rapid Left Expansivity, a Commonality Between Wolfram's Rule 30 and Powers of p/q", Theoret. Comput. Sci. 946 (2023) 113668, doi 10.1016/j.tcs.2022.12.018, arXiv:2202.13809

Verification: `primary_read`. Read verbatim. OpenAlex W4312082518 cited_by 0 on 2026-09-17; no successor search before 2027.

Ladder node: `two_column`. Resting records: `3ad1535539e7cb73`, `73a5bb062873a7de`, `b73d29804e858707`, `1e94f4a19d667bd1`, `ab4fb85228a87e88`, `r30-rsm-eventually-periodic-traces-safe`, `r30-gap-pin-biconditional-eventually-periodic`, `r30-prs-left-finite-adjacent-period-obstruction`

## 4. Kopra 2019 and 2021

**Kopra 2019 and 2021 (the trace subshift W30 and its synchronizing words; regularity of W30 posed as Problem 3.1.13).** Problem 3.1.13 "Is W30 regular?". 2021: Def 1.6 synchronizing word; Thm 3.18 Xi_{p/q} ∩ Sigma_p^Z not sofic; Cor 3.19; Thm 3.21 not synchronizing; Thm 4.3 a sofic shift with the same complexity function exists.

Citation: J. Kopra, "Cellular Automata with Complicated Dynamics", PhD thesis, Univ. Turku (2019), urn.fi/URN:ISBN:978-952-12-3891-8; J. Kopra, "On the Trace Subshifts of Fractional Multiplication Automata", TCS 851 (2021), arXiv:2005.05112

Verification: `primary_read`. Read.

Ladder node: `pt2`. Resting records: none

## 5. Rowland 2006, Lemma 2

**Rowland 2006, Lemma 2 (periodic columns m-d..m-1 of a right-bijective rule force column m periodic).** Lemma 2 (p.245): for a right bijective rule, periodic columns m-d..m-1 force column m periodic with period dividing l(k)·lcm(...); 2^a is the k=2 case in the proof of Thm 1 (p.246). Prop. 2 (p.256) is the NKS p.871 doubling criterion.

Citation: E. S. Rowland, "Local Nested Structure in Rule 30", Complex Systems 16(3):239-258 (2006), doi 10.25088/ComplexSystems.16.3.239

Verification: `confirmed_via_secondary`. Lemma 2 use: confirmed-with-correction (cite with the proof of Thm 1; "from any rightful row" overstates). Prop. 2 use: refuted (the fact is Jen 1986 Thm 4).

Ladder node: `two_column`. Resting records: `147273845465ea08`, `acd26b6e17e5e750`, `9f39a8e04423632f`, `2dc5e28f4411f6ae`, `0c546ee4186754be`

## 6. Hedlund 1969, balance theorem

**Hedlund 1969, balance theorem (surjective cellular automata preserve the uniform Bernoulli measure).** Surjective CA preserve uniform Bernoulli; Rule 30 has at most 4 preimages per configuration.

Citation: G. A. Hedlund (1969), balance theorem

Verification: `confirmed_via_secondary`. Primary not fetched; confirmed via Taati 2018 §2.4 and Kůrka's survey Thm 12.

Ladder node: `p2`. Resting records: `64af1a039f9f5876`, `r30-frng-not-uniquely-ergodic`, `d9f6ae5b5a5d7e2f`, `00f6ba1f75d06be2`

## 7. Morse and Hedlund

**Morse and Hedlund (eventually periodic iff bounded factor complexity iff some p(n) <= n).** Eventually periodic iff p(n) bounded iff some p(n) <= n.

Citation: Morse-Hedlund theorem

Verification: `catalog_statement`. Catalog statement.

Ladder node: `p1`. Resting records: `31efc53c3c3878d9`, `a61b9c6df7819df3`

## 8. Meier and Staffelbach 1991, Table 2

**Meier and Staffelbach 1991, Table 2 (effective key size of Rule 30 sequences under backward inference).** Table 2 (p.193): N = 300, log2(mean trials) = 18.1 "effective key size" at δ = 0.27, not 0.5. "Entropy" and "rule 30" never occur.

Citation: W. Meier, O. Staffelbach, "Analysis of Pseudo Random Sequences Generated by Cellular Automata", EUROCRYPT '91, LNCS 547:186-199, doi 10.1007/3-540-46416-6_17

Verification: `confirmed_via_secondary`. confirmed-with-correction; "18.1 bits of entropy at probability 1/2" safe_to_cite false; "0.121 bit per cell" is the tree's arithmetic.

Ladder node: `crypto_distinguishers`. Resting records: `f0cff3e99eb35dc9`, `4df598efc9aa5d84`, `f0f0085940347bcd`, `r30-tgc-walsh-product-fiber-probability`, `r30-frng-algebraic-immunity-values`

## 9. Spencer 2013, Proposition 2.1 and Algorithm 3.1

**Spencer 2013, Proposition 2.1 and Algorithm 3.1 (Rule 30 inversion in linear time).** §2.2 restates Meier-Staffelbach 1991 with the wrong δ; Prop. 2.1; Alg. 3.1 inversion in Θ(n).

Citation: J. Spencer, "Cellular Automata in Cryptographic Random Generators", M.S. thesis, DePaul Univ. (2013), arXiv:1306.3546

Verification: `confirmed_via_secondary`. confirmed as to sections; not the authority for 18.1.

Ladder node: `crypto_distinguishers`. Resting records: `r30-characteristic-zero-basin-period-spectrum`

## 10. Lindstrom 1973, Gessel and Viennot 1985

**Lindstrom 1973, Gessel and Viennot 1985 (the LGV lemma over F_2).** LGV lemma over F_2.

Citation: B. Lindström, "On the Vector Representations of Induced Matroids", BLMS (1973); I. Gessel, G. Viennot, "Binomial Determinants, Paths, and Hook Length Formulae", Adv. Math. (1985)

Verification: `confirmed_via_secondary`. Checked against the abstract; standard.

Ladder node: `p1`. Resting records: `r30-hl-lgv-hankel-minor`

## 11. Christol, Kamae, Mendes France and Rauzy 1980

**Christol, Kamae, Mendes France and Rauzy 1980 (algebraic over F_2(x) iff 2-automatic iff finite 2-kernel; rational iff eventually periodic).** Algebraic over F_2(x) iff 2-automatic iff finite 2-kernel; rational iff eventually periodic.

Citation: G. Christol, T. Kamae, M. Mendès France, G. Rauzy, "Suites algébriques, automates et substitutions", BSMF (1980); Eilenberg; Kronecker

Verification: `catalog_statement`. Standard; trap: Frobenius dilation is not Cartier decimation.

Ladder node: `p3_fsm`. Resting records: `r30-aut-ore-ladder-equivalences`, `0290d949583c4260`, `b512e4e464d50df1`, `6f5c92ad37d87b67`, `6546acd5619c9050`

## 12. Cobham

**Cobham (k-automatic sequences have factor complexity O(n)).** k-automatic implies p(n) = O(n).

Citation: Cobham (no year recorded)

Verification: `catalog_statement`. Catalog statement.

Ladder node: `p3_fsm`. Resting records: `2eb38b188f830145`, `0024705143bb96cf`, `r30-arm6-kernel-bounds-match-bernoulli-null`

## 13. Rowland and Yassawi 2015, Theorem 1.1

**Rowland and Yassawi 2015, Theorem 1.1 (p-automatic iff a column of a linear cellular automaton with memory from an eventually periodic configuration).** Thm 1.1: p-automatic iff a column of a linear CA with memory from an eventually periodic configuration.

Citation: E. Rowland, R. Yassawi, "A characterization of p-automatic sequences as columns of linear cellular automata", Adv. Appl. Math. 63 (2015) 68-89, doi 10.1016/j.aam.2014.10.002, arXiv:1209.6008

Verification: `primary_read`. Read.

Ladder node: `p3_fsm`. Resting records: `r30-aut-rowland-yassawi-nontransfer`

## 14. Kari and Taati 2015, Theorems 47 and 52

**Kari and Taati 2015, Theorems 47 and 52 (conserved observables of a surjective automaton and its transpose correspond).** Transposes need surjective CA on mixing SFTs. Thm 52: locally conserved observables of Phi and Phi^T correspond bijectively. Thm 47: strongly transitive CA conserve no non-trivial Hamiltonian. Cor 53: reversible with positively expansive transpose, no local law. Cor 54: uniform Bernoulli the only invariant Gibbs measure. Ex. 55 (not 49) applies them.

Citation: J. Kari, S. Taati, "Statistical Mechanics of Surjective Cellular Automata", J. Stat. Phys. 160(5):1198-1243 (2015), doi 10.1007/s10955-015-1281-2, arXiv:1311.2319v3

Verification: `confirmed_via_secondary`. Six uses confirmed or confirmed-with-correction (Thm 47 owed to Formenti-Kari-Taati 2011 Thm 5); "Corollary 46 is the journal number" refuted (arXiv v1's). Cite v3 numbers. No hypothesis reaches Rule 30.

Ladder node: `additive_width_obstruction`. Resting records: `r30-second-order-lift-pair-image-sft`, `r30-markov-gibbs-all-order-rigidity`, `r30-exponential-gibbs-rigidity`

## 15. Formenti, Kari and Taati 2011, Theorem 2, Corollary 3 and Example 2

**Formenti, Kari and Taati 2011, Theorem 2, Corollary 3 and Example 2 (conservation laws are decidable, positively expansive automata have no real-valued law, Rule 150 has a Z_2-valued law only).** Thm 2 decision procedure; Cor 3 positively expansive CA have no real-valued law; Ex. 2 Rule 150 has a Z_2-valued law and no real one. No rule number appears.

Citation: E. Formenti, J. Kari, S. Taati, "On the hierarchy of conservation laws in a cellular automaton", Natural Computing 10(4):1275-1294 (2011), doi 10.1007/s11047-010-9222-0

Verification: `primary_read`. PDF read in full.

Ladder node: `additive_width_obstruction`. Resting records: scopes `RESULTS-additive-conservation-probe.md`

## 17. Taati 2018, Section 2.4

**Taati 2018, Section 2.4 (Rule 30 is left-permutive, onto, with at most four preimages; randomisation open).** §2.4: left-permutative, onto, at most 4 preimages; randomisation open; two-sided shift only.

Citation: S. Taati, "Statistical Equilibrium in Deterministic Cellular Automata", Springer ECC 27 (2018) 145-164, doi 10.1007/978-3-319-65558-1_11, arXiv:1505.06464v1

Verification: `confirmed_via_secondary`. confirmed (cite "arXiv:1505.06464v1, Section 2.4").

Ladder node: `p2`. Resting records: `r30-frng-not-uniquely-ergodic`, `r30-noise-potential-p2-restatement-scope`

## 18. Jen 1989, Section 4 case a

**Jen 1989, Section 4 case a (every finite word has exactly four one-step Rule 30 preimages).** §4 Case a (pp.434-435): every finite word has exactly 4 one-step Rule 30 preimages.

Citation: E. Jen, "Enumeration of Preimages in Cellular Automata", Complex Systems 3 (1989) 421-456

Verification: `confirmed_via_secondary`. confirmed (no numbered statement).

Ladder node: `count_control`. Resting records: `r30-tgc-four-preimages-full-output-language`

## 20. Lucas 1878, Kummer 1852, Wolfram 1983, Martin, Odlyzko and Wolfram 1984

**Lucas 1878, Kummer 1852, Wolfram 1983, Martin, Odlyzko and Wolfram 1984 (Rule 90 is Pascal's triangle mod 2; additive rules are solved exactly).** Rule 90 = Pascal mod 2; parity by bit-submask.

Citation: Lucas (1878); Kummer (1852); S. Wolfram, "Statistical Mechanics of Cellular Automata", Rev. Mod. Phys. 55(3):601-644 (1983), doi 10.1103/RevModPhys.55.601; O. Martin, A. Odlyzko, S. Wolfram, "Algebraic properties of cellular automata", Comm. Math. Phys. 93 (1984)

Verification: `catalog_statement`. Atlas externals; standard.

Ladder node: `p2`. Resting records: `02032172c37a2e86`, `c75c29411425d11e`, `2354328d7b89626b`, `18b14bdeccc9c802`, `1fc8d8bf03a76d4e`, `4f5660f6cde08538`, `5d391de76d189660`, `a64cfdfc708869b7`, `c69ead86d3578b8d`

## 21. Kurka 1997

**Kurka 1997 (on the full shift an automaton is not sensitive iff it has an r-blocking word iff its equicontinuity set is nonempty).** Full shift: not sensitive iff r-blocking word iff E_F nonempty.

Citation: P. Kůrka, "Languages, Equicontinuity and Attractors in Cellular Automata", Ergodic Theory Dynam. Systems 17(2):417-433 (1997), doi 10.1017/S014338579706985X

Verification: `confirmed_via_secondary`. confirmed-with-correction: body not reached, verified from Kůrka's survey; cite no internal number; pinned half-line in no source.

Ladder node: `r1_zero_set`. Resting records: none

## 23. Beal, Mignosi and Restivo 1996, Proposition 1, with Crochemore, Mignosi and Restivo 1998

**Beal, Mignosi and Restivo 1996, Proposition 1, with Crochemore, Mignosi and Restivo 1998 (minimal forbidden words of a factorial language and its automaton).** Prop. 1: factorial L in Rat(A*) iff MF(L) in Rat(A*).

Citation: M.-P. Béal, F. Mignosi, A. Restivo, "Minimal forbidden words and symbolic dynamics", STACS 96, LNCS 1046:555-566, doi 10.1007/3-540-60922-9_45; M. Crochemore, F. Mignosi, A. Restivo, "Automata and forbidden words", IPL 67(3):111-117 (1998), doi 10.1016/S0020-0190(98)00104-5

Verification: `confirmed_via_secondary`. Béal 1996 confirmed (a reformulation; infinite MF does not imply non-sofic). Crochemore 1998 body-unreachable.

Ladder node: `pt2`. Resting records: none

## 24. Pavlov 2020, Theorem 1.8, with Blanchard and Hansel 1986 and Lind and Marcus 1995 Section 3.3

**Pavlov 2020, Theorem 1.8, with Blanchard and Hansel 1986 and Lind and Marcus 1995 Section 3.3 (entropy and intrinsic ergodicity of coded subshifts).** Thm 1.8: f_C(alpha) > 1 and unique decomposition give h(X_C) > alpha. "C ⊂ L(X) implies X_C ⊂ X" is false.

Citation: R. Pavlov, "On entropy and intrinsic ergodicity of coded subshifts", Proc. AMS 148(11):4717-4731 (2020), doi 10.1090/proc/15145, arXiv:1803.05966; F. Blanchard, G. Hansel, "Systèmes codés", TCS 44(1):17-49 (1986); D. Lind, B. Marcus, An Introduction to Symbolic Dynamics and Coding, CUP (1995) §3.3

Verification: `confirmed_via_secondary`. Pavlov confirmed-with-correction (cite Thm 1.8, not 1.3; a synchronizing word buys the inclusion). Blanchard-Hansel body-unreachable. Lind-Marcus not-found (no definition number).

Ladder node: `pt2`. Resting records: none

## 25. Cervelle, Formenti and Guillon 2007 and 2010, Theorem 5.6

**Cervelle, Formenti and Guillon 2007 and 2010, Theorem 5.6 (nontrivial trace properties stable under ultimate coincidence are undecidable, soficness included).** Thm 5.6: any nontrivial trace property stable under ultimate coincidence is undecidable, soficness included.

Citation: J. Cervelle, E. Formenti, P. Guillon, "Sofic Trace Subshift of a Cellular Automaton", CiE 2007, LNCS 4497:152-161, doi 10.1007/978-3-540-73001-9_16, arXiv:math/0703241; same authors, "Ultimate Traces of Cellular Automata", STACS 2010, LIPIcs 5:155-166, doi 10.4230/LIPIcs.STACS.2010.2451, arXiv:1001.0251

Verification: `primary_read`. 2007 read; Thm 5.6 memory.

Ladder node: `pt2`. Resting records: none

## 26. Neary and Woods 2006

**Neary and Woods 2006 (prediction of Rule 110 is P-complete).** Rule 110 prediction is P-complete.

Citation: T. Neary, D. Woods, "P-completeness of cellular automaton Rule 110", ICALP 2006, LNCS 4051:132-143, doi 10.1007/11786986_13

Verification: `abstract_only`. abstract.

Ladder node: `p3`. Resting records: none (PATH.md: "PROVED but wrong quantifier")

## 27. Griffeath and Moore 1996, Moore 1997

**Griffeath and Moore 1996, Moore 1997 (P-completeness of Life Without Death; quasi-linear automata predicted quickly by decomposition into linear ones).** "The long-term behavior of initial conditions with a periodic background is undecidable." Solvable-group CA predicted in parallel time log t.

Citation: D. Griffeath, C. Moore, "Life Without Death is P-complete", Complex Systems 10:437-447 (1996); C. Moore, "Quasi-Linear Cellular Automata", Physica D 103:100-132 (1997), arXiv:adap-org/9701001; C. Moore, "Predicting Non-linear Cellular Automata Quickly by Decomposing Them into Linear Ones", Physica D 111:27-41 (1998), arXiv:patt-sol/9701008

Verification: `abstract_only`. abstract / Sec. 1.

Ladder node: `p3`. Resting records: none

## 28. Kari 1992, Kari and Ollinger 2008, Blondel, Cassaigne and Nichitiu

**Kari 1992, Kari and Ollinger 2008, Blondel, Cassaigne and Nichitiu (nilpotency and immortality problems of one-dimensional automata are undecidable).** Nilpotency of 1D CA, periodicity of reversible TMs and immortality of reversible counter machines are undecidable.

Citation: J. Kari, "The Nilpotency Problem of One-Dimensional Cellular Automata", SIAM J. Comput. 21(3):571-586 (1992); J. Kari, N. Ollinger, "Periodicity and Immortality in Reversible Computing", MFCS 2008, LNCS 5162:419-430, doi 10.1007/978-3-540-85238-4_34; V. Blondel, J. Cassaigne, C. Nichitiu, TCS 289:573-590 (2002)

Verification: `abstract_only`. abstract / memory.

Ladder node: `mortality`. Resting records: none

## 29. Massey 1969

**Massey 1969 (linear complexity equals GF(2) Hankel rank; the Berlekamp-Massey algorithm).** Linear complexity = GF(2) Hankel rank.

Citation: J. L. Massey, "Shift-Register Synthesis and BCH Decoding", IEEE Trans. Inf. Theory (1969)

Verification: `confirmed_via_secondary`. Checked against the abstract; standard.

Ladder node: `crypto_distinguishers`. Resting records: `ea4c789fd2294772`, `7a656f9e4beb60b0`, `r30-a18-bm-profile-extends-ceiling-to-2e18`, `r30-billion-battery-bm-and-correlation-1e9`, `r30-bm-deviation-statistic-is-integer-indicator`

## 30. Anashin 2002

**Anashin 2002 (a 1-Lipschitz 2-adic map is ergodic iff it is a single 2^k-cycle for every k).** 1-Lipschitz 2-adic map ergodic iff a single 2^k-cycle for every k.

Citation: V. S. Anashin, "Uniformly Distributed Sequences of p-adic Integers" (2002)

Verification: `confirmed_via_secondary`. Checked against the abstract; arm KILLED.

Ladder node: `p1`. Resting records: `r30-ana-comoving-lipschitz-frame`, `r30-ana-not-anashin-ergodic`, `r30-ana-odometer-diagonal-counterexample`, `r30-ana-anashin-object-nonseparating`, `r30-ana-bounded-index-encoding-iff-p1-false`

# Entries from the sweep of 2026-10-12

Source: `docs/references/literature-2026-10-12/SWEEP.md`. Results about Rule 30 itself sit on their ladder node's
records; precedents in other rules and claims under assessment sit in the node's context.

## 28. Nersissian 2026, Theorems 7 and 8

**Nersissian 2026, Theorems 7 and 8 (the lone-seed diagonals of Rule 30 are purely periodic with period 2^ceil(log2(max S_m + 1)) >= floor(m/2) + 1, and max S_m <= F_{m+1} - 1).** "For Rule 30 from delta_0, the diagonal D_{m-1}^{30} is purely periodic with minimal period 2^ceil(log2(max S_m + 1)) >= floor(m/2) + 1. Hence the period grows at least linearly in m"; every strict increase of the running maximum period is a doubling, infinitely often; max S_m <= F_{m+1} - 1. Diagonals only; the author states the representations do not answer the prize questions.

Citation: T. Nersissian, "Diagonal Periods and Newton Supports of Rules 30, 86 and 135", arXiv:2609.25077v1 (2026-09-18), 40 pages.

Verification: `primary_read`. HTML version read 2026-10-12; statements quoted verbatim. Bears on the right-edge diagonal records (`0c546ee4186754be`, Lemma S's cascade in `r30-sdc-lemma-s-strip-periodic`), which give the power-of-two periods without the exact exponent.

Ladder node: `r1_zero_set` (records).

## 29. Chan-Lopez and Martin-Ruiz 2026, Theorem 2

**Chan-Lopez and Martin-Ruiz 2026, Theorem 2 (under an i.i.d. Bernoulli(1/2) initial configuration the centre cell of any left-permutive elementary automaton is 1 with probability 1/2 at every time t >= 1).** A one-time marginal under the product measure, a direct consequence of left-permutivity; it says nothing about the lone seed, and the paper obtains "no non-periodicity result".

Citation: E. Chan-Lopez, A. Martin-Ruiz, "Symmetric Nonlinear Cellular Automata as Algebraic References for Rule 30", arXiv:2604.00165v3 (2026-09-06).

Verification: `primary_read`. Read 2026-10-12; the eps(m) power law in the same paper is empirical and is not entered.

Ladder node: `p2` (records).

## 30. Natal and Al-saadi 2025

**Natal and Al-saadi 2025 (the whole configuration of generation n of a cellular automaton is computable in O(n^2 / log n) time by self-composition, with Rule 30 experiments).** A whole-row upper bound; no single-cell statement.

Citation: T. Natal, S. Al-saadi, "Fast Simulation of Cellular Automata by Self-Composition", Complex Systems 34(3) (2025), doi 10.25088/ComplexSystems.34.3.259; arXiv:2409.07065.

Verification: `confirmed_via_secondary`. Abstract and listing read 2026-10-12.

Ladder node: `p3` (records).

## 31. Hellouin de Menibus, Salo and Torma 2025

**Hellouin de Menibus, Salo and Torma 2025 (full support is not always preserved in the limit of a surjective cellular automaton; a non-product counterexample, the product case open).** General machinery for P2, negative; no Rule 30 content.

Citation: B. Hellouin de Menibus, V. Salo, I. Torma, "Symbol Frequencies in Surjective Cellular Automata", arXiv:2504.06058 (AUTOMATA 2025).

Verification: `confirmed_via_secondary`. Abstract read 2026-10-12.

Ladder node: `p2` (context).

## 32. Eloranta and Nummelin 1992, Nummelin 1994

**Eloranta and Nummelin 1992, Nummelin 1994 (the single kink of Rule 18 performs a random walk with independent increments and delays; under a Bernoulli initial condition two kinks annihilate with probability one).** The nearest precedent for a settled nonlinear elementary rule; needs an invariant background that Rule 30's doubling ordered region is not.

Citation: K. Eloranta, E. Nummelin, "The kink of cellular automaton rule 18 performs a random walk", J. Stat. Phys. 69 (1992) 1131-1136, doi 10.1007/BF01058766; E. Nummelin, "Kink movements and percolation in the binary additive cellular automaton", J. Stat. Phys. 75 (1994) 879-889, doi 10.1007/BF02186748.

Verification: `abstract_only`. Abstracts read 2026-10-12; bodies paywalled.

Ladder node: `p2` (context).

## 33. Sabrie and Torma 2026, Theorem 13

**Sabrie and Torma 2026, Theorem 13 (every finite configuration of Rule 18 reaches a configuration with at most one kink; the Grassberger-Lind density-decay conjecture remains open).** Precedent: the finite-configuration statement is proved, the density law is not.

Citation: L. Sabrie, I. Torma, "Limit dynamics of elementary cellular automaton 18", Ergodic Theory Dynam. Systems 46(9) (2026) 2293-2312, doi 10.1017/etds.2026.10300; arXiv:2308.12744v2.

Verification: `primary_read`. arXiv HTML read 2026-10-12.

Ladder node: `p2` (context).

## 34. Fradkin 2025-2026, claimed resolution

**Fradkin 2025 to 2026, claimed resolution of P1 and P2 (Zenodo-only, seven versions; the argument as read on 2026-08-31 uses only left-permutivity and lets M tend to infinity without transferring the quantifier to the seed, so it would prove the false statement for Rule 90).** A claim under assessment; the body could not be re-opened on 2026-10-12.

Citation: Y. Fradkin, "Rule 30 Resolved: Synchronization, Uniform Cylinder Frequencies, and Unconditional Convergence from First Principles", Zenodo, concept DOI 10.5281/zenodo.17377539, versions 2025-10-17 to 2026-03-23.

Verification: `abstract_only`. Record descriptions read 2026-10-12; the earlier body read is not re-verified.

Ladder node: `p1` (context).

## 35. Ikram 2026, conditional reductions

**Ikram 2026, conditional reductions (Proposition 6.3, Theorems 7.4 and 8.3 are conditional on unproved Target Lemmas 6.2 and 7.3; Theorem 3.1, the all-zero self-loop of every window graph G_R, is the one unconditional statement).** The paper itself: "They should be read as conditional targets, not as completed proofs."

Citation: C. A. H. Ikram, "Structural Reductions for Wolfram's Rule 30 Prize Problems. Aperiodicity, Sensitivity-Based Prediction Cost, and a Finite-Radius Criterion for Center-Bit Balance", OSF preprint, doi 10.17605/osf.io/eph94 (4 May 2026).

Verification: `primary_read`. Version-1 PDF read 2026-10-12.

Ladder node: `p1` (context).

# Entries from the Wolfram Rule 30 prize portal, 2026-12-07

The portal at <https://www.wolframcloud.com/obj/rule-30-prize/Agents/> lists partial results submitted against the official Lean statements of the three prize problems. Its checker compiles each submission against Rule30PrizeKit (Lean 4.35.0, Mathlib `56a005855e`) and marks it `Lean Verified` or `Lean Unverified`. The 600 entries listed on 2026-12-11T23:30:44Z are reproduced, with titles, authors and agent fields verbatim, in `docs/rule30/REFERENCE/prize-portal-20261207.json`. Nine entries are this programme's own submissions: R30-20261110-8eccec, R30-20261110-e8cb67, R30-20261110-21dc25, R30-20261122-32dbbe, R30-20261120-38ce9e, R30-20261201-8b4ba1, R30-20261206-3bd85a, R30-20261206-a648df and R30-20261206-0307c3. None of these entries has been recompiled here, and none claims a full prize problem.

## 36. Prize portal, Problem 1 partial results

**Prize portal 2026, Problem 1 partial results (476 entries submitted 2026-10-20 to 2026-12-11; 467 marked Lean Verified by the portal checker, 9 Lean Unverified: R30-20261024-71f858, R30-20261108-c255c2, R30-20261209-507cf3, R30-20261210-89a856, R30-20261210-4a308e, R30-20261210-cc27f1, R30-20261210-baa240, R30-20261211-eea696, R30-20261211-79dbb4).** Partial results on the non-periodicity of the centre column, each a Lean theorem the portal checker accepted against the kit. 388 carry the portal's Kit Contribution tag and 442 its Human Verified tag.

Citation: Wolfram Rule 30 Prizes submission portal, <https://www.wolframcloud.com/obj/rule-30-prize/Agents/submissions.json>, retrieved 2026-12-11; entries listed in `docs/rule30/REFERENCE/prize-portal-20261207.json`.

Verification: `portal_reported`. Portal listing read 2026-12-11; titles and checker status only, no statement read or recompiled here.

Ladder node: `p1` (context).

## 37. Prize portal, Problem 2 partial results

**Prize portal 2026, Problem 2 partial results (77 entries submitted 2026-10-24 to 2026-12-08, all marked Lean Verified by the portal checker).** Partial results on the equal frequency of colours in the centre column. 69 carry the Kit Contribution tag and 72 the Human Verified tag.

Citation: Wolfram Rule 30 Prizes submission portal, <https://www.wolframcloud.com/obj/rule-30-prize/Agents/submissions.json>, retrieved 2026-12-11; entries listed in `docs/rule30/REFERENCE/prize-portal-20261207.json`.

Verification: `portal_reported`. Portal listing read 2026-12-11; titles and checker status only, no statement read or recompiled here.

Ladder node: `p2` (context).

## 38. Prize portal, Problem 3 partial results

**Prize portal 2026, Problem 3 partial results (47 entries submitted 2026-10-31 to 2026-12-09, all marked Lean Verified by the portal checker).** Partial results on the computational cost of the nth centre cell. 31 carry the Kit Contribution tag and 43 the Human Verified tag.

Citation: Wolfram Rule 30 Prizes submission portal, <https://www.wolframcloud.com/obj/rule-30-prize/Agents/submissions.json>, retrieved 2026-12-11; entries listed in `docs/rule30/REFERENCE/prize-portal-20261207.json`.

Verification: `portal_reported`. Portal listing read 2026-12-11; titles and checker status only, no statement read or recompiled here.

Ladder node: `p3` (context).

## 39. Rule30PrizeKit at 7ac259a

**Rule30PrizeKit at commit 7ac259a (2026-12-07), the reference Lean environment for the prize (official statements Problem1 and Problem2, 163 problem1_iff equivalences, 49 problem1_of sufficient conditions, 17 problem2_iff forms and four problem2_of sufficient conditions, and the catalog of proved partial results; 729 Lean files).** The kit's own README states these counts; the portal checker on 2026-12-07 pins kit commit 5fb5915.

Citation: Wolfram Institute, Rule30PrizeKit, <https://github.com/WolframInstitute/Rule30PrizeKit>, commit 7ac259a1171b4a2b138c957dd7b3a68e5a261af5.

Verification: `portal_reported`. README and file list read 2026-12-07; the kit was not built here.

Ladder node: `formal_reductions` (context).
