# Literature sweep 2026-10-04: Hankel determinants and linear complexity of automatic and algebraic sequences over GF(2)

Scope: Hankel determinants of automatic sequences (Thue-Morse, paperfolding, period-doubling,
Cantor), Han's Hankel continued fraction, apwenian criteria, number walls (the GF(2) Hankel
table with its zero windows), fast Hankel-determinant algorithms, and "Hankel rank unbounded"
criteria. Verification tags: **read** = statement read in the source; **abstract** = abstract,
Crossref or index page only; **unverified** = citation seen only in a secondary source.
Prior coverage (do not re-search): Christol 1980, Massey 1969, Lindström 1973, Gessel-Viennot
1985, `r30-hl-lgv-hankel-minor`, `r30-hl-divisor-profile-order-65`, Rowland-Yassawi 2015.

Headline: a mature theory exists for the exact Hankel-determinant table (number wall) of
2-automatic sequences over F_2, with the zero regions ("windows") proved automatic and in
several cases bounded in size. No published criterion gives unbounded Hankel rank for a
sequence defined by a nonlinear recurrence; every nonvanishing theorem found rests on a
substitution or a quadratic functional equation, which Rule 30's centre column is not known
to satisfy. The transferable objects are (i) the window-size bound as a certificate shape and
(ii) the "reduce modulo p to a proxy sequence" trick for determinants.

## Leads (ranked)

### 1. Number walls: the GF(2) Hankel table with square zero windows (method, direct object)
W. F. Lunnon, "The Number-Wall Algorithm: an LFSR Cookbook", J. Integer Sequences 4 (2001),
Article 01.1.1 (**abstract**). The number wall is defined as "the table of Toeplitz
determinants associated with a sequence over an arbitrary integral domain", with Z, F_p, R
"and their polynomial and series extensions" treated; "Zero Window" is a keyword, and the
non-normal (zero-containing) case is handled in Sec. 4 by recursive generation (the "frame"
relations). Fred Lunnon, "The Pagoda Sequence: a Ramble through Linear Complexity, Number
Walls, D0L Sequences, Finite State Automata, and Aperiodic Tilings", arXiv:0906.3286, EPTCS 1
(2009) 130-148 (**abstract**): "We review the concept of the number wall as an alternative to
the traditional linear complexity profile (LCP)".
Mapping: the marked Hankel minors of `r30-hl-lgv-hankel-minor` and the divisor profile of
`r30-hl-divisor-profile-order-65` are entries of the number wall of the centre column over
F_2; finite Hankel rank (eventual periodicity, P1 false) is exactly an infinite zero window
opening at some depth and never closing. The frame relations give an O(n^2) recursion for the
whole table that already handles the zero windows the LGV audit stalls on.
Node: r1_zero_set, p1 (direct object, method).
Next step: compute the number wall of the centre column to depth 2^12 with Lunnon's frame
recursion and record the largest window side as a function of depth; a window side that
stays bounded while the depth grows is the first quantitative "not eventually periodic to
depth N" certificate that is also the natural statistic for a Bernoulli null.

