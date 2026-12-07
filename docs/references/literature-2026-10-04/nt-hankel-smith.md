# Literature sweep 2026-10-04: Hankel matrices over finite fields and polynomial rings, linear complexity profiles, Hankel determinants mod 2

Scope: Smith normal forms and elementary divisors of Hankel matrices over polynomial
rings, Hankel continued fractions over finite fields, linear complexity profiles
(Niederreiter's perfect profiles, Rueppel, Dai-Jiang-Imamura-Gong), linear complexity
of Thue-Morse / Rudin-Shapiro / paperfolding, Hankel determinants mod 2, and whether
any sequence with unbounded Hankel rank was proved so by a marker, deformation or
Schur-complement argument. Allouche-Peyriere-Wen-Wen 1998, Han 2016, Coons, Fu-Han
and Bugeaud are in hand and are used as seeds.
Verification tags: **read** = statement read in the source; **abstract** = abstract,
index page or Crossref record only; **unverified** = not confirmed at a primary page.

Headline: "Nth linear complexity", "Hankel rank at truncation N" and "degree sum of
the first partial quotients of the continued fraction of the generating function" are
one object under three names, and the three communities (stream ciphers, Hankel
determinants of automatic sequences, Diophantine approximation in F_q((1/t))) were
only formally joined in 2020 (Allouche-Han-Niederreiter). Every published unbounded-
rank proof goes through an algebraic equation for the generating function or an
explicit continued fraction; none uses a marker, deformation or Schur-complement
argument on the matrices themselves. The Smith-normal-form literature for Hankel
matrices is about moment matrices of orthogonal polynomials over Z[q] (Miller-Stanton)
and about counting over F_q (Garcia-Armas-Ghorpade-Ram, Dwivedi-Grinberg); no paper
computes elementary divisors of a Hankel matrix over F_2[u] for a non-automatic
sequence. The rank-structure theorem (Iohvidov; Heinig-Rost) is the one tool that
describes how Hankel rank jumps as the truncation grows and it is the formal content
behind the "rank jump by at least one" step in any Schur-complement argument.

## Leads (ranked)

### 1. Allouche-Han-Niederreiter: perfect linear complexity profile = apwenian (direct, dictionary)
Allouche, Han, Niederreiter, "Perfect linear complexity profile and Apwenian
sequences", Finite Fields Appl. 68:101761 (2020), arXiv:2008.12160 (**abstract**).
Verbatim (abstract): "Sequences with perfect linear complexity profile were defined
more than thirty years ago in the study of measures of randomness for binary
sequences. More recently apwenian sequences, first with values +-1, then with values
in {0, 1}, were introduced in the study of Hankel determinants of automatic sequences.
We explain that these two families of sequences are the same up to indexing, and give
consequences and questions that this implies."
Definitions (WebSearch digest of the arXiv text, **unverified** wording): perfect
linear complexity profile means L(N) = ceil(N/2) for all N >= 1; apwenian means every
Hankel determinant H_n == 1 (mod 2).
Relevance: p1, r1_zero_set. This is the dictionary that lets the catalog's Hankel-
minor computations be read as a linear complexity profile and vice versa. A perfect
profile is the extreme of unbounded rank (the rank grows as fast as possible); the
Rule 30 column is not expected to be apwenian (the measured profile has jumps larger
than 1), and the published mod-2 Hankel results (Thue-Morse, paperfolding, Cantor,
period-doubling) all concern apwenian or near-apwenian automatic sequences, so the
toolset is built for the opposite regime from Rule 30's.
Next step: compute the Rule 30 column's jump statistics (sizes of L(N+1) - L(N))
and record whether the profile is d-perfect for any d (lead 4); this classifies the
column in the stream-cipher taxonomy with no theorem required.

### 2. Merai-Winterhof: linear-order profile for every non-periodic automatic sequence (direct, method)
Merai, Winterhof, "On the Nth linear complexity of automatic sequences", J. Number
Theory 187:415-429 (2018), doi 10.1016/j.jnt.2017.11.008, arXiv:1711.10764 (**read**,
pp. 1-3; full record in nt-transcendence.md lead 1).
Verbatim (p. 3): "ceil((N-1)/2) <= L(t_n, N) <= floor(N/2) + 1" for the Thue-Morse
sequence, and "L(t_n, N) = 2 floor((N+2)/4)" exactly; the Rudin-Shapiro exact formula
depends on N mod 12 (Section 3, **abstract** level). The general bound is proved in
Section 2 from the algebraic equation h(G(t), t) = 0 via continued fractions; the
keyword list names "Baum-Sweet sequence, paper folding sequence" among the treated
examples.
Relevance: p1. The only published proof technique that yields unbounded Hankel rank
for a whole class rather than one sequence; it needs an algebraic equation, which is
exactly what Rule 30 lacks. The Thue-Morse profile has jumps of size exactly 2 at
every other step, so "jumps bounded by deg h" is the signature to test the Rule 30
profile against (same next step as nt-transcendence.md lead 1).
Next step: as in nt-transcendence.md lead 1.

### 3. Dai-Jiang-Imamura-Gong: the normalised profile of ANY ultimately nonperiodic binary sequence (direct, unconditional)
Dai, Jiang, Imamura, Gong, "Asymptotic Behavior of Normalized Linear Complexity of
Ultimately Nonperiodic Binary Sequences", IEEE Trans. Inform. Theory 50(11):2911-2915
(2004), doi 10.1109/TIT.2004.836704 (**abstract**, Crossref record; statement
**unverified**: for every ultimately nonperiodic binary sequence liminf L(N)/N <= 1/2
<= limsup L(N)/N, with equality on both sides iff the profile is "d-perfect" in the
sense that the jumps are bounded by d).
Relevance: p1 (negative, as a reminder). This is the unconditional structure theorem
about the profile of a sequence that is already known non-periodic; it says the
normalised rank oscillates around 1/2. It cannot be used to prove non-periodicity,
only to describe it, and the measured Rule 30 profile hovering near N/2 is exactly
what this theorem predicts for every non-periodic sequence, so the observation is not
evidence for anything beyond non-periodicity at the computed depth.
Next step: none; cite as the reason "the Hankel rank grows like N/2" is not a
distinguishing feature.

### 4. Niederreiter's continued-fraction reading of the profile (direct, method)
Niederreiter, "Sequences with almost perfect linear complexity profile", EUROCRYPT
'87, LNCS 304 (1988) and "The probabilistic theory of linear complexity", EUROCRYPT
'88, LNCS 330 (**unverified**, standard citations; the WebSearch digest of the Berthe
survey "On continued fraction expansions in positive characteristic" states the
content: a profile is perfect iff all partial quotients of the continued fraction of
the generating Laurent series in F_q((1/t)) have degree 1, and in general the jump
sizes are the partial-quotient degrees). Wang, Massey (in hand) is the other classical
source.
Relevance: p1, r1_zero_set. The partial-quotient degrees ARE the Hankel rank jumps,
so any statement about the Rule 30 column's continued fraction in F_2((1/t)) is a
statement about its Hankel profile. Irrationality of the series is equivalent to the
continued fraction being infinite. No continued-fraction structure is known for c.
Next step: none beyond the jump statistics of lead 1.

