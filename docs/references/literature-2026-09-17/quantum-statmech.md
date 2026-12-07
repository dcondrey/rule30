# Quantum information and statistical mechanics analogues for (PT2)

Snapshot 2026-09-17. Verification tags: **read** = statement read in the source on 2026-09-17 or in an earlier verbatim read recorded in the project notes; **abstract** = abstract page only; **memory** = not verified online.

Governing fact for every lead below: Rule 30 is left-permutive and nothing else. Leftward space evolution is deterministic (our G), rightward is not, and time evolution is not reversible. Every quantum framework that needs unitarity in two directions (dual-unitary, solvable initial states, Bernoulli circuits) fails at the first hypothesis. What transfers is the *space-transfer-matrix* formulation and the *classical decorrelator / Boolean-derivative* apparatus.

## Leads, ranked

### 1. Klobas, Prosen, "Space-like dynamics in a reversible cellular automaton", SciPost Phys. Core 2, 010 (2020), arXiv:2004.01671. [abstract]
Statement (abstract, verbatim): "the spatial translation of time configurations of the automaton is given in terms of local deterministic maps with the support that is small but bigger than that of the time evolution. The model is thus an example of space-time dual reversible cellular automaton, i.e. its dual is also (in general different) reversible cellular automaton." Also: the local space-evolution maps give "an alternative derivation of the matrix product representation of multi-time correlation functions of local observables positioned at the same spatial coordinate."
Mapping: our G(u,v)[t] = v[t+1] XOR (v[t] OR u[t]) is exactly this object for Rule 30: the space-dual automaton, acting on time configurations (columns), neighbourhood {t, t+1} in the time direction, second order in space. Rule 30 is a *one-sided* space-time dual: G is a deterministic CA leftward, and no CA rightward. The multi-time correlation machinery (same spatial coordinate, i.e. a column) is precisely the wall-trace object rho_k = s(2k,1).
Next step: write G as a circuit of local maps on the pair (column i, column i+1) and check whether the same-coordinate multi-time correlations of the driven half-line admit a finite matrix-product form. If they do, the wall-trace language R is sofic and the 4,189 minimal forbidden factors through length 60 should stabilise; if the MPS bond dimension grows with t, that is a computable certificate that R is not sofic, which is what the "no eventually periodic demand" side needs.
Strength: analogy (direct in form, different rule).

### 2. Klobas, Bertini, Piroli, "Exact thermalization dynamics in the 'Rule 54' Quantum Cellular Automaton", Phys. Rev. Lett. 126, 160602 (2021), arXiv:2012.12256. [abstract]
Statement: the time evolution of finite subsystems is recast "in terms of a transfer matrix in space" and its fixed points are constructed; for a class of product initial states the full thermalization dynamics is solved exactly by "space evolution".
Mapping: the driven right half-line i >= 1 under the pin is a space transfer matrix T_t acting column-to-column on {0,1}^t, with the periodic drive 0101... as the boundary column. The wall-trace subshift R (entropy <= 0.124 bits, forbidden 11 and 00000) is the set of columns reachable from the drive, i.e. the "fixed-point sector" of T_t in the space direction. A periodic drive is translation-invariant in time, so in the space picture it is a translation-invariant boundary state, the classical analogue of their solvable product states.
Next step (runnable this week): build T_t for the driven Rule 30 half-line at t = 8..24 as a 0/1 matrix on time-words, compute the leading eigenvalue lambda_t of the transfer matrix restricted to words reachable from the 0101 boundary, and check log2(lambda_t)/1 against the 0.124-bit trace-entropy bound. A leading eigenvalue with a spectral gap that closes as t grows is the signature of an unbounded-memory R.
Strength: analogy.

### 3. Courbage, Kaminski, "Space-time directional Lyapunov exponents for cellular automata", J. Stat. Phys. (2006), doi 10.1007/s10955-006-9172-1, arXiv:nlin/0603058. [read in an earlier pass, recorded in the project notes]
Statement (Sec. 3 and Remark p.10): for a left-permutive f with neighbourhood [l,r], the directional exponent in direction v=(a,b) is lambda_v^+ = max(-z_l, 0) with z_l = a + b l, exactly; the directional entropy inequality h_v <= h(sigma)(lambda_v^+ + lambda_v^-) is an equality when f is left permutative and z_r <= 0. Shereshevsky (J. Nonlinear Sci. 2:1-8, 1992) is the source inequality.
Mapping: the column-direction (v=(0,1)) Lyapunov exponent of Rule 30, hence of G read as a dynamical system on columns, is pinned at 1 by left-permutivity. The "computable Lyapunov exponent for the column dynamics" the question asks for exists and equals 1, and it is vacuous: it bounds directional entropy by 2 log 2.
Next step: none. Record as settled so the column-Lyapunov route is not re-opened.
Strength: direct (negative).

