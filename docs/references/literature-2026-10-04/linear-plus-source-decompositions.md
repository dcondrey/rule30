# Literature sweep 2026-10-04: linear-part plus nonlinear-source decompositions in discrete dynamics

Scope: Green-function / Duhamel elimination of a linear part with a nonlinear source over
GF(2), "free propagator plus source" decompositions of CA, Thue-Morse-plus-residual
decompositions, NFSR Galois/Fibonacci decompositions. Verification tags: **read** =
statement read in the source; **abstract** = abstract, Crossref or index page only;
**unverified** = citation seen only in a secondary source. Prior coverage (do not
re-search): Moore 1997/1998 (quasi-linear CA, quasidirect products), Rowland-Yassawi 2015,
Martin-Odlyzko-Wolfram 1984, Rule 150 mask (`RESULTS-defect-mask-flux.md`), Rule 210
conjugacy (catastrophic cancellation dead end).

Headline: no paper states a discrete Duhamel formula for a nonlinear CA over GF(2). The
decomposition s = (Rule 90 propagator applied to the seed) + (Rule 90 propagator applied to
the source q r) is an identity, not a theorem, and the only literature that uses it is the
tree's own defect-mask work. The nearest published objects are (i) the linear-CA
"Green's function" (binomial kernel mod 2) in Martin-Odlyzko-Wolfram 1984 and
Rowland-Yassawi 2015/2020, and (ii) the NFSR literature's cascade decomposition of a
nonlinear register into an LFSR driven by a nonlinear block, which is the shift-register
version of the same identity and has no bound attached. The honest use is notational:
the source term is as hard as the full orbit.

## Leads (ranked)

### 1. Linear CA kernels as Green's functions (method, prior)
E. Rowland, R. Yassawi, "Automaticity and invariant measures of linear cellular automata",
arXiv:1811.01256, Canad. J. Math. 72 (2020) 1691-1726 (**abstract**): "spacetime diagrams
of linear cellular automata with (-p)-automatic initial conditions are automatic"; Thue-Morse
is the centre column of a linear CA over GF(2) with memory 12 (secondary summary,
**unverified** for the memory figure).
Mapping: the Rule 90 propagator K_t(i) = C(t, (t+i)/2) mod 2 is the Green's function of the
linear part of Rule 30 (p + q + r) once the source qr is moved to the right-hand side; the
Duhamel sum s(t,0) = sum_i K_t(i) x_i + sum_{s<t} sum_i K_{t-1-s}(i) (q r)(s, i) is exact
over F_2. The Rowland-Yassawi theorem says the first term is automatic for any automatic
seed; the second term is the entire difficulty (the source is the orbit's own pair
products). Writing the column as "Thue-Morse plus residual" is therefore a change of
variables with no information content unless the residual has structure the orbit lacks.
Node: energy, shell_max (method; notational).
Next step: none; cite as the reason a propagator decomposition is not a reduction.

### 2. NFSR cascade decomposition (analogy)
Secondary listings only: "Further Results on the Decomposition of an NFSR into the Cascade
Connection of an NFSR into an LFSR" (ResearchGate listing, **unverified**); arXiv:1911.01002
"Generalized NLFSR Transformation Algorithms" and arXiv:1911.01588 "An improved transformation
between Fibonacci FSRs and Galois FSRs" (**unverified**, listings); arXiv:1702.01423
"Deciding Irreducibility/Indecomposability of Feedback Shift Registers is NP-hard"
(**unverified**, listing).
Mapping: the Rule 30 column automaton G is a nonlinear register of unbounded width, so
cascade decompositions (which need a fixed register) do not apply; the NP-hardness of
deciding decomposability is the register-world warning that "linear part plus source" is
not canonical.
Node: p3_fsm (analogy, negative).
Next step: none.

### 3. Quasidirect products (prior, closed)
C. Moore 1998 (in tree): nonlinear CA decomposable into quasidirect products of linear ones
are predictable fast; Rule 30's algebra is not a solvable group (prior sweep). The
Duhamel identity is not a quasidirect product because the source depends on the full state.
Node: p3_fsm (closed).

## Dead ends checked (do not recheck)
- "Duhamel" / "variation of constants" with "cellular automaton" or "Boolean network":
  zero relevant hits across two searches.
- T. E. Raptis, "On Certain Analytical Representations of Cellular Automata",
  arXiv:1708.08367 (**abstract**): "superpotential" universal maps; no Green's function,
  no Rule 30, no Thue-Morse.
- arXiv:1005.0086, 1005.0058, 1005.0108, 1005.1771 (Fúster-Sabater linear models of
  nonlinear cryptographic generators): LFSR-based generators, not CA with a nonlinear local
  rule.
- arXiv:1206.2556 (modular-arithmetic general rule for CA): representation only.
- Thue-Morse as a CA column with memory: Rowland-Yassawi 2015 Thm 1.1 (in tree); no
  "Thue-Morse plus residual" paper exists.
- Dispersive-PDE scattering analogies (Strichartz, Duhamel iteration): no discrete GF(2)
  analogue in the literature; the "free propagator" has no decay over F_2 (K_t has
  2^{s(t)} ones), so no smallness mechanism exists to iterate.
