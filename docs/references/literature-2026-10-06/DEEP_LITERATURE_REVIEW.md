# Deeper cross-disciplinary literature review for the Rule 30 project

Review date: 6 October 2026.

**Literature review only. No Rule 30 prize problem, all-width settling theorem, or new computational shortcut is proved here.**

## Coverage and access

**Zenodo:** Direct repository records and README/description inspected; artifacts not executed.

**Researchgate:** Used for paper discovery and citation leads; technical conclusions checked against primary manuscripts where obtainable. Read-full-text labels not treated as proof of complete access.

**Semantic Scholar:** Domain-targeted searches and native/API/DOI access attempted; direct retrieval failed. No claim of complete Semantic Scholar citation-graph coverage.

**Iacr:** Followed ePrint and publisher records, then author-hosted PDFs when ePrint downloads failed. Newly retrieved full manuscripts include 2026/1193 and 2024/1335.

**Older Research:** Historical chains back to 1852 and 1913. Bibliographic identification is not claimed to equal reading the original proofs.

**Repository Effects:** No user repository accessed, changed, rebuilt, or catalogued.

## Most relevant proposed transfers

### 1. Exact event-time regularity through whole-run amalgamation
For a fixed finite right seed y, a periodic drive w of period p, and a zero phase r, let E(w,y,r) be the set of k for which the first right cell at time pk+r equals one. The desired visible response is eventually periodic if each of these finitely many event-time sets is ultimately periodic. The unary word a^k must encode elapsed macrotime, not the number of events.

Anand et al., Section 4.3, supplies a theorem about unary languages accepted by an amalgamation system. Its assumptions concern admissible embeddings of complete runs, a well-quasi-order, and compatible concatenation of inserted gaps. Applying it here would require proving those assumptions for the actual histories with the seed and drive fixed. Ordinary word-subsequence embedding does not provide them.

The finite-basis/additive-length mechanism is a possible alternative to proving that every return stops. It allows an eventually repeating event sequence. It has not been instantiated for Rule 30.

### 2. Domination of event cost by finite-origin cost
For a finite exact run rho from y, put f(rho)=the number of H visits and g(rho)=the initial width of y. The all-seed finite-return target is equivalent to: for each r there is a finite B(r) such that g(rho)<=r implies f(rho)<=B(r). More simply: f(rho)<=B(g(rho)) for all exact runs. This permits arbitrarily fast growth of B.

The equivalence follows because there are finitely many seeds of width at most r and the evolution is deterministic. Regular cost functions supply a formalism preserving boundedness rather than exact costs. The unproved part is an applicable representation of the exact Rule 30 histories and a proof of domination; defining B from the desired conclusion would be circular.

### 3. Nonlocal cancellation from complementary bijections
The Garsia–Milne principle constructs a bijection on residual finite sets from two bijections on larger sets. The proposed use is to combine exact partial matchings in the Hankel-history branch. Every match must preserve source labels, physical time, allowed edges, and whichever marker is being used. A residual family with uniformly known parity is still missing.

### 4. Finite families of nonlinear proof relations up to valid symmetry
Equivariant Gröbner-basis results concern finite generation despite infinitely many variables, under strong symmetry and order assumptions. A possible transfer would use a proved phase- and origin-preserving monoid of history transformations. Arbitrary lattice relabelings are invalid. No such sufficient Rule 30 symmetry or certificate family is established.

## Annotated source ledger

Access levels are deliberately explicit. A “full manuscript inspected” entry means the relevant sections were examined, not every theorem independently reproved. Historical records and abstract-only leads must not be cited as independently audited proofs.

### 1. Über die Ergänzungssätze zu den allgemeinen Reciprocitätsgesetzen (1852)
Ernst Eduard Kummer. Journal für die reine und angewandte Mathematik 44, 93–146.
Source: https://doi.org/10.1515/crll.1852.44.93
**Access:** Bibliographic record only; original proof not inspected.
**Proposed use:** Historical arithmetic root for carry-sensitive valuations.
**Missing transfer:** No valuation estimate on the actual Rule 30 observable is supplied.
DOI: 10.1515/crll.1852.44.93

### 2. Finiteness of the Odd Perfect and Primitive Abundant Numbers with n Distinct Prime Factors (1913)
Leonard Eugene Dickson. American Journal of Mathematics 35(4), 413–422.
Source: https://doi.org/10.2307/2370405
**Access:** Original bibliographic record checked; relevant order-theoretic consequence examined in later primary papers.
**Proposed use:** Finite-basis arguments can concern an order on proof objects, rather than a finite state space.
**Missing transfer:** A valid fixed-dimensional or otherwise well-quasi-ordered encoding must be proved.
DOI: 10.2307/2370405

