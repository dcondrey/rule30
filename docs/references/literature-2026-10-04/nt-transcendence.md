# Literature sweep 2026-10-04: irrationality and transcendence criteria for power series over finite fields

Scope: Christol's theorem and its converses, Hankel-determinant and continued-fraction
criteria (Baum-Sweet, Mills-Robbins, Lasjaunias, Thakur), algebraic independence of
automatic series, Mahler's method in positive characteristic, Kedlaya's generalized
power series, and the positive-characteristic Skolem-Mahler-Lech line. The question
asked of every lead: does it give a sufficient condition for non-rationality (or
non-algebraicity) that can be applied to a sequence defined by a nonlinear recurrence
rather than by an automaton?
Verification tags: **read** = statement read in the source; **abstract** = abstract,
index page or Crossref record only; **unverified** = citation not confirmed at a
primary page on 2026-10-04. Works already in hand (Christol 1980, Cobham,
Rowland-Yassawi 2015, Allouche-Peyriere-Wen-Wen, Han, Coons, Fu-Han, Bugeaud,
Massey) are used only as seeds.

Headline: every criterion found is of the form "algebraic (equivalently automatic)
implies X", and X is then verified or refuted for a given automatic sequence. No
published criterion certifies irrationality of a power series over F_2 from a
nonlinear recurrence on its coefficients. The one tool that does not presuppose
automaticity is Diem's expansion complexity (lead 2), which is a computable
N-truncated measure of approximate algebraicity; its only use for P1 is as a probe.
The positive-characteristic Skolem-Mahler-Lech theorem (lead 4) is the one result
whose conclusion is about zero sets rather than about algebraicity, and it bears on
r1_zero_set only in the contrapositive direction.

## Leads (ranked)

### 1. Merai-Winterhof: automatic sequences have linear-growth Hankel rank (direct, method)
Merai, Winterhof, "On the Nth linear complexity of automatic sequences", J. Number
Theory 187:415-429 (2018), doi 10.1016/j.jnt.2017.11.008, arXiv:1711.10764
(**read**, pp. 1-3 of the arXiv PDF; Crossref record confirmed).
Verbatim (abstract): "We prove that any (not ultimately periodic) q-automatic sequence
over F_q has Nth linear complexity of order of magnitude N. For some famous sequences
including the Thue-Morse and Rudin-Shapiro sequence we determine the exact values of
their Nth linear complexities." Verbatim (p. 3, eq. (1)): for the Thue-Morse sequence
over F_2, L(t_n, N) = 2 floor((N+2)/4), N = 1, 2, .... Verbatim (p. 3): "It is
well-known ([18, Lemma 1]) that L(u_n) < infinity if and only if (u_n) is ultimately
periodic, that is, its generating function is rational".
Mechanism: the generating function G(t) satisfies h(G(t), t) = 0 with h of small
degree (for Thue-Morse h(s,t) = s(t+1)^2 + s^2(t+1)^3 + t, p. 2); the linear complexity
profile is read off the continued fraction of G, and the bound comes from the
algebraic equation forcing the partial quotients to have bounded degree. The proof
uses the equation, not the automaton.
Relevance: p1. The Nth linear complexity L(c, N) of the Rule 30 centre column IS the
Hankel rank at truncation N (the two are the same object under different names; see
nt-hankel-smith.md lead 1). The mechanism transfers only if c's generating series
satisfies a polynomial equation of bounded degree, which is the hypothesis P1 cannot
supply. What does transfer is the diagnostic: for an automatic sequence the profile
has jumps of bounded size tied to the degree of h; a profile with unbounded jump
sizes is incompatible with automaticity (contrapositive of Section 2 there). The
measured Rule 30 column profile (catalog: hankel-lift records) can be tested against
this immediately.
Next step: compute the jump-size distribution of L(c, N) for N up to the current
Hankel computations and compare with the bounded-jump signature; record the result as
the first empirical exclusion of automaticity for c (which is otherwise open in print,
since only eventual periodicity of the column has been excluded by Kopra-type and
constant-trace arguments, not 2-automaticity).

