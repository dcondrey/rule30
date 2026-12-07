# Literature sweep 2026-10-04: fractional parts and binary digits of (p/q)^n and of 3^m

Scope: Mahler's Z-numbers, Flatto-Lagarias-Pollington, Dubickas, Akiyama-Frougny-
Sakarovitch, Bugeaud-Kaneko, Kari's p/q-multiplication automata and Kopra's bridge to
Rule 30, everything citing Kopra 2023 / arXiv:2202.13809, and the 2026 results on the
binary expansion of 3^m. The question asked of each lead: is the proof MECHANISM (not
the statement) transferable to a left-permutive CA column?
Verification tags: **read** = statement read in the source; **abstract** = abstract,
index page or Crossref record only; **unverified** = not confirmed at a primary page.

Headline: the only non-periodicity results in this area with an explicit, effective
mechanism are Stephan's 2026 Theorem A (periodic windows in the binary expansion of
3^m are short, via Baker-Wustholz linear forms in logarithms) and Bugeaud's 2026
companion (factor complexity of the binary word of 3^m is superlinear, via the p-adic
Subspace theorem). Both mechanisms are Diophantine: they need 3^m to be an S-unit
with a two-base representation, which is exactly what the Rule 30 column lacks. Kari's
p/q automaton is a CA whose columns ARE the digits of (p/q)^n, so every result here is
a theorem about a column of a left-permutive CA; the transfer obstruction is that the
arithmetic structure (carries, S-unit growth) has no Rule 30 analogue. Citation
indices show no paper citing Kopra 2023 as of 2026-10-04 other than arXiv:2609.09431.

## Leads (ranked)

### 1. Stephan 2026: periodic windows in bin(3^m) are O(log m)-short, effectively (method)
Stephan, "Aperiodicity and subword complexity in the binary expansion of powers of
three", arXiv:2607.14774v3 (v1 2026-07-16, v3 2026-08-30; dated 2026-09-01 in the
PDF) (**read**, pp. 1-4).
Verbatim (Theorem A, p. 3): "For every fixed period p >= 1 there is a constant C_p > 0
such that B_p(3^m) >= log m / (log log m + C_p) - 2 for every m >= 2; in particular
B_p(3^m) -> infinity. Equivalently, no window of the binary expansion of 3^m deeper
than a fixed power of log m can be p-periodic." Here B_p(N) = #{i < M(N) : bit_i(N) !=
bit_{i+p}(N)} (Definition 1.1, p. 1).
Verbatim (Theorem B, p. 3): "For every length n >= 1, the low-order binary word of 3^m
meets the Morse-Hedlund floor, p_{3^m}(n) >= n+1, for all sufficiently large m."
Mechanism (p. 2-3, **read**): Stewart's Theorem 2 (1980) on integers with few digits
in two bases, driven by the Baker-Wustholz effective bound log|Lambda| >= -C(n,d)
max(log B, 1/d) prod h'(alpha_i) on a nonzero linear form in logarithms; the new
engine is "a new estimate for periodic windows (Lemma 2.7), a four-logarithm companion
of the run estimates behind the classical bounds", with explicit constants (C_1 <
39.31, C_p < 40 + 3 log(p+1), Remark 3.3). Theorem B uses "a quantitative finite
version" of Morse-Hedlund (Lemma 4.1). Both theorems are stated as formally verified
in Lean 4 (p. 4). The "Note added" (Sec. 1.3, p. 4) records that Bugeaud's
arXiv:2608.23017 "is stronger, and subsumes Theorem B" qualitatively, while
"Quantitatively, nothing above is superseded" because Bugeaud's results rest on the
p-adic Subspace theorem and are ineffective.
Relevance: p1 (analogy with an explicit mechanism), r1_zero_set. The object is a
finite word (the low bits of one integer 3^m) whose p-periodic windows are bounded in
length, and the bound is a function of the "time" m. The Rule 30 analogue is a
finite window of the centre column c_0..c_T and the question is whether any
p-periodic window of length growing with T can exist. Stephan's engine is a
Diophantine inequality: a long p-periodic window in bin(3^m) means 3^m is close to a
rational with denominator 2^k(2^p - 1), and Baker's theorem forbids that closeness.
The structural content that could transfer is the template "periodic window of
length L at depth k implies an identity 3^m == r (mod 2^k) with r of a special shape,
and the special shape is Diophantine-impossible beyond L ~ log m". For Rule 30 the
analogue would be "a p-periodic window of the column of length L implies, by
left-permutivity, that a width-L block of the spacetime diagram is determined by its
column, hence a finite-configuration identity". That is the Kopra repetition-threshold
argument (in hand), and it gives a threshold linear in the configuration width, not a
Baker-type bound.
Next step: none beyond recording the template; a Rule 30 version would need an
arithmetic embedding of the column, which is what nt-two-adic.md looks for.