### 2. Window-size bounds for automatic sequences over F_p (analogy, certificate shape)
F. Adiceam, E. Nesharim, F. Lunnon, "On the t-adic Littlewood Conjecture", arXiv:1806.04478
(2018, rev. 2020; 36 pp.) (**abstract**): a counterexample in characteristic 3 is proved
"by showing that a specific matrix encoding Hankel determinants from the Paper-Folding
sequence over F_3 can be obtained as a two-dimensional automatic tiling satisfying a finite
number of suitable local constraints". S. Robertson, "Combinatorics on Number Walls and the
P(t)-adic Littlewood Conjecture", arXiv:2307.00955 (2023, v3 2025-10-31; 58 pp.)
(**abstract**); a Mathematika 2026 version is listed by Wiley as doi 10.1112/mtk.70064
(**unverified**). S. Robertson, N. Soffer Aranov, "Fractals Emerging from the Toeplitz
Determinants of the p-Cantor Sequence", arXiv:2510.19449 (2025; 92 pp.) (**abstract**): "the
so-called profile of this sequence (which encodes the zero regions) is [p,p]-automatic".
Mapping: for a p-automatic sequence the number-wall profile is itself 2-dimensionally
automatic, so bounded window size is decidable by a finite tiling check. This is the
converse direction to what P1 needs: if the centre column were 2-automatic (P3 false), its
window profile would be an automatic tiling. A tiling-shaped certificate (finitely many local
constraints on the wall) is therefore the published shape of "Hankel rank unbounded" proofs.
Node: r1_zero_set, p3_fsm (analogy; certificate shape).
Next step: test whether the window profile of the centre column to depth 2^12 admits a
finite set of local constraints (2x2, 3x3 frame patterns) consistent with every window seen;
a growing set of distinct frame patterns is evidence against automaticity of the profile,
consistent with the Bernoulli null of `r30-arm6-kernel-bounds-match-bernoulli-null`.

### 3. Thue-Morse Hankel determinants never vanish; the mod-p proxy trick (method)
J.-P. Allouche, J. Peyrière, Z.-X. Wen, Z.-Y. Wen, "Hankel determinants of the Thue-Morse
sequence", Ann. Inst. Fourier 48(1):1-27 (1998), doi 10.5802/aif.1609 (**abstract**): the
double sequence of Hankel determinants mod 2 "is automatic" and obeys sixteen recurrences.
G.-N. Han, "Hankel Determinant Calculus for the Thue-Morse and related sequences",
arXiv:1406.1586 (2014) (**abstract**): "the Hankel determinants of each sequence g equal to
f modulo p are equal to the Hankel determinants of f modulo p", giving a short proof of
nonvanishing. Y. Bugeaud, G.-N. Han, "A combinatorial proof of the non-vanishing of Hankel
determinants of the Thue-Morse sequence", arXiv:1406.1587 (2014), EJC 21(3) P3.26
(**abstract**).
Mapping: every nonvanishing proof uses the substitution structure (epsilon_{2n} = epsilon_n,
epsilon_{2n+1} = 1 - epsilon_n). The Rule 30 column has no known substitution, so the proofs
do not transfer; the proxy trick does: any sequence congruent to the column modulo 2 has the
same F_2 Hankel table, so a closed-form integer lift (Nersissian's p + (q+r-qr) - 2p(q+r-qr))
could be chosen for determinant evaluation without changing the mod-2 answer.
Node: r1_zero_set (method).
Next step: none this week; cite as the reason a substitution-based route is closed.

### 4. Hankel continued fraction: ultimately periodic for quadratic series over F_q (direct, negative)
G.-N. Han, "Hankel continued fraction and its applications", arXiv:1406.1593 (2014); Ann.
Inst. Fourier 66 (2016) per the search record (**abstract** for the arXiv page; journal ref
**unverified**). Verbatim: "If a power series f over a finite field satisfies a quadratic
functional equation, then the Hankel continued fraction is ultimately periodic." F. Liu,
G. Xin, Z. Zhang, "An O(n log^2 n) Algorithm for Computing Hankel Determinants up to Order n",
arXiv:2501.05182 (2025, v3 2026-07-08) (**abstract**): relates the Hankel continued fraction
to generalized Sturm sequences.
Mapping: Christol gives algebraic over F_2(x) iff 2-automatic; Han's theorem gives the finer
statement that a quadratic series has a periodic Hankel continued fraction, so its wall
profile is periodic. A periodic Hankel continued fraction for the centre column would be a
P3-refuting certificate; a BM profile that is "random-like to 2^25"
(`r30-a18-bm-profile-extends-ceiling-to-2e18`) is the null against this.
Node: p3_fsm, r1_zero_set (direct negative test).
Next step: compute the Hankel continued fraction of the column to order 2^14 with the
Liu-Xin-Zhang algorithm and test the partial quotients for periodicity; any period is a
quadratic equation for the generating series.

### 5. Apwenian sequences and criteria (analogy)
H. Fu, G.-N. Han, "Computer assisted proof for Apwenian sequences related to Hankel
determinants", arXiv:1601.04370 (2016) (**abstract**): a ±1-sequence is apwenian if "its
Hankel determinant of order n divided by 2^(n-1) is an odd number for every positive integer
n". Y.-J. Guo, G.-N. Han, W. Wu, "Criteria for apwenian sequences", arXiv:2001.10246 (2020,
v5 2021) (**abstract**): "an easy to check criterion"; all constant-length-substitution
apwenian sequences determined; Sturmian sequences are never apwenian; the period-doubling
sequence is the only zero-one fixed-point example. Y.-J. Guo, G.-N. Han, "On a family of
automatic apwenian sequences", Discrete Math. 348(5) (2025) 114399 (**abstract**, Crossref
record).
Mapping: apwenian is the strongest possible "no zero window at all" property; the criterion
is a finite check on a substitution. Rule 30's wall has zero windows (the LGV audit sees
cancellation), so the column is not apwenian; the criteria do not apply.
Node: r1_zero_set (analogy only).
Next step: none.

