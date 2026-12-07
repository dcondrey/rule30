# Literature sweep 2026-10-04: moment matrices under polynomial basis change, Toeplitz-plus-Hankel, Hankel-transform invariance, orthogonal polynomials over finite fields

Scope: moment-matrix congruences under a basis change to a Chebyshev-type family q_n
with q_i q_j = q_{i+j} + q_{|i-j|}; Toeplitz-plus-Hankel matrices and their ranks and
determinants; invariance of the Hankel transform; orthogonal polynomials over finite
fields and their Hankel determinants; the free-walk Green function
1/((1+zx)(1+z/x)) and constant-term identities.
Verification tags: **read** = statement read in the source; **abstract** = abstract,
index page or Crossref record only; **unverified** = not confirmed at a primary page.

Headline: the object the catalog calls a "moment matrix in the Chebyshev basis" has a
published name, Chebyshev-Hankel matrix (Heinig 2001), and the published theorem is
that centrosymmetric Toeplitz-plus-Hankel matrices are exactly moment matrices in
Chebyshev bases; rank and determinant are therefore basis-change invariants of the
underlying functional, not new quantities. The Hankel transform (sequence of Hankel
determinants) is invariant under the binomial and invert transforms (Layman 2001,
Spivey-Steil 2006) and under the more general Cigler-Krattenthaler "linear
combinations of moments" calculus; all of this is over characteristic zero but the
congruence identities are integral and reduce mod 2. No paper treats orthogonal
polynomials over a finite field as a tool for Hankel determinants of a non-moment
sequence; Han's Hankel continued fraction (in hand) is the characteristic-free
substitute. Nothing here bears on P1 directly; the value is that it names and settles
the basis-change bookkeeping so the catalog does not re-derive it.

## Leads (ranked)

### 1. Heinig: Chebyshev-Hankel matrices = centrosymmetric Toeplitz-plus-Hankel (direct, bookkeeping)
Heinig, "Chebyshev-Hankel matrices and the splitting approach for centrosymmetric
Toeplitz-plus-Hankel matrices", Linear Algebra Appl. 327:181-196 (2001), doi
10.1016/S0024-3795(00)00300-1 (**abstract**, Crossref record; content from the
WebSearch digest: centrosymmetric Toeplitz-plus-Hankel matrices "can be investigated
through their 'splitting property' and considered as Hankel matrices (moment matrices)
in bases of Chebyshev polynomials, which are called Chebyshev-Hankel matrices"; a
superfast solver "based on real trigonometric transforms" is given).
Relevance: energy, r1_zero_set (bookkeeping). With q_n the Chebyshev-type basis
(q_i q_j = q_{i+j} + q_{|i-j|}, i.e. 2 T_i T_j = T_{i+j} + T_{|i-j|} up to the
normalisation), the Gram matrix of a linear functional L in that basis has entries
L(q_i q_j) = m_{i+j} + m_{|i-j|}, a Hankel plus a symmetric Toeplitz part; Heinig's
theorem is the converse. Over F_2 the factor 2 in 2 T_i T_j vanishes, so the q_n must
be normalised as q_n = 2 T_n (or taken as x^n + x^{-n} on the unit circle, the free-
walk convention) before reducing. The rank of the Chebyshev-Hankel matrix equals the
rank of the ordinary Hankel matrix of the same functional only when the basis change
is unimodular, which it is (triangular with unit diagonal in the x^n + x^{-n}
normalisation), so Hankel rank is basis-independent and the Chebyshev form adds no
information about P1; it changes only which minors are easy to evaluate.
Next step: state the unimodularity once in the catalog's moment-basis note and cite
Heinig; drop any separate rank computation in the Chebyshev basis.