### 5. Hankel rank structure theorem: how the rank of a Hankel matrix jumps (method, the formal Schur-complement content)
Al'pin, "The Hankel matrix rank theorem revisited", Linear Algebra Appl. 534:97-101
(2017), doi 10.1016/j.laa.2017.08.010 (**abstract**, Crossref record). Classical
sources: Iohvidov, "Hankel and Toeplitz Matrices and Forms", Birkhauser 1982;
Heinig, Rost, "Algebraic Methods for Toeplitz-like Matrices and Operators",
Birkhauser 1984 (**unverified**, standard citations; the WebSearch digest of the
Heinig-Hochstenbach kernel-structure notes states "Due to the Hankel structure, if
kernel is nonzero, the dimension of the kernel increases by at least 1, a
generalization from Heinig & Rost (1984)").
Relevance: r1_zero_set, p1. The catalog's hankel_minor_certificate.py and the "marker /
deformation" idea (a rank certificate obtained from a bordered minor after a Schur
complement) are instances of the (r, k)-characteristic theory: a Hankel matrix of rank
r has a kernel described by a single polynomial of degree r (the minimal recurrence),
and the rank of the (n+1) x (n+1) truncation is r until the recurrence fails, then
jumps by the amount the next partial quotient dictates. The theorem supplies the
bookkeeping, not the irrationality.
Next step: cite Al'pin / Heinig-Rost in the certificate document as the source of the
rank-jump bookkeeping, replacing any ad hoc derivation.