### 2. Diem's expansion complexity: a computable N-truncated algebraicity measure (method)
Diem, "On the use of expansion series for stream ciphers", LMS J. Comput. Math.
15:326-340 (2012), doi 10.1112/S146115701200109X (**abstract**, Crossref record;
definition **read** as quoted in Merai-Winterhof p. 2).
Verbatim (Merai-Winterhof p. 2): "Diem [7] defined the Nth expansion complexity
E_N(u_n) of (u_n) as the least total degree of a nonzero polynomial h(s,t) in
F_q[s,t] with h(G(t), t) == 0 mod t^N if the first N sequence elements are not all 0
and E_N(u_n) = 0 otherwise. Hence, the q-automatic sequences over F_q are exactly the
sequences over F_q with E(u_n) = sup_N E_N(u_n) < infinity."
Relevance: p1 (probe only). E_N(c) is a finite linear-algebra computation (Groebner
or a nullspace over the monomials s^i t^j of total degree <= d, truncated mod t^N).
If E_N(c) grows without bound the column is not 2-automatic, hence not algebraic over
F_2(t), which is strictly stronger than P1 but is still only a numerical observation
at any finite N. If E_N(c) stabilises at some d, an explicit h would be found and P1
would reduce to Christol plus a finite check. Either outcome is informative; the
second is the only route on this list that could close P1 outright.
Next step: run the E_N computation for N up to a few thousand (the monomial count for
degree d is (d+1)(d+2)/2, so d ~ 60 is cheap); record the profile beside the Hankel
rank profile.

### 3. Lasjaunias-Yao: algebraic continued fractions correspond to automatic sequences (direct, in the wrong direction)
Lasjaunias, Yao, "Hyperquadratic continued fractions and automatic sequences",
arXiv:1509.09075 (2015) (**abstract**; the published version is in Finite Fields
Appl. per the WebSearch record, journal reference **unverified**).
Verbatim (abstract): "The aim of this note is to show the existence of a
correspondance between certain algebraic continued fractions in fields of power
series over a finite field and automatic sequences in the same finite field. this
connection is illustrated by three families of examples and a counterexample."
Background chain (**abstract** for all): Baum, Sweet, "Continued fractions of
algebraic power series in characteristic 2", Ann. of Math. 103:593-610 (1976)
(bounded partial quotients for a cubic over F_2); Mills, Robbins, "Continued fractions
for certain algebraic power series", J. Number Theory 23:388-404 (1986) (explicit
expansion of x f^3 + f + x = 0 over GF(2) and the first bounded-degree examples in odd
characteristic); Lasjaunias, "A short history of some recent research on continued
fractions in function fields", arXiv:1704.08959 (survey).
Relevance: p1. These results go from an algebraic equation (hyperquadratic: f =
(A f^r + B)/(C f^r + D)) to the shape of the continued fraction. The counterexample in
Lasjaunias-Yao shows the correspondence is not two-sided even for algebraic series.
Nothing here produces irrationality from a recurrence; the direction needed for Rule
30 is absent.
Next step: none. Record as the reason continued-fraction structure theorems do not
transfer.

### 4. Positive-characteristic Skolem-Mahler-Lech: zero sets are p-automatic (direct, contrapositive only)
Derksen, "A Skolem-Mahler-Lech theorem in positive characteristic and finite automata",
Invent. Math. 168:175-224 (2007), doi 10.1007/s00222-006-0031-0 (**abstract**,
Crossref record; statement from the Adamczewski-Bell survey chapter listed in the
WebSearch results). Adamczewski, Bell, "On vanishing coefficients of algebraic power
series over fields of positive characteristic", Invent. Math. (2012), doi
10.1007/s00222-011-0337-4, arXiv:1205.4091 (**abstract**). Dong, Shafrir,
"Skolem-Mahler-Lech in rings of positive characteristic: a shorter proof and a
multi-dimensional generalization", arXiv:2609.03127 (submitted 2026-09-02)
(**abstract**, verbatim: "the zero set of every n-dimensional linear recurrence
sequence over an R-module M satisfying lM = 0 is the intersection of effectively
computable p-normal sets").
Relevance: r1_zero_set, p1. If c were eventually periodic its generating series would
be rational and the zero set {n : c_n = 0} would be a finite union of arithmetic
progressions plus a finite set, a special case of a p-normal set. The theorems say
nothing in the other direction. They become useful only if some auxiliary sequence
attached to c (a Hankel-minor sequence, a lift to Z) is proved to be a linear
recurrence, after which its zero set is automatic and effectively computable. No such
auxiliary sequence is identified in the catalog.
Next step: none now; the lead is a conditional tool.

### 5. Kedlaya: Christol for generalized power series (analogy)
Kedlaya, "Finite automata and algebraic extensions of function fields", J. Theorie
Nombres Bordeaux 18:379-420 (2006; Crossref issued 2008), doi 10.5802/jtnb.551,
arXiv:math/0410375 (**abstract**).
Verbatim (abstract, via the arXiv listing): the paper gives "an automata-theoretic
description of the algebraic closure of the rational function field F_q(t) over a
finite field", generalizing Christol to "generalized power series" whose index sets
"may be arbitrary well-ordered sets of nonnegative rationals".
Relevance: p1 (negative). The theorem widens the index set, not the class of
sequences; the Rule 30 column is indexed by N and the extension adds nothing.
Next step: none.

### 6. Algebraic independence of automatic series (analogy)
Allouche, Mendes France, van der Poorten, "Independance algebrique de certaines series
formelles", Bull. SMF 116:449-454 (1988), doi 10.24033/bsmf.2106 (**abstract**,
Crossref record); Allouche, Mendes France, van der Poorten, "An infinite product with
bounded partial quotients", Acta Arith. 59:171-182 (1991), doi
10.4064/aa-59-2-171-182 (**abstract**, Crossref). Sharif, Woodcock, "Algebraic
functions over a field of positive characteristic and Hadamard products", J. London
Math. Soc. s2-37:395-403 (1988), doi 10.1112/jlms/s2-37.3.395 (**abstract**,
Crossref; statement **unverified**: Hadamard products of algebraic series in
characteristic p are algebraic, the standard citation for closure of automatic
sequences under termwise product).
Relevance: p1 (negative). All three presuppose algebraicity of the inputs. The
Sharif-Woodcock closure is the reason the Hankel-minor sequences of an automatic
sequence stay automatic (used by Han and by Fu-Han); for a non-automatic c it says
nothing.
Next step: none.

