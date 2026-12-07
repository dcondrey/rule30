# Literature sweep 2026-10-04: surjective and permutive CA ergodic theory relevant to P2

Scope: randomisation theorems, uniqueness of the uniform Bernoulli measure, measure rigidity
for (bi)permutive CA, symbol frequencies along orbits of surjective CA, Sablik, Salo, Pivato,
Yassawi, Host-Maass-Martínez. Verification tags: **read** = statement read in the source;
**abstract** = abstract, Crossref or index page only; **unverified** = citation seen only in
a secondary source. Prior coverage (do not re-search): Hedlund 1969, Kari-Taati 2015,
Formenti-Kari-Taati 2011, Taati 2018, Boyer-Delacourt-Poupet-Sablik-Theyssier
arXiv:1309.6730, Lind 1984, Pivato 2002.

Headline: every theorem in this field is about measures, and the newest one (Hellouin de
Menibus, Törmä, Salo 2025) is a negative result: a full-support ergodic measure iterated
under a surjective CA can have limit points without full support. Measure rigidity for
left-permutive non-algebraic CA (Rule 30's class) has no published theorem; the rigidity
results need an algebraic (group) local rule. Nothing bears on the singleton orbit; the
transferable content is the exact list of hypotheses that Rule 30 fails.

## Leads (ranked)

### 1. Symbol frequencies in surjective CA: full support is not preserved in the limit (direct, negative)
B. Hellouin de Menibus, I. Törmä, V. Salo, "Symbol Frequencies in Surjective Cellular
Automata", arXiv:2504.06058 (2025-04-08), AUTOMATA 2025, Springer LNCS, doi
10.1007/978-3-032-01570-9_11 (**abstract**; the DOI is from the Springer listing,
**unverified**). The question whether an ergodic full-support initial measure has all weak-*
limit points of full support is answered in the negative; "The initial measure of our
solution is not a product measure, and in this case the question remains open."
Mapping: P2 is a frequency statement for one orbit, not a measure; but the paper's
counterexample shows that even the ensemble version of "density stays in (0,1)" fails for
some surjective CA and some ergodic measures. For product initial measures (the Bernoulli
null the tree uses) the question is open, so no ensemble theorem is available to import.
Node: rw, sep (direct negative; scope).
Next step: read Sec. 1 for whether the counterexample CA is permutive; if it is
left-permutive, the "symbol frequencies" obstruction applies to Rule 30's class and should be
recorded as a reason P2 cannot follow from surjectivity plus ergodicity.

### 2. Randomisation characterised for abelian CA by absence of solitons (analogy)
B. Hellouin de Menibus, V. Salo, G. Theyssier, "Characterizing Asymptotic Randomization in
Abelian Cellular Automata", arXiv:1703.07289 (2017, v2 2018); Ergodic Theory Dynam. Systems
(**unverified** journal ref) (**abstract**): an abelian CA randomises in Cesàro mean "if and
only if it has no soliton, i.e. a finite configuration whose time evolution remains bounded
in space"; strong (simple-convergence) randomisers exist; none with commuting coefficients.
Mapping: abelian only; Rule 30 is not abelian. The soliton criterion is nonetheless the
cleanest statement that "a finite configuration staying bounded" is the obstruction to
randomisation; Rule 30 has no bounded finite orbits (left-permutive: every finite seed grows
left at speed 1), which is the direction consistent with P2 but proves nothing nonlinear.
Node: rw (analogy).
Next step: none.

### 3. Uniform Bernoulli as the unique positive-entropy invariant measure (analogy)
B. Host, A. Maass, S. Martínez, "Uniform Bernoulli measure in dynamics of permutative
cellular automata with algebraic local rules", Discrete Contin. Dyn. Syst. 9 (2003)
1423-1446 (**abstract**, Crossref record). M. Sablik, "Measure rigidity for algebraic
bipermutative cellular automata", arXiv:math/0510564 (2005, rev. 2006), ETDS 27 (2007)
(**abstract**; journal ref **unverified**): "conditions which force a probability measure
which is invariant for the N x Z-action of F and the shift map sigma to be the Haar measure
on G", extending Host-Maass-Martínez and Pivato. M. Pivato, "Module shifts and measure
rigidity in linear cellular automata", ETDS 28 (2008) 1945-1958, doi
10.1017/s0143385708000096 (**abstract**, Crossref).
Mapping: all three need an algebraic (group-homomorphism) local rule; Rule 30 is permutive
but not algebraic, and `r30-frng-not-uniquely-ergodic` already records it is not uniquely
ergodic. Rigidity for non-algebraic left-permutive CA is an open gap with no literature.
Node: rw, energy (analogy; hypotheses fail).
Next step: none; record the gap.

### 4. Asymptotic randomisation of sofic and subgroup shifts by linear CA (analogy)
M. Pivato, R. Yassawi, "Asymptotic randomization of sofic shifts by linear cellular
automata", ETDS 26 (2006) 1177-1201, doi 10.1017/s0143385706000228; A. Maass, S. Martínez,
M. Pivato, R. Yassawi, "Asymptotic randomization of subgroup shifts by linear cellular
automata", ETDS 26 (2006) 1203-1224, doi 10.1017/s0143385706000216 (both **abstract**,
Crossref records).
Mapping: linear CA only; the Rule 90 control (`4f5660f6cde08538`, centre eventually
constant) shows randomisation of measures and a constant single-orbit column coexist, so
these theorems are the canonical example of why ensemble results say nothing about P2.
Node: p2 (analogy, negative).

## Dead ends checked (do not recheck)
- "uniform Bernoulli is the unique invariant measure" for surjective CA 2021-2026: no new
  theorem; search returns Kari-Taati 2015 and the pre-2010 rigidity papers.
- "density of ones along columns of surjective CA", "Kakutani-type equidistribution" for CA
  columns: no literature.
- Marcolli-Pivato-type ergodic CA surveys (Pivato, "The Ergodic Theory of Cellular Automata",
  euclid.trentu.ca): survey, pre-2010.
- Hellouin de Menibus, Sablik, "Self-organisation in cellular automata with coalescent
  particles" (ETDS 2018): particle CA, not Rule 30; not fetched.
- "Cold Dynamics in Cellular Automata: a Tutorial", arXiv:2206.08139: freezing/convergent
  CA, no density content.
- Ban-Chang-Chen-Lin "Complexity of permutive CA": prior verdict "do not cite for Rule 30"
  stands.
- Marcovici, Mairesse ergodicity under noise (arXiv:1712.05500): probabilistic CA only.