### 3. On a Problem of Formal Logic (1930)
Frank P. Ramsey. Proceedings of the London Mathematical Society, series 2, 30, 264–286.
Source: https://doi.org/10.1112/plms/s2-30.1.264
**Access:** Original publication metadata checked; applications examined in modern cost and transition-invariant papers.
**Proposed use:** Global comparisons along an infinite execution, not just isolated one-step decreases.
**Missing transfer:** Requires a sound finite classification of the relevant composed relations.
DOI: 10.1112/plms/s2-30.1.264

### 4. Démonstration d'une hypothèse de M. Artin (1935)
Claude Chevalley. Abhandlungen aus dem Mathematischen Seminar der Universität Hamburg 11, 73–75.
Source: https://doi.org/10.1007/BF02940714
**Access:** Publisher bibliographic record; original proof not inspected.
**Proposed use:** Root of exact divisibility methods that do not require statistical independence.
**Missing transfer:** Raw Rule 30 gate equations do not automatically meet useful degree-versus-variable conditions.
DOI: 10.1007/BF02940714

### 5. Ordering by Divisibility in Abstract Algebras (1952)
Graham Higman. Proceedings of the London Mathematical Society, series 3, 2, 326–336.
Source: https://doi.org/10.1112/plms/s3-2.1.326
**Access:** Publisher record checked; theorem and uses examined through Haines and modern primary manuscripts.
**Proposed use:** Well-quasi-ordering of finite structured objects may support a finite family of proof patterns.
**Missing transfer:** Arbitrary word embeddings need not preserve Rule 30 adjacency, phases, or origin.
DOI: 10.1112/plms/s3-2.1.326

### 6. A Method for Synthesizing Sequential Circuits (1955)
George H. Mealy. Bell System Technical Journal 34(5), 1045–1079.
Source: https://doi.org/10.1002/j.1538-7305.1955.tb03788.x
**Access:** Publisher and Bell Labs records/abstract examined; full original not read.
**Proposed use:** Historical root of the exact transducer-property framework developed in the 2026 cryptanalysis paper.
**Missing transfer:** A finite transducer for one sweep does not provide bounded-state temporal evolution.
DOI: 10.1002/j.1538-7305.1955.tb03788.x

### 7. Zeroes of Polynomials Over Finite Fields (1964)
James Ax. American Journal of Mathematics 86(2), 255–261.
Source: https://doi.org/10.2307/2373163
**Access:** Original publication record only; later primary statements and refinements examined.
**Proposed use:** Exact parity or higher divisibility of families of constrained histories.
**Missing transfer:** An applicable uniform bound must survive fixed-seed and output constraints.
DOI: 10.2307/2373163

### 8. On Context-Free Languages (1966)
Rohit J. Parikh. Journal of the ACM 13(4), 570–581.
Source: https://doi.org/10.1145/321356.321364
**Access:** Publisher abstract and bibliographic record; connection checked in the amalgamation paper.
**Proposed use:** Exact sets of unary lengths can be ultimately periodic even when derivations are not finite-state.
**Missing transfer:** No context-free representation of the actual event-time language has been established.
DOI: 10.1145/321356.321364

### 9. On Free Monoids Partially Ordered by Embedding (1969)
Leonard H. Haines. Journal of Combinatorial Theory 6(1), 94–98 (1969); earlier Berkeley report ERL-M219 (1967).
Source: https://www2.eecs.berkeley.edu/Pubs/TechRpts/1967/Archive/ERL-m-219.pdf
**Access:** Full 1967 primary report inspected, including Theorems 1–3; 1969 publication record checked.
**Proposed use:** Finite bases under embedding; distinguishes lossless exact languages from regular upward/downward closures.
**Missing transfer:** Regularity of a closure does not prove regularity of the original event-time language.
DOI: 10.1016/S0021-9800(69)80111-0
The linked file is the 1967 author report; the DOI identifies the 1969 journal publication.

### 10. On the Laws of a Metabelian Variety (1967)
D. E. Cohen. Journal of Algebra 5, 267–273.
Source: https://arxiv.org/pdf/0908.1777
**Access:** Historical reference identified in Hillar–Sullivant; original paper not retrieved.
**Proposed use:** Older algebraic antecedent of finite generation up to symmetry.
**Missing transfer:** Use the later inspected theorem for technical hypotheses; not an independently audited original result.

