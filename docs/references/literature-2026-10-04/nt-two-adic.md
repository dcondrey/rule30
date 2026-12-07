# Literature sweep 2026-10-04: 2-adic and profinite dynamics

Scope: Anashin's p-adic theory of automata functions and ergodic T-functions,
Vuillemin's 2-adic characterisation of circuits, Rowland-Yassawi profinite automata,
Collatz-type non-periodicity, Koopman/Carleman linearisation over Z_2, and any
"2-adic Rule 30" in print. Anashin's book and the Collatz conjugacy material (Lagarias
1985, Bernstein 1994, Bernstein-Lagarias 1996) are in hand and are used as seeds only.
Verification tags: **read** = statement read in the source; **abstract** = abstract,
index page or Crossref record only; **unverified** = not confirmed at a primary page.

Headline: no "2-adic Rule 30" exists in print. The one structural result that applies
without modification is Vuillemin's: a 2-adic integer is computed by a FINITE
synchronous circuit from a rational input iff it is 2-algebraic, and the Rule 30
column fed by the one-cell seed is NOT computed by a finite circuit (its light cone
grows), so Vuillemin gives no conclusion either way, only a precise reason the
automaton-based criteria fail. Anashin's van der Put criterion is the p-adic form of
the same finiteness test. The Rowland-Yassawi profinite automata treat sequences of
p-adic integers whose reductions mod p^a are all automatic; that class contains
columns of linear CA with integer lifts and excludes nothing about Rule 30. No
Koopman or Carleman linearisation over Z_2 of a CA appears anywhere.

## Leads (ranked)

### 1. Vuillemin: 2-algebraic integers are exactly the outputs of finite circuits (direct, negative)
Vuillemin, "On circuits and numbers", IEEE Trans. Computers 43(8):868-879 (1994), doi
10.1109/12.295849 (**abstract**, Crossref record; statement as summarised in the
WebSearch digest of the di.ens.fr copy: "a function is computable by a synchronous
circuit (possibly of infinite memory) if and only if it is contracting for the 2-adic
distance"; rationals with odd denominator correspond to "output only synchronous
circuits"). Vuillemin, "Finite Digital Synchronous Circuits Are Characterized by
2-Algebraic Truth Tables", ASIAN 2000, LNCS 1961:1-12, doi 10.1007/3-540-44464-5_1
(**abstract**, Crossref).
Relevance: p1, p3_total_cost. Read the centre column as the 2-adic integer C = sum
c_n 2^n. P1 says C is irrational in Z_2. Vuillemin's 1994 theorem makes "C rational"
equivalent to "C is the output stream of a finite autonomous synchronous circuit", and
the 2000 paper makes "C is 2-algebraic" equivalent to "C is the output of a finite
circuit driven by a rational input". The Rule 30 column is produced by an INFINITE
circuit (one cell per lattice site, cone growing by one per step), so neither
equivalence applies; the only content for P1 is the reformulation "P1 iff no finite
autonomous circuit emits c", which is the automaton-free restatement of eventual
periodicity and adds nothing. For p3_total_cost the 1994 contraction theorem says any
online (bit-serial, causal) computation of C is 1-Lipschitz in the 2-adic metric;
Problem 3 asks for a non-online computation (random access to c_n), so the theorem
bounds nothing there either.
Next step: none; record the two equivalences so the 2-adic reformulation is not
re-derived.

### 2. Anashin: automaton finiteness in terms of van der Put coefficients (direct, same negative)
Anashin, "Automata finiteness criterion in terms of van der Put series of automata
functions", p-Adic Numbers Ultrametric Anal. Appl. 4(2):151-160 (2012),
arXiv:1112.5089 (**abstract**).
Verbatim (abstract): "Every automaton (transducer) whose input/output alphabets consist
of p symbols can be associated to a continuous (in fact, 1-Lipschitz) map from p-adic
integers to p-adic integers, the automaton function f_A. ... In the paper we prove a
criterion for finiteness of the number of states of automaton in terms of van der Put
series of the automaton function."
Relevance: p1, p3_total_cost. The Rule 30 time evolution on a half-line with a wall is
a transducer from the exterior input stream to the wall trace (the driven half-line
model in the catalog); its automaton function is 1-Lipschitz on Z_2 and Anashin's
criterion decides whether it has finitely many states. It has infinitely many (the
half-line is unbounded), so the criterion is not applicable as a finiteness test; it
IS the right language for the energy node's "which exterior inputs make the wall
trace periodic" question, since f_A is then a 1-Lipschitz map and the periodic traces
are its rational points. No paper applies it to any CA.
Next step: none now; the catalog's driven-half-line transducer could be written as
f_A and its van der Put coefficients computed for the first few levels as a
diagnostic, but no theorem is waiting at the end of that computation.

### 3. Rowland-Yassawi profinite automata (analogy)
Rowland, Yassawi, "Profinite automata", Adv. Appl. Math. 85:60-83 (2017),
arXiv:1403.7659 (v4, 2016-11-12) (**abstract**).
Verbatim (abstract): "Many sequences of p-adic integers project modulo p^alpha to
p-automatic sequences for every alpha >= 0. Examples include algebraic sequences of
integers, which satisfy this property for every prime p, and some cocycle sequences,
which we show satisfy this property for a fixed p. For such a sequence, we construct a
profinite automaton that projects modulo p^alpha to the automaton generating the
projected sequence. In general, the profinite automaton has infinitely many states."
Relevance: p1 (negative). The hypothesis is automaticity at every level; the Rule 30
column is a sequence in F_2, not a sequence of 2-adic integers, and its only lift in
the catalog (the Nersissian binomial-integer lift, memory 2026-09-17) is not known to
be automatic mod 4. Rowland-Yassawi 2015 (in hand) is the paper that bears on CA
columns; this one does not.
Next step: none.

### 4. Measure-preserving and ergodic T-functions (analogy for p2)
Anashin's criteria (in hand; the arXiv:1303.6472 "Criteria of ergodicity for p-adic
dynamical systems in terms of coordinate functions" and arXiv:1111.4635 "Linear
Relation on General Ergodic T-Function" records appeared in the WebSearch, **abstract**
for the titles only): a T-function on Z_2 is measure-preserving iff bijective and
ergodic iff single-cycle on every Z/2^k.
Relevance: p2 (analogy). Rule 30 as a map on finite cyclic configurations is a
T-function in the cell-index sense only after a nonstandard encoding, and it is not
bijective, so the Haar-measure invariance that gives density 1/2 for ergodic
T-functions does not apply. The Anashin machinery gives density 1/2 only for maps that
are already known to be ergodic, which is the content of P2, not a tool for it.
Next step: none.