### 6. Automaticity of the mod-2 Hankel table for small-kernel sequences (analogy)
Y. Hu, G. Wei-Han, "On the automaticity of the Hankel determinants of a family of automatic
sequences", arXiv:1806.05864 (2018) (**abstract**): "the reduced Hankel determinants modulo 2
of ±1-automatic sequences with kernel of cardinality at most 2" are automatic. H. Song, W. Wu,
"Hankel determinants of a Sturmian sequence", arXiv:2007.09940 (2020) (**abstract**): zero
distribution of the determinants partitions the first-quadrant lattice.
Mapping: the 2-kernel of the centre column is not finite as far as measured
(`r30-arm6-kernel-bounds-match-bernoulli-null`), so the hypothesis fails; the statement is
the model of what a finite kernel would buy.
Node: p3_fsm (analogy).
Next step: none.

### 7. Hankel determinants of digit-sum sequences (control)
B. Sobolewski, M. Ulas, "Hankel determinants of weighted binary sums of digits",
arXiv:2607.09376 (2026) (**abstract**): a general recursion and closed forms such as
H_w(ceil(2^{k+2}/3)) = (-1)^{(k+2)(k+3)/2} (k+1), settling an Allouche-Shallit problem.
Mapping: a 2-regular (not automatic) sequence whose Hankel determinants are still explicit;
useful only as a control for the determinant code.
Node: none (control).

## Dead ends checked (do not recheck)
- "Hankel rank unbounded" criteria for nonlinear recurrences: no result in any search; all
  nonvanishing theorems need a substitution or a quadratic functional equation.
- LGV-type determinant parities beyond Lindström/Gessel-Viennot: nothing new (see
  path-determinants.md for Zeilberger/Stembridge).
- Linear complexity profiles of CA sequences: Spencer 2013 (already in tree) and vendor
  slides only; no theorem on the LCP of any ECA column.
- Bugeaud-Han-Wei-Yao "Hankel determinants, Padé approximations, and irrationality
  exponents" (irma.math.unistra.fr bhwy37.pdf) and the p-adic sequel (Ann. Mat. Pura Appl.,
  doi 10.1007/s10231-016-0602-7): irrationality exponents only; not fetched.
- Han, "On t-extensions of the Hankel determinants of certain automatic sequences",
  arXiv:1406.1589: t-extensions, not fetched.
- arXiv:2404.15356 (banded Toeplitz determinants over F_p are periodic): banded, not Hankel of
  a sequence.
- arXiv:2109.05415 "On the rank of Hankel matrices": generic rank, not fetched.
- arXiv:2003.02388 "Finding linearly generated subsequences": cryptographic, not fetched.
- Coons-Vrbik conjecture (paperfolding Hankel determinants) is settled by Guo-Wu-Wen and Han
  1406.1593; no open item.