### 7. Mahler's method in positive characteristic (analogy)
Fernandes, "Methode de Mahler en caracteristique non nulle : un analogue du theoreme
de Ku. Nishioka", Ann. Inst. Fourier 68:2553-2580 (2018), doi 10.5802/aif.3216,
arXiv:1707.08033 (**abstract**, Crossref record).
Relevance: p1 (negative). Mahler's method needs a functional equation f(t^q) =
rational in f(t), t; the Rule 30 column has no known functional equation of this or
any other type. Rowland-Yassawi 2015 (in hand) shows a column of a LINEAR CA has such
an equation; the nonlinear term q r in Rule 30 is exactly what breaks it.
Next step: none.

## Dead ends (checked, do not recheck)
- "power series over F_2 with unbounded Hankel rank": no paper uses this phrase as a
  hypothesis; unbounded Hankel rank is equivalent to irrationality (Kronecker) and is
  always the conclusion, never the input.
- Christol "converse": the theorem is already an iff; the "converse" literature is
  Furstenberg/diagonals (Adamczewski-Bell, "Diagonalization and rationalization of
  algebraic Laurent series", Ann. Sci. ENS 46:963-1004 (2013), arXiv:1205.4090,
  **abstract**), which goes from algebraic to diagonal-of-rational; no irrationality
  criterion.
- Lasjaunias-Yao counterexample: shows automaticity of partial quotients is not
  implied by algebraicity; irrelevant to a non-algebraic target.
- Adamczewski "A note on Christol's theorem", arXiv:1906.08703: a shorter proof of
  Christol, no new criterion.
- Bugeaud-Han-Wei-Yao, "Hankel determinants, Pade approximations, and irrationality
  exponents" (irma preprint bhwy37): bounds irrationality EXPONENTS of real numbers
  from nonvanishing Hankel determinants of automatic sequences; the input is again
  automatic.
- Yao, "Criteria for non-automaticity": works on sequences with known structure
  (Lasjaunias-Yao families); no recurrence-based criterion.
- "The Thue-Morse continued fractions in characteristic 2 are algebraic",
  arXiv:2203.02213: characteristic-2 continued fraction built from an automatic
  sequence; wrong direction.
- Mahler method in several variables (Adamczewski-Faverjon): values of Mahler
  functions, not coefficient sequences.
- export.arxiv.org/api/query with 7-14 ids: 429 / 503 / timeout three times on
  2026-10-04; arxiv.org/abs/<id> pages and api.crossref.org query.bibliographic worked
  every time.
- api.semanticscholar.org citations for arXiv:2202.13809 returned data: [] (0) and
  OpenAlex cited_by_count 0 for doi 10.1016/j.tcs.2022.12.018 (2026-10-04); neither
  index yet carries arXiv:2609.09431, the one known citer.