### 11. Problèmes combinatoires de commutation et réarrangements (1969)
Pierre Cartier; Dominique Foata. Lecture Notes in Mathematics 85, Springer.
Source: https://www.mat.univie.ac.at/~slc/books/cartfoa.html
**Access:** Authorized electronic reedition record inspected; inversion machinery studied through its Krattenthaler appendix.
**Proposed use:** Preserve order of dependent events while permitting only justified commutations.
**Missing transfer:** Actual Rule 30 history weights and permitted commutations must be identified.

### 12. On a Theorem of Ax (1971)
Nicholas M. Katz. American Journal of Mathematics 93(2), 485–499.
Source: https://doi.org/10.2307/2373389
**Access:** Original bibliographic record; proof not retrieved.
**Proposed use:** Historical refinement of divisibility bounds for polynomial zero counts.
**Missing transfer:** No direct arithmetic estimate for the singleton or driven response is obtained.
DOI: 10.2307/2373389

### 13. Method for Constructing Bijections for Classical Partition Identities (1981)
Adriano M. Garsia; Stephen C. Milne. Proceedings of the National Academy of Sciences 78(4), 2026–2028.
Source: https://doi.org/10.1073/pnas.78.4.2026
**Access:** Original research record/abstract checked; principle examined in the full Ekhad–Zeilberger 2025 treatment.
**Proposed use:** Build a nonlocal cancellation/bijection from simpler matchings on larger finite sets.
**Missing transfer:** Need a known residual family and weight-preserving identifications at every determinant order.
DOI: 10.1073/pnas.78.4.2026

### 14. A Rogers–Ramanujan Bijection (1981)
Adriano M. Garsia; Stephen C. Milne. Journal of Combinatorial Theory, Series A 31(3), 289–339.
Source: https://doi.org/10.1016/0097-3165(81)90062-5
**Access:** Publisher record and citation chain only; 51-page original not fully read.
**Proposed use:** Substantial historical application of the involution principle.
**Missing transfer:** No claim that the specific partition bijection maps to Rule 30 histories.
DOI: 10.1016/0097-3165(81)90062-5

### 15. Limitedness Theorem on Finite Automata with Distance Functions (1982)
Kosaburo Hashiguchi. Journal of Computer and System Sciences 24(2), 233–244.
Source: https://doi.org/10.1016/0022-0000(82)90051-4
**Access:** Publication metadata checked; full original blocked; role examined in Colcombet.
**Proposed use:** Bound existence without requiring exact numerical costs to be retained.
**Missing transfer:** Must represent the actual history cost in the applicable model.
DOI: 10.1016/0022-0000(82)90051-4

### 16. Factorization Forests of Finite Height (1990)
Imre Simon. Theoretical Computer Science 72(1), 65–94.
Source: https://doi.org/10.1016/0304-3975(90)90047-L
**Access:** Bibliographic record and later primary use checked; original full text not retrieved.
**Proposed use:** Bounded-depth decomposition of arbitrarily long products over a fixed finite algebra.
**Missing transfer:** The finite algebra must retain the needed guarded cost; a known boundary action alone is insufficient.
DOI: 10.1016/0304-3975(90)90047-L

### 17. Loop-Erased Walks and Total Positivity (2001)
Sergey Fomin. Transactions of the American Mathematical Society 353(9), 3563–3583.
Source: https://arxiv.org/pdf/math/0004083
**Access:** Full manuscript inspected around Theorems 6.1, 6.4, and 7.1.
**Proposed use:** Determinant cancellation for path models with genuine loops.
**Missing transfer:** On an acyclic layered graph this reduces to the existing path method; positivity is not odd parity.
DOI: 10.1090/S0002-9947-01-02824-0

### 18. Tight Bounds for Chevalley–Warning–Ax–Katz Type Estimates, with Improved Applications (2004)
Oscar Moreno; Kenneth W. Shum; Francis N. Castro; P. Vijay Kumar. Proceedings of the London Mathematical Society 88(3), 545–564.
Source: https://doi.org/10.1112/S002461150301462X
**Access:** Primary abstract and publication record inspected; complete proof not audited.
**Proposed use:** Support-sensitive divisibility bounds instead of a degree-only or independence argument.
**Missing transfer:** The actual constrained polynomial support still needs an all-scale estimate.
DOI: 10.1112/S002461150301462X