### 2. Bugeaud 2026: only finitely many powers of 3 have a "simple" binary expansion (method, ineffective)
Bugeaud, "On the binary representation of powers of 3", arXiv:2608.23017 (submitted
2026-08-24, 10 pages) (**abstract**; the theorem numbers below are as reported by
Stephan's Note added, p. 4, **read** there).
Verbatim (abstract): "We establish that only finitely many powers of 3 can have a
simple binary representation."
As reported by Stephan (p. 4): [Bug26, Thm 1.2] "Let b >= 2, let C >= 2, and let S be
a finite set of primes. If x has all its prime factors in S, if its base-b word
a_0...a_n satisfies b^{floor(n/(C+2))} does not divide x, and if x is large enough in
terms of b, S and C, then that word has more than C l distinct factors of length l :=
ceil(n/(C+2))"; consequences: the binary word of 3^m is not Sturmian for large m
([Bug26, Thm 1.1]) and "is not generated by a k-uniform morphism on an alphabet of D
letters with k + D bounded [Bug26, Cor. 1.3]". Mechanism: "the p-adic Subspace theorem
of Schmidt and Schlickewei", hence ineffective.
Relevance: p1 (analogy). Cor. 1.3 is a non-automaticity statement for the finite words
bin(3^m) with bounded automaton size, which is the (p/q)-side analogue of "the Rule 30
column is not 2-automatic". The mechanism (Subspace theorem applied to S-units) has no
CA analogue.
Next step: none; cite as the strongest known statement on the (p/q)-side.

### 3. Kari 2012: (p/q)^n digits are the columns of a one-dimensional CA (direct analogy)
Kari, "Cellular Automata, the Collatz Conjecture and Powers of 3/2", DLT 2012, LNCS
7410:40-49, doi 10.1007/978-3-642-31653-1_5 (**abstract**, Crossref record; content
from the 2026-09-15 memory snapshot: the x3 automaton over base 6 realises
multiplication by 3/2 and the paper links it to Collatz; Rule 30 is not named).
Kopra (in hand) puts this automaton and Rule 30 in one class, "rapidly left expansive",
and the repetition-threshold Lemma 4.2 there is the only result proved for the class
as a whole.
Kurganskyy, Potapov, "De Bruijn graphs and powers of 3/2", arXiv:1811.02254 (2018, in
Russian) (**abstract**): two-way infinite words over a base-6 alphabet with
multiplication and division, "finite automata methods to analyze sequences of
expressions involving powers of 3/2, relating to Z-numbers in Mahler's classical
problem", and the two-dimensional representation "displays structural characteristics
of de Bruijn graphs"; yields emptiness conditions for certain sets, "building on
cellular automata approaches from prior literature".
Relevance: p1, r1_zero_set. The Kurganskyy-Potapov paper is the only one found that
reasons about the Kari automaton's spacetime diagram as a de Bruijn-graph object,
which is the same representation the catalog uses for Rule 30 finite rows. It is in
Russian and only the abstract was read.
Next step: obtain the body (the arXiv PDF is 23 pages) and check whether the
emptiness conditions are of the "no finite configuration generates a constant/periodic
column" type; if so it is the (p/q)-side twin of the constant-trace theorem
(arXiv:2609.09431).

### 4. Dubickas 2009: powers of a rational mod 1 cannot stay in a short interval (direct for (p/q), statement only)
Dubickas, "Powers of a rational number modulo 1 cannot lie in a small interval", Acta
Arith. 137:233-239 (2009), doi 10.4064/aa137-3-4 (**abstract**, Crossref record).
Dubickas, "Arithmetical properties of powers of algebraic numbers", Bull. London Math.
Soc. 38 (2006), doi 10.1112/S0024609305017728 (**abstract**, publisher listing).
Flatto, Lagarias, Pollington, "On the range of fractional parts {xi (p/q)^n}", Acta
Arith. 70:125-147 (1995) (**abstract**, Lagarias publication list + eudml record).
Lu, Zheng, "Fractional parts of powers of negative rationals", arXiv:2603.16794 (v4
2026-09-04) (**abstract**, verbatim: the sequence (xi(-p/q)^n) mod 1 "cannot fit
within any interval shorter than (1+q/p-q^2/p^2)/p in length").
Relevance: p2 (analogy). These are "the orbit is not too concentrated" statements and
the mechanism is a carry/digit argument on p^n xi mod q^n (Flatto-Lagarias-Pollington
work directly with the base-q digits and a combinatorial word argument). The Rule 30
analogue of "fractional part in a short interval" is "column locally constant", which
is excluded only for finite configurations (constant-trace theorem). The density
statement P2 has no counterpart here: none of these papers proves equidistribution of
{(3/2)^n}, which remains open, so the (p/q)-side is no further along on the density
question than Rule 30 is.
Next step: none.

### 5. Akiyama-Frougny-Sakarovitch: rational base number systems (analogy)
Akiyama, Frougny, Sakarovitch, "Powers of rationals modulo 1 and rational base number
systems", Israel J. Math. 168:53-91 (2008), doi 10.1007/s11856-008-1056-4
(**abstract**, Springer record).
Relevance: p3_total_cost (analogy). The p/q-expansion language is not regular but has
a "rational" tree structure; the computation of the n-th digit of (p/q)^n from scratch
has no known sublinear algorithm either, and nobody has stated a lower bound. The
analogy fixes expectations: Problem 3 on the (p/q) side is equally open.
Next step: none.

### 6. Bugeaud-Kaneko: effective block counts for S-units (method, already absorbed)
Bugeaud, Kaneko, "On the digital representation of smooth numbers", Math. Proc.
Cambridge Philos. Soc. (2018), arXiv:1704.00432 (**abstract**); Stephan (p. 2,
**read**) attributes to their "Corollary 1.5 and ... Remark 4.4" the effective bound
T(3^m) >= log m / (log log m + C) - 1 on the number of binary blocks of 3^m
(Theorem 1.3 there, jointly with Blecksmith-Filaseta-Nicol 1993).
Relevance: p1 (analogy); same Baker mechanism as lead 1, and the p = 1 case of
Stephan's Theorem A.
Next step: none.

## Dead ends (checked, do not recheck)
- Citations of Kopra 2023: OpenAlex (W4312082518) reports cited_by_count 0; Semantic
  Scholar citations endpoint for arXiv:2202.13809 returns an empty data array; the
  only citer found by WebSearch is arXiv:2609.09431 (this project). Google Scholar is
  unfetchable from this environment.
- Mahler Z-numbers: no progress beyond Flatto-Lagarias-Pollington's density-zero
  result; the Kurganskyy-Potapov automaton approach (lead 3) is the only CA-flavoured
  attack.
- "De Bruijn graphs and powers of 3/2" is in Russian; abstract only.
- Lu-Zheng 2026 (negative rationals): statement-level only; same carry mechanism.
- Veerman, "On the uniformity of (3/2)^n modulo 1" (web.pdx.edu PDF): unrefereed
  note found by search, not opened.
- "Numbers whose powers are arbitrarily close to integers", Axioms 14(6):420 (2025):
  Pisot-number direction, irrelevant.
- Dubickas-Bugeaud "Fractional parts of powers and Sturmian words", C. R. Math. 341(2)
  (2005): Sturmian characterisation of {xi alpha^n} in an interval; the Sturmian
  structure is the one Bugeaud 2026 excludes for 3^m, so it is subsumed by lead 2.
- Kari "Universal pattern generation" / "Reversible cellular automata" (DLT 2005):
  not about p/q digits.
- Wikipedia "Rule 30" and pith.science review of 2609.09431: tertiary.