### 5. Collatz-type non-periodicity (analogy, no transfer)
Lagarias 1985 / Bernstein 1994 / Bernstein-Lagarias 1996 (in hand; memory
2026-09-15): the proven direction is "eventually periodic parity vector implies x
rational in Z_2"; the conjecture is the converse. The 2-adic conjugacy Phi makes the
3x+1 map conjugate to the shift on Z_2.
Relevance: p1 (analogy, inverse direction). For Rule 30 the proven direction is the
same shape: a periodic column forces structure on the configuration (Kopra, constant-
trace theorem), and the open direction is that the one-cell seed never produces it.
No Collatz technique transfers because the conjugacy to the shift is special to the
3x+1 map's arithmetic.
Next step: none.

## Dead ends (checked, do not recheck)
- "Rule 30" with "2-adic" or "p-adic" or "profinite": WebSearch returns only the
  prize announcement, arXiv:2604.00165, arXiv:2609.09431 and arXiv:1209.6008; no
  p-adic treatment of Rule 30 exists.
- Koopman / Carleman linearisation over Z_2 or Z_p: the search returns only real-
  analytic Koopman literature (arXiv:2102.12086, 2310.19078, 2102.02522); nothing
  p-adic and nothing CA.
- ResearchGate "The 2-Adic Dynamical System of the 3x+1 Problem: Ergodicity, Invariant
  Measure, and a Measure-Theoretic Proof of the Collatz Conjecture" (2025): unrefereed
  claimed proof; not opened.
- Vuillemin "Digital Algebra and Circuits" (LNCS 2003 Festschrift) and the College de
  France lecture page: expository restatements of lead 1.
- Anashin-Khrennikov-Yurova "The p-adic Theory of Automata Functions" (Springer book
  chapter, 2021): survey of lead 2, paywalled.
- Klimov-Shamir T-functions: cryptographic design papers, no non-periodicity criterion
  beyond the single-cycle test.
- Merai-Winterhof-type "Nth 2-adic complexity of binary sequences identified with
  algebraic 2-adic integers", Discrete Appl. Math. (2025), doi
  10.1016/j.dam.2025.05.024 (**abstract** via the WebSearch title only): the 2-adic
  analogue of the linear-complexity bound for 2-ALGEBRAIC integers; again presupposes
  algebraicity; not opened.