### 6. Hankel determinants mod 2 of automatic sequences (direct results, wrong regime)
Fokkink, Kraaikamp, Shallit, "Hankel Matrices for the Period-Doubling Sequence",
arXiv:1511.06569 (**abstract**, listing only); Guo, Wu, Wen, "On the automaticity of
the Hankel determinants of a family of automatic sequences", Theoret. Comput. Sci.
(2019), S0304397519303950 (**abstract**, WebSearch digest: "for each positive integer
d >= 2 and each +-1-vector v of length d, the sequence of the reduced Hankel
determinants modulo 2 is d-automatic"); Wen, Wu, Hankel determinants of the Cantor
sequence ("two-dimensional 3-automatic", **abstract** via the same digest); Han,
"Hankel continued fraction and its applications", Adv. Math. (2016), arXiv:1406.1593
(in hand).
Relevance: p1 (negative). Every result is "the Hankel determinant sequence of an
automatic sequence is itself automatic (2-dimensional) and nonzero with positive
frequency"; the engine is Sharif-Woodcock closure plus Han's Hankel continued fraction,
which exists for every series but is ultimately periodic only under a quadratic
functional equation. The Rule 30 column's Hankel continued fraction can be computed
but there is no theorem about it.
Next step: none.

### 7. Smith normal forms of Hankel matrices: orthogonal-polynomial and counting results only (analogy)
Miller, Stanton, "Orthogonal polynomials and Smith normal form", arXiv:1704.03539
(2017) (**abstract**): Smith normal forms of Hankel matrices of q-Catalan, q-Motzkin,
q-Schroder, q-Stirling numbers "proven in two ways", one "using orthogonal
polynomials" that "generalizes to a number of other Hankel matrices, Toeplitz
matrices, and Gram matrices"; Bessenrodt-Stanley and the Berlekamp-Carlitz-Roselle-
Scoville multivariate matrix are the antecedents. Garcia-Armas, Ghorpade, Ram,
"Relatively prime polynomials and nonsingular Hankel matrices over finite fields", J.
Combin. Theory Ser. A 118:819-828 (2011), doi 10.1016/j.jcta.2010.11.005
(**abstract**, Crossref). Dwivedi, Grinberg, "On the rank of Hankel matrices over
finite fields", Linear Algebra Appl. 641:156-181 (2022), arXiv:2109.05415
(**abstract**; verbatim: "if we fix the first k of the entries x_0, ..., x_{k-1} for
some k <= r <= min{p,q}, then the number of ways to choose the remaining p+q-k+1
entries ... such that the resulting Hankel matrix has rank <= r is q^{2r-k}").
Relevance: energy, r1_zero_set (counting null). Dwivedi-Grinberg gives the exact
count of rank-<= r completions of a prefix-fixed Hankel matrix over F_q, i.e. the
Bernoulli-null probability that a random continuation keeps the rank low; this is the
right null model for "how surprising is the observed rank" in the catalog's hankel-
lift records, and it is exact rather than heuristic. Miller-Stanton's Smith forms are
over Z[q] for moment sequences with an orthogonal-polynomial structure; the Rule 30
column over F_2[u] (u a deformation parameter) has no orthogonality, so the method
does not transfer.
Next step: use the q^{2r-k} count as the null in any statement that the Rule 30
Hankel rank is "as expected"; no theorem follows.

## Dead ends (checked, do not recheck)
- Unbounded Hankel rank proved by a marker / deformation / Schur-complement argument:
  nothing in print; every unbounded-rank proof found goes through an algebraic
  equation or explicit continued fraction.
- Smith normal form of a Hankel matrix over F_2[u] or over any polynomial ring for a
  non-moment sequence: no paper; the SNF literature is Stanley's survey
  (arXiv:1602.00166), Miller-Stanton, and local-ring algorithmics (Elsheikh thesis,
  arXiv:0809.2978), none Hankel-specific beyond moment matrices.
- Rueppel's conjecture (the sequence with ones at positions 2^k - 1 has a perfect
  profile, proved by Dai): historical; subsumed by Allouche-Han-Niederreiter.
- Paperfolding linear complexity: covered by Merai-Winterhof's examples and by the
  apwenian dictionary (Allouche-Peyriere-Wen-Wen in hand); no separate paper needed.
- "On Sequences with a Perfect Linear Complexity Profile", arXiv:1108.4224:
  characterisation of perfect-profile sequences; same regime as lead 1.
- Hankel determinants of Sturmian sequences (arXiv:2007.09940) and of Thue-Morse-like
  sequences (arXiv:1406.1594): explicit evaluations for automatic / Sturmian inputs.
- Bugeaud-Han-Wei-Yao irrationality exponents: real-number consequence, not a
  criterion.
- Al'pin 2017: Crossref carries no abstract; body not opened (Elsevier CAPTCHA).
- Heinig-Hochstenbach kernel-structure talk PDF (people.math.ethz.ch): not opened;
  the one quoted sentence is from the search digest.
