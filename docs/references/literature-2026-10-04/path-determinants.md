# Literature sweep 2026-10-04: path determinants, involutions and cancellation over GF(2) beyond LGV

Scope: Zeilberger's combinatorial matrix algebra, sign-reversing involutions for determinant
identities, Stembridge pfaffians, division-free determinant algorithms (which are
involution proofs in disguise), Smith-form and Schur-complement techniques for polynomial
matrices with a marker variable. Verification tags: **read** = statement read in the source;
**abstract** = abstract, Crossref or index page only; **unverified** = citation seen only in
a secondary source. Prior coverage (do not re-search): Lindström 1973, Gessel-Viennot 1985,
`path_determinant_audit.py`, `r30-hl-lgv-hankel-minor`.

Headline: over GF(2) every sign-reversing involution is a parity-pairing involution, so the
classical toolkit (Zeilberger 1985, Stembridge 1990, Rote 2001) applies verbatim with signs
dropped; Stembridge's pfaffian theorem is the only one that handles paths with free
endpoints, which is the situation of the marked Hankel minor (the source column is free). No
paper treats determinants of polynomial matrices "with a marker" as a named technique; the
Smith-form literature is algorithmic and gives nothing beyond what Gaussian elimination
over F_2[x] already provides.

## Leads (ranked)

### 1. Stembridge: nonintersecting paths with free endpoints give pfaffians (method)
J. R. Stembridge, "Nonintersecting paths, pfaffians, and plane partitions", Adv. Math.
83:96-131 (1990), doi 10.1016/0001-8708(90)90070-4 (**abstract**, Crossref record;
statement **unverified** this sweep).
Mapping: LGV needs fixed sources and sinks; the marked minor of `r30-hl-lgv-hankel-minor`
sums over paths whose source column is free. Stembridge's theorem expresses sums over
families of nonintersecting paths with a free end as a pfaffian; over F_2 a pfaffian is a
perfect-matching count mod 2, which is the matching object already used for P2
(`matching`). This is the direct route from the defect recurrence to a parity-of-matchings
statement.
Node: r1_zero_set, matching (method).
Next step: write the marked minor as a Stembridge pfaffian for T = 0, p = 2 and check that
the 15-step capture of `path_determinant_audit.py` is reproduced by the matching parity;
if so the T = 5, 10 cancellation is a matching-parity cancellation and can be attacked by a
pairing involution on matchings.

### 2. Zeilberger: determinant identities by sign-reversing involutions (method)
D. Zeilberger, "A combinatorial approach to matrix algebra", Discrete Math. 56:61-72
(1985), doi 10.1016/0012-365x(85)90192-x (**abstract**, Crossref record).
Mapping: the generic recipe: write each side of a determinant identity as a signed sum over
combinatorial objects, exhibit a sign-reversing involution on the difference. Over F_2 "sign
reversing" means "pairs objects", so any fixed-point-free involution on the path families of
the defect recurrence proves vanishing, and the fixed points of an involution are the
surviving terms. The involution principle (Garsia-Milne) composes such pairings.
Node: r1_zero_set (method).
Next step: none beyond lead 1.

### 3. Division-free determinant and pfaffian algorithms as involution proofs (method)
G. Rote, "Division-Free Algorithms for the Determinant and the Pfaffian: Algebraic and
Combinatorial Approaches", Computational Discrete Mathematics, LNCS 2122, 119-135 (2001),
doi 10.1007/3-540-45506-x_9; A. Urbańska, "Faster Combinatorial Algorithms for Determinant
and Pfaffian", Algorithmica 56:35-50 (2010), doi 10.1007/s00453-008-9240-9 (both
**abstract**, Crossref records).
Mapping: the Mahajan-Vinay clow-sequence algorithm computes det over any commutative ring
without division and is proved by a sign-reversing involution on clow sequences; over
F_2[x] it computes the marked determinant as a polynomial with no division by the marker.
This is the correct tool if the Smith-form route (lead 5) is wanted without fraction-field
arithmetic.
Node: r1_zero_set (method).

### 4. Determinants as signed perfect-matching sums (method)
A. Ayyer, "Determinants and perfect matchings", J. Combin. Theory Ser. A 120:304-314
(2013), doi 10.1016/j.jcta.2012.08.007 (**abstract**, Crossref record; the secondary
summary says the determinant is a generating function over Brauer diagrams with sign
replaced by crossing count, explaining det = Pf^2 for even antisymmetric matrices).
Mapping: over F_2 the crossing sign vanishes, so det equals the number of Brauer diagrams
mod 2; a second bridge from the Hankel minor to a matching count.
Node: r1_zero_set, matching (method).

### 5. Smith form over F_2[x] with a marker (method, generic)
E. Kaltofen, M. S. Krishnamoorthy, B. D. Saunders, "Fast Parallel Computation of Hermite and
Smith Forms of Polynomial Matrices", SIAM J. Algebraic Discrete Methods 8 (1987)
(**unverified**; users.cs.duke.edu listing); R. Wilkening, "A local construction of the
Smith normal form of a matrix polynomial", arXiv:0809.2978 (**unverified**, listing).
Mapping: with the source variable as the marker x, the marked Hankel matrix is a matrix over
F_2[x]; its Smith invariants factor the determinant and the largest invariant's x-adic
valuation is the "order" of `r30-hl-divisor-profile-order-65`. Nothing in the literature
is specific to a marker; the Schur complement of the unmarked block is the same computation.
Node: r1_zero_set (method, generic).
Next step: none; elimination over F_2[x] is already what the audit scripts do.

## Dead ends checked (do not recheck)
- "Zeilberger involution principle determinants modulo 2": only the Garsia-Milne
  experimentation note arXiv:2501.18061, not determinant-specific.
- Zeilberger holonomic ansatz for pfaffians (arXiv:1201.5253) and Koutschan "Advanced
  computer algebra for determinants" (arXiv:1112.0647): symbolic evaluation of structured
  determinants over Q, not F_2 path cancellation.
- arXiv:1408.6405 (Torelli pfaffian involution), arXiv:2602.13183 (particle annihilation
  determinants): identity-specific.
- "Determinants of polynomial matrices with a marker": no named technique in any search.
- Knus-Merkurjev-Rost-Tignol "The Book of Involutions": algebra with involution, unrelated.
- Crossref DOI 10.1016/j.jcta.2012.08.001 is a sandpile-monoid paper (Chapman et al.), not
  Ayyer; the correct Ayyer DOI is ...08.007.
- Crossref DOI 10.1016/0012-365X(85)90081-7 returns 404; Zeilberger 1985 is 90192-x.
