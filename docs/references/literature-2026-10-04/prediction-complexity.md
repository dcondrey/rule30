# Literature sweep 2026-10-04: computational complexity of CA prediction relevant to P3

Scope: communication complexity of ECA prediction (Goles and coauthors), traced
communication complexity, sublinear-time CA models, hardness magnification, algebraic-degree
growth of iterates, Hashlife. Verification tags: **read** = statement read in the source;
**abstract** = abstract, Crossref or index page only; **unverified** = citation seen only in
a secondary source. Prior coverage (do not re-search): Neary-Woods 2006, Griffeath-Moore 1996,
Moore 1997/1998, NKS p.1097, KRW 1995, Natal and Al-saadi arXiv:2409.07065, Boura-Canteaut
2013, Kornyak 2010, Chan-López and Martín-Ruiz arXiv:2604.00165 (Fibonacci degree growth
deg P_m = F_{m+1} - 1 for Rule 30).

Headline: the only published lower-bound framework that classifies individual ECA is
communication complexity of the prediction problem PRED (Goles, Meunier, Rapaport,
Theyssier 2011); it proves Omega(n) communication for specific rules and shows that
P-completeness and communication complexity are independent. Whether Rule 30 is treated
there was not confirmed: the pages read (15-21) name Rules 218, 33 and 110 only. The
"traced" variant (Goles, Guillon, Rapaport 2011) is the one whose object is literally a
column. No sublinear-prediction lower bound for any ECA column exists; the sublinear-time
CA literature (Modanese) is about CA as recognisers, not about predicting a CA.

## Leads (ranked)

### 1. Communication complexity of PRED for ECA (method, direct framework)
E. Goles, P.-E. Meunier, I. Rapaport, G. Theyssier, "Communication complexity and intrinsic
universality in cellular automata", Theoret. Comput. Sci. 412(1-2):2-21 (2011); erratum
TCS 412 (2011); arXiv:0912.1777 (**read**, pp. 15-21 of the arXiv PDF). Corollary 2 (p. 16),
verbatim: "Let F be an intrinsically universal CA. Then it holds that: 1. there exists u s.t.
CC(INV^u_F) in Omega(n), 2. CC(PRED_F) in Omega(n), 3. there exists k s.t. CC(CYCLE^k_F) in
Omega(n)." Corollary 3: an intrinsically universal CA "cannot be: neither expansive, nor
linear, nor reversible." Sec. 5.1 (p. 21), verbatim: "we do not know of an automaton that
would have, for instance, polylogarithmic communication complexity, and still a P-complete
prediction problem, nor do we have a nonexistence proof. We leave this as an open problem."
Proposition 12: for any k >= 1 there is a CA with CC(PRED_F) in O(n^{1/k}) and PRED_F
P-complete. Sec. 4.4.5: "Elementary rule 218 is a natural example" easy for INV, hard for
PRED; Sec. 4.4.6: Rule 33 has constant CYCLE protocol and PRED in Omega(log n).
Mapping: CC(PRED) is a lower-bound measure on the n-th-row value of a cell given a split
input, which is the p3_total_cost object restricted to one row. Rule 30 is expansive in the
left direction only, so Corollary 3 does not exclude intrinsic universality, and no theorem
on CC(PRED_30) was seen. A proof of CC(PRED_30) in Omega(n) would be the first per-instance
hardness statement for the rule; it would still not bound a uniform o(n) query for a single
fixed orbit (the prize's Problem 3 is about one input).
Node: p3_total_cost (method).
Next step: search the paper's Section 6 and the Goles-Guillon-Rapaport traced paper for
"30" via a text extraction (the PDF on disk is binary to the summariser; `pdftotext` then
grep), and record the verdict; if absent, compute CC(PRED_30) experimentally for n <= 12 by
the fooling-set bound on the 2^n x 2^n prediction matrix.

### 2. Traced communication complexity: the column as the communicated object (direct object)
E. Goles, P. Guillon, I. Rapaport, "Traced communication complexity of cellular automata",
Theoret. Comput. Sci. 412 (2011) 3906-3916, doi 10.1016/j.tcs.2011.02.025 (**abstract**:
Crossref record only; no abstract in the metadata).
Mapping: the title names the trace (column) as the communicated object; this is the only
communication-complexity formulation whose output is a whole column rather than one cell.
Node: p3_total_cost, p3_fsm (direct object; statement unread).
Next step: obtain the abstract (TCS open archive) and check whether the trace is of a
single cell over time and whether any ECA is classified.

### 3. Rule 218 protocol (analogy)
E. Goles, C. Little, I. Rapaport, "Understanding a Non-trivial Cellular Automaton by Finding
Its Simplest Underlying Communication Protocol", ISAAC 2008, LNCS 5369, 592-604, doi
10.1007/978-3-540-92182-0_53 (**abstract**, Crossref record; the Crossref volume field reads
3153 and is wrong for ISAAC 2008).
Mapping: a worked example of lowering the communication complexity of an ECA's PRED by
exhibiting a protocol; the template for an upper bound, the opposite of what P3 needs.
Node: p3_fsm (analogy).

### 4. Sublinear-time CA as recognisers (framing, not prediction)
A. Modanese, "Lower Bounds and Hardness Magnification for Sublinear-Time Shrinking Cellular
Automata", arXiv:2007.12048 (2020, rev. 2021) (**abstract**): a language needing
Omega(n / log n) time on shrinking CA while having faster streaming algorithms; hardness
magnification relative to MCSP. A. Modanese, "Sublinear-Time Language Recognition and
Decision by One-Dimensional Cellular Automata", arXiv:1909.05828 (**unverified**, listing
only).
Mapping: "sublinear time" here is time of a CA deciding a language, not time of an algorithm
predicting a CA; the hardness-magnification connection (a modest lower bound for a restricted
model implies a circuit lower bound) is the only reason to keep it: an Omega(n) lower bound
for a uniform Rule 30 query would likely imply circuit lower bounds of the same magnified
kind, which is the standard barrier explanation for why P3 is hard to prove.
Node: p3_total_cost (framing; barrier).
Next step: none.