### 19. The ANF of the Composition of Addition and Multiplication mod 2^n with a Boolean Function (2005)
An Braeken; Igor Semaev. Fast Software Encryption 2005, LNCS 3557, 112–125.
Source: https://doi.org/10.1007/11502760_8
**Access:** Primary institutional record checked; relevant theorem inspected through the 2024 paper and its new proof.
**Proposed use:** Older exact arithmetic monomial theorem behind modern carry analysis.
**Missing transfer:** Modular-addition monomials and support-index increment are not interchangeable without a map.
DOI: 10.1007/11502760_8

### 20. The Theory of Heaps and the Cartier–Foata Monoid (2006)
Christian Krattenthaler. Appendix to the electronic reedition of Cartier–Foata.
Source: https://irma.math.unistra.fr/~foata/paper/pub11Kratt.pdf
**Access:** Full appendix inspected, especially heap definition and Theorem 4.1; inversion page rendered.
**Proposed use:** Global sign-reversing cancellation based on a distinguished minimal dependent piece.
**Missing transfer:** Need exact history-to-heap correspondence and coefficientwise finiteness.

### 21. Finite Gröbner Bases in Infinite Dimensional Polynomial Rings and Applications (2012)
Christopher J. Hillar; Seth Sullivant. Advances in Mathematics 229(1), 1–25.
Source: https://arxiv.org/pdf/0908.1777
**Access:** Full manuscript inspected, especially Theorems 1.1 and 2.12 and the symmetry/monoid hypotheses.
**Proposed use:** A finite family of nonlinear relation schemas may represent unbounded-variable certificates.
**Missing transfer:** Rule 30 adjacency and a fixed origin do not admit arbitrary index permutations.
DOI: 10.1016/j.aim.2011.08.009

### 22. Regular Cost Functions, Part I: Logic and Algebra over Words (2013)
Thomas Colcombet. Logical Methods in Computer Science 9(3:3), 1–47.
Source: https://arxiv.org/pdf/1212.6937
**Access:** Full manuscript inspected around cost equivalence, Proposition 1, stabilization monoids and factorization machinery.
**Proposed use:** Express finite return counts as cost domination by initial seed width, allowing an unspecified finite correction function.
**Missing transfer:** An exact or sound cost representation of the actual histories must first be constructed.
DOI: 10.2168/LMCS-9(3:3)2013

### 23. Decidability of the HD0L Ultimate Periodicity Problem (2013)
Fabien Durand. RAIRO–Theoretical Informatics and Applications 47(2), 201–214.
Source: https://arxiv.org/pdf/1111.3268
**Access:** Full manuscript inspected around the main theorem and treatment of growing/non-growing letters.
**Proposed use:** Ultimate periodicity can be decided for a coded growing substitution system.
**Missing transfer:** An exact finite-alphabet morphic presentation of the response has not been established.
DOI: 10.1051/ita/2013035

### 24. Verifying Unboundedness via Amalgamation (2024)
Ashwani Anand; Sylvain Schmitz; Lia Schütze; Georg Zetzsche. 39th Annual ACM/IEEE Symposium on Logic in Computer Science (LICS 2024).
Source: https://arxiv.org/html/2405.10296v2
**Access:** Full manuscript inspected: admissible embeddings, gap amalgamation, and Lemmas 4.2–4.3; effectiveness distinguished.
**Proposed use:** Prove ultimate periodicity of exact event times through a well-quasi-order on complete runs and compatible gap insertion.
**Missing transfer:** Both the source-preserving run order and concatenative amalgamation remain unproved for Rule 30.
DOI: 10.1145/3661814.3662133

### 25. Perfect Monomial Prediction for Modular Addition (2024)
Kai Hu; Trevor Yap. IACR Transactions on Symmetric Cryptology; ePrint 2024/1335.
Source: https://hukaisdu.github.io/files/papers/2024-perfect-monomial-prediction.pdf
**Access:** Author-hosted full PDF obtained; Sections 2–3 and the proof of Theorem 2 inspected.
**Proposed use:** Replace approximate local carry propagation by an exact whole-operation monomial criterion.
**Missing transfer:** No fast composition theorem for successive Rule 30 generations follows.

