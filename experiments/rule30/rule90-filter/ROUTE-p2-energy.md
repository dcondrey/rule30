# Control-rule filter: route `p2-energy` (2026-09-29)

Target: route `p2-energy` in `data/research-metadata/research_routes.json` (P2, "Prove
singleton P2 through cancellation or limiting measures"): nodes `energy`, `ordered_energy`,
`shell_max`, `fixed_window`, `matching`, `p2`, the Lean P2 bridge, the entropy/rigidity records
`r30-short-return-entropy-gradient`, `r30-entropy-profile-right-threshold`,
`r30-exponential-gibbs-rigidity`, `r30-continuous-characteristic-invariant-rigidity`,
`r30-finite-origin-continuous-kernel-rigidity`, `r30-invariant-sft-finite-seed-rigidity`, and
the bounded-run invariant-SFT census. Protocol: [PROTOCOL.md](PROTOCOL.md). Controls: Rule 90
(g = r), Rule 150 (g = q XOR r), Rule 210 (g = NOT q AND r), all with P2 false (centre density
0, 1, 0).

Scripts (all `uv run --no-project python experiments/rule30/rule90-filter/<name>`):
`energy_control_limits.py` (what the controls' temporal empirical limits are),
`energy_ambiguity_core.py` (inverse pair maps, ambiguity core, reset words, short-return
graphs per rule), `energy_return_transitivity.py` (prefix return permutations, doublings and
level transitivity per rule), `energy_sft_census_control.py` (bounded-run census and
zero-background dichotomy per rule), `energy_lean_bridge_controls.py` (Lean bridge
instantiated at the three control centres).

## 1. The controls' singleton limits

`energy_control_limits.py`, window x_[-3,3] over t < 2^14:

| rule | limit of T^-1 sum_t delta_(F^t delta_0) | F-invariant | spatially stationary | full support | nonnull kernel | nonzero finite row in support | e_+ |
|---|---|---|---|---|---|---|---|
| 90 | delta_(0^Z) (P[window = 0^7] = 0.9976 at T = 2^14, rising) | yes | yes | no | no (g = 0) | no | 0 |
| 210 | delta_(0^Z) (same numbers as Rule 90) | yes | yes | no | no | no | 0 |
| 150 | proper law with x_0 = 1 a.s.; site one-frequencies (1/3,1/3,1/3,1,1/3,1/3,1/3) | yes | no | no | no (g_0 = 1) | yes: P[x_0 = 1, x_[-3,3] otherwise 0] = 1/3, so delta_0 lies in the support | not measured |

delta_(0^Z) has a continuous reverse kernel version (g = 0 on the whole tail space, so also
relative to its support), a zero common zero-tail modulus, and is an irreducible finite-order
Markov law with support {0^Z}. Every hypothesis of the limiting-measure theorems that mentions
continuity, invariance, finite origin or a modulus is satisfied by it; every hypothesis that
charges nonzero rows (full support, nonnullness, a nonzero finite island in the support,
e_+ = 1, a Gibbs potential) fails. Rule 150 separates the two support-type hypotheses: its
limit contains the nonzero island delta_0 in its support but is not spatially stationary.

## 2. Classification table

| id / step | class | where the OR enters, or why it does not | control replay |
|---|---|---|---|
| node `energy` (F_k = min_j[V_(k,j)+4^(j-k)] -> 0) | HOLDS-VERBATIM | Statement about an arbitrary Boolean sequence; `Rule30P2Bridge.densityHalf_iff_flexibleEnergyToZero (c : Nat -> Bool)` (Rule30P2Bridge.lean:1279) never reads the rule. | On the Rule 90/210 centre (1 then 0^infinity) every block sum is +-2^j, V_(k,j) = 1 for all j, F_k -> 1; on Rule 150 (all ones) the same with sign reversed. Equivalence holds, target false, consistent. |
| node `ordered_energy` (H_k = o(N^2)) | HOLDS-VERBATIM | `densityHalf_iff_orderedEnergyLittleO (c : Nat -> Bool)` (Rule30P2Bridge.lean:1295). | Controls: H_k = sum_(j<=k) 2^(k-j) 4^j = N(2N-1), not o(N^2). |
| node `shell_max` (M_k = o(N)) | HOLDS-VERBATIM | `densityHalf_iff_shellMaxLittleO (c : Nat -> Bool)`. | Controls: M_k = N. |
| node `fixed_window` (P2-C) | HOLDS-VERBATIM | A contraction inequality on V_(k,j) of any sign word; stronger than P2 for every sequence (record ed8bae2f15256b6e is sequence-level). | Controls: V_(k,j) = 1 for all (k,j), so P2-C fails with any eta > 0, C = 0; consistent. |
| node `matching` (D_+(R_k)+D_-(R_k) = o(R_k)) | HOLDS-VERBATIM | Packing bound U_R <= K_(N,R)(D_+ + D_-) is proved for every sign word (record 3d05f972790014e7). | Controls: constant sign word, D_+(R) = R (Rule 90/210), fails; consistent. |
| node `p2` / `r30-lean-p2-bridge-equivalences` | HOLDS-VERBATIM | Theorems quantify over `c : Nat -> Bool`; `center` is only an instance. | `energy_lean_bridge_controls.py`: appended `center90`, `center150`, `center210` (first eight bits checked by `decide`: 10000000, 11111111, 10000000) and the three bridge instantiations; `lean` exit 0, axioms propext/Classical.choice/Quot.sound only. |
| `r30-short-return-entropy-gradient` (e_+ - e_- <= log_2(7/5)) | USES-OR | entropy-return-gap/RESULTS.md:81 "T_0=(0,2,3,3), T_1=(2,0,1,1)": the collapse of pair states 2,3 (g(1,0) = g(1,1)) is what makes the recurrent ambiguity core (lines 86-93) a proper language; RESULTS.md:117-122 "Both Q_0 and Q_1 map into Q_0 ... mu(Q_1)=0" uses g(1,1) = 1; RESULTS.md:187-188 certificate 5A_m v_m < 7v_m is Rule-30 numerics. The record's own scope says "The Rule90 mirror control fails the Rule30-specific return-language cap" and RESULTS.md:67-68 "Rule 90 has no corresponding strict ambiguity-language cap". | `energy_ambiguity_core.py`: Rule 90/150 have bijective T_y, four preimages of every tail, ambiguity core = all six off-diagonal pairs with path growth 2 (entropy 1), J_1/J_2 growth 2: bound (6) is mu(E) = 1, vacuous. Rule 210: T_y non-injective, three preimages sustainable on eventually-zero outputs (not eventually-one), all-ones row fixed (mu(Q_1) = 0 fails), core of 3 states with growth sqrt 2 (entropy 1/2), J_1/J_2 growth 1.4142 > 7/5, so certificate (10) fails. The mechanism (non-injective inverse pair map) survives on 210 with constant 1/2; only the value g(1,1) = 1 and the certified constants are Rule-30-specific. |
| `r30-entropy-profile-right-threshold` (e_+ <= h_* + (1-h_*)e_-; e_+ = 1 forces fair) | HOLDS-FOR-SOME | ENTROPY-PROFILE.md:207 same pair tables; :216-231 core; :253-260 matrix M; :269-283 lambda^3 - lambda^2 - 2 = 0. The proof uses the core only through its Perron root and the four-preimage bound (:137-143, column-blind). Rule 210: the same proof runs with its own core (3 states, growth sqrt 2), giving e_+ <= 1/2 + e_-/2 and "e_+ = 1 forces fair" for Rule 210, a rule where P2 is false. Rule 90/150: h_* = 1, (3) reads e_+ <= 1 and the P2 conclusion at ENTROPY-PROFILE.md:446-450 fails: entropy-return-gap/RESULTS.md:381 "The Rule 90 mirror law has e_-=0, e_+=1", not fair. | `energy_ambiguity_core.py` as above: core growth 1.6956 (Rule 30, log_2 = 0.7618), 2 (90, 150), 1.4142 (210). |
| `r30-exponential-gibbs-rigidity` | HOLDS-VERBATIM | exponential-gibbs-rigidity/RESULTS.md:18 "Rule 210 has the same real endpoint-width argument and an eventually-zero singleton center, showing this invariant-measure classification alone cannot imply singleton P2." The back-solve at :43-47 uses g(0,0) = 0, g(0,1) = 1 and left permutivity only; the span bound uses radius one; Kari-Taati Corollary 10 needs surjectivity, shared. Only (B) at :59-61 changes: the singleton's image has 2 particles under Rules 90 and 210 (3 under 150), so the constant 1/2 becomes 1. | none needed; constants only. |
| arbitrary-island cutoff theorem (RESULTS-ALL-ITERATE-RETURNS.md:269-329, input to the next two rows) | HOLDS-VERBATIM | The one OR-shaped sentence, :284-288 "The update (Gz)_i=z_i XOR(z_(i+1) OR z_(i+2)) then forces the third bit to be zero", uses only g(0,c) = c; :292-295 "highest occupied bit b+2" uses g(0,1) = 1, g(0,0) = 0; the rest is tree-automorphism group theory. | `energy_return_transitivity.py`: for Rules 90, 150, 210 (w = 1, 11; p = 1, 2; n <= 70) the least periods of 0^n w 0^infinity are unbounded powers of two with infinitely many doublings (at n = 2^k, sparser than Rule 30's), depth-one exchanges recur, and the returns with n >= N generate a transitive group at every depth <= 6 for N = 0, 8, 17, 33: 60/60 checks pass. |
| `r30-continuous-characteristic-invariant-rigidity` | HOLDS-VERBATIM | Sections 2-5 use (4) transitivity, left permutivity, the conditional KL identity with the rule's own gate a_p, continuity and the support hypotheses. RESULTS-CONTINUOUS-INVARIANTS.md:357-359 already names the control: "the zero point mass and the alternating-row orbit measure are stationary and F-invariant, with continuous kernels on their finite relative supports, but their supports contain no nonzero finite row." | Transitivity replay above. Rule 90/210 limit delta_0: fails full support (measure corollary) and the nonzero-island premise (support corollary). Rule 150 limit: has delta_0 in its support, fails spatial stationarity (:353-355 "Only spatial stationarity (q=1) is used ... it supplies every padding n"). |
| `r30-finite-origin-continuous-kernel-rigidity`, main theorem | HOLDS-FOR-SOME | finite-origin-kernel-rigidity/RESULTS.md:111-126 "T_0T_0T_1T_0=[3,3,3,3] ... the spatial output word 0010 fixes the input pair": a synchronizing word for the inverse pair map. None exists for Rules 90/150 (bijective maps), so nonnullness cannot produce inverse resets and (5)-(6) are not derived; :288-293 is the document's own Rule 90 control. Rule 210 has its own reset word (110); the theorem goes through there with 0010 replaced by 110 (each block then has conditional probability at least epsilon^3) and is otherwise unchanged. | `energy_ambiguity_core.py`: shortest synchronizing word 0100 (Rule 30), 110 (Rule 210), none (90, 150). |
| same record, stationary corollary (RESULTS.md:213-241) | HOLDS-VERBATIM | Transport (6) from stationarity + invariance + left permutivity; continuity at 0^infinity and the finite-origin tails. No reset word. | For the controls the corollary is vacuous: their limits lack full support. |
| `r30-invariant-sft-finite-seed-rigidity` | USES-OR (removable) | invariant-sft-zero-rigidity/RESULTS.md:152-153 "the first two bits at that edge are both one after every positive step": the second edge bit is 0 XOR g(1, x_(e+1)), which is 1 only for Rule 30 (x_(e+1) for 90, 1 XOR x_(e+1) for 150, always 0 for 210). It is used only for odd n in the first-arrival lemma; even n use the first edge bit (g(0,1) = 1), and (6) at :170-176 gives Q_n >= Q_(n-1), so unbounded periods and infinitely many doublings hold for every control. Sections 5-7 (Parry measure, kernel identity, doubling at the zero tail, 1/lambda = 1/2) are column-blind. | `energy_return_transitivity.py`: doublings for all rules. `energy_sft_census_control.py` (b): for every rule, m <= 6, p <= 2, no proper irreducible branching F^p-invariant word set contains 0^(m+1); the dichotomy {0^Z} or full holds on the controls in that range (complete except Rule 210 at (m,p) = (5,2), (6,2), where the enumeration stopped at the 120 s limit after 88017 and 89058 models, none containing 0^(m+1)). The controls' limit delta_(0^Z) is the first alternative of the Markov corollary (:380-385). |
| `r30-bounded-run-sft-essential-reduction` | HOLDS-VERBATIM | Uses essential-word sets, surjectivity and finite-to-one images only (bounded-run-invariant-sft/RESULTS.md:32-66). | The same clauses solve for every rule in the replay. |
| `r30-bounded-run-irreducible-invariant-sft-census` | FINITE-ONLY | Finite SAT census on Rule 30's table. | `energy_sft_census_control.py` (a): Rules 90, 150: none for m <= 6, p <= 2 (like Rule 30). Rule 210: proper irreducible positive-entropy invariant SFTs exist: (m,p) = (3,1) one, entropy 1/3, forbidden words 0000, 0001, 0101, 0111, 1000, 1100, 1110, 1111; (2,2) two, entropy 0.2878; (4,1) five; (5,1) 34; (6,1) 3928; (4,2) 598; (5,2) and (6,2) > 88000 before the 120 s limit. Qualitatively different answer on 210. |
| `r30-bounded-run-reducible-zero-entropy-census` | FINITE-ONLY | Finite enumeration. | Rule 210 fails it a fortiori (the irreducible witnesses above are constant-free invariant sets with positive entropy). |
| `r30-invariant-sft-zero-entropy-conjecture` | UNCLEAR (conjecture) | Unproved. False for Rule 210 (witness above), true so far for 90 and 150 in the searched range. A proof for Rule 30 would have to use the OR, since Rule 210 shares left permutivity, quiescence, the speed-one edge, nonlinearity and a non-injective inverse pair map. | as above |

Counts: HOLDS-VERBATIM 11 (six nodes/bridge rows, Gibbs, cutoff theorem, continuous
invariants, stationary corollary, essential reduction); HOLDS-FOR-SOME 2 (entropy profile,
finite-origin main theorem: hold on 210, fail on 90/150); USES-OR 2 (entropy gradient;
finite-seed rigidity, removable); FINITE-ONLY 2; UNCLEAR 1.

## 3. Which hypothesis the singleton premise must supply

For each theorem the route lists as a sufficient P2 alternative, the hypothesis that fails on
every control's actual limit, and hence the one the singleton premise has to establish:

| theorem | hypotheses satisfied by delta_(0^Z) (Rules 90, 210) | failing hypothesis | Rule 150 limit |
|---|---|---|---|
| finite-origin main theorem | finite origin, F-invariance, continuous kernel versions (g = 0), common zero-tail modulus (omega_M = 0) | uniform nonnullness epsilon <= g_i <= 1 - epsilon (equivalently full support plus resets) | same failure (g_0 = 1) |
| finite-origin stationary corollary | stationarity, invariance, continuous kernel | full support | not stationary, not full support |
| continuous-characteristic measure corollary | F^p- and shift-invariance, continuous kernels at all phases | full support | not shift-invariant |
| finite-island support corollary | stationarity, invariance, relative continuity | a nonzero finite-support row in the support ("Zero alone is insufficient") | has delta_0 in its support; fails spatial stationarity |
| entropy-profile P2 criterion | invariance | e_+ = 1 for every accumulation law (delta_0 has e_+ = 0) | e_+ < 1 |
| exponential Gibbs rigidity | invariance | being Gibbs for a summable-variation potential (Gibbs laws have full support) | same |
| invariant-Markov corollary of finite-seed rigidity | irreducible finite-order Markov, stationary, invariant, 0^Z in support | nontriviality: delta_(0^Z) is the theorem's first alternative | not Markov/stationary |

Every failing hypothesis is a positivity statement about nonzero configurations at the zero
tail of the limit law. Continuity, invariance, a finite origin, a modulus at the zero tail and
(for Rule 90/210) spatial stationarity all hold for the controls' limits, so no theorem in the
route can be closed by proving regularity of the actual limits alone; the premise must charge
nonzero rows near 0^infinity, which is the content of P2 itself restated on the limit law.

## 4. OR entry point

The route's intended chains are (1) energy/shell/matching reformulations, then an all-scale
cancellation estimate; (2) an actual-limit regularity premise, then a classification theorem.
In chain (1) every proved step is a sequence identity checked in Lean for all Boolean sequences;
nothing uses the rule. In chain (2) every classification theorem is column-blind, with two
exceptions that use the OR: `r30-short-return-entropy-gradient` at entropy-return-gap/
RESULTS.md:81 and :117-122 (the pair-map collapse and mu(Q_1) = 0) and `r30-invariant-sft-
finite-seed-rigidity` at invariant-sft-zero-rigidity/RESULTS.md:152-153 (removable). Neither
is separating: Rule 210 admits the entropy-profile theorem with h_* = 1/2 and the same
"e_+ = 1 forces fair" consequence, and the finite-seed dichotomy holds on all three controls
in the census range. The first step at which every control fails is the unproved singleton
premise itself (Section 3), which is not a step of the route but its `missing` field.

## 5. Verdict

OR ENTERS ONLY IN CENSUSES. Every all-n statement attached to `p2-energy` is column-blind or
uses the OR only in constants and inessential sub-lemmas that have Rule 210 analogues; the OR
appears decisively only in finite Rule 30 computations (the lag-1/lag-2 certificate 5A_m v_m
< 7v_m, which Rule 210 violates at growth sqrt 2, and the bounded-run census, which Rule 210
answers positively with an entropy-1/3 invariant SFT at memory 3). The route has no candidate
all-n mechanism: its target reduces, through checked equivalences, to a positivity property of
the actual limit laws that the controls fail and that no retained theorem addresses. The Lean
P2 bridge is confirmed rule-independent: the same file compiles with `center90`, `center150`
and `center210` substituted for `center`.