### 2. Layman / Spivey-Steil: Hankel transform invariance under binomial and invert transforms (direct, bookkeeping)
Layman, "The Hankel transform and some of its properties", J. Integer Seq. 4 (2001),
Article 01.1.5 (**abstract**, journal PDF listing); Spivey, Steil, "The k-Binomial
Transforms and the Hankel Transform", J. Integer Seq. 9 (2006), Article 06.1.1
(**abstract**, journal PDF listing; WebSearch digest: "a new proof of the invariance
of the Hankel transform under the binomial transform of a sequence", generalising to
"the k-binomial transform, the rising k-binomial transform, and the falling
k-binomial transform").
Relevance: r1_zero_set, hankel-lift records. The binomial transform of the Rule 30
column (the Nersissian binomial-integer lift, memory 2026-09-17) has the SAME Hankel
determinants as the column itself, so a Hankel certificate computed on the lift is a
certificate on c and vice versa; equally, no new information about c's Hankel rank can
come from the lift. Over Z this is an identity of determinants, so it reduces mod 2.
Next step: record the invariance in the hankel-lift documents so the lift is not
re-tested for Hankel content.

### 3. Cigler-Krattenthaler: Hankel determinants of linear combinations of moments (method)
Cigler, Krattenthaler, "Hankel determinants of linear combinations of moments of
orthogonal polynomials, II", Ramanujan J. (2021), doi 10.1007/s11139-021-00514-8,
arXiv:2101.04225 (**abstract**; WebSearch digest: "a formula expresses Hankel
determinants of linear combinations of moments of orthogonal polynomials in terms of
d x d determinants of the orthogonal polynomials themselves", with closed forms "in
terms of Chebyshev polynomials ... for Hankel determinants of linear combinations of
moments arising from weighted Motzkin and Dyck paths with constant step weights").
Krattenthaler, "Advanced determinant calculus: a complement", Linear Algebra Appl. 411
(2005), arXiv:math/0503507 (**unverified**, standard citation; the orthogonal-
polynomial / continued-fraction method for Hankel determinants is its Section 5.4).
Relevance: energy (method). The identity det(sum_j a_j m_{i+k+j}) = (d x d determinant
of orthogonal polynomials) x det(m_{i+k}) is the general form of the catalog's "shifted
Hankel minor" relations; it holds over any field in which the orthogonal polynomials
exist, which for the Rule 30 functional over F_2 is only where the leading Hankel
determinants are nonzero (the quasi-definite condition). Where they vanish, Han's
Hankel continued fraction (in hand) is the replacement.
Next step: none beyond citing it as the source of the shifted-minor identities.

### 4. Amdeberhan-Koutschan-Zeilberger: a Toeplitz-plus-Hankel determinant proved by constant terms (method, example)
Amdeberhan, Koutschan, Zeilberger, "A Tale of Toeplitz Plus Hankel Determinants",
sites.math.rutgers.edu/~zeilberg/mamarim/mamarimPDF/tem2.pdf, dated 2023-06-30
(**read** from the PDF text: title, abstract, matrix definition and formula).
Verbatim (abstract): "Three versatile tools (Dodgson's Condensation, the Holonomic
Anstaz and Constant Term evaluations) developed by the third-named author are shown to
operate in tandem to prove a certain intriguing determinantal formula conjectured by
the first-named author." The matrix is T_{c,a}(b) = [u_{i-j} - u_{i+j+1}] with u_k =
binom(a+b, a-k), and the determinant is prod_{i=1}^{n} prod_{j=1}^{m} (x+i-j)(x+2i+j-2)
/ ((x+2i-j)(i+j-1)).
Relevance: energy (method). This is the worked example of exactly the Toeplitz-minus-
Hankel shape [u_{i-j} - u_{i+j+1}] that the free-walk Green function produces (the
reflection principle gives walks confined to a half-line as Toeplitz minus Hankel, with
the Hankel index shifted by one). The constant-term route is: the (i,j) entry is CT of
x^{i-j} F(x) - x^{i+j+1} F(x) for F the walk generating function; the determinant is
then a constant-term integral evaluated by condensation. For the free walk
1/((1+zx)(1+z/x)) the coefficient of z^n is sum_k x^{n-2k} up to sign, so u_k is the
central-trinomial-type coefficient and the same three tools apply.
Next step: none now; if a Toeplitz-plus-Hankel minor of the Rule 30 free-walk
functional needs a closed form, this is the template.

### 5. Orthogonal polynomials over finite fields: no dedicated literature (negative)
WebSearch on "orthogonal polynomials over finite fields Hankel determinants" returns
only characteristic-zero sources (Cigler-Krattenthaler, Dominici on Hahn polynomials,
Chen-Its-type random-matrix Hankel determinants). The one characteristic-free
framework is Han's Hankel continued fraction (in hand), whose existence "and
uniqueness are guaranteed without any condition for the power series" (WebSearch
digest of arXiv:1406.1593, **abstract**), unlike the J-fraction which needs all Hankel
determinants nonzero.
Relevance: p1 (negative). "Formal orthogonal polynomials" over F_2 exist exactly on
the nonsingular Hankel prefixes; the Rule 30 column's Hankel determinants vanish
infinitely often (measured), so the J-fraction does not exist and the H-fraction is
the only object. Garcia-Armas-Ghorpade-Ram (nt-hankel-smith.md lead 7) count the
nonsingular Hankel matrices over F_q via coprime polynomial pairs, which is the
finite-field form of "quasi-definite functional".
Next step: none.

## Dead ends (checked, do not recheck)
- Basor-Ehrhardt Toeplitz-plus-Hankel asymptotics (Math. Nachr. 228 (2001); Oper.
  Theory Adv. Appl. 259 (2017); arXiv:0804.3073 "Determinant computations for some
  classes of Toeplitz-Hankel matrices"): operator-theoretic Szego-type asymptotics
  over C for smooth symbols; no finite-field or rank content.
- Riemann-Hilbert Toeplitz+Hankel II (arXiv:2509.12345), Fredholm theory (arXiv:
  1110.0577), bounded/compact T+H (arXiv:2007.04744): analysis over C.
- Deift-Its-Krasovsky Annals 174 (2011) Toeplitz/Hankel/T+H asymptotics: same.
- "Fast polynomial transforms based on Toeplitz and Hankel matrices" (arXiv:
  1604.07486): numerical algorithms.
- Bedratyuk, "A note about invariant polynomial transformations of integer sequences",
  J. Integer Seq. 15 (2012), arXiv:1202.2507: which polynomial transforms preserve the
  Hankel transform; generalises lead 2 but adds nothing for the binomial lift.
- French, J. Integer Seq. 10 (2007) Article 07.7.3: further Hankel-transform
  invariances of the same type.
- "Formal orthogonal polynomials and Hankel/Toeplitz duality" (Springer, BF02140773):
  characteristic-zero numerical linear algebra.
- Wikipedia "Cyclotomic identity": irrelevant hit on "constant term identity".
- The free-walk constant-term identity itself (CT_x of x^k/((1+zx)(1+z/x)) is the
  generating function of the k-th diagonal of the Pascal-like trinomial array) is
  textbook; no primary citation was sought.