### 26. Experimenting with the Garsia–Milne Involution Principle (2025)
Shalosh B. Ekhad; Doron Zeilberger. SIGMA 21, 015, 6 pages.
Source: https://emis.muni.cz/journals/SIGMA/2025/015/sigma25-015.pdf
**Access:** Full article inspected; the general finite-set bijection construction is the relevant part.
**Proposed use:** Compose complementary matchings instead of demanding one canonical local pairing.
**Missing transfer:** Need an explicit second matching and a residual set whose parity is known uniformly.
DOI: 10.3842/SIGMA.2025.015

### 27. Integral Cryptanalysis in Characteristic p (2025)
Tim Beyne; Michiel Verbauwhede. ASIACRYPT 2025, LNCS 16245, 66–96; online 8 December 2025.
Source: https://eprint.iacr.org/2025/932
**Access:** ePrint record, publisher abstract, and references inspected; full PDF retrieval failed.
**Proposed use:** Further finite-field and Newton-polyhedral development of the ultrametric cancellation route.
**Missing transfer:** No exact claimed theorem from inaccessible sections is used as a premise.
DOI: 10.1007/978-981-95-5018-0_3
Springer generated citation may use a later book year; conference and online date are given explicitly.

### 28. Cryptanalytic Properties of Mealy Machines (2026)
Zhongfeng Niu; Tim Beyne; Kai Hu; Meiqin Wang. CRYPTO 2026, LNCS 16805, 374–405; ePrint 2026/1193.
Source: https://hukaisdu.github.io/files/papers/2026-1193-mealy-machines.pdf
**Access:** Author-hosted 53-page manuscript obtained; Sections 2–4, Theorem 2, boundary conditions and compact-constraint criterion inspected.
**Proposed use:** Exact property transport using partial state maps and products of small matrices for compatible chunk factorizations.
**Missing transfer:** Fixed local state and factorized probes must hold for the desired composed relation; one sweep is not all-time closure.
DOI: 10.1007/978-3-032-35412-9_13

### 29. Transition Invariants Revisited: Termination Witnesses and Their Validation (2026)
Dirk Beyer; Marek Jankola; Marian Lingsch-Rosenfeld. CAV 2026, 28–53.
Source: https://link.springer.com/chapter/10.1007/978-3-032-32537-2_2
**Access:** Primary full-text sections on transition invariants and validation inspected, including finite-state hypothesis of Theorem 3.
**Proposed use:** Independent validation of a future termination argument rather than trusting a synthesizer.
**Missing transfer:** Finite-state cycle reductions cannot replace an argument excluding infinite growth.
DOI: 10.1007/978-3-032-32537-2_2

### 30. Reproduction Package: Transition Invariants Revisited: Termination Witnesses and Their Validation (2026)
Dirk Beyer; Marek Jankola; Marian Lingsch-Rosenfeld. Zenodo; version CAV26-artifact-evaluation-submission.
Source: https://zenodo.org/records/19812377
**Access:** Repository metadata and README inspected. Package not downloaded or executed.
**Proposed use:** Concrete witness exchange and validator infrastructure.
**Missing transfer:** Not a supplied Rule 30 rank or proof; unbounded arithmetic and semantics need explicit preservation.
DOI: 10.5281/zenodo.19812377

### 31. Sound and Complete Witnesses for Template-Based Verification of LTL Properties on Polynomial Programs (2024)
Krishnendu Chatterjee; Amir Kafshdar Goharshady; Ehsan Kafshdar Goharshady; Mehrdad Karrabi; Đorđe Žikelić. FM 2024, LNCS 14933, 600–619; online 11 September 2024.
Source: https://link.springer.com/chapter/10.1007/978-3-031-71162-6_31
**Access:** Primary abstract, introduction, scope, and conclusion inspected; not a complete proof audit.
**Proposed use:** Witnesses can express eventual-always properties, including eventual absence of events.
**Missing transfer:** Synthesis result assumes polynomial program and witness templates; bitwise unbounded rows need a sound encoding.
DOI: 10.1007/978-3-031-71162-6_31

### 32. Artifact: Sound and Complete Witnesses for Template-Based Verification of LTL Properties on Polynomial Programs (2024)
Krishnendu Chatterjee; Amir Kafshdar Goharshady; Ehsan Kafshdar Goharshady; Mehrdad Karrabi; Đorđe Žikelić. Zenodo.
Source: https://zenodo.org/records/12518217
**Access:** Repository description and metadata inspected. Artifact not downloaded or run.
**Proposed use:** Reproducible implementation to evaluate after an applicable proof encoding exists.
**Missing transfer:** A successful bounded bit-vector experiment would not settle the arbitrary-width problem.
DOI: 10.5281/zenodo.12518217

