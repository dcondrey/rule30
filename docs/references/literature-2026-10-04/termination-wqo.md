# Literature sweep 2026-10-04: transition invariants, well-quasi-orders and termination for discrete dynamics

Scope: Podelski-Rybalchenko transition invariants, WQO-based termination and well-structured
transition systems, Higman/Kruskal applications to CA mortality or immortality, nilpotency
and periodicity decidability after Kari. Verification tags: **read** = statement read in the
source; **abstract** = abstract, Crossref or index page only; **unverified** = citation seen
only in a secondary source. Prior coverage (do not re-search): Podelski-Rybalchenko LICS
2004, Dershowitz-Manna 1979, Kari 1992, Kari-Ollinger 2008, Blondel-Cassaigne-Nichitiu 2002,
Giacobbe-Kroening-Parsert arXiv:2102.03824.

Headline: no paper applies WQO or transition-invariant termination to CA mortality or
immortality. The WQO literature (well-structured transition systems) needs a quasi-order
compatible with the transition relation; Rule 30 on the pinned half-line has no monotone
order (left-permutivity makes every state reachable from a unique predecessor given the
right part). The one decidability advance since Kari is Ollinger-Theyssier: nilpotency is
decidable in dimension 1 for freezing, bounded-change and convergent CA, classes Rule 30 is
not in. The field yields method templates only.

## Leads (ranked)

### 1. Well-structured transition systems: the WQO termination template (method)
S. Schmitz, Ph. Schnoebelen, "The Power of Well-Structured Systems", CONCUR 2013, LNCS 8052,
5-24, arXiv:1402.2908 (invited talk) (**abstract**): WSTS are systems where "the set of
possible configurations is equipped with a well-quasi-ordering which is compatible with the
transition relation"; the two classic decision algorithms become searches for bad sequences,
with complexity analysed by controlled bad-sequence lengths.
Mapping: mortality (every seed settles) would follow if the pinned-half-line transition
relation were monotone for a WQO on configurations; Higman's order on the finite left part
is a WQO, but compatibility fails because Rule 30 is not monotone in the subword order (a
single extra cell changes the whole left cone). The template that does survive is the
"bad-sequence length" bound: a termination proof via a ranking function into a WQO gives an
explicit (if huge) settling-time bound, which is the shape finite_all_periods needs.
Node: mortality, finite_all_periods (method).
Next step: none until a candidate quasi-order compatible with G is proposed; record the
non-monotonicity obstruction once in the mortality route.

### 2. Decidable nilpotency in dimension 1 for freezing / bounded-change / convergent CA (analogy)
N. Ollinger, G. Theyssier, "Freezing, Bounded-Change and Convergent Cellular Automata",
arXiv:1908.06751 (2019, v4 2022) (**abstract**): freezing CA ("the state of a cell can only
decrease according to some order on states"), bounded-change and convergent CA; "nilpotency
becomes decidable in one dimension for all three classes but remains undecidable in higher
dimensions for freezing automata"; short-term prediction from NLOGSPACE to P-complete.
Mapping: these are exactly the CA classes where a WQO (the state order) is compatible with
the dynamics; decidability follows. Rule 30 is not freezing, bounded-change or convergent on
any seed (left-permutivity). The result is the positive example that fixes what the
mortality route would need: an order on the pinned configuration that the dynamics respects.
Node: mortality (analogy; negative for Rule 30).
Next step: none.

### 3. Pointwise eventual periodicity equals eventual periodicity for NUCA (analogy)
X. K. Phung, arXiv:2210.00676 (2022) (**abstract**; see ca-columns-periodicity.md lead 5).
Mapping: lifts a per-configuration property to the global map for NUCA with finite memory;
the pinned half-line is such an NUCA. Does not decide the per-orbit question.
Node: mortality, finite_all_periods (analogy).

### 4. Pointwise periodic CA groups are finite (analogy)
T. Meyerovitch, V. Salo, arXiv:1703.10013 (2017) (**abstract**; see ca-columns-periodicity.md
lead 4).
Node: finite_all_periods (analogy).

## Dead ends checked (do not recheck)
- "immortality of cellular automata" after Kari-Ollinger 2008: no new result; Kari-Ollinger
  is for reversible TMs and counter machines, not for a fixed CA with a boundary.
- Higman/Kruskal applied to CA: no paper; the WQO results in CA are quasi-orders on rules
  (Delorme, Mazoyer, Ollinger, Theyssier, "Bulking II: Classifications of cellular
  automata", TCS 412 (2011), **unverified**), not on configurations of one rule.
- Podelski-Rybalchenko successors (size-change termination, Giacobbe neural termination):
  already in the tree; nothing CA-specific since.
- arXiv:1904.10703 (ideal approach to WQO closed sets), arXiv:1909.01667 (controlled bad
  sequences over N^d): complexity of WQO algorithms; no dynamics.
- arXiv:2511.12453 (self-organisation beyond equilibrium perspective): not a termination
  result.
