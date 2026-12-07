# P2 and P3 reduced to fundamentals: what a proof would have to contain

Dated 2026-10-13. Scope: Wolfram's Problem 2 (the singleton centre column c_t has density 1/2) and Problem 3 (computing c_n needs work linear in n; the repository's operational target `r30-p3-scope-operational-target` is to exclude every uniform exact o(n)-work query from binary n, construction charged). This document maps the two problems; it proves no prize statement. Each claim is labelled proved (with the proof given here or a cited record), computed (with its range), or conjectured. The one new computation is `rightframe.py` (log `rightframe.log`).

## 1. The atoms

**Local rule.** x'(i) = x(i-1) XOR (x(i) OR x(i+1)) = L + C + R + C*R over GF(2). Rule 30 is Rule 150 plus the source term C*R. It is permutive in L only. Among the sixteen rules x' = L XOR g(C,R) that keep the zero background and move the left edge at speed one, the other three are Rules 90, 150 and 210; their singleton centres are 1 0 0 0 ..., 1 1 1 ... and 1 0 0 0 ..., so P1, P2 and P3 are all false for them (`r30-control-rule-family`). Any step that also holds for those three cannot be the step that proves a prize statement.

**Right-edge frame (exact, every finite row).** With right endpoint B at time 0 and D_k[t] = s(t, B+t-k), the rule becomes D_k[t] = D_k[t-1] XOR (D_(k-1)[t-1] OR D_(k-2)[t-1]), with D_(-1) = 0 and D_0 = 1 (`r30-pss-depth4-diagonal-pinning`). Two consequences:

- *Pure power-of-two periods (re-derived here; this is Theorem 8 of Nersissian 2026, `r30-ext-nersissian-2026-diagonal-periods`, confirmed against simulation in `r30-xl-nersissian-diagonal-laws-confirmed`, which also gives the exact least period 2^ceil(log2(max S + 1)) from the diagonal's Newton support S, a least period of at least floor(k/2) + 1, and max S <= F - 1 with F a Fibonacci number).* Let g = D_(k-1) OR D_(k-2). D_k is the delayed running XOR of g, starting from D_k[0] = 0 for k >= 1. If g is purely periodic with period M, then D_k[t+M] = D_k[t] XOR (parity of g over one period). So D_k is purely periodic with period M when that parity is 0, and with period 2M when it is 1. In the second case D_k[t+M] = NOT D_k[t], so D_k has density exactly 1/2 (this is the odd-gate mechanism of the same record). By induction from D_0 and D_(-1), every column has period P_k = 2^(e_k) dividing 2M, where M = max(P_(k-1), P_(k-2)).
- *Singleton values (computed, k <= 55, minimal periods, cross-checked against direct simulation for t < 600 and k <= 40 with zero mismatches).*
  - The minimal period exceeds max(P_(k-1), P_(k-2)) at 23 of the 55 steps, and e_55 = 23, about 0.42k. That lies between the theorem's bounds, about log2(k/2) below and about 0.69k above.
  - P_k > 2k for every 6 <= k <= 55.
  - Column densities d_k over a full period are 3/8 at k = 5 and lie within 0.047 of 1/2 throughout. They equal 1/2 exactly at every doubling step and at the non-doubling steps 2, 8, 10, 17 and 18.

**Where the centre sits in this frame.** For the singleton (B = 0), c_t = D_t[t], and D_k[t] = 0 for t < k/2, outside the light cone. So c_t reads column D_t at its t-th entry, t/2 steps after the column can first be nonzero. The column's period exceeds 2t (computed for 6 <= t <= 55). The centre therefore never sees a column's periodic statistics. Even exact column equidistribution (d_k -> 1/2) would not imply P2. A proof in this frame has to control initial segments of length about k/2 of columns whose period grows exponentially in k.

**Left-edge frame.** E_k(t) = x_(k-t)(t) satisfies E_k(t+1) = E_(k-2) XOR (E_(k-1) OR E_k). Fixed diagonals are eventually periodic under any drive. For the singleton, the eventual periods are powers of two and double only at k = 3, 8, 29 and 400, so the period is 16 from k = 400 through k = 4000. The source measures the periodicity front moving left at speed 0.245 (`r30-ldf-left-diagonal-reset-law`). How that front is defined has not been re-derived here. The singleton's spacetime thus has a regular left wedge with small periods. Its diagonal densities need not be 1/2.

**Source form.** The corrected Duhamel identity writes the centre as the Rule 150 propagation of the seed plus a GF(2) sum of source terms C*R. The sum runs over earlier times s and over offsets in the support of the Rule 150 kernel K150_(t-1-s) (`497877870cf1b045`; the literal form `5b2e2dd0cf18f00a` is refuted). For the singleton the Rule 150 term is constant 1. So P2 says exactly that the parity of the source field, summed over the trinomial fractal behind (t,0), takes the value 1 half the time. The source density in the cone is 0.25 on shell 22 (p2-or-current).

**Saturation.** Fix the right half of a row. The initial cell at -k is then the only free input that reaches the centre at time k, so any prescribed centre prefix of length T is realised by a finite row of width about T (`4df598efc9aa5d84`). A statistic of the centre over a finite window, or over the cells within a finite distance, can take any value on some finite row.

## 2. How P1, P2 and P3 relate

- **P3 implies P1 (proved here).** If c is eventually periodic with preperiod tau and period p, a fixed machine with tau and p hard-wired computes c_n in O(log n) steps: it compares n with tau, reduces n mod p, and looks the bit up in a table. That contradicts the P3 target. The same argument shows that `p3_polylog` and `p3_power` each imply P1. `p3_fsm` (c is not 2-automatic) implies P1 because eventually periodic sequences are automatic. Consequence: any unrestricted proof of P3 contains a proof of P1. Without P1, P3 progress can only be restricted-model.
- **P1 and P2 are independent as statements about sequences.** (01)^omega has density 1/2 and is periodic. The indicator of the powers of two is aperiodic with density 0.
- **Joint sufficient conditions.**
  - Subquadratic dyadic translate energy implies both P1 and P2 (`r30-sdc-subquadratic-translate-energy`).
  - Every fixed-lag correlation being o(N) implies P2, by van der Corput (`024b1c16efc5ba22`).
  - The shell maximum, ordered energy and flexible energy forms are each equivalent to P2. The equivalences are Lean-checked and hold for every Boolean sequence (`r30-lean-p2-bridge-equivalences`).

## 3. Which hypotheses a proof may use

The open cell is a statement that is asymptotic, uses the AND/OR, and uses left-finiteness or the singleton itself. The table records what forces each requirement.

| Requirement | Witness that a proof without it fails |
|---|---|
| Uses the nonlinearity, beyond the latch Rule 30 shares with Rule 210 | Rules 90, 150 and 210 share left permutivity, finite support and the speed-one edge, and P2 fails for all three (`r30-control-rule-family`) |
| Uses left-finiteness | Every centre trace, the all-one trace included, has a left completion of any fixed right half (`4df598efc9aa5d84`). For the all-one trace that completion is the infinite checkerboard (`fd1afc7c97082d28`, `19766d9ca09f1f2d`), so a row with a finite right half and an infinite left half has centre density 1 |
| Asymptotic, not a finite-window statistic | Any centre prefix is realised by a finite row (`4df598efc9aa5d84`). A finite row agreeing with the singleton on cells from -(2^K - 1) rightward realises any word on shell K (p2-shell-cross-term), so the bound must read the seed's zeros at distances [2^K, 2^(K+1)) |
| Not periodic column statistics | Section 1: the centre reads only initial segments of right-frame columns |
| Not one-sided density bounds | Each one-sided bound holds on at least one of Rules 90, 150 and 210. Only the two-sided form fails on all three (p2-or-current) |

**Seed-uniform or singleton-specific.** "Every nonzero finite row has centre density 1/2" is not known to be true. A single finite row with an eventually periodic centre of density other than 1/2 would falsify it. The P1 sieve excludes many eventual periods for every finite row: periods up to 100,000 with preperiod below about 10^6 for the singleton (`r30-a18-autocorrelation-excludes-period-band`), and cone-certified necklaces for all finite rows (`r30-dhs-01111111-excluded-cone-certificate`, `r30-tps-five-necklaces-cone-closed`, `r30-tcf-one-run-tail-families-378`). It does not exclude every period.

A seed-uniform statement has one forced feature (proved here from `4df598efc9aa5d84`): if |A_y(T) - T/2| <= eps T holds for all T >= T_0(w) on every row y of width w, then T_0(w) >= (1 - 2 eps) w - O(1). The reason is that a row of width about w realises an all-zero centre prefix of length about w. So any seed-uniform form must carry an onset at least linear in the width. The singleton itself has width 1, and the origin-deficit invariant is zero exactly on its orbit (`1ab45b018dfc0b22`).

## 4. Routes to P2, each with the one missing lemma

| Route | Exact reduction (proved) | Missing lemma | Why the known tools stop |
|---|---|---|---|
| Invariant measures | P2 holds iff every weak-* limit point of the time averages of F^t(singleton) gives the origin cell probability 1/2 | The limit points have full-support left accumulation measures and reverse-kernel variation v_M <= C rho^M with rho < 1/sqrt(5). This would give fairness by `r30-nonstationary-reverse-kernel-rigidity` | The rigidity theorems are about measures. Nothing is known about the limit points of this one orbit. The route would prove full Bernoulli behaviour, far more than P2 |
| Correlations (van der Corput) | C_N(h) = o(N) for every h >= 1 implies P2 | A lag-h correlation bound | Each lag is a density statement of the same kind for c_t XOR c_(t+h). The rule turns it into frequencies of multi-column spacetime patterns, and additive closures grow in width (`r30-additive-interaction-width-all-lengths`) |
| Shell energy | P2 iff M_k = o(N) iff F_k -> 0 (Lean) | Cross term o(N^3) at every fixed depth | At every depth this is P2 itself at block level, and it must read the left zeros at distances [2^K, 2^(K+1)) (p2-shell-cross-term) |
| Spatial current | A(T) - T/2 = P_T + sum_(t<T)(K_t - 1/2), with the potential bound free (`0e974aca4fb8f4f5`) | Current sum o(T) | A current bound below (1/4 - eps)T gives only the two-sided bound. Memoryless corrections are refuted (p2-or-current, `r30-filter-p2-spatial-current-only`) |
| Source / Duhamel | P2 holds iff the source parity summed over the trinomial fractal behind (t,0) is balanced on average | Decorrelation of the deterministic source field from the fixed 2-automatic kernel support | The kernel support is explicit. The source field is the unknown, and it is generated by the same dynamics |
| Right-edge frame | c_t = D_t[t]; columns are purely periodic with power-of-two periods | Equidistribution of the diagonal entries of the triangular array (D_k), using only initial segments | Column densities are exactly computable but irrelevant (Section 1) |
| Runs (weak P2) | A run of length L forces an explicit alternating or checkerboard block of length L just left of centre in row T (p2-or-current R0/R1) | No such block of length eps T in singleton row T | The proved singleton bounds are logarithmic: 1-runs have L <= (3T+14)/5, and the 0-run bound is conditional (p2-polynomial-ones) |

**What every route needs.** Each route ends at the same irreducible statement: a property of the interior of the singleton's spacetime, at a scale growing with T, that uses the AND/OR and is inherited from the zero half-line on the left. The tools in the catalogue each supply only part of that, as the table shows.

| Tool | Asymptotic | Rule-30-specific | Uses left-finiteness | What it lacks |
|---|---|---|---|---|
| Lean bridge | yes | no | no | A bound on the centre column |
| Measure rigidity | yes | yes | no; it is about measures, not one orbit | Information about the singleton's limit points |
| Finite cones and SAT | no | yes | yes | Uniformity in T |
| Fiber and run lemmas | yes | yes | yes | Strength: logarithmic only |
| Statistical batteries | no | yes | yes | They are data, not proofs |

The fiber and run lemmas are the only tools with all three properties. They supply rates that are logarithmic where linear is needed.

**The shape a P2 proof would have to take (conjectured template).** Three steps:

1. A functional Phi_t of row t, controlled at the left wedge. This is possible because the fixed left diagonals there are eventually periodic with small power-of-two periods (`r30-ldf-left-diagonal-reset-law`).
2. A transfer inequality that carries the control rightward across the chaotic wedge. It must use the AND term, and it must fail for Rule 90, where linear transport preserves structure and the centre stays 0.
3. A step showing that a small Phi at the centre gives a small density deviation.

This is the "constraint that composes in time while retaining the singleton ancestry" named in `experiments/rule30/joint-history/RESULTS.md`, now pinned to its input (the left wedge) and to its output (the centre). None of the external theorems registered in `docs/rule30/REFERENCE/EXTERNAL-THEOREMS.md` proves an individual-orbit density from a finite seed for a nonlinear cellular automaton. The nearest precedent there is Sabrie and Torma 2026 on Rule 18, which proves a finite-configuration statement and leaves the density law open.

## 5. P3 reduced to fundamentals

- **Unrestricted P3 contains P1** (Section 2).
- **It also meets complexity barriers.**
  - The non-uniform version would make E require exponential-size circuits (p3-power-node, via Impagliazzo-Wigderson; not re-verified there).
  - A uniform proof cannot relativise: relative to the language of c, the query costs O(log n).
  - The time hierarchy gives Omega(n) only for diagonal sequences. Placing a hierarchy-hard problem's answers into the singleton's column would need a reduction that no known mechanism supplies.
- **Every feasible P3 theorem is therefore restricted-model.** The meaningful models are the ones that do not win merely by forbidding the controls' shortcuts. Requirements for such a model:
  1. It contains the O(log n) evaluators of Rules 90 and 150, and the trivial evaluator of Rule 210, which shares Rule 30's source term: Lucas digit products for the trinomial kernel (`df16f1a5ae73a8a4`), and the 3-bit Rule 150 extension machine (p3-newton-summary).
  2. It allows arithmetic on n.
  3. It excludes o(n) for Rule 30 through a property that uses the AND term.
- **The existing lower bounds all fail requirement 1.**
  - Local lazy derivation, (k+1)(k+2)/2 nodes (`r30-p3-local-evaluation-barrier-quadratic`).
  - Macroblock tiling, Omega(n^2 / log^2 n) (`r30-p3-macroblocks-barrier`).
  - Finite-window autonomous coordinates are constant (Lean, `r30-finite-window-autonomous-factor-no-go`).
  - Each also holds for Rule 90 (p3-power-node).
- **The linear-channel Newton summaries (p3-newton-summary) separate Rule 30 from Rules 90 and 150 at levels L <= 3.** Rule 210 was not tested. At L = 1 and 2 the result holds for Rule 30 on every input, and Rule 210 is equally nonlinear on general inputs. So the result may share the artifact that the Duhamel evaluator shows (below) until it is replayed with Rule 210's local map.

**The shape a P3 restricted theorem would have to take (conjectured template).** A linear-shortcut model:

- The algorithm may evaluate any trinomial kernel coefficient and any GF(2)-linear propagation of known data at polylogarithmic cost.
- It pays unit cost for each evaluation of a source term C*R.
- The target is a lower bound on the number of source evaluations needed to determine c_n, proved by an adversary that uses the AND.

Rule 90 and Rule 150 need no source evaluations, so they pass. Rule 210 does not. Rule 210 is Rule 90 plus the same source term C*R, and its singleton centre is 0 for every n > 0. In p3-duhamel-closure, the lazy Duhamel evaluator touches Theta(n^2) cells on Rule 30 and is equally quadratic on Rule 210. For fixed factor orders and every restart policy it touches at least n^2/6 cells when the left factor is evaluated first and n^2/20 when the right factor is first. That bound is proved there from four kernel taps and uses no cell values; it was read here, not re-derived. A replay at n = 1024 touches 523,538 of the 524,288 cone cells on Rule 30 and 523,266 on Rule 210, and touches 1 cell with the source switched off. So a bare count of source evaluations is a model artifact, not a P3 bound. A sound source-count lower bound must also fail on Rule 210. The adversary therefore has to use the interaction between the Rule 150 linear part and the source, since that is the only point where Rule 30 differs from Rule 210 (Rule 150 + CR against Rule 90 + CR). Still open: aggregate evaluation of a whole source sum without computing each term. It lies outside both the evaluator's premise and `r30-p3-local-evaluation-barrier-aggregate`.

**Positive side.** The right-frame recursion gives c_n in Theta(n^2) work: n columns, each through its first n entries. The pure periodicity does not shorten this, because P_t > 2t for 6 <= t <= 55. The best exact algorithm remains O(n^2 / log^2 n) (`r30-p3-macroblocks-upper`).

## 6. Next steps, ranked by how much each would change this map

1. **P2, right frame.** State and test an initial-segment lemma for the triangular array (D_k): a bound on the deviation of the diagonal D_t[t] summed over t, in terms of a quantity defined column by column. It should hold on the singleton and fail on Rule 90's frame. Its failure would close the frame route.
2. **P2, left-wedge transfer.** Pick the functional Phi_t at the front of the regular wedge (speed 0.245) and measure whether any monotone quantity crosses the chaotic wedge. Rule 90 is the control.
3. **P3, linear-shortcut model.** Fix the model precisely, and prove that it contains the Rule 90 and Rule 150 evaluators and Rule 210's trivial evaluator. Then attempt a lower bound that fails on Rule 210. First sub-question, a yes/no test with Rule 210 as the control: can an aggregate source sum sum_j K(j) q_s(i+j) be evaluated in time sublinear in its width?
4. **Weak P2.** No alternating or checkerboard block of length eps T just left of centre in singleton row T. This gives runs o(T), the first linear-scale improvement.