### 4. Bagnoli, Rechtman, Ruffo, "Damage spreading and Lyapunov exponents in cellular automata", Phys. Lett. A 172, 34 (1992), arXiv:cond-mat/9811159. [read, arXiv HTML]
Statement (verbatim): "The quantities F'_{i,j} = ∂x_i(t+1)/∂x_j(t) are the elements of the Boolean Jacobian matrix of F; they are expressed by the Boolean derivatives of the local evolution rule f", with ∂x_i(t+1)/∂x_{i+1} = f(x_{i-1},x_i,x_{i+1}) ⊕ f(x_{i-1},x_i,x_{i+1}⊕1); maximal Lyapunov exponent lambda(T) = (1/T) sum_t log eta(t), eta(t) = |N(t+1)|/|N(t)|, N the vector of defect-path counts. No Rule 30 number and no left/right velocity in the paper.
Mapping: for s' = p + q + r + qr the Boolean derivatives are ∂/∂p = 1 (permutivity), ∂/∂q = 1 + r, ∂/∂r = 1 + q. A shield (near-wall block closed under every exterior input) is exactly a region where every Boolean-derivative path from the exterior column to the near-wall block is zero, i.e. the product of Boolean Jacobians along every path has a factor with q = r = 1 (the forbidden factor 11 in the trace is the same object seen along the wall).
Next step: for the 1,895 width-16 shield seeds, compute the Boolean Jacobian product from the exterior column to the wall column and confirm it vanishes identically; then count derivative paths |N(t)| for the driven half-line to get a measured lambda for the driven system, to compare with the zero-wall left half-line. A lambda that differs between the two half-lines is a quantitative asymmetry the two-column theorem does not see.
Strength: analogy, close to direct.

### 5. Liu, Willsher, Bilitewski, Li, Smith, Christensen, Moessner, Knolle, "Butterfly effect and spatial structure of information spreading in a chaotic cellular automaton", Phys. Rev. B 103, 094109 (2021). [abstract]
Statement: a "spatiotemporally resolved Hamming distance" (decorrelator, classical OTOC) for the one-dimensional Kauffman CA; a butterfly velocity v_b and velocity-dependent Lyapunov exponent lambda(v) ~ mu (v - v_b)^beta, with analytic v_b and beta.
Mapping: the decorrelator between two driven half-lines that differ only in the exterior seed measures how exterior information reaches the wall; its zero set at the wall is the shield, and its left-edge scaling is the Rule 30 left spreading speed (the 0.24-0.25 figure; not re-verified 2026-09-17, see dead ends).
Next step: measure the decorrelator for the driven Rule 30 half-line with the pin, fit lambda(v) near the leftward v_b, and test whether beta is the Kauffman value; a different exponent would be the first quantitative statement about how the drive alters scrambling.
Strength: analogy.

### 6. Baetens, Gravner, "Introducing Lyapunov profiles of cellular automata", AUTOMATA 2014, arXiv:1509.06639. [abstract]
Statement (abstract): Lyapunov exponents of CA have been read either as "the rate by which the resulting defect cone widens" or "the rate by which defects accumulate"; Lyapunov profiles unite the two.
Mapping: a Lyapunov profile of the driven half-line with the pin, indexed by distance from the wall, would show whether defect accumulation is suppressed near the wall (the shield mechanism) or uniform.
Next step: compute the profile for width-16 seeds; compare zero-wall vs driven half-lines.
Strength: inspiration.

### 7. Prosen, Mejia-Monasterio, "Integrability of a deterministic cellular automaton driven by stochastic boundaries", J. Phys. A 49, 185003 (2016), arXiv:1512.01385. [abstract]
Statement: Rule 54 on a finite lattice with stochastic boundary reservoirs; ergodicity and mixing for generic bath parameters; exact NESS by a "patch" matrix product ansatz. Companion: Wilkinson, Prosen, Garrahan, "Exact solution of the Rule 150 reversible cellular automaton", Phys. Rev. E 105, 034124 (2022), arXiv:2110.15085 (full spectrum of the time evolution operator for an additive RCA). [abstract]
Mapping: our right half-line is a deterministically boundary-driven CA; a period-2 drive is the zero-temperature limit of a bath. Every exact boundary-driven result rests on integrability (Rule 54) or additivity (Rule 150); none exists for a chaotic rule, and none treats a deterministic periodic drive.
Next step: attempt the patch ansatz on driven Rule 30 with a Bernoulli(p) boundary and see whether any finite patch closes; expected failure, but a demonstrated non-closure at small patch size is a citable negative.
Strength: inspiration.

## Dead ends checked (do not recheck)
- No published theorem that a periodically driven boundary of a chaotic classical circuit cannot produce a periodic response. The only such statement for Rule 30 is our own two-column theorem (Jen 1990 Prop. 3 / Kopra 2023 Thm 3.5).
- Krylov complexity: classical versions exist (arXiv:2603.19359, arXiv:2303.12151) but are defined for Hamiltonian/Koopman flows; nothing for CA, and Rule 30's non-invertibility makes the Koopman operator non-unitary. Not a route.
- Dual-unitary circuits (Bertini-Kos-Prosen line, generalized space-time duality arXiv:2312.12239, arXiv:2411.07783) require unitarity in both directions. Rule 30 has determinism only leftward in space and none in time. "Solvable initial state" theorems do not transfer.
- Wikipedia "Rule 30" contains NO Lyapunov sentence; a fetched search summary attributing lambda_R = 1, lambda_L ~ 0.24 to it was unreliable and is not cited. arXiv:2604.00165 (Chan-Lopez, Martin-Ruiz) also contains no such number. The 0.2428 figure stands on the NKS note recorded in the project notes (Wolfram 1986 RSG PDF is unfetchable); treat as memory-grade as of 2026-09-17.
- Bagnoli-Rechtman-Ruffo 1992 gives no Rule 30 number and no left/right velocity.
- Liu et al. PRB 2021 is a stochastic Kauffman CA, not an ECA; only the method transfers.
- Klobas-Bertini-Piroli and Klobas-Prosen are Rule 54 only; no space-evolution paper on Rule 30 exists in the arXiv/APS record searched.