### 5. Hashlife (framing)
No primary source found that gives a worst-case bound for Hashlife on an ECA; Hashlife
speed-ups rely on repeated subpatterns, which the Rule 30 lone-seed cone lacks by
Kopra's width-two theorem for columns and Jen 1990 for pairs. Natal and Al-saadi
arXiv:2409.07065 (prior dead end) is the only ECA-specific self-composition bound.
Node: p3_total_cost (framing).

## Dead ends checked (do not recheck)
- arXiv:0912.1777 pages 15-21 do not mention Rule 30; the summariser's earlier "YES" came
  from the binary stream and is void. Section 6 unread.
- Goles-Moreira-Rapaport "Communication complexity in number-conserving and monotone cellular
  automata", TCS 412 (2011), doi 10.1016/j.tcs.2011.03.008: Rule 30 is neither
  number-conserving nor monotone.
- Modanese arXiv:2203.14614 (probabilistic sublinear-time CA): recognisers, not prediction.
- "cellular automata cannot be predicted in sublinear time" searches: no such theorem for
  any 1D rule.
- Algebraic-degree growth of iterated ECA 2020-2026: only arXiv:2604.00165 and Nersissian
  arXiv:2609.25078 (Fibonacci bound); no lower bound on circuit or query cost follows from
  degree.
- Zenil BDM complexity of Rule 30 (IJBC 2013): an estimator, not a bound.
- Kavuncu arXiv:2609.19521 and Silva arXiv:2606.13799: learned predictors and program
  discovery; no bound.
- "Rule 30 predictability" 2020-2023 searches: blogs and prize restatements only.
