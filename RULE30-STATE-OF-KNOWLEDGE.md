# Rule 30: the state of knowledge across the whole catalog

Dated 2026-10-02; catalog counts, manuscript status and OEIS audits updated 2026-10-18; the all-words sustain measurement and the constant-trace publication status added 2026-10-21. Built from the research catalog (`data/research-metadata/rule30_research_db.jsonl`, 2,734 records from 737 claim-source files) and the proof atlas (71 ladder nodes). "Proved" includes exact finite censuses; each scope distinguishes those from uniform theorems. The tables use stored problem tags, which overlap. The atlas separately applies its documented tag corrections. The October 17 review incorporated thirteen records and 33 newly scoped entries; the October 18 OEIS audits add seven precisely scoped records, including the all-width finite-preimage count, A327972's closed-cycle leading-bit proof, and three transfer obstructions. Counts measure archive composition, not independent theorems. Literature verification dates retain their original scope.

| Problem | Records | Proved | Conditional | Conjectured | Refuted or retracted |
|---|---:|---:|---:|---:|---:|
| P1: the lone-seed centre column is never eventually periodic | 2,036 | 1,314 | 351 | 86 | 285 |
| P2: its density of ones tends to one half | 516 | 460 | 13 | 15 | 28 |
| P3: exclude uniform exact o(n)-work singleton queries for its nth cell in the stated model | 338 | 266 | 3 | 7 | 62 |

None of the three problems is solved. What exists is a large body of exact reductions, partial exclusions, kernel-checked implications, finite censuses, and a long list of approaches shown to fail.

## Manuscripts, 2026-10-18

The [manuscript guide](docs/papers/README.md) identifies one planned follow-up, *Excluded Eventual Periods for the Center Column of Rule 30*. Its deduplicated ancillary census contains 651 explicit primitive necklaces; the original 160-case single-run domain has 83 cases still open. The census checks retained receipts and hashes, without claiming a new replay of every solver proof. Period-two, density and structure manuscripts remain supporting drafts. The constant-trace manuscript, *Finite Configurations Cannot Generate a Constant Trace in Rule 30* ([arXiv:2609.09431](https://arxiv.org/abs/2609.09431)), was received by the *Journal of Cellular Automata* on September 10, 2026 and accepted on October 10, 2026. The publisher's typeset version carries no volume, issue or page assignment yet, so no journal citation is given here; the accepted source stays in the repository while the paper is in production.

## P1 in one page

**Proved outright.**
- Period one is excluded for every nonzero finite row: no column is ever eventually constant (`72eeb498d347f11a`).
- Two adjacent columns of a nonzero (left-)finite diagram cannot both be eventually periodic (Jen 1990, Kopra 2023), extended to adjacent observers at every rational speed strictly between -1 and 1.
- Column -1 of the driven left half-plane is never eventually periodic, with a tight rate; kernel-checked in Lean, as are the shift lemma, the pin identity, and the Rule 90 barrier facts.
- Infinite families of centre words are excluded at every onset: every word whose one-runs are all at least 9 (and related families), every nonconstant word whose cyclic zero runs are all at least 21, and the infinite language (Q v^k)^infinity.
- Residual words 1^a 0^b, 1<=a<=8 and 1<=b<=21: the historical 81-of-168 total is now at least 85 covered cases. The later five-necklace result closes `00000011 = 1^2 0^6`, and the retained period-14,15,16 receipts add (a,b)=(5,9),(5,10),(5,11). The other 83 are not covered by these lists. Verification levels remain distinct: 30 cases of the earlier 58-word sweep and the deep `00000011` cone were solver-confirmed in their original reports; this refresh does not upgrade them to independently replayed proofs.
- Capacity-17 mortality of auxiliary Z-frontiers, uniformly, with sharp bounds; three capacity-18 seams closed.
- The lone-seed column has no period with r+q <= 999,999,942 (10^9 bits) and no autocorrelation distinguisher at any lag to 5x10^8.

**Proved reductions (each turns P1, or one period, into an open statement).**
- Period two reduces three ways: to rank-zero hard-core endpoints with eventually constant cut; to infinite support of one reconstructed left row xhat(y) for every finite right seed; to a bounded deepest constant-cut run. Kernel-checked chain: BWH+ & SmallRW => RW => SEP => period-two exclusion, and mortality => period-two exclusion.
- Any single word is excluded if every finite right seed settles on the drive's zero set (per-word exclusion, phase lemma, shift lemma).
- R1 is equivalent to P1; S1 is equivalent to P1 (via Kopra).
- Unbounded GF(2) Hankel rank of the centre column is equivalent to P1; the leading N x N Hankel determinant is the parity of vertex-disjoint path systems in the Koopman monomial graph (`r30-hl-lgv-hankel-minor`). Marking multi-cell excursions by u gives D_N(u) = u^(N-1) H_(N-1)(R(u^2, z)) and rank H_N >= N - ord_(u+1) D_N / 2; through order 65 the marked determinant never vanishes identically, ord_(u+1) reaches 22 and the rank stays within 4 of N (`r30-hl-divisor-profile-order-65`); the statement that would prove P1 is that N - ord_(u+1) D_N / 2 is unbounded. The excess over 2 x nullity sits on one invariant factor at one order (N = 12, 58), decided by a determinant-sized cancellation across all Hasse coefficients rather than any single one (`r30-hl-deep-factor-schur-cancellation`); exponent against kernel-direction age is bounded in Rule 30 and Rule 190 alike, so persistence is not a separator (`r30-hl-kernel-persistence-age-bounded`). H_(N+1)(c) is congruent to diag(1, S_N) with S_N built from explicit sums over the adjacent-11 field, rank-exact and marker-free, lifting to GF(2)[v] with a diagram-free Hasse series for the moments; neither gives a lower bound on rank S_N (`r30-hl-source-basis-congruence`, `r30-hl-marked-source-basis`). Two closing steps on this route are refuted: a centre recurrence does not propagate through the adjacent-11 source (a period-7 Rule 30 cycle has (1 + E^2) c = 0 and (1 + E^2)(cr) != 0; at a fixed period the law is the masked-defect identity Delta_(-1) = (1 + c_t) Delta_1, `r30-hl-recurrence-closure-obstruction`), and the valid bound rank H_N(1) >= N - (deg_u D_N - ord_u D_N)/2 is vacuous at order 10 and at every order 12 to 33 (`r30-hl-extreme-degree-bound-vacuous`). Rule 190, with the same one-cell terms, has infinite marked rank but ord growing at least 2(N - 4): the control every mechanism must fail on (`r30-hl-source-formula-rule190-control`).
- Period three at 001 (2026-10-07): under the right drive 001 every right row, finite or infinite, has x_1(3k) = 0 for k >= 8 (all 2^25 cones; `r30-w3-001-phase-zero-forcing`), so a centre eventually (001)^infinity pins the left neighbour to 0 at phase 0 and 1 at phase 2: the TP3-001 schedule strengthens from (*, *, 1) to (0, *, 1), its dual keeps two of four branches, and one starting phase suffices (`r30-tp3-001-forced-schedule`, `r30-tp3-001-one-start-phase`). The remaining lemma (M_F) is mortality of the wall map under (0, *, 1) from position 0; measured lifetimes drop from 86 to 32 at n = 24 and match TP3-011, and no cascade, lexicographic closure or trigram rank closes it (`r30-tp3-001-forced-census-no-closure`). The same right-cone route proves period-three exclusion for Rule 210 (`r30-tp3-rule210-period3-exclusion-right-cone`), so a Rule 30 proof is support, not a closing step.
- Necklace sieve (2026-10-07): over all 745 primitive necklaces of period 2 to 12, right cones force 789 of 1,983 zero residues; five more necklaces close (`r30-tps-five-necklaces-cone-closed`), and partial forcing fed into the exact left cascade closes nothing (`r30-tps-partial-forcing-cascade-never-closes`). Below the capture threshold, 378 further necklaces 1^L v (periods 8 to 32, 26 tails of length up to 6, every L >= L0(v)) close by right cones (`r30-tcf-one-run-tail-families-378`); full capture is exactly 2 floor(L/9) cells (`r30-tcf-capture-rate-exact`). Every period from 2 to 12 keeps open necklaces. Automaton-computed ranks for the period-three duals: none found (`r30-tmr-rule30-dual-ranks-not-found`).
- Periods three and four reduce to one undetermined bit per block at 001, 011, 0011 and 0001 (`r30-w4-0011-0001-one-bit-reductions`); the census removal of 001 rested on its horizon (`r30-w3-001-census-removal-rests-on-horizon`).
- At the 0111 wall, settling of a finite seed is equivalent to finitely many bad samples during its single stay in one 14,179-state component A of the window-20 graph, with at most 19 bad samples outside it (`r30-bw-component-reduction`); the open A-stay lemma is the remaining statement for period four, and fifteen candidate ranks on the first-return relation are refuted. Its all-row form holds iff the strip widths M_n (2, 9, 22, 9, 8, 22, 8, 11, 22, 22, 27, 31, 29, 26, 30, 26, 25, 56, 32 for n = 1..16, 18, 20, 24) are bounded; no row periodic in time with n <= 9 visits H; producer reach and frontier slack are refuted ranks; an exact 34-rule relative-termination encoding defeats the 2026 competition provers (`r30-w0111-strip-width-window-cycle-sandwich`, `r30-w0111-time-periodic-rows-no-visit`, `r30-srs-0111-provers-no-verdict`).
- Period two, both sides (2026-10-07): at the right drive 01 eventual zero response is impossible, response periodicity reduces to the closed 5,221-window component A20 with a {3, 5} gap law, and 96.4 percent of seeds of width <= 22 show no period through 16,384 steps, so the right-response route is unsupported at period two (`r30-w01-a20-closed-component-reduction`, `r30-w01-response-periodicity-unsupported`). On the left, S3 holds to width 70 and for every finite checkerboard row and every row whose core has at most 12 cells (61 cores keep finitely many residue classes) by a junction-periodicity lemma (`r30-p2l-checkerboard-families`); fourteen ranks and the additive class fail, and the extremal free phases are coin-like runs (`r30-p2l-ranks-and-coin-supply`).
- Period two, right environment eliminated (2026-10-12): a finite left row admits an arbitrary right environment with an alternating centre iff its autonomous driven evolution keeps the odd-time pin and its even-time column -1 is accepted by every strip automaton A_d (`r30-rr-left-only-intersection-theorem`). The open condition (C+) has left width N >= 114 and a second pin, x^{2k}(-4) = 0 (`r30-rr-remaining-condition-c-plus`). The weaker fixed-depth target (FS_4) keeps only avoidance of 00 and 11111 and is excluded exhaustively through width 24; the 114 bound does not transfer to it (`r30-fs-exclusion-to-width-24`).
- Period four, complete singleton origin (2026-10-09 to 12): exact-origin SAT with independently replayed RUP refutations excludes all three primitive classes at all phases for onsets 0..64 (`r30-period4-actual-origin-onsets64`). At 0011 every infinitely compatible hypothetical onset must enter A0 and return infinitely often to the birth-reset set within origin-dependent deadlines (`r30-period4-0011-all-onset-birth-return-reduction`). This is a necessary reduction; the all-onset contradiction remains open (`r30-period4-0011-origin-coverage-obligation`).

**Open at the frontier.**
- Period two: SEP, RW/DLP, BWH+ beyond n = 30, capacity mortality at every capacity, the repeat budget (C).
- Periods three, four and eight: not excluded. Period four is supported by exhaustive settling to width 27 (0111) and 24 (0011, 0001); at 0111 settling is proved seed by seed for every right seed of width at most 28, by entry into the 92,271-state safe set S20 or the pumped family C_m (2026-10-02, experiments/rule30/safe-invariant/), and the open statement is that every finite seed enters one of them; at 0011 and 0001 settling is proved seed by seed to width 26 by three cap families extended one stackable block at a time; the two-sided sustain overhang stays at most 22 to half-width 130; seven residual words admit no cone certificate at any depth.
- Conditional routes: frequency lines (a nonzero scaled limit at 1/3 or an irrational coherent line would prove P1), entropy profile (needs an unproved singleton entropy bound), filtered correlation.

**Shown not to work.**
- Bounded-state or window summaries: no finite lossless summary; DFA lower bound 2^18; wall trace not finite-state.
- Additive energies and ranks; first-moment and spectral counting.
- Bounded-degree proof certificates on the measured range.
- Uniform cone certificates for multi-attractor words; the pin alone; a finite late-trace set.
- Periodic infinite rows of temporal period at most 28 at 0111 (no witness in that class explains the late disagreements).
- Growing poles; relaxed sources.
- External claims: Topal, a Collatz conditional, a proposed conservation law.
- Per-phase-constant one-time targets on column -1 of the driven left half-plane: none survives width 14 under Rule 30, while Rule 210 keeps its checkerboard rows forever.
- Recovering a left row from its one-time trace: 88 to 98 percent of width-14 rows sit in trace clusters.
- The left-edge diagonal family (Jen 1986: eventually periodic under any drive, constrains nothing).
- The Z3-fitted active-core potential (it is minus the word length).
- The skein involution on Hankel path systems (vacuous at every enumerable order); the fixed-slice involution (pairs most systems but is generic and leaves Rule 190 untouched in kind); kernel-direction persistence as a Rule 30/190 separator.
- Nonperiodicity of every finite Rule-30-then-150 shutdown (Rule 158 has the same property with a periodic centre); a centre recurrence as a sitewise identity (the source term escapes it); the extreme-degree bound on the marked determinant (vacuous from order 12); one-time left-edge observation as a proxy for persistent observation (certificates pull back in onset, never forward, and the finite-dimensional stabilisation of the tail observation spaces holds for Rule 90 too, `r30-sso-fixed-origin-persistence-target`).
- Any proof must fail for Rule 90 (and 150, 210), so it must use the OR; no catalogued all-n P1 statement yet uses the OR as its separating step.

## P2 in one paragraph

No record proves P2. Three forms are kernel-checked equivalent to it (energy decay F_k -> 0, shell maximum o(N), ordered energy o(N^2)); all three are open. An exact identity splits the density defect into a spatial potential plus a local current sum, and the difficulty sits in the current sum. Seed matching, the fixed-window recurrence and dyadic-translate cancellation are sufficient but unformalized. Obstructions are proved for several mechanisms (cut data cannot certify the seed; additive closures grow in width).

## P3 in one paragraph

The P3 node is "Exclude uniform exact o(n)-work singleton queries in the stated computational model": canonical binary n, the singleton seed, one fixed uniform finite-alphabet multitape Turing machine, all work charged, no advice growing with n. That is not an Omega(n) lower bound: an eventual Omega(n) bound is stronger than excluding uniform o(n) queries. No lower bound is proved in a general model. The positive side is exact: binary section machines and a shared-expression evaluator for the nth cell, affine scans, rise chains, shortcuts when objects are supplied; paid macroblocks give O(n^2 / log^2 n) word-RAM work (`r30-p3-macroblocks-upper`). That bound does not transfer to the stated Turing-machine model without a separate simulation analysis; no sublinear query is established. Every lower bound holds only inside a restricted model (local lazy derivation, macrotable tiling, finite-window or additive summaries, finite or linear group annotations). The degree-to-memory inference is refuted; automaticity and kernel-count arguments match a Bernoulli null.

The regeneration-transfer checks sharpen that distinction: six labels are necessary and sufficient for the certified phase-only decoder constraints (`r30-p3-phase-decoder-minimum-six-labels`), but allowing scaled-start metadata and the full directory/stack fits all nine certified cases with four labels (`r30-p3-full-input-finite-fit-four-labels`). The implemented exact eager six-state consumer initializes at least n/2 distinct central leaves for every dyadic n >= 4 (`r30-p3-sat-six-state-eager-consumer-linear`). That is a bound on this constructor, not every initializer or a P3 time lower bound.

## Frontier changes through 2026-10-13

- **Right trace versus finite left completion.** Every finite right seed has a unique left completion sustaining the alternating centre; existence is automatic and finiteness is the unresolved condition (`r30-ce-left-completion-unique`). Strip languages strictly refine the depth-4 monitor, and no short suffix window determines the left generator over the checked depth range (`r30-rr-no-suffix-window-localisation`). The recovered September period-7 entries and independent width-32, phase-14 closure certificates prove every rotation of (1000010)^infinity (`r30-kr-period-seven-shields-recovered`, `r30-xl-period-seven-word-is-a-trace`). All edges under both exterior-bit choices, the actual prefixes and the prelude are checked: 541 states each for 76ec/b6ec and 475 for ec41. Trace onset 14/14/2 precedes shield entry 18/18/6. These periodic responses have no finite left partner and do not solve (C+).
- **Period-four capture and origin.** The 209-block 0011 capture theorem covers two specified unbounded relay/cap families (`r30-period4-0011-two-domain-uniform-capture`), without proving singleton coverage. Necessary first and second origin images, absolute clock predicates and a lawful third left macro retain more of the singleton prehistory. The saved nonnegative and signed birth-rank templates fail on exact larger domains; several counterwords are themselves proved unreachable from every free origin. A failed rank on an enlarged domain does not refute the singleton target. The remaining obligation retains the full history, both ordered halves, the clock and all future compatibility equations.
- **Settling samples and shields.** Actual singleton right rows at sampled widths up to 3,072 settle at period four within the recorded horizon, as do random controls; this is sampled evidence, not exhaustive coverage of every row of those widths (`r30-actrow-period-four-universal-settling-to-width-3072`). At periods two and three those actual rows show no settling advantage (`r30-actrow-no-settling-advantage-periods-two-three`). The 856 re-triggers among 7,200 far-one pairs at 0001 all occur with m <= 4 k_entry + L; none of the 1,172 pairs beyond that bound re-triggers (`r30-xl-lemma-e-bounds-far-one-retrigger`). Closed-family entry shields against arbitrary farther tails. Re-triggering before entry does not by itself construct an infinite non-settling tail.
- **Escape audit, now catalogued.** Section 39 of [origin_coverage/RESULTS.md](experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/RESULTS.md) and [ESCAPE-AUDIT.md](experiments/rule30/proof-sprint-20261009/workarounds/origin_coverage/ESCAPE-AUDIT.md) retain an independently checked 105-vertex, 785-edge birth-return certificate: infinitely many births with eventually all gaps <= 8 force eventual head period 7 or 8, for arbitrary right tails. Thus a hypothetical compatible singleton 0011 escape requires infinitely many gaps >= 9 (`r30-kr-period-four-recurrent-long-birth-gaps`). This leaves both larger bounded gaps and unbounded gaps open.
- **Recorded construction failures.** The two counterexample-engineering reports now have scoped entries (`r30-kr-inverse-digit-constructions-forced-forward-collapse`, `r30-kr-gap79-fixed-prefix-zero-extension-collapse`). Stopped inverse digits force the forward evolution of the selected finite prefix. The gap-7/9 zero-extension has b_7 equal to 9 or 14 and first loses the required centre at time 29. These independently replayed failures concern the selected prefixes and cutoffs; later cutoffs remain open.

## Coverage refresh, 2026-10-17

- **The quiet relay branch is now represented.** The finite-seed ledger's (60) is an open quiet-uncaptured first-crossing statement under drive0011. Universal post-extinction consecutive-unit descent (219) would imply it, using J(h)=18279748h+5100050109 and initial-support induction. Both have explicit open ladder nodes; separate entry and other-period obligations remain (`r30-ka-quiet-first-crossing-open`, `r30-ka-pair-descent-implies-first-crossing`).
- **The near corridor remains open.** A minimal counter has support a>=5, critical r=b(v,k), E<=t=N_(a-1), width<=14+7(a-2)+18t and failure endpoint n<=t+J(a-2+2t). The all-buffer 4386/130954 constructors close (234), with near virtual-X bounds79/54; their new (219) vacuity argument covers the far range only. Exact inverse erasure, a parent-X repair clock and the specified complete-width rank fail on retained witnesses. Virtual repayment never revives a first-exit flag.
- **The proposed surplus/ANF closure is not a proof.** The five named double witnesses have no unit pairs through the requested100-block virtual histories. The toy four-microstep calculation gives degrees[0,1,2,3] without imposing the target word or extinction. Full proper extinction gives degree a for the whole-prefix survival predicate product_i z_i, not each current boundary bit (`r30-ka-surplus-degree-probes-insufficient`, `r30-ka-history-survival-full-monomial`). Claims(219) and(60) remain unproved.
- **More prescribed words, no whole period.** The completed period-13 receipt excludes eight additional necklaces. The retained period-14,15,16,17 receipts certify18,34,52,91 words respectively, with177,342,509,867 residue certificates. Their prior filter reports15,31,49,87 new exclusions. The new [receipt summary](experiments/rule30/necklace-periods-14-16/RESULTS.md) separates these filters, the recorded RUP/control checks and the unfinished period-18 output. The period-18 cone sweep was stopped before certification, so it excludes no word and no period-18 record exists. This review checks receipts and retained artifacts; it does not rerun SAT or replay all proof traces.
- **Sustain times of all periodic words of period 2 to 8 grow with slope near one in the width and exclude nothing.** The exact largest time T_c(W) that a finite row of half-width W keeps a periodic centre word c was computed for all 69 necklaces and every phase to W=70, and for the retained phases to W=76. The overhang T_c(W)-W is 3 to 19 at W=70, the upper-half slope of T_c on W is 0.88 to 1.26, and 63 of the 69 words exceed slope 1. No common linear bound appears, nested witnesses were not examined, and 375 budget rows at W=75 to 77 are not read as unbounded. This is a finite measurement of the quantity a finiteness proof must control, not an exclusion ([`sustain-all-words/RESULTS.md`](experiments/rule30/sustain-all-words/RESULTS.md), `r30-saw-sustain-slopes-periods-2-to-8`).
- **Mortality measurements retain their finite scope.** Post-fresh trajectory-class pin kills were measured under01 and011 through width40,0111 phase0 through44 and001 phase0 through30. Near fair-coin kill fractions, merging and truncation lifetimes do not prove a uniform balance law or mortality (`r30-ka-mortality-class-measurements`).
- **P3's new obstruction is restricted.** Linear summaries with a three-block update need full channel width2,4,8 at levels1,2,3; levels1,2 cover all inputs and level3 uses orbit certificates. Level4 remains data-limited through t=16384. Rule210 shares the low-level obstruction, so it does not separate Rule30. The Rule150 three-bit extension is a positive control, not a Rule30 sublinear algorithm (`r30-ka-newton-linear-summary-low-levels`, `r30-p3-newton-summary-rule210-model-artifact`).
- **Every repository-visible Markdown/TeX source is indexed.** The atlas Audit view and global search now expose source paths and section headings even without an atomic claim record, including manuscript drafts and archived runs. The [inventory](data/research-metadata/knowledge-coverage-review.json) keeps remaining atomic extraction debt explicit. Six artifact references on two source-audit records point to three missing archived Fomin-v6 files; those gaps are not repaired by a successful snapshot check. Source discovery and fingerprint checks are not an independent mathematical audit of every claim.

## Coverage review and newly connected experiments

[The coverage and connection review](experiments/rule30/knowledge-cross-links/RESULTS.md) and [its file/section inventory](data/research-metadata/knowledge-coverage-review.json) distinguish missing claims, duplicate summaries, plans and remaining coverage debt. The review records thirteen experiment chains and typed context relations alongside the catalog's declared dependencies. Section anchors, citations and wording proximity do not certify semantic completeness or historical influence; remaining unclassified documents stay visible.

- **Periodic tails connect P3 coordinates to P2 rigidity.** Positive A/B/C boundary words have infinite order; their least-return sections act transitively at every finite level. Nonzero finite islands retain unrestricted return transitivity after every padding cutoff (`r30-kr-periodic-tail-return-transitivity`, `r30-kr-periodic-tail-island-cutoff`). Moving from unrestricted extensions to an invariant constrained support still needs admissibility and a common conditional-law transport.
- **A language route to P1 has an explicit missing hypothesis.** Exact finite right ancestry, a correlated FIFO inverse queue and same-orbit unary defect languages are now represented. If the global observable language K30 were context-free, its fixed unary sections would be regular, yielding eventual masked-response periodicity and the existing P1 bridge (`r30-kr-exact-cfl-response-transfer`). K30's global nonregularity, complete-history non-context-freeness and fixed-ray regularity have different quantifiers; neither obstruction disproves the needed K30 hypothesis. The transfer uses the unary-section mechanism in [Anand et al., *Verifying Unboundedness via Amalgamation*](https://arxiv.org/html/2405.10296v2), section 3.4 and Lemma 4.3.
- **Reset synchronization is not source consumption.** The high-to-low reset words 0100/0101 are the physical 0010/1010 words in reversed scan order. Every finite defect has an increasing reset-free escape carrier, and actual quiet episodes reuse an initial source after a reset (`r30-kr-reset-does-not-consume-finite-defect-source`). A potential charging each return to one lost initial label therefore fails. The synchronizing inverse four-state maps have image size three; the reversible rotated-wedge carry letters are permutations, so a bijective state renaming cannot identify them.
- **Source packets close a restricted response decomposition.** Disjoint source rays, live endpoint lifetimes and a locally finite growing front yield the C4 decomposition for every finite seed under b111 drives, with residual support O_y(N^(7/8) log^2 N)=o(N) (`r30-kr-c4-growing-front-and-composition`). This is a genuine density-zero residual theorem on that driven domain; residual density does not establish eventual response periodicity. The drive family excludes 0011, and the actual driver/source construction remains part of the proof and cost.
- **September already anticipated the October left-survivor machinery.** The forward-boundary census has the same autonomous pinned-left evolution, halving in the newest even-step bit and level sets later used in the survivor reduction. Its M(w) agrees with the October last pin-failure counts at widths 8..18 after converting to even-step units ([cross-experiment links, section 8](experiments/rule30/cross-experiment-links/RESULTS.md#8-the-left-half-of-the-october-machinery-was-already-the-september-forward-boundary-census)). This is provenance and an exact coordinate identification; the new all-strip compatibility obligation remains separate.
- **Published diagonal laws need exact strip coordinates.** Nersissian's fixed right-edge periods and reflected left-edge tails identify both measured families. At onset T, the free strip uses original depths T and T−1; the full cascade exponent is log2(max_(j<=T)P_j). Literal Newton supports and the independent block implementation agree through depth 22, placing the first exponent-six/seven failures at onsets 16/17. Their eligibility therefore stops at 15/16, already inside the exact-origin exclusion through 64. The left-diagonal result bounds the running maximum period below by (1/2)log2(m+2); it supplies neither a matching upper rate nor a record-spacing law ([coordinate review](experiments/rule30/knowledge-cross-links/RESULTS-DIAGONAL-COORDINATES.md), [primary paper](https://arxiv.org/html/2609.25077)).
- **Period-four partial cases need the physical seam.** First-equal and position-two cascade obligations have all-period proofs; an exact untwisted position-four false cycle shows why two independently compatible laps do not replace one half-shifted history. R0's all-height induction remains open. The exponent-six strip bound covers cascades whose every intermediate period stays at most 64; identifying them by the final period alone needs monotonicity (`r30-sdc-exponent-six-all-widths`).
- **P2 sufficient criteria have distinct controls.** A balanced aperiodic irrational rotation without rational spectral atoms has dyadic translate energy tending to one (`r30-kr-irrational-dyadic-resonance`). The singleton empirical conditioning statistic also tends toward one when log(T)<<L<<T. Triple ambiguity visits can support positive ordinary language entropy without time invariance. None supplies the missing singleton cancellation or invariant-law hypothesis.
- **Fixed-window and shell work locate the P2 difficulty.** Independent fair signs violate every fixed block-count P2-C domain infinitely often, while a floor b>=A log(k) restores that control. The actual singleton mesoscopic variance law remains open. Exact shell coupling estimates at every fixed depth are equivalent to P2; any fixed finite number of top levels is insufficient. Finite rows sharing the singleton's right half and early centre can saturate the later shell, identifying the required left-origin band (`r30-kr-all-fixed-depth-cross-terms-equivalent-p2`, `r30-kr-shell-saturating-finite-row-left-band`).
- **There is a small unconditional singleton count gain.** Backward stripe persistence gives one-run length L<=floor((3T+14)/5), hence N_0(T)>=floor(1+log_(8/5)((3T+22)/28)) for T>=2 (`r30-kr-singleton-stripe-persistence-log-count-gain`). The gain changes a logarithmic base. Zero-run improvement still requires a bound on the centred zero triangle; sublinear runs and positive density remain unproved.
- **P3 exact summaries retain a construction cost.** Three-bit and fourteen-bit pair signatures fail nesting; the three-letter trace grammar and demand-restricted rectangles retain exact trajectories and charged construction. A row-free backward defect consumer still initializes at least n/2 distinct leaves. The full historical defect-consumer wrapper fails a preservation baseline after factor_Ln.py moved, while its mathematical controls pass separately; that distinction is retained in the evidence.
- **Archived primary-source gap.** Two P3 support-wave source-audit records retain missing Fomin-v6 `flagship.tex`, `provenance.json` and `wave/window_fast.py` references (`r30-p3-support-wave-source-audit-static-cost`, `r30-p3-support-wave-source-audit-front-evidence`). The atlas exposes these as artifact drift; the archive was not found in the repository tree. The passing snapshot check fingerprints retained certificates and does not restore these archived primary sources or independently replay their original implementation.
- **Stronger P3 collisions meet a stronger fast-query control.** Decimation exclusions reach radius 24 with two sources and 26/27 on WDR. An O(log n) middle-bit sequence has no fixed-radius decimation law for any radius or residue modulus (`r30-kr-fast-query-all-radius-decimation-control`). Large OBDD width likewise occurs on fast-query controls; proving unbounded singleton width would already imply P1. Neither property provides a general P3 lower bound.
- **Old route screens overgeneralized narrower failures.** A width-independent death-horizon obstruction and finite local-pattern censuses do not prove that every S3 mechanism needs state growing in both width and time. Full-shift conjugacy supplies no pointwise finite-origin exclusion, but also does not prohibit using additional origin constraints in a measure argument (`r30-kr-s3-joint-screen-overgeneralization`). Repaired BWH+ remains open; an older retired weak-guard variant with the same name does not retire the current node.

## Where the whole programme stands

The remaining P1 routes require uniform survival, response-periodicity or exact-language statements retaining the finite seed and its history. Period-two SEP, mortality and bounded-run targets, period-four driven settling, and the context-free K30 hypothesis remain open. Left permutivity, edge propagation, exact finite cones and SAT refutations are certified on their stated domains. Failed bounded substitutes delimit particular methods; they do not exclude every possible summary or inequality. P2 has restricted singleton count gains and exact reformulations, while its density claim remains open. P3 has exact charged constructions and model-specific obstructions, with no general uniform query lower bound.


Diagnosis (2026-10-06, `experiments/rule30/joint-history/RESULTS.md`). The failed routes share one pattern: they replace the single history descending from the singleton by a family of locally consistent histories (affine hulls, single-cell marginals, overlap-consistent windows with exact pairwise output laws, arbitrary finite seeds), and each such family admits a false history the real one excludes (`r30-jh-affine-hull-loses-support-bound`, `r30-jh-marginal-relaxation-false-alternation`, `r30-jh-overlap-relaxation-support-two`, `r30-jh-unrestricted-observability-false`). Exact rewritings (source basis, marked lift, the Rota-Baxter law of support carries, `r30-jh-support-carry-rota-baxter`) keep the history but move the difficulty into a residual, a multiplicity or a construction cost. The missing ingredient is a constraint that composes in time while retaining the singleton ancestry. It does not have to predict the evolution: a summary that merges states with different futures is harmless for a proof when every state it represents obeys the bound, and fatal only when it represents a state that violates it.

---

# Frontier: open ladder nodes

From `data/research-metadata/research_synthesis.json`, ladder statuses reviewed2026-10-17 and attachment counts updated2026-10-18 (71 nodes: P1 16 proved, 23 conjectured, 2 refuted; P2 8 conjectured, 1 conditional, 4 proved; P3 2 refuted, 9 conjectured, 6 proved). Open nodes remain open when an implication between them is proved; partial-case arrows are not sufficient implications. Counts below are current direct record attachments; closure and next-action text are compressed from the synthesis.

### P1 (23 conjectured)

| Node | Rec | Closes when | Next action |
|---|---:|---|---|
| `p1` | 68 | Singleton centre trace not eventually periodic, every onset and period at once; one period, or every period below a bound, is not success; every edge into the prize is source_review_unformalized. | |
| `r1_zero_set` | 248 | c eventually periodic forces r eventually periodic on {c_t = 0}; equivalent to P1 (`73a5bb062873a7de`, `23894e5200c348d9`), no easier subgoal. | Raw finite-left codes under any eventually periodic C have no omega-regular sublanguage (`r30-periodic-boundary-finite-left-mask-nonregular`); with gated target Z = (1-c)x_1 and reset-return composition, cover further prescribed periodic words or prove an actual-orbit entry restriction. |
| `trace_left_edge` | 48 | LE for every finite support, or a certified infinite-trace counterexample; boundary (C, Z), Z = (1+C)R; backward gauge absorption refuted by 0001 and 1011 -> 01. | Seek a constraint from actual left/right compatibility or the entire boundary prefix, keeping ancestry, fixed lag, observation point and unknown onset; J(H_t) >= t + l_t is a lower bound only. |
| `finite_all_periods` | 34 | Argument uniform in support size and period p; census reaches radius 17, p <= 64, left depth 12. | Cover further prescribed periodic words or prove an entry restriction; cyclic-zero-run >= 22 words and the three mask-reset families are done; universal single-cylinder reset coverage is excluded. |
| `period3` | 41 | Exclude both 001 and 011 for nonzero finite rows by phase-driven reconstruction with a finite-origin obstruction or mortality. | Word-length contraction is dead (signed-geodesic theorem); prove for every K a finite B(K) bounding lifetimes of all R(v), \|v\| = K (R(1^7) has lifetime three). |
| `pt2` | 89 | No nonzero finite row has a nonconstant period-two centre, uniform in the row; (C+) eliminates the right environment but leaves finite-left pin plus every strip monitor open. | Exclude (C+) at every N >= 114, or prove some fixed-depth (FS_d) sufficient for all finite left rows; the depth-4 census stops at N = 24. |
| `sep` | 72 | Uniform argument at c = 2 and c = 3 that no infinite hard-core endpoint E has I(E) in O_c, in the frontier-graph transducer coordinates; SEP => period-two exclusion is Lean-checked (2026-09-26). | |
| `rw` | 113 | All-length exclusion uniform in n, r, c: a guard-preserving rewrite on arbitrary binary sources, or a summary coarser than Q_W proved closed under one prepend; census extension is not success. | |
| `bwh` | 25 | Uniform argument for every n >= 7 giving max_c M_c(n) <= n+1 (any N_0 <= 31 spliced onto the census); PSI form counts; n = 30 held out at M_2 = 25, M_3 = 24; fitted slope 0.857 bounds nothing. | |
| `xhat_infinite` | 23 | Infinite support of xhat(y) for every finite right seed y; the prefix and eventually-periodic lemmas are inputs. | |
| `zero_wall_s3` | 23 | S3, S3-hc or S3-hc5 on the half-line automaton; section counts (to depth 22) are not success. | Show every finite H_0 input has a zero odd-time parity using a property of finite support that survives evolution; torus truncations defeat right-half sample decoders. |
| `budget` | 54 | Finite B(r) at every r depending only on r, uniform argument; cumulative inequality \|C_r(alpha)\| 2^D(alpha) <= 2^(2r-1) is a sufficient shape; r <= 20 is certified. | |
| `mortality` | 19 | For every r an N with U_r ... U_(r+N-1) = 0, uniform in r. | Retain original length and chronology; scalar-labelled simulation WQO on a fixed-age sector is excluded (`r30-fixed-origin-history-wqo-controls`: 20001 at times 2, 7; 2000001 at times 5, 10); survival-only simulations, ordinal ranks, restricted fixed-origin domains stay open. |
| `capacity` | 4 | Explicit B(K) bounding repeats uniformly over originals with Q_2 <= K, every K; K <= 17 is proved. | |
| `potential` | 12 | Nonnegative Phi bounded by B(r), dropping on every accepted extension, defined without future repeats. | |
| `closure_certificates` | 11 | An open rung recast as a finite object with computed closure, the all-length implication proved separately, and a planted guard violation reported non-closed; caps and partial contractions are not certificates. | Apply `a157acddf91b97ac` before retiring a projected rank (deterministic closure vs universal inequality); a rank must keep legal guards and cover every concrete successor. |
| `cap18_idx8` | 4 | Independently checked closed guarded joint state set with zero survivors at a common depth and representative (a,b) per state; depth 18 is not success. | |
| `cap18_idx15` | 27 | Positive lower bound on the kept fraction at every layer (giving unbounded lifetimes via r+N+1 <= 2^(D+1)(r+2)) or a layer with kept fraction 0; halving holds through layer 23 in [0.4970, 0.5054], s_n nowhere near zero through depth 18. | |
| `cap18_idx23` | 5 | As idx8; depth 19 is not success. | |
| `cap18_idx34` | 11 | As idx8; depth 17 is not success. | Use the dictionary D^2 S D^(a+b) E_(a+b-1)...E_a P(0), P(0) = 100(3322)^infinity, controlling the ordered interval uniformly in a, b; (03)^infinity and (30)^infinity are unreachable. |

| `period4` | 144 | For each of 0001, 0011 and 0111, a proof that every finite right seed's masked response is eventually periodic (universal entry into the closed families, or an equivalent), uniform in the seed. Exhaustive settling to any width (27 at 0111, 24 at 0011 and 0001), seed-by-seed settling (28 and 26), settling of every exponent class, sampled settling to width 3,072 and the singleton's exclusion at onsets 0 to 64 are evidence, not success. A single finite seed whose masked response never settles at one of the words refutes (Aux_w) for that word without refuting the exclusion, which would then need the finiteness of the left row. | At 0001 prove that a finite seed in K begins 0111 at only finitely many block times (the one undetermined bit e_k per block); at 0011 discharge the origin-coverage obligation with the full singleton prehistory, both ordered halves, the clock and all future compatibility equations, or find the bounded-below coupled birth rank that every template so far has failed to be; at 0111 prove the A-stay lemma (finitely many bad samples in the single stay in component A). Run every certificate used as a separating step on Rule 210 first; the exponent route cannot reach all widths. |
| `finite_quiet_first_crossing` | 23 | Prove (60) for every finite support, or exhibit a certified infinite finite-origin uncaptured nonnegative-debt trajectory. Finite clocks on named families are not universal success. | Prove post-extinction unit-pair descent (219), retaining all proper initial controls, actual sigmas, complete exteriors and first-exit flags. The numerical near corridor and toy ANF probe do not supply its missing transition law. |
| `post_extinction_unit_descent` | 2 | Prove (219) uniformly, or produce a complete counterexample with original survival through l+1, consecutive units, D_l>=D_k and every proper initial first exit<=k, all independently checked. | Supply an extinction-dependent structural consumption charge M>=2Q+2, or another proof of pair descent. Earlier virtual events, exact inverse relay erasure and degree of one boundary bit do not preserve the required premise. |

### P2 (8 conjectured, 1 conditional)

| Node | Rec | Closes when | Next action |
|---|---|---|---|
| `p2` | 88 | A(T) - T/2 = o(T) on the actual singleton; finite A(T), M_k or energies are not success; closing `energy`, `shell_max` or `ordered_energy` closes it via Lean-checked edges. | D_n^0 = O(beta^n), beta^3 = beta+2, is proved; the invariant-law route needs liminf beta^m v_m = 0 with full-support left limit; fixed-ray growth N_m(r) >= exp(c m^alpha) is an alternative; the BC/CB pair code is not injective. |
| `energy` | 18 | All-scale decay estimate for F_k on the actual shells. | |
| `shell_max` | 21 | M_k = o(N) on the actual word; k <= 28 integers are the frontier; screens refute uniform sqrt only for C < 2.4555. | Extend past k = 28 only with a law to reject; estimate the cross term n_v D_u^2 + 2 D_u A_v, the only seam where Rule 30 enters (`r30-p2-route1-reduces-to-adjacent-block-cross-term`). |
| `ordered_energy` | 15 | H_k = o(N^2), or any O(N^(2-eps)); the k <= 28 table is not a proof. | |
| `fixed_window` | 20 | Uniform l >= 2, eta > 0, C independent of k, j satisfying P2-C at every shell, by an argument in k; l = 2, 3, 4 hold with C = 0 on all admissible pairs k <= 28 (`r30-fwr-seed-min-loss-k28`). | Do not re-search l >= 2, C >= 1/4; the l = 2 minimum falls from 5/8 to 19/188 at (9,7); recompute per-shell minima restricted to block count >= B for B = 4, 8, 16, 32 and report where the dips stop. |
| `matching` (conditional) | 12 | Radius schedule R_k = o(N_k) fixed in advance plus a seed proof that D_+(R_k) + D_-(R_k) = o(R_k); the packing bound (`3d05f972790014e7`) already carries it to P2. | |
| `spatial_potential` | 18 | \|P_t\| <= eps_h t + C_h on the seed with eps_h -> 0; a coefficient below 1/4 uniform over rows fails ((0100)^Z saturates floor((t+3)/4)). | Seek a singleton bound on the full half-row potential or a global initial-mass estimate (P_t^2 <= C t log^2(t+2) suffices); zero rectangles at T = 2^(4m+1) exclude bounded currents on the right interior. |
| `spatial_current` | 26 | Estimate for sum_(t<T)(K_t - 1/2) that is not a finite list of balanced local statistics; memoryless corrections inside radius 18 are refuted on 2^20 rows. | Control aggregate boundary fluxes over growing depth (depths 4..7 drift -16 per 32 steps); block 10^J, J >= 22, carries charge -(J-1)/2, excluding bounded endpoint repairs. |
| `sdc_dyadic` | 9 | liminf_m Lambda_m = 0 on the singleton (or the stronger per-lag/aggregate condition); measurement is not closure. | Prove it with m fixed before N; periodic words with period 2^v q have liminf >= 1/q^2, the square-wave rotation theta = sum 2^(-n^2) has Lambda_m -> 1, and pointwise dissipation fails at m = 2, 3, so averaged cancellation is what remains. |

### P3 (9 conjectured)

| Node | Rec | Closes when | Next action |
|---|---:|---|---|
| `p3` | 21 | Lower bound excluding every uniform exact o(n)-work singleton query in the stated model; one parameterized family is not success; the key lemma must fail on the `p3_polylog` and `p3_power` controls. | |
| `p3_total_cost` | 26 | One uniform exact singleton algorithm with T(n) = o(n), every cost charged (would refute the operational target). | |
| `p3_fsm` | 26 | Explicit infinite family of pairwise-distinct 2-kernel residuals with witness indices, or a proof that a size-m kernel forces size m+1; 8191 residuals and rank 512 are not success. | |
| `p3_polylog` | 8 | No machine computes c_n in O((log n)^k); the lemma must fail on d_n = c_(floor(log n)), computable in O(log^2 n); decimation exclusions reach R <= 24 with two sources and R <= 26/27 on WDR; even all-radius exclusion passes an O(log n) control. | |
| `p3_power` | 5 | One argument for every 0 < alpha < 1 at once; must fail on d_n = c_(floor(n^(alpha/2))). | |
| `p3_summary` | 48 | State S_n decoding c_n exactly and preserving every boundary dependency its extension needs; prescribed-trace frontier states are not success. | Fixed-width additive motif summaries are unrepairable by nonlinear update, finite past or ancestry; define both binary-index extensions with charged construction; inverse-order shortcuts refuted (`r30-backward-gauge-absorption-refuted`). |
| `p3_extension` | 14 | Exact maps S_m -> S_(2m), S_(2m+1) from a fixed base state, proved by induction on the index bits; a wrong base state is the control. | The Newton strip transform (A_n = (1+X+X^2)^n) is an exact first scale transform; seek a closed iterated summary family with exact initialization and decoding, all channels charged. |
| `p3_construction_bound` | 9 | Explicit bounds in l = ell(n) for operand size, per-map cost and decoding; C n^alpha (log n)^b per extension with alpha < 1 suffices; all preprocessing charged. | The eager six-state constructor initializes at least n/2 leaves for dyadic n; another initializer needs its own all-n cost argument. |
| `p3_control_construction` | 6 | Uniform constructor of actual last-rise and range-parity histories from binary n at o(n) charged work, agreeing with the saved time-0/time-4 collision. | |

# Ranked next targets (proof atlas)

Current generated snapshot: 35 targets. Scores rank research prompts, not proof validity; the live atlas retains each prompt's exact closure condition.

| Rank | Node | Title | Tract | Dominant killer (n) | Untried |
|---:|---|---|---:|---|---|
| 1 | `fixed_window` | Fixed-window recurrence | 4 | none recorded |  |
| 2 | `matching` | Seed matching deficit | 4 | none recorded |  |
| 3 | `p2-energy` | Prove singleton P2 through cancellation or limiting measures | 4 | Implication refuted by an explicit periodic or automatic family (4) |  |
| 4 | `shell_max` | Shell maximum o(N) | 4 | none recorded |  |
| 5 | `ordered_energy` | Ordered energy o(N^2) | 4 | none recorded |  |
| 6 | `sdc_dyadic` | Dyadic-translate energy cancellation | 2 | Implication refuted by an explicit periodic or automatic family (3), Monotone potential or rank refuted by an explicit witness (2) |  |
| 7 | `p3_polylog` | No polylog-time query | 3 | none recorded |  |
| 8 | `p3_power` | No n^alpha-time query | 3 | none recorded | yes |
| 9 | `trace_left_edge` | Recover the left edge from the trace | 3 | Implication refuted by an explicit periodic or automatic family (10) |  |
| 10 | `p3_fsm` | No finite-state predictor | 2 | Finite computation cannot certify an all-length statement (4), Exclusion of a bounded-complexity family only (4) |  |
| 11 | `finite_all_periods` | Finite rows, all periods | 2 | Finite computation cannot certify an all-length statement (2), Implication refuted by an explicit periodic or automatic family (2) |  |
| 12 | `potential` | Repeat potential | 3 | Monotone potential or rank refuted by an explicit witness (2) |  |
| 13 | `r1_zero_set` | R1 zero-set obligation | 1 | Implication refuted by an explicit periodic or automatic family (23), Exclusion of a bounded-complexity family only (21), Relaxation admits spurious solutions the true system excludes (12), Finite computation cannot certify an all-length statement (9), Argument survives Rule 90 substitution (8) |  |
| 14 | `p1-repeats` | Bound total repeats using ordered history | 3 | Implication refuted by an explicit periodic or automatic family (11), Exclusion of a bounded-complexity family only (5), Sharp positive constant blocks a vanishing-rate certificate (4), Claim generalised from one instance fails at another (3), Relaxation admits spurious solutions the true system excludes (3) |  |
| 15 | `p1-sep` | Keep the real constraints in the weakest separator | 3 | Monotone potential or rank refuted by an explicit witness (18), Proposed state quotient or window is not a congruence (15), Finite computation cannot certify an all-length statement (14), Exact object has unbounded degree, rank or support (13), Claim generalised from one instance fails at another (11) |  |
| 16 | `p1-wedge` | Prove the repaired binary-wedge horizon | 2 | Proposed state quotient or window is not a congruence (4), Finite computation cannot certify an all-length statement (2), Claim generalised from one instance fails at another (2), Counting injection or matching fails to cover (2) |  |
| 17 | `capacity` | A bound at every capacity | 2 | none recorded |  |
| 18 | `zero_wall_s3` | Zero-wall statement S3 | 4 | none recorded |  |
| 19 | `mortality` | All auxiliary frontiers die | 1 | Implication refuted by an explicit periodic or automatic family (11), Relaxation admits spurious solutions the true system excludes (6), Proposed state quotient or window is not a congruence (5), Exclusion of a bounded-complexity family only (4), Claim generalised from one instance fails at another (3) |  |
| 20 | `cap18_idx34` | Capacity 18, seam 34: 30322(2)^a100(0)^b32 | 4 | none recorded |  |
| 21 | `cap18_idx15` | Capacity 18, seam 15: 213(13)^a1213(13)^b03 | 4 | none recorded |  |
| 22 | `cap18_idx8` | Capacity 18, seam 8: 21213(13)^a1213(13)^b03 | 3 | none recorded |  |
| 23 | `cap18_idx23` | Capacity 18, seam 23: 3031(31)^a213(13)^b03 | 3 | none recorded |  |
| 24 | `xhat_infinite` | Infinite-support xhat(y) | 1 | Claim generalised from one instance fails at another (2), Relaxation admits spurious solutions the true system excludes (2), Finite computation cannot certify an all-length statement (2) |  |
| 25 | `period4` | Periods 0001, 0011 and 0111 | 2 | Implication refuted by an explicit periodic or automatic family (7), Finite computation cannot certify an all-length statement (2) |  |
| 26 | `p2-spatial` | Prove a separate quarter-wave spatial milestone | 4 | Implication refuted by an explicit periodic or automatic family (2) |  |
| 27 | `p3_construction_bound` | Construction bound | 4 | none recorded |  |
| 28 | `finite_quiet_first_crossing` | Finite quiet first crossing (60) | 4 | none recorded | yes |
| 29 | `p3_control_construction` | Construct ordered actual controls | 3 | none recorded |  |
| 30 | `p3_summary` | Sufficient summary S_n | 3 | Omitted step carries the whole cost or difficulty (2), Proposed state quotient or window is not a congruence (2) |  |
| 31 | `p3-scope` | Construct the actual itinerary controls and charge their full cost | 2 | Omitted step carries the whole cost or difficulty (7), Route is equivalent to, or restates, the open target (3), Argument survives Rule 90 substitution (2), Exact object has unbounded degree, rank or support (2), Measured rate is short of the required rate and drifts wrong with n (2) |  |
| 32 | `period3` | Periods 001 and 011 | 2 | Finite computation cannot certify an all-length statement (3), Relaxation admits spurious solutions the true system excludes (3) |  |
| 33 | `spatial_current` | Current sum o(T) | 2 | Monotone potential or rank refuted by an explicit witness (4), Exclusion of a bounded-complexity family only (2), Implication refuted by an explicit periodic or automatic family (2) |  |
| 34 | `post_extinction_unit_descent` | Post-extinction unit-pair descent (219) | 2 | none recorded | yes |
| 35 | `closure_certificates` | Finite closure-certificate program | 1 | Proposed state quotient or window is not a congruence (2), Exclusion of a bounded-complexity family only (2) |  |

# Controls

| Control | What it must do | Carried by |
|---|---|---|
| Rules 90, 150, 210 (the other speed-one quiescent left-permutive rules; additive) | Any P1 proof must fail on them; it must use the OR. No all-n statement among the 82 load-bearing P1 records uses the OR as its separating step; eight overstate OR-specificity. No seed of width <= 13 has a period 2 to 16 centre under any speed-one rule. | Slice B §11; `r30-control-rule-family` (P3 false for 90/150/210) |
| Rule 90 specifically | Driven LHP column -1 theorem holds for Rule 90 too, so it separates nothing; the rule-generic R1 implication fails on it; its omega-limit is not {0^infinity}; q < 1/(2 phi) does not isolate Rule 30; OR makes front degree grow and fails for Rule 90; Hashlife memo count n^0.142 against n^1.57. | `c4526cb8dfb7eb13`, `d0f87a134c62e6bb`, `6928e53a88240cb0`, `03435dd57288b1ab`, `r30-ocd-rule90-pipeline-control`, `98afc5e2b6a751a5` |
| Rule 210 | Same width growth with an eventually zero centre; keeps 128, 192 and 2,048 checkerboard rows forever where Rule 30 keeps none at width 14; any admissible P3 closing lemma must fail for it. | `r30-rule210-width-growth-control`, `r30-ldf-no-constant-one-time-target`, `r30-attack-reformulation-admissibility` |
| Rule 190 (Hankel route) | Same one-cell source terms, infinite marked rank, ord growing >= 2(N-4): every Hankel mechanism must fail on it; persistence exponent bounded in both. | `r30-hl-source-formula-rule190-control`, `r30-hl-kernel-persistence-age-bounded`, `r30-hl-fixed-slice-involution` |
| Rule 158 | Rule-30-then-150 shutdowns are nonperiodic for Rule 158 too, with a periodic centre. | Slice B §4 |
| P3 controls d_n = c_(floor(log n)) and c_(floor(n^(alpha/2))) | Any polylog or n^alpha lower-bound lemma must fail on them (computable in O(log^2 n), O(n^alpha)). | `p3_polylog`, `p3_power` success criteria |
| Cross-problem | P3 implies P1 (periodic => O(log n) query); P2 does not imply P1 (010101...); P1 and P2 do not imply P3 (Thue-Morse). | synthesis `controls` |
| Synthesis controls on method | Full degree coexists with two states (`r30-degree-state-correction`); frontiers keep growing after synchronization (`r30-temporal-graded-operator`, `482d51ef8e093059`); spatial mixing uses the opposite limit order; a fitted matrix gap need not describe the process (`3d2a9f457aa4b7cc`, `2f79c8086c888e78`); supplied information has a construction cost; rise-only summaries collide (`r30-p3-actual-alternating-guard-classification`); Nerode classes grow 1.77x per symbol, DFA >= 2,255 states (`r30-srs-reg-kill-and-dfa-lower-bound`, `r30-onr-dfa-lower-bound-two-to-the-eighteen`); bounded-degree F_2 certificates fail (`r30-pcd-pc-degree-equals-axiom-floor`, `r30-pcd-axiom-floor-full-through-width-27`, `r30-pcd-no-simple-mechanism-for-full-floor`, `r30-hcad-affine-depth-seven-columns`); the right trace is a fair-coin partner (`r30-rsm-width16-margin-fair-coin`, `r30-rsm-census-w26-margin`, `r30-rsm-census-w28-margin`, `r30-rsm-census-w30-margin`, `r30-rsm-deep-seed-neighborhood`); temporal means do not close (`e310f27af1fc6abd`, `ba83d568d7b2abc2`); no sublinear cutoff fits every balanced sequence (`b46c843b88634c14`); ANF degree does not transfer to the index function (`r30-anf-c1-parity-theorem`); ten retracted alternating-fibre claims (`6e063e837bdf186a`, `0c77b54086c0a46c`, `eb60aa38524621b7`, `be39f9620d00bd1d`, `e78baf7b701ccab5`, `4153241d122cfce5`, `45abe6e87e6d9a78`, `1cfa53c1a123313c`, `248cd47d13eef9b2`, `baec712a78975098`). | synthesis `controls` |

# Proof-shape sieve for P1

Necessary conditions on any proof of P1, each a catalogued theorem or control, crossed with the mechanism classes the catalog has tried. A cell names the record that excludes the class under that condition, "passes" where the class satisfies it by construction, and "open" where neither holds. A row with no "open" cell is dead as a complete proof; a row's open cells are where a closing step would have to live. The table cannot show that a proof exists in any row; it shows where one cannot.

Conditions:
- **OR**: the argument must fail for Rules 90, 150 and 210 (additive, same one-cell terms), so it must use the OR; no catalogued all-n P1 statement yet uses the OR as its separating step (`r30-control-rule-family`, `4f5660f6cde08538`).
- **Finite**: it must use finiteness of the seed; every bounded-object substitute fails (`r30-dhs-finiteness-is-the-missing-hypothesis`).
- **All-n**: uniform in onset, period and width; a census is evidence, not success (`r30-la3-finite-census-does-not-force-aperiodicity`).
- **Hankel controls**: on the Hankel route it must separate Rule 30 from Rule 190 (infinite marked rank, periodic centre) and Rule 158 (asymmetric rows, periodic centre) (`r30-hl-source-formula-rule190-control`).
- **Settling control**: at a fixed period a settling or shield certificate must fail for Rule 210 (`r30-dhs-shield-certificate-rule210-only`, `r30-dhs-settling-certificate-rule210-only`).
- **Origin**: the step that excludes source cancellation must use the singleton origin, since spatially periodic Rule 30 orbits satisfy every local identity with a periodic centre (`r30-hl-recurrence-closure-obstruction`).

| Mechanism class | OR | Finite | All-n | Hankel controls | Settling control | Origin |
|---|---|---|---|---|---|---|
| Finite-window or finite-state summaries of the trace | excluded, DFA >= 2^18 and no bounded Nerode quotient (`r30-onr-dfa-lower-bound-two-to-the-eighteen`, `r30-clq-no-bounded-quotient-for-nj`) | excluded (`r30-sbc-no-finite-width-certificate`, `r30-wc-no-bounded-width-certificate`) | excluded | n/a | n/a | excluded |
| Additive energies, ranks, potentials | excluded, no additive energy of locality <= 4, no translation-invariant paired rank (`e586f73aa86e8990`, `51f05c0b0346405e`, `r30-paired-trace-translation-invariant-rank-no-go`) | excluded | open | n/a | n/a | excluded |
| First-moment, spectral and counting arguments | excluded, equidistribution route and lambda_max < 2 criterion vacuous (`r30-p4f-equidistribution-route-refuted`, `r30-sbc-lambda-under-two-criterion-vacuous`) | excluded, counts sit at the Bernoulli null (`r30-rsm-width16-margin-fair-coin`, `r30-arm6-kernel-bounds-match-bernoulli-null`) | open | n/a | n/a | excluded |
| Bounded-degree F_2 proof certificates, SAT cones per word | passes (uses the rule) | passes per word | excluded as a complete proof, degree = axiom floor through width 27 and no cone for seven words (`r30-pcd-pc-degree-equals-axiom-floor`, `r30-wc-no-bounded-width-certificate`) | n/a | passes (`r30-dhs-shield-certificate-rule210-only` separates) | passes |
| Driven half-line settling for every finite seed (periods 2, 4, words) | passes | the lemma itself | open: the open statement at every wall (`r30-si-0111-entry-target-open`, `r30-bw-a-stay-lemma-open`, `r30-sep-open`, `r30-rw-open`, `r30-bwh-plus`) | n/a | passes | passes |
| Pin and left-edge structure alone | excluded, the driven-LHP column -1 theorem holds for Rule 90 (`r30-dac-rule90-positive-control`, `r30-io3-rule90-five-zero-control`) | excluded, pin forces nothing past column 10 (`r30-lpf-pinned-left-half-overhang-null`) | excluded | n/a | n/a | excluded |
| Left-diagonal family and one-time left-edge targets | excluded, eventually periodic under any drive (`r30-ldf-left-diagonal-reset-law`) | excluded (`r30-ldf-no-constant-one-time-target`) | excluded | n/a | n/a | excluded |
| One-time observability certificates (restarted onset) | open | passes (fixed origin) | excluded as stated: certificates pull back in onset, never forward, and tail-space stabilisation holds for Rule 90 (`r30-sso-fixed-origin-persistence-target`) | n/a | n/a | passes; persistence open |
| Marked Hankel determinant, rank bound from ord_(u+1) | passes (marker is the OR) | passes | open: ord <= 22 through order 65 with no bound (`r30-hl-extreme-degree-bound-vacuous`) | open: Rule 190 has ord >= 2(N-4), persistence does not separate (`r30-hl-kernel-persistence-age-bounded`) | n/a | open |
| Involutions on Hankel path systems | passes | passes | excluded as known: skein vacuous, fixed-slice generic (`r30-hl-skein-involution-vacuous`, `r30-hl-fixed-slice-involution`) | excluded, same involutions act on Rule 190 | n/a | open |
| Finite shutdown nonperiodicity (Rule-30-then-150) | passes | excluded, every shutdown is finite | excluded | excluded, Rule 158 (`r30-hl-source-formula-rule190-control`) | n/a | excluded |
| Centre recurrence propagated sitewise | passes | excluded | excluded | n/a | n/a | excluded, period-7 cycle (`r30-hl-recurrence-closure-obstruction`) |
| Mortality, capacity and repeat budgets (period two) | passes | passes | open: capacity 17 proved, 18 partly (`r30-bw-ranks-refuted` kills fifteen ranks at 0111; WQO on a fixed-age sector excluded, `r30-fixed-origin-history-wqo-controls`) | n/a | n/a | passes |
| Random-source and spectral nulls | n/a | excluded, left half on the zero set is a fair coin (`r30-po-left-half-random-source-on-zero-set`) | excluded | n/a | n/a | excluded |

Rows with open cells: settling for every finite seed (All-n only), marked Hankel (All-n, Hankel controls, Origin), mortality and budgets (All-n), additive energies and counting (All-n, but excluded on OR and Finite, so dead as complete proofs), restarted observability (persistence). Every live row needs an all-n statement that uses the OR and the singleton origin together; no catalogued record supplies one.

# Measured limits for P1

Each bound is finite and marks where exhaustive or numerical evidence stops; none is a uniform proof.

| Quantity | Limit | Carried by |
|---|---|---|
| Lone-seed period search | no period with r+q <= 999,999,942 on 10^9 bits; period <= 100,000 with preperiod <= 995,020 excluded | Slice B §14 |
| Autocorrelation distinguisher | none at any of 5x10^8 lags | Slice B §14 |
| Period-four exact singleton onsets | onsets 0..64, all phases of 0001, 0011 and 0111, independently RUP-checked; maximum matching prefixes 6, 8 and 7 | `r30-period4-actual-origin-onsets64` |
| Period-four sampled actual rows | sampled widths up to 3,072, every tested period-four case settles within the horizon; random controls do too | `r30-actrow-period-four-universal-settling-to-width-3072` |
| Period-two fixed-depth monitor | every finite left row through width 24 fails the pin or depth-4 monitor by time 36; (C+) at all depths requires width >= 114 | `r30-fs-exclusion-to-width-24`, `r30-rr-remaining-condition-c-plus` |
| 0011 two-family capture | all padding parameters in the two specified relay/cap families enter a closed family by block 209; singleton coverage open | `r30-period4-0011-two-domain-uniform-capture` |
| Period-four settling, exhaustive | width 27 (0111), 24 (0011, 0001) | Slice B §4 |
| Period-four settling, seed by seed | width 28 at 0111 via S20 (92,271 states) or C_m; width 26 at 0011/0001 via three cap families | `r30-si-0011-0001-settling-proved-width-26`; experiments/rule30/safe-invariant/ |
| Component reduction at 0111 | one 14,179-state component A of the window-20 graph, at most 19 bad samples outside it, no window <= 49 cells decides the A-stay lemma, fifteen ranks refuted | `r30-bw-component-reduction`, `r30-bw-a-stay-lemma-open`, `r30-bw-ranks-refuted` |
| Visit budget at 0111 | B(r) = 35 at r = 24 (37, 42 at 25, 26); motif needs width 12, 12, 20, 21, 26 for 1..5 periods | `r30-w0111-visit-budget-to-24`, `r30-w0111-motif-width-cost` |
| S3 (period-two left obligation) | exhaustive to width 70, B_L(70) = 64, free_hc5 <= 12 | `r30-p2l-bl-census-to-70` |
| Strengthened TP3-001 | every left row below 2^28 dies under (0, *, 1); L'(28) = 39 | `r30-tp3-001-forced-census-no-closure` |
| Drive 01 response | 4,042,097 of 4,194,304 width-22 seeds unperiodic through 8,192 blocks; seven long seeds none to 2^20 blocks | `r30-w01-response-periodicity-unsupported` |
| Relay buffer | P^m z has finitely many bad events for every z < 2^24 | `r30-ed-relay-buffer-theorem` |
| Cone certificates | 0111 needs depth > 700 (from 524); 25 words need depth > 32; seven words have no cone at any depth; 01111111 closed at depth 12 | Slice B §3 |
| Sustain overhang | period-four overhang in [0, 22] to half-width 130 (UNSAT side CaDiCaL plus Glucose at 30..60); 2 to 13 at periods two, three, five to width 26 | Slice B §4 |
| Periodic infinite rows at 0111 | none of temporal period <= 28 with a zero-time 1; rows with left part up to 1,016 cells excluded at phase 0 on [0, 3000] | Slice B §4 |
| Pin reach | forces nothing past column 10 | Slice B §4 |
| Self-trace | no row of radius <= 17 has the trace of its own p-th iterate, p <= 64 | Slice B §4 |
| Left frontiers | empty by time 96 for all 470 words of length 2 to 8 | Slice B §4 |
| Capacity | 17 proved uniformly, N <= 24, D <= 14 sharp; capacity-18 seams 5, 12, 27 closed; 8, 15, 23, 34 open | `r30-cap17-mortality` |
| Repeat budget (C) | exhaustive for r <= 20, D <= r-1; (C) proved for D <= 6 and tapes <= 9 symbols | Slice B §7 |
| Hankel lift | order 65, ord_(u+1) <= 22, rank within 4 of N; deep factors at N = 12, 58; ord <= 14 through order 33 | `r30-hl-divisor-profile-order-65`, `r30-hl-marked-determinant-rank-bound` |
| DFA for L_1(c) | >= 2^18 states; wall-trace sections >= n+1 at every depth, exact to depth 22 | `r30-onr-dfa-lower-bound-two-to-the-eighteen`; Slice A1 §9 |
| Width 14 (driven LHP, column -1) | no per-phase-constant one-time target; 88 to 98 percent of rows in trace clusters | `r30-ldf-no-constant-one-time-target`, `r30-ldf-trace-not-injective` |
| Width 16 right seeds | 1,905 of 65,536 decided for PT2; shields classified for j* <= 17 | `r30-rsm-width16-decided-seeds` |
| Counting law 2^(W - n + C) | C about 6, periods 2 to 5, widths 6 to 18 | `r30-ldf-counting-law-bounded-deviation` |
| Length 22 | LHP affine in rho through column -7; scale-telescoping charge certified | `7e9e68b85826c37d` |
| Zero-prefix greedy lemma | 242,783 cases; exhaustive to length 23, adversarial to 135, random to 2000 | `37f5516a354c929b`, `cfc06efa01064efb` |
| BWH+ | 7 <= n <= 30 exhaustive; M_c(n) <= n fails at n = 15 | `r30-bwh-plus`, `r30-bwh-sharp-refuted` |
| DLP / binary wedge | no DLP witness n = 1..20; wedge census to n = 29 | Slice A1 §4 |
| Trace language R | \|R_60\| = 103,220; h(R) <= 0.124; minimal forbidden factors at every length 9 to 49 | `r30-rst-entropy-sft-bound` |
| Proof complexity | 88 placements width <= 11 die at horizon <= 15; PC degree = w-2 for w <= 14; axiom floor through 27 | Slice A1 §8 |
| Rho necklaces | 4,716 of 4,720 excluded through h = 15 | Slice B §8 |
| Mask degree | affine through depth 4, cubic at 9, quartic at 13, envelope ceil(k/4) through 13 | Slice B §13 |
| Census support cutoff | rank-zero candidates stop being hard-core before 2T+2, cutoff 23 | `3df6b11dbe8b4f34` |
| Speed-one seeds | no seed width <= 13 with period 2 to 16 centre under any speed-one rule | Slice B §11 |
| Number wall of c over GF(2) | 8192 rows x 16384 columns: no all-zero row, maximum zero-window side 23, geometric side histogram as for random walls; Thue-Morse and paperfolding windows reach 8190 and 4095 | `r30-nw-number-wall-random-like-8192` |
| Linear-complexity jumps, expansion complexity | Berlekamp-Massey to N = 2^16: jumps geometric, maximum 14; E_N at the count bound for N = 16..8192; automatic controls bounded | `r30-as-automaticity-signatures-random-like` |
| Hankel continued fraction of c | 16,339 certified partial quotients: degrees follow the random null, no ultimate period; matches the vanishing determinants at all N <= 65 | `r30-p3p-hankel-continued-fraction-random-null` |
| Prediction-matrix rank | n <= 12: rank 153 at n = 12, growth about 2^(n/2); one-sided protocol size maximal | `r30-p3p-prediction-matrix-rank-half-exponent` |
| Width-2 trace language | length 21: 143,901,720 words, ratio falling through 2.25; MF_2(20) = 362,628; right extension j*(T) = T - 3 for T <= 12; no synchronizing word of length <= 5 | `r30-ts-width2-trace-language-counts`, `r30-ts-right-extension-property-fails`, `r30-ts-no-short-synchronizing-words` |
| NIST SP 800-22 battery and balance, 10^9 bits | no rejection at p < 0.001; ones 500,025,038 at 10^9, max deviation 1.505 sqrt(n) | `r30-ctb-nist-battery-1e9-no-rejection`, `r30-ctb-balance-1e9-sqrt-scale` |

# Where things live

| Item | Path |
|---|---|
| Catalog | `data/research-metadata/rule30_research_db.jsonl` (2,726 lines; one record per line) |
| Synthesis (ladder nodes, edges, controls) | `data/research-metadata/research_synthesis.json` (compact JSON) |
| Routes | `data/research-metadata/research_routes.json` (route `support` feeds no ladder or Next tab) |
| Research atlas | `data/research-metadata/rule30_research_atlas.json`, `.html` |
| Proof atlas data and pages | `rule30-proof-atlas/atlas-data.json`; source `rule30-proof-atlas/index.html`; generated `rule30-proof-atlas.html` |
| Record-count mirror | `data/research-metadata/uniform_invariants.json` (`ratio.records`, written only by appliers) |
| Pattern view | `data/research-metadata/pattern_assignments.json` (hand-authored, `json.dumps(obj, indent=1)`) |
| Verifier | `scripts/research-pipeline/verify_research_snapshot.py` (writes the current receipt at the root; the metadata mirror is synchronized by this refresh) |
| Canonical source index (root; metadata copies are mirrors) | `research_source_manifest.json`, `research_source_sections.jsonl`, `research_source_chunks.jsonl`, `research_source_vectors.{npy,json}` at the repo root |
| Catalog appliers | `experiments/rule30/catalog_*.py` (e.g. `catalog_dhs_*.py`, `catalog_frs_finite_row_sustain.py`) |
| Lean | `experiments/rule30/Rule30P1Reduction.lean`, `Rule30ResearchReduction.lean`, `Rule30ZeroTail.lean`; `formal-barriers/Rule30{DrivenLHP,DrivenLHPRate,PinIdentity,ShiftLemma}.lean`; `formalize-the-reduction-chain/Rule30{AlternatingTraceBridge,P2Bridge}.lean`; `additive-width-growth/Rule30BoundaryRetraction.lean` |
| Period-two thread | `experiments/rule30/p1-period2-invariant/` (and `uc/r1-*/`), `r1-zero-set-attack/`, `p1-seam-cegis/`, `ladder/` |
| Period four and residual words | `experiments/rule30/safe-invariant/`, `entry-descent/`, `bare-wall-return/`, `driven-halfline-settling/`, `finite-row-sustain/`, `reset-return-composition/` |
| Left half-plane, Hankel | `experiments/rule30/left-diagonal-family/`, `hankel-lift/`, `local-manifold-coordinates/` |
| Capacity | `experiments/rule30/a-bound-at-every-capacity/`, `cap18-idx15-group-extension/`, `cap18-idx34-*/` |
| Documents | `docs/rule30/RESULTS-p1`, `RESULTS-p2`, `RESULTS-p3`, `RESULTS-r1`, `RESULTS-other`, `RESULTS-followup`, `REFERENCE`, `REFUTATION`, `AUDIT` |

Chain, from `<repo>`, in this order (`.atlas29-contract.md`):

```sh
uv run --offline --no-project python scripts/research-pipeline/build_source_index.py --allow-dirty
uv run --offline scripts/research-pipeline/build_embeddings.py
uv run --offline --no-project python scripts/research-pipeline/build_research_atlas.py --write-db
```

Then the proof atlas, which nothing above writes:

```sh
cd rule30-proof-atlas
uv run --offline --no-project python build/1-build-base.py
uv run --offline --no-project python build/2-enrich.py
cd <repo>
uv run --offline --no-project python scripts/research-pipeline/inline_proof_atlas.py
uv run --offline --no-project --with numpy python scripts/research-pipeline/verify_research_snapshot.py
```

The snapshot verifier now checks proof-atlas record IDs and database hash as well as every source-document/section entry. A successful fingerprint check still does not independently replay the mathematical certificates.

---

# Third-party literature and cross-field connections

Covers every external work the tree has read, cited, verified or rejected, from `docs/references/` (including the 22-file sweep of 2026-10-04, summarised in its own subsection below), `docs/rule30/LITERATURE-CONNECTIONS.md`, the REFERENCE checks and notes, the three paper bibliographies and `rule30-proof-atlas/atlas-data.json`.
Verification policy: 25 references in eight clusters were checked against primary sources on 2026-09-17 (`citation-verification-2026-09-17.json`) and carry their verdicts verbatim (confirmed, confirmed-with-correction, refuted, body-unreachable, not-found); the three PDFs on disk were read 2026-09-17 and title pages re-read 2026-10-04; everything else carries the sweep's tag (read = statement seen in the source; abstract = abstract or secondary page only; memory = not re-verified online) and was checked only to the extent its tag states (source text or abstract page), with no recorded verdict; fuel-instrument and venue citations are retrieval reports, re-verified only where the 2026-09-05 corrections say so.
No lead is a result about Rule 30 unless a catalog record id is attached; the cited authors claim nothing about the lone seed, the pinned half-line or the prize problems. Each work is cited in full once, then as "Author Year".

## Load-bearing external theorems

| Citation | Statement used | Records | Verification |
|---|---|---|---|
| E. Jen, "Global Properties of Cellular Automata", J. Stat. Phys. 43(1-2):219-242 (1986), doi 10.1007/BF01010579 | Thm 4: columns of a range [-d,0] CA from a rightful row are eventually periodic; so Rule 30's left diagonals are eventually periodic with power-of-two period. | `r30-ldf-left-diagonal-reset-law`, `269928fd7f63d4c8`, `0c546ee4186754be` | PDF on disk; attribution confirmed via Rowland 2006 p.256. "Silent on density." |
| E. Jen, "Aperiodicity in One-Dimensional Cellular Automata", Physica D 45(1-3):3-18 (1990), doi 10.1016/0167-2789(90)90169-P | Prop. 3: from a single black cell, no two adjacent cells have a periodic colour sequence. | `269928fd7f63d4c8`, `1e94f4a19d667bd1`, `12196b62c8d5d083`, `c6667219e870b37c`, `b73d29804e858707` | Read; in all three bibliographies. |
| J. Kopra, "Rapid Left Expansivity, a Commonality Between Wolfram's Rule 30 and Powers of p/q", Theoret. Comput. Sci. 946 (2023) 113668, doi 10.1016/j.tcs.2022.12.018, arXiv:2202.13809 | Thm 3.5: "If F is rapidly left expansive with width w and x in L_0(Sigma), then `Tr_[i,i+w-1](x)` is not eventually periodic for any i." Cor. 3.7 = Jen 1990 Prop. 3. Problem 3.10: width 1. Lemma 4.2: a column repetition past a linear threshold forces eventual periodicity. | `3ad1535539e7cb73`, `73a5bb062873a7de`, `b73d29804e858707`, `1e94f4a19d667bd1`, `ab4fb85228a87e88`, `r30-rsm-eventually-periodic-traces-safe`, `r30-gap-pin-biconditional-eventually-periodic`, `r30-prs-left-finite-adjacent-period-obstruction` | Read verbatim. OpenAlex W4312082518 cited_by 0 on 2026-09-17; no successor search before 2027. |
| J. Kopra, "Cellular Automata with Complicated Dynamics", PhD thesis, Univ. Turku (2019), urn.fi/URN:ISBN:978-952-12-3891-8; J. Kopra, "On the Trace Subshifts of Fractional Multiplication Automata", TCS 851 (2021), arXiv:2005.05112 | Problem 3.1.13 "Is W30 regular?". 2021: Def 1.6 synchronizing word; Thm 3.18 Xi_{p/q} ∩ Sigma_p^Z not sofic; Cor 3.19; Thm 3.21 not synchronizing; Thm 4.3 a sofic shift with the same complexity function exists. | none | Read. |
| E. S. Rowland, "Local Nested Structure in Rule 30", Complex Systems 16(3):239-258 (2006), doi 10.25088/ComplexSystems.16.3.239 | Lemma 2 (p.245): for a right bijective rule, periodic columns m-d..m-1 force column m periodic with period dividing l(k)·lcm(...); 2^a is the k=2 case in the proof of Thm 1 (p.246). Prop. 2 (p.256) is the NKS p.871 doubling criterion. | `147273845465ea08`, `acd26b6e17e5e750`, `9f39a8e04423632f`, `2dc5e28f4411f6ae`, `0c546ee4186754be` | Lemma 2 use: confirmed-with-correction (cite with the proof of Thm 1; "from any rightful row" overstates). Prop. 2 use: refuted (the fact is Jen 1986 Thm 4). |
| G. A. Hedlund (1969), balance theorem | Surjective CA preserve uniform Bernoulli; Rule 30 has at most 4 preimages per configuration. | `64af1a039f9f5876`, `r30-frng-not-uniquely-ergodic`, `d9f6ae5b5a5d7e2f`, `00f6ba1f75d06be2` | Primary not fetched; confirmed via Taati 2018 §2.4 and Kůrka's survey Thm 12. |
| Morse-Hedlund theorem | Eventually periodic iff p(n) bounded iff some p(n) <= n. | `31efc53c3c3878d9`, `a61b9c6df7819df3` | Catalog statement. |
| W. Meier, O. Staffelbach, "Analysis of Pseudo Random Sequences Generated by Cellular Automata", EUROCRYPT '91, LNCS 547:186-199, doi 10.1007/3-540-46416-6_17 | Table 2 (p.193): N = 300, log2(mean trials) = 18.1 "effective key size" at δ = 0.27, not 0.5. "Entropy" and "rule 30" never occur. | `f0cff3e99eb35dc9`, `4df598efc9aa5d84`, `f0f0085940347bcd`, `r30-tgc-walsh-product-fiber-probability`, `r30-frng-algebraic-immunity-values` | confirmed-with-correction; "18.1 bits of entropy at probability 1/2" safe_to_cite false; "0.121 bit per cell" is the tree's arithmetic. |
| J. Spencer, "Cellular Automata in Cryptographic Random Generators", M.S. thesis, DePaul Univ. (2013), arXiv:1306.3546 | §2.2 restates Meier-Staffelbach 1991 with the wrong δ; Prop. 2.1; Alg. 3.1 inversion in Θ(n). | `r30-characteristic-zero-basin-period-spectrum` | confirmed as to sections; not the authority for 18.1. |
| B. Lindström, "On the Vector Representations of Induced Matroids", BLMS (1973); I. Gessel, G. Viennot, "Binomial Determinants, Paths, and Hook Length Formulae", Adv. Math. (1985) | LGV lemma over F_2. | `r30-hl-lgv-hankel-minor` | Checked against the abstract; standard. |
| G. Christol, T. Kamae, M. Mendès France, G. Rauzy, "Suites algébriques, automates et substitutions", BSMF (1980); Eilenberg; Kronecker | Algebraic over F_2(x) iff 2-automatic iff finite 2-kernel; rational iff eventually periodic. | `r30-aut-ore-ladder-equivalences`, `0290d949583c4260`, `b512e4e464d50df1`, `6f5c92ad37d87b67`, `6546acd5619c9050` | Standard; trap: Frobenius dilation is not Cartier decimation. |
| Cobham (no year recorded) | k-automatic implies p(n) = O(n). | `2eb38b188f830145`, `0024705143bb96cf`, `r30-arm6-kernel-bounds-match-bernoulli-null` | Catalog statement. |
| E. Rowland, R. Yassawi, "A characterization of p-automatic sequences as columns of linear cellular automata", Adv. Appl. Math. 63 (2015) 68-89, doi 10.1016/j.aam.2014.10.002, arXiv:1209.6008 | Thm 1.1: p-automatic iff a column of a linear CA with memory from an eventually periodic configuration. | `r30-aut-rowland-yassawi-nontransfer` | Read. |
| J. Kari, S. Taati, "Statistical Mechanics of Surjective Cellular Automata", J. Stat. Phys. 160(5):1198-1243 (2015), doi 10.1007/s10955-015-1281-2, arXiv:1311.2319v3 | Transposes need surjective CA on mixing SFTs. Thm 52: locally conserved observables of Phi and Phi^T correspond bijectively. Thm 47: strongly transitive CA conserve no non-trivial Hamiltonian. Cor 53: reversible with positively expansive transpose, no local law. Cor 54: uniform Bernoulli the only invariant Gibbs measure. Ex. 55 (not 49) applies them. | `r30-second-order-lift-pair-image-sft`, `r30-markov-gibbs-all-order-rigidity`, `r30-exponential-gibbs-rigidity` | Six uses confirmed or confirmed-with-correction (Thm 47 owed to Formenti-Kari-Taati 2011 Thm 5); "Corollary 46 is the journal number" refuted (arXiv v1's). Cite v3 numbers. No hypothesis reaches Rule 30. |
| E. Formenti, J. Kari, S. Taati, "On the hierarchy of conservation laws in a cellular automaton", Natural Computing 10(4):1275-1294 (2011), doi 10.1007/s11047-010-9222-0 | Thm 2 decision procedure; Cor 3 positively expansive CA have no real-valued law; Ex. 2 Rule 150 has a Z_2-valued law and no real one. No rule number appears. | scopes `RESULTS-additive-conservation-probe.md` | PDF read in full. |
| J.-C. Ban, C.-H. Chang, T.-J. Chen, M.-S. Lin, "The complexity of permutive cellular automata" (NCTS preprint 2009; PDF on disk) | Entropy formulas for permutive CA; "permutive" there needs one-sided dependence, which Rule 30 fails; Cor 3.6 assumes strong transitivity. | none: "Do not cite Ban et al. for Rule 30" | PDF read. |
| S. Taati, "Statistical Equilibrium in Deterministic Cellular Automata", Springer ECC 27 (2018) 145-164, doi 10.1007/978-3-319-65558-1_11, arXiv:1505.06464v1 | §2.4: left-permutative, onto, at most 4 preimages; randomisation open; two-sided shift only. | `r30-frng-not-uniquely-ergodic`, `r30-noise-potential-p2-restatement-scope` | confirmed (cite "arXiv:1505.06464v1, Section 2.4"). |
| E. Jen, "Enumeration of Preimages in Cellular Automata", Complex Systems 3 (1989) 421-456 | §4 Case a (pp.434-435): every finite word has exactly 4 one-step Rule 30 preimages. | `r30-tgc-four-preimages-full-output-language` | confirmed (no numbered statement). |
| R. D. Beer, "Computing aggregate properties of preimages for 2D cellular automata", Chaos 27:111104 (2017), doi 10.1063/1.5006143, arXiv:1711.04563 | Row-by-row preimage aggregation for one target; no spectral content. | none | confirmed-with-correction. |
| Lucas (1878); Kummer (1852); S. Wolfram, "Statistical Mechanics of Cellular Automata", Rev. Mod. Phys. 55(3):601-644 (1983), doi 10.1103/RevModPhys.55.601; O. Martin, A. Odlyzko, S. Wolfram, "Algebraic properties of cellular automata", Comm. Math. Phys. 93 (1984) | Rule 90 = Pascal mod 2; parity by bit-submask. | `02032172c37a2e86`, `c75c29411425d11e`, `2354328d7b89626b`, `18b14bdeccc9c802`, `1fc8d8bf03a76d4e`, `4f5660f6cde08538`, `5d391de76d189660`, `a64cfdfc708869b7`, `c69ead86d3578b8d` | Atlas externals; standard. |
| P. Kůrka, "Languages, Equicontinuity and Attractors in Cellular Automata", Ergodic Theory Dynam. Systems 17(2):417-433 (1997), doi 10.1017/S014338579706985X | Full shift: not sensitive iff r-blocking word iff E_F nonempty. | none | confirmed-with-correction: body not reached, verified from Kůrka's survey; cite no internal number; pinned half-line in no source. |
| F. Blanchard, P. Tisseur, "Some Properties of Cellular Automata with Equicontinuity Points", Ann. IHP Prob. Stat. 36(5):569-582 (2000), arXiv:math/0312137; R. H. Gilman, "Classes of linear automata", ETDS 7(1):105-118 (1987) | §2.2 blocking-word definition; Prop 2.1 credited to Kůrka alone. Gilman Prop. 3.4(v): same content in behaviour-set language. | none | "Due to Kůrka and Gilman": refuted. Gilman: confirmed-with-correction (no blocking word defined; "linear" means one-dimensional). |
| M.-P. Béal, F. Mignosi, A. Restivo, "Minimal forbidden words and symbolic dynamics", STACS 96, LNCS 1046:555-566, doi 10.1007/3-540-60922-9_45; M. Crochemore, F. Mignosi, A. Restivo, "Automata and forbidden words", IPL 67(3):111-117 (1998), doi 10.1016/S0020-0190(98)00104-5 | Prop. 1: factorial L in Rat(A*) iff MF(L) in Rat(A*). | none | Béal 1996 confirmed (a reformulation; infinite MF does not imply non-sofic). Crochemore 1998 body-unreachable. |
| R. Pavlov, "On entropy and intrinsic ergodicity of coded subshifts", Proc. AMS 148(11):4717-4731 (2020), doi 10.1090/proc/15145, arXiv:1803.05966; F. Blanchard, G. Hansel, "Systèmes codés", TCS 44(1):17-49 (1986); D. Lind, B. Marcus, An Introduction to Symbolic Dynamics and Coding, CUP (1995) §3.3 | Thm 1.8: f_C(alpha) > 1 and unique decomposition give h(X_C) > alpha. "C ⊂ L(X) implies X_C ⊂ X" is false. | none | Pavlov confirmed-with-correction (cite Thm 1.8, not 1.3; a synchronizing word buys the inclusion). Blanchard-Hansel body-unreachable. Lind-Marcus not-found (no definition number). |
| J. Cervelle, E. Formenti, P. Guillon, "Sofic Trace Subshift of a Cellular Automaton", CiE 2007, LNCS 4497:152-161, doi 10.1007/978-3-540-73001-9_16, arXiv:math/0703241; same authors, "Ultimate Traces of Cellular Automata", STACS 2010, LIPIcs 5:155-166, doi 10.4230/LIPIcs.STACS.2010.2451, arXiv:1001.0251 | Thm 5.6: any nontrivial trace property stable under ultimate coincidence is undecidable, soficness included. | none | 2007 read; Thm 5.6 memory. |
| T. Neary, D. Woods, "P-completeness of cellular automaton Rule 110", ICALP 2006, LNCS 4051:132-143, doi 10.1007/11786986_13 | Rule 110 prediction is P-complete. | none (PATH.md: "PROVED but wrong quantifier") | abstract. |
| D. Griffeath, C. Moore, "Life Without Death is P-complete", Complex Systems 10:437-447 (1996); C. Moore, "Quasi-Linear Cellular Automata", Physica D 103:100-132 (1997), arXiv:adap-org/9701001; C. Moore, "Predicting Non-linear Cellular Automata Quickly by Decomposing Them into Linear Ones", Physica D 111:27-41 (1998), arXiv:patt-sol/9701008 | "The long-term behavior of initial conditions with a periodic background is undecidable." Solvable-group CA predicted in parallel time log t. | none | abstract / Sec. 1. |
| J. Kari, "The Nilpotency Problem of One-Dimensional Cellular Automata", SIAM J. Comput. 21(3):571-586 (1992); J. Kari, N. Ollinger, "Periodicity and Immortality in Reversible Computing", MFCS 2008, LNCS 5162:419-430, doi 10.1007/978-3-540-85238-4_34; V. Blondel, J. Cassaigne, C. Nichitiu, TCS 289:573-590 (2002) | Nilpotency of 1D CA, periodicity of reversible TMs and immortality of reversible counter machines are undecidable. | none | abstract / memory. |
| J. L. Massey, "Shift-Register Synthesis and BCH Decoding", IEEE Trans. Inf. Theory (1969) | Linear complexity = GF(2) Hankel rank. | `ea4c789fd2294772`, `7a656f9e4beb60b0`, `r30-a18-bm-profile-extends-ceiling-to-2e18`, `r30-billion-battery-bm-and-correlation-1e9`, `r30-bm-deviation-statistic-is-integer-indicator` | Checked against the abstract; standard. |
| V. S. Anashin, "Uniformly Distributed Sequences of p-adic Integers" (2002) | 1-Lipschitz 2-adic map ergodic iff a single 2^k-cycle for every k. | `r30-ana-comoving-lipschitz-frame`, `r30-ana-not-anashin-ergodic`, `r30-ana-odometer-diagonal-counterexample`, `r30-ana-anashin-object-nonseparating`, `r30-ana-bounded-index-encoding-iff-p1-false` | Checked against the abstract; arm KILLED. |
| Bibliography-only: S. Wolfram, "Cryptography with cellular automata", CRYPTO '85, 429-432; S. Wolfram, A New Kind of Science (2002); D. A. Lind, "Applications of ergodic theory and sofic systems to cellular automata", Physica D 10(1-2):36-44 (1984); B. Voorhees, "Predecessor States for Certain Cellular Automata Evolutions", CMP 117(3):431-439 (1988), doi 10.1007/BF01223374; A. Gajardo, V. Nesme, G. Theyssier, "Pre-Expansivity in Cellular Automata", TCS 816:37-66 (2020), doi 10.1016/j.tcs.2019.10.034, arXiv:1603.07215; S. Wolfram, "Announcing the Rule 30 Prizes" (2019) | NKS p.871: left-edge doublings at depths 3, 8, 29, 400, 87867, >2.1e9; p.1097: at most t^2 Nands with copies. | `r30-ldf-left-diagonal-reset-law` | NKS p.1097 read. |

## Cellular-automata theory

| Rank | Lead | Citation | Offers | Target | Status |
|---|---|---|---|---|---|
| 1 | Blocking words name the shield | Kůrka 1997; Blanchard-Tisseur 2000 | A shield is a one-sided blocking word of the driven half-line; the dichotomy splits seeds into shielded and sensitive. | settling | open; analogy |
| 2 | Non-uniform CA | "Nilpotency and periodic points in non-uniform cellular automata", Acta Informatica (2020), doi 10.1007/s00236-020-00390-7 (authors not captured); A. Dennunzio, E. Formenti, J. Provillard, Inf. Comput. 215 (2012) 32-46 (memory) | The pinned system is a NUCA with an eventually periodic rule distribution; periodic-point section unread. | settling | open |
| 3 | Nilpotency on subshifts | P. Guillon, G. Richard, MFCS 2008, LNCS 5162:375-386; V. Salo, EPTCS 90:86-96 (2012), arXiv:1205.6714 (abstract) | If Y' (demands that are wall traces) is G'-invariant and asymptotically nilpotent, a uniform bound contradicts shift-invariance. | PT2 | open |
| 4 | Conservation laws, lifts | Kari-Taati 2015; Formenti-Kari-Taati 2011; T. Hattori, S. Takesue, Physica D 49 (1991); N. Boccara, H. Fuks, J. Phys. A 31 (1998); M. Pivato, Nonlinearity 15 (2002) | No additive density through width 12; 30R centre identically one; G' no transpose; group-valued laws open. | conservation | used (negative) |
| 5 | Preimage counting | Jen 1989; Taati 2018; Beer 2017; K. Sutner, Complex Systems (content.wolfram.com 05-1-3.pdf) | 4-to-1 two-sided; the wall trace conjugates the zero-wall step to the full one-sided 2-shift (`r30-s3-wall-trace-full-shift-conjugacy`). | fibres | used |
| 6 | Directional Lyapunov exponents | M. Courbage, B. Kaminski, J. Stat. Phys. (2006), doi 10.1007/s10955-006-9172-1, arXiv:nlin/0603058 (read); M. Shereshevsky, J. Nonlinear Sci. 2:1-8 (1992) | Column exponent = 1 for left-permutive rules; the entropy bound 2 log 2 is vacuous. | column dynamics | dead end |
| 7 | Boolean Jacobians | F. Bagnoli, R. Rechtman, S. Ruffo, Phys. Lett. A 172:34 (1992), arXiv:cond-mat/9811159 (read) | A shield is where every derivative path to the wall vanishes; no Rule 30 number given. | shield | open |

Dead ends (do not recheck):
- Moore arXiv:cond-mat/9701118, Moore-Nordahl arXiv:comp-gas/9704001: d >= 2; no P-completeness or NC result for any ECA but 110.
- Sutner JCA 4(3) (2009), Finkel arXiv:0903.4615: phase-space properties, not a column.
- Bagnoli-Dridi-Fates arXiv:2504.03691: the only SAT work on Rule 30, n <= 50.
- Sutner JCSS 50(1):87-97 (1995): CAPTCHA, unverified.
- Milnor, Complex Systems 2(3):357-385 (1988): no rule number; no published directional entropy for Rule 30.
- Blanchard-Maass, Israel J. Math. 99 (1997) 149-174: positive expansivity does not apply.
- Rule 30R lift: KILLED BY PROOF; OpenAlex "second order cellular automata" 15 works, none on Rule 30.
- Not searched (memory): Kari-Lukkarila; Jen, "Cylindrical cellular automata", CMP 118 (1988); Toffoli-Margolus boundaries; normal-number results for CA columns.
- Wikipedia "Rule 30": no Lyapunov sentence; lambda_L ~ 0.24 attribution fabricated; 0.2428 rests on an NKS note (Wolfram 1986 RSG PDF unfetchable).

## Symbolic dynamics and ergodic theory

| Rank | Lead | Citation | Offers | Target | Status |
|---|---|---|---|---|---|
| 1 | Projective subdynamics | R. Pavlov, M. Schraudner, Trans. AMS 367 (2015) 3371-3421 (pp.1-4 read; PDF on disk) | A "simple condition" on zero-entropy sofic shifts is necessary on R if sofic with h = 0; "no universal period" not read in the paper. | soficity of R | open |
| 2 | Non-soficity by pumping | Kopra 2021 Thm 3.18; J. Jalonen, J. Kari, AUTOMATA 2018, LNCS 10875:57-71, Prop 6 | Missing: a Lemma 3.14 analogue certifying realization from finite trace words. | Kopra 3.1.13 | open |
| 3 | Sofic traces of expansive CA | Jalonen-Kari 2018 Thm 2 | Soficness under a "left-extension property"; test the mirrored hypothesis. | soficity of R | open |
| 4 | Expansive subdynamics | M. Boyle, D. Lind, Trans. AMS 349 (1997) 55-102 (read); V. Cyr, J. Franks, B. Kra, arXiv:1610.07923, Trans. AMS 371 (2019, memory) | Inferred, in no source: left-tilted lines expansive, the vertical not; (PT2) asks for periodicity along a nonexpansive direction. | framing | inspiration |
| 5 | Follower sets, rationality | Lind-Marcus 1995 Thm 3.2.10 (memory); Kůrka survey Thm 52; F. Blanchard, A. Maass, Israel J. Math. 99 (1997) 149-174 | Kopra 2021 Thm 4.3 and Cervelle-Formenti-Guillon 2010 Thm 5.6 make plateaus non-evidence: "stop soficity-from-data attempts". | soficity of R | settled |
| 6 | Diagonal facts | Rowland 2006; Jen 1986 | Right diagonals pure, left eventual; "cite, do not re-prove". | diagonals | used |
| 7 | Invariant measures | Hedlund 1969; Kari-Taati 2015; Kůrka-Maass; L. Boyer, M. Delacourt, V. Poupet, M. Sablik, G. Theyssier, arXiv:1309.6730 | Ensemble theorems "cannot simply be applied to the singleton point mass"; Sigma^0_3-hardness of mu-limit sets is not evidence that P2 is undecidable. | P2 | used (negative) |

Dead ends (do not recheck):
- Pavlov-Schraudner 2015: realizability of R imposes no constraint; non-sofic case "postponed".
- Salo arXiv:1605.09623: finite-support traces only; R contains (00001)^inf.
- Guillon-Zinoviadis, CiE 2012, LNCS 7318:253-263: CA entropies, nothing on a driven half-line.
- Boundary-driven trace languages: two searches, no literature.
- OpenAlex `cites:W4319452436` wrong id; arXiv:1611.05966 is supersymmetry; Guillon-Richard 2008 page gives no abstract.
- Vere-Jones, LLL, random SFTs, directional entropy: prior verdicts stand.
- Devaney chaos of Rule 30: bears on neither P1 nor P2.

## Combinatorics on words and automata

R: 4,189 minimal forbidden factors through length 60, h(X_60) = 0.124 bits.

| Rank | Lead | Citation | Offers | Target | Status |
|---|---|---|---|---|---|
| 1 | Antidictionary regularity | Béal 1996; Crochemore 1998; G. Fici, slides (2013) | Regular inference on MF words to length 60, checked by the SAT oracle. | soficity of R | open |
| 2 | Bispecial factors | J. Cassaigne, Bull. Belg. Math. Soc. 4(1):67-88 (1997) (read); F. Mignosi, A. Restivo, M. Sciortino, TCS 273:99-117 (2002), via N. Rampersad, J. Wiebe, arXiv:2309.07070 | Inferred #MF_{n+2} = B(n) - (s(n+1) - s(n)); audit against p_R(n). | soficity / h(R) | open |
| 3 | Cluster method | J. Noonan, D. Zeilberger, arXiv:math/9806036 (abstract); A. M. Shur, arXiv:1009.4415v2 (read) | Rational g.f. of X_60; extrapolate h(X_k); recurrence test on the NKS width-2 counts. | h(R) | open |
| 4 | Two-sided bounds | Shur, DLT 2009, LNCS 5583:466-477; TCS 411 (2010) 3209-3223; CSR 2008, LNCS 5010:289-301 (abstracts) | Needs a shape theorem for long MF words; zero entropy is not certifiable from finite data. | h(R) | open |
| 5 | Synchronizing words | Kopra 2021 Def 1.6; Blanchard-Hansel 1986; Pavlov 2020 | If m synchronizes R, h(R) >= log lambda_N computably. | h(R) | open |
| 6 | Automaticity floor | Rowland-Yassawi 2015; Christol 1980 | 2-kernel counts match a Bernoulli null (`r30-arm6-kernel-bounds-match-bernoulli-null`). | P1/P3 | used (null) |

Dead ends (do not recheck):
- Balogh-Bollobás, RAIRO-ITA 39(1):49-66 (2005): nothing on the exponential side.
- Mignosi-Restivo-Sciortino 2002, Béal AAM 2000, Shur bodies: unobtainable 2026-09-17.
- arXiv:1303.6570: withdrawn; use arXiv:2509.04122 for the synchronizing-word definition.
- Follower-set plateaus to length 60: not evidence (Kopra 2021 Thm 4.3).

## Cryptanalysis and Boolean-function algebra

| Rank | Lead | Citation | Offers | Target | Status |
|---|---|---|---|---|---|
| 1 | State recovery | Meier-Staffelbach 1991 | Their attack is the (PT2) decomposition; compare trace-fibre entropy with their per-cell figure (0.121 vs 0.124 is the tree's inference). | PT2 | used; measurement open |
| 2 | Gröbner basis | V. V. Kornyak, "Structural and Symmetry Analysis of Discrete Dynamical Systems", arXiv:1006.1754 (2010) §3.2.2 (read) | Basis {qr+s+r+q+p, qs+pq+q, rs+pr+r}: affine whenever q or r is 1; elimination ideals would certify the affine window (through column -7, cubic by -15). | affine window | open |
| 3 | Best affine approximation | C. K. Koç, A. M. Apohan, IEE Proc. Comput. Digit. Tech. 144(5):279-284 (1997), doi 10.1049/ip-cdt:19971518 (via Mariot 2024) | Failure set = complement of the hard-core domain. | affine window | open |
| 4 | Cryptographic profiles | L. Mariot, AUTOMATA 2024, doi 10.1007/978-3-031-65887-7_3, arXiv:2405.02875 (read); E. Formenti, K. Imai, B. Martin, J.-B. Yunes, LNCS 8808 (2014) 56-70, doi 10.1007/978-3-319-13350-8_5 (abstract) | Nonlinearity is tabulated for the local rule only; compute it for trace versus demand coordinates. | PT2 invariant | open |
| 5 | Degree of iterates | C. Boura, A. Canteaut, IEEE Trans. Inf. Theory 59(1):691-702 (2013) (abstract) | deg(G∘F) <= n - (n - deg G)/deg(F^{-1}); predicts slow degree growth. | degree ceiling | open |
| 6 | Binomial-Lucas lifting | T. Nersissian, Wolfram Cloud obj/b04b6551-fecf-465d-b02d-63d95abd751c; Wolfram Community 3647733 (not peer reviewed) | Integer lift s' = p + (q+r-qr) - 2p(q+r-qr); "keep overlaps". Log-query claim refuted: `a64cfdfc708869b7`, `a8747a6539575fc7`, `r30-bco-nersissian-no-log-center-bit`. | P3 | refuted / inspiration |
| 7 | Distinguisher batteries | Massey 1969 | BM profile random-like to 2^25; correlation test INCONCLUSIVE (`r30-billion-battery-bm-and-correlation-1e9`); none at T <= 2^21 (`r30-a18-cryptanalytic-battery-no-distinguisher-at-2e21`). | P1 null | used |

Dead ends (do not recheck):
- Algebraic immunity of iterates: no literature; local AI = 2 maximal; AI(f_t) = 3, 3, 4, 5, 6, 6 at t = 3..8 (`r30-frng-algebraic-immunity-values`).
- Gröbner/XL attacks: none beyond Kornyak 2010; ePrint 2024/347 targets arithmetisation primitives.
- Chan-López, Martín-Ruiz arXiv:2604.00165 v3: Prop 3 is Rule 22; only epsilon(m) ~ m^1.11 concerns Rule 30; disclaims any prize claim; Mersenne-index deviation not followed.
- Guan-Wang, Complex Systems 20(1) (2011): no algebra.
- Hartman-Heule et al., EJC 20(3) P16 (2013); Beer arXiv:2210.07837; Warne, Complex Systems 22(4): Life or generic.
- Koç-Apohan 1997 primary, Wolfram AAM 1986: unobtainable; Meier-Staffelbach 1991 has no distinguisher claim.
- Sipper-Tomassini (1996): N parallel columns, not the centre column (authors' caveat).
- Hecht ia.cr/2021/672: not followed.

## Computational and circuit complexity

| Rank | Lead | Citation | Offers | Target | Status |
|---|---|---|---|---|---|
| 1 | Blocking word = shield | Kůrka 1997; Blanchard-Tisseur 2000 | See above. | settling | open |
| 2 | ECA prediction complexity | Neary-Woods 2006 | P-completeness refutes polylog-parallel prediction, says nothing about the Pi_1 statement (PT2). | P3 | used |
| 3 | Sublinear prediction | Moore 1997, 1998 | Problem 3 = is Rule 30 quasi-linear; check G for a quasidirect-product decomposition. | P3 | open |
| 4 | Periodic background | Griffeath-Moore 1996 | The certificate must be an inductive invariant, never a bounded simulation. | PT2 | used |
| 5 | Repetition threshold | Kopra 2023 Lemma 4.2 | Instantiate N for w = 2; scan the 65,536 width-16 traces. | settling | open |
| 6 | Circuit size | NKS p.1097; M. Karchmer, R. Raz, A. Wigderson, Comput. Complexity 5:191-204 (1995) (memory) | O(t^2) gates, depth >= log2(2t+1); no superlogarithmic depth bound for any iterated ECA (KRW). Proposed: ANF of s(t,0), s(t,1), t <= 16. | P3 | weak open |
| 7 | "Shield" is taken | R. Bloem, B. Könighofer, R. Könighofer, C. Wang, "Shield Synthesis", TACAS 2015, LNCS 9035:533-548, doi 10.1007/978-3-662-46681-0_51 (abstract) | Gloss once as "one-sided blocking word (Kůrka), i.e. a safety-game trap". | naming | settled |

Dead ends (do not recheck):
- Natal, Al-saadi arXiv:2409.07065: O(n^2/log n) upper bound only.
- Kapytka arXiv:2604.01041, Cavagnetto 2011: no cell-value proof-complexity bound.
- Deva: three-row input-model filter; `r30-anf-degree-theorem-inert-for-p3`.
- Fuel/word-cost instrument, NOT PUBLISHED 2026-08-31, prior art: Bouras, Hanna, Petke, SSBSE 2025, LNCS 16228, doi 10.1007/978-3-032-24839-8_4 (perf cycles beat wall-clock by 5.1%; confirmed 2026-09-05; cite the 2026 year); Nethercote, Seward, "Valgrind", PLDI 2007; EIP-2565 (2020; EIP-198 is byte-granular); Albert, Arenas, Genaim, Puebla, Zanardini, ESOP 2007; Binder, Hulaas, ENTCS 2006; Chen, Revels arXiv:1608.04295; Curtsinger, Berger, ASPLOS 2013; Mytkowicz et al., ASPLOS 2009; Jin, Branke, IEEE TEC 9(3) 2005 (last two DOIs unconfirmed); AlgoTune arXiv:2507.15887 (closest). Twelve language-model code-evolution systems: FunSearch, AlphaEvolve arXiv:2506.13131, ShinkaEvolve arXiv:2509.19349, program-search, AlgoTune, Ishibashi-Yano-Oyamada arXiv:2605.15221, SATLUTION arXiv:2509.07367, AdaEvolve arXiv:2602.20133, CodeEvolve arXiv:2510.14150, EoH arXiv:2401.02051, ReEvo arXiv:2402.01145, Sakana CUDA Engineer (fix arXiv:2509.14279; the one documented failure). Surviving: `r30-fli-cost-model-granularity`. Rename to word cost.

## Statistical mechanics and quantum analogues

Frameworks needing unitarity in two directions fail at the first hypothesis.

| Rank | Lead | Citation | Offers | Target | Status |
|---|---|---|---|---|---|
| 1 | Space-like dynamics | K. Klobas, T. Prosen, SciPost Phys. Core 2, 010 (2020), doi 10.21468/SciPostPhysCore.2.2.010, arXiv:2004.01671 (abstract) | G is the one-sided space-dual automaton; growing MPS bond dimension would certify R non-sofic. | soficity of R | open |
| 2 | Space transfer matrix | K. Klobas, B. Bertini, L. Piroli, PRL 126, 160602 (2021), doi 10.1103/PhysRevLett.126.160602, arXiv:2012.12256 | MPOs "acting on the lattice in time and propagating in space"; a quench on a ring. Proposed: T_t for t = 8..24 against 0.124 bits. | h(R) | open; confirmed-with-correction ("transfer matrix in space" absent) |
| 3 | Lyapunov exponents | Courbage-Kaminski 2006 | Column exponent = 1, vacuous. | column dynamics | dead end |
| 4 | Decorrelator, profiles | Liu, Willsher, Bilitewski, Li, Smith, Christensen, Moessner, Knolle, PRB 103, 094109 (2021) (abstract); J. Baetens, J. Gravner, AUTOMATA 2014, arXiv:1509.06639 (abstract) | lambda(v) ~ mu (v - v_b)^beta for the stochastic Kauffman CA (method only); profiles by wall distance. | shield | open |
| 5 | Boundary-driven CA | T. Prosen, C. Mejía-Monasterio, J. Phys. A 49, 185003 (2016), doi 10.1088/1751-8113/49/18/185003, arXiv:1512.01385 (confirmed); J. W. P. Wilkinson, T. Prosen, J. P. Garrahan, PRE 105, 034124 (2022), doi 10.1103/PhysRevE.105.034124, arXiv:2110.15085 (confirmed); Prosen-Buča, J. Phys. A 50, 395002 (2017); Inoue-Takesue, J. Phys. A 51, 425001 (2018); Buča-Garrahan-Prosen-Vanicat, PRE 100, 020103(R) (2019) | Staggered RCA54/150; every drive is stochastic; "periodic boundary" means a ring; a deterministic periodic drive is treated for no rule. | PT2 | settled negative |

Dead ends (do not recheck):
- No published theorem that a periodically driven chaotic boundary cannot give a periodic response.
- Krylov complexity arXiv:2603.19359, arXiv:2303.12151: Koopman flows only.
- Dual-unitary circuits (Bertini-Kos-Prosen; arXiv:2312.12239, arXiv:2411.07783): need unitarity both ways.
- No space-evolution paper on Rule 30 in arXiv/APS (2026-09-17).
- Merbis, Bakker arXiv:2406.04895: full-operator MPO, Rule 30 type II.B, numerical; no bound against prediction algorithms.
- Rule 201 / Floquet-PXP, PRE 102, 062107 (2020): secondary-sourced only.

## P2 cross-science transfer

Dated 2026-09-10.

| Rank | Lead | Citation | Offers | Target | Status |
|---|---|---|---|---|---|
| 1 | Hypocoercivity | J. Dolbeault, C. Mouhot, C. Schmeiser, "Hypocoercivity for linear kinetic equations conserving mass", Trans. AMS 367(6):3807-3828 (2015), arXiv:1005.1495 §1.3 | Analogue: sum_s 2^{-s-1} D_{k,j+s} >= eta E_{k,j} - CN; the contrast kernel contains constant vectors; "do not silently subtract the unknown temporal mean". | spatial_current / matching | open (first) |
| 2 | Integral feedback | T.-M. Yi, Y. Huang, M. Simon, J. Doyle (PMC18287); C. Briat, A. Gupta, M. Khammash, doi 10.1016/j.cels.2016.01.004 | z_t = B(x^{t+1}) - B(x^t) + r_t; search a compensating observable Q. | spatial_current | open |
| 3 | Echo cancellation | D. Hayes, K. Khodjasteh, L. Viola, M. Biercuk, arXiv:1109.6002 | Opposite-sign pairs within R leaving U unmatched give prefix sums <= U + R; U_k + R_k = o(2^k) proves P2. | matching | open |
| 4 | Relaxation-enhancing flows | P. Constantin, A. Kiselev, L. Ryzhik, A. Zlatoš (Thms 1.2, 1.4) | The mean is preserved; assuming mean zero assumes P2. | spatial_current | diagnostic |
| 5 | Hyperuniformity | S. Torquato, F. H. Stillinger, Phys. Rev. E 68, 041113 (2003), doi 10.1103/PhysRevE.68.041113 | V = variance around the measured mean + m̄^2; keep both. | energy decay | diagnostic |
| 6 | Deterministic homogenization | D. Kelly, I. Melbourne (fast-slow limits) | Forcing assumed centred; "not the first theorem to try importing". | none | screened out |
| 7 | Normality, automaticity | Champernowne; Copeland-Erdős (1946); Bailey-Crandall; Mauduit-Rivat; Drmota-Müllner; Drappeau-Müllner, Acta Arith. 185, arXiv:1710.01091; Sarnak arXiv:1710.04039; Niederreiter-Winterhof | Each needs a hypothesis unproved for the singleton; automaticity would refute P3 and is a valid outcome. | P2 | open bridges |
| 8 | Linear-CA density | arXiv:2310.07167; Rowland-Yassawi, Canad. J. Math. (2020) | Controls; Rule 210's orbit equals Rule 90's (density zero). | controls | used |

Dead ends (do not recheck):
- 2026-09-09 search: no proof of convergence, of 1/2, or of bounds away from 0 and 1; no award.
- Wolfram 2019: not-P1 implies not-P3; not-P2 does NOT imply not-P3.
- Das arXiv:2207.13237: P1 preprint, unreviewed.
- Fradkin 2026, Zenodo 10.5281/zenodo.18838072, .18838239, .18865858, .19148341, .19187115: refuted `4f5660f6cde08538`, `d49e1b8ba0c2f2ef`.
- Topal 2026, Zenodo 10.5281/zenodo.21780750: refuted `6f5c92ad37d87b67`, `b512e4e464d50df1`.
- "Structural Reductions for Wolfram's Rule 30 Prize Problems" (Ikram OSF); ResearchGate "Bas-Zeta": unassessed or conditional.
- Wen, "A Billion Bits of the Center Column"; Brunnbauer (2019, brunni.de/findings30/); Rowland video (14 Aug 2026): not followed.
- Wolfram Community t/1802242: HTTP 503 on 2026-09-09.

## Boolean networks, termination, observability, p-adic and self-similar groups, power series

| Rank | Lead | Citation | Offers | Target | Status |
|---|---|---|---|---|---|
| 1 | Hankel rank | Christol 1980; Massey 1969 | Eventual periodicity iff rational C(z) iff finite Hankel rank. | `r30-hl-lgv-hankel-minor`, `r30-hl-divisor-profile-order-65`, `r30-hl-source-basis-congruence` | used; bound open |
| 2 | Path determinants | Lindström 1973; Gessel-Viennot 1985 | Defect recurrence over F_2; `path_determinant_audit.py`: captured in 15 steps for T=0, p=2; cancellation to t=60 for T=5, 10. | period two | partial |
| 3 | Boolean control networks | K. Zhang, L. Zhang, "Observability of Boolean Control Networks: A Unified Approach Based on Finite Automata", IEEE TAC (2016) | No orbit pair at shift p stays indistinguishable at coordinate 0. | framing | inspiration |
| 4 | Termination | N. Dershowitz, Z. Manna, "Proving Termination with Multiset Orderings", CACM (1979); A. Podelski, A. Rybalchenko, "Transition Invariants", LICS (2004) | Transitive closure covered by finitely many well-founded relations. | potential / mortality | inspiration |
| 5 | p-adic, self-similar groups | Anashin 2002; R. Grigorchuk et al., "Self-Similar Groups, Automatic Sequences, and Unitriangular Representations" (2016) | The adding machine's lowest bit alternates while the state never repeats; extract the section. | P1 | used (negative) |
| 6 | Wave observability | C. Bardos, G. Lebeau, J. Rauch, SIAM (1992) | Over F_2 intersection does not guarantee observation. | framing | inspiration |
| 7 | Neural termination | M. Giacobbe, D. Kroening, J. Parsert, arXiv:2102.03824 | Learn-then-verify precedent. | potential | inspiration |

Dead ends (do not recheck):
- Scalar resets, Rule 210 conjugacy: catastrophic cancellation.
- Fifteen bounded-summary mechanisms (CROSS-ARCHIVE §1): the block monoid is free on three generators.
- Stationary spatial energy (NOTE-ml §3): superharmonic h is constant.
- Phase-dependent scan weights (Farkas); window families through width three: no uniform repeat rate.

## OEIS sequences

Historical candidate triage: 2026-09-25. Live source/definition audit:
2026-10-18, covering 42 OEIS records, including the unrelated 2D
Rule 30 naming collision. The [audit and reproducible checks](experiments/rule30/oeis-research-audit-20261018/RESULTS.md)
retain official raw snapshots, retrieval versions and hashes. No OEIS edit
or new prize-problem theorem follows from this audit.
The [companion diagonal/preimage report](experiments/rule30/oeis-research-audit-20261018/DIAGONALS-AND-PREIMAGES.md)
adds thirteen records and an all-width finite-preimage transfer-matrix
certificate, independently reviewed on 2026-10-18. Its half-line interpretation is
separate from the September generating-function identity below.
The [closed left-edge certificate](experiments/rule30/oeis-research-audit-20261018/XOR-LEFT-EDGE.md)
also proves A327972's leading-bit conjecture at every n>=2, preserving
its original attribution. This is a moving-edge statement, not a
fixed-center nonperiodicity result.

The [deeper source and transfer audit](experiments/rule30/oeis-deep-audit-20261018/README.md)
follows thirteen further Rule 30 records, five Hankel comparators and fifteen
word-complexity/return comparators to their primary sources. It establishes
three scoped controls in the catalog, without closing a prize problem:

- **The actual half-row has a missing input.** For `Q_n=A110240(n)>>n`,
  `Q_(n+1)=H(Q_n) XOR ((1-c_n)*b_n)`, with
  `H(q)=(q OR 2q) XOR(q>>1)`, `c_n=x(n,0)`, `b_n=x(n,1)`.
  A074890 iterates H without this feedback; the singleton first differs
  at time 11. Counting inverse fibers of H does not restrict the forced
  input supplied by the right half-plane.
- **The inverse counter is not a forward congruence.** Width-eight rows
  193 and 207 have the same fourteen-state observer and current boundary
  bit, but opposite next boundary bits and different successor observers.
  The all-width A078044 counting theorem remains valid; interpreting its
  scanner as a forward invariant fails even on finite-image rows.
- **Perfect Hankel rank can be manufactured.** The published apwenian
  selector completion gives full rank at every order for any binary input,
  while preserving automaticity and existence of uniform sublinear queries.
  A constant input already produces an aperiodic completion. An actual-moment
  rank comparison is essential; no rational correction or bounded-rank error
  for the Rule 30 center was found.

The same audit isolates two conditional realization problems: construct
matching singleton center factors ending in one with different left seam
cells at unbounded lengths (sufficient for P1), or prove arbitrary-level
singleton-tail coverage by a charge-contracting block family (sufficient
for P2). Neither constructor nor coverage theorem is established. A189820
is a primary-source control with complexity `2n`, unbounded one-runs and
density one, so these properties alone cannot supply balance or hard queries.
Macfarlane's even-rule generating-function paper explicitly excludes CA(30)
and CA(110); it supplies no missing center generating function.

The [A077949 correction](experiments/rule30/oeis-research-audit-20261018/FOLLOW-UP.md)
is retained for when an OEIS draft slot becomes available. No scheduled
notification was created.

| Entry | Relation | Status |
|---|---|---|
| A051023 | `nonn` only; `ea4c789fd2294772`, `7a656f9e4beb60b0` too sparse; a dense BM run 2^6..2^16 by a second implementation is the bar. | no candidate |
| A327982 | States P2 verbatim. | reference |
| A078044, A077949 | \|A078044(n)\| = A077949(n) + A077949(n-1), proved from the published g.f.s. For the zero-wall half-line map in the companion report, C_L = \|A078044(L-2)\| for every L>=2. The interpretation unverified in September is now proved by a fourteen-state integer transfer certificate and independent review. | all-width count verified 2026-10-18; no nonperiodicity or all-buffer conclusion |
| A087206 | The Rule 150 mask of `RESULTS-defect-mask-flux.md`; cites J. C. Claussen, arXiv:math/0410429. Not Rule 30. | ruled out |
| A094604-6 | September comparison: OEIS ahead (58/47/70 vs 27/30/65). These describe moving-edge diagonal data, not fixed-column periods. | historical no-extension finding; separate diagonal audit |
| A363343, A364238 | Brunnbauer diagonal-related records; not inspected in the September triage. | separate diagonal audit |
| A327983, A327974 | Exact temporal center-run lengths and adjacent-time changes. Corrects the older literature inventory's overbroad statement that no run-length record exists. | source clarified; no asymptotic run law |
| A327984, A327985 | Positions of center ones and zeros. Density one-half is equivalently position(m)/m -> 2 when the positions exist indefinitely. | standard inverse-count reformulation |
| A328100-102 | Fixed spatial columns at offsets +2,+1,-1; the published sideways identity is the local rule solved for its left parent. | exact recoding; no diagonal-period transfer |
| A070950-952, A110240, A269160 | Full rows, row weights and packed integer update. | spatial observables are not temporal center averages |
| A226481-482, A100053 | Spatial row-run lengths/counts and maximum internal zero runs. | center-crossing/location estimate remains missing |
| A319606 | Data and C attachment detect a maximal zero run of exactly n anywhere in a row, sequentially after the previous hit. Posted Mathematica instead selects row maxima and disagrees at index 2: generation 5 has runs of lengths 2 and 3. | reproducible code/definition correction candidate; not submitted |
| A399055 | Counts terminal cycles modulo rotation. At width 8: four quotient cycles versus five labeled cycles (lengths 1,1,1,8,40). | symmetry-quotient scope caution |
| A334496-497 | Full-state ring periods from a one-ON-cell seed, and maximum periods over all ring states. | cyclic boundary conditions; no infinite-lattice conclusion |
| A274474 | Axis of a two-dimensional von Neumann-neighborhood CA also labeled Rule 30. | different automaton |
| A400323 | Published center-walk record-time sequence; the linked proof treats both bounded and unbounded walks. | published; P2 reformulation, not solution |
| A327972 | floor(log2(a(n))) = 2n - (1,2,1,4,1,2,1,5)[n mod 8] for every n>=2; a(0)=a(1)=0. Six-cell Rule 30/150 left-edge prefixes enter an exact eight-cycle after time two. | conjecture proved 2026-10-18 by a closed cycle certificate |
| A400892, A400898 | The user's two current drafts: alternating-wall neighbor-trace counts and odd wedge-restricted weight. Supporting source/proof attachments are retained locally. | draft status from user-provided text; private draft account not accessed |

For [A400323](https://raw.githubusercontent.com/oeis/oeisdata/main/seq/A400/A400323.seq),
write `c(j)=A051023(j)` and
`a(n)=min{k>=1: |sum_{j=0..k-1}(2*c(j)-1)|=n}`. If the walk is bounded,
only finitely many terms exist and P2 holds; otherwise P2 is equivalent to
`a(n)/n -> infinity`. Its [published attachment](https://oeis.org/A400323/a400323.txt)
states this qualification explicitly, although the short entry comment
does not. No unboundedness assumption should be silently added.

The new audit reproduces listed short prefixes with an independent scalar
Rule 30 evolution through time 512, checks the sideways identity at 510
times, and checks the cycle-quotient distinction on ring widths 1..8.
These checks resolve definitions and indexing; they do not establish a
limiting density, unbounded center runs or a singleton cancellation bound.

## ML and tensor/crypto method notes

Dated 2026-09-13.

| Rank | Lead | Citation | Offers | Target | Status |
|---|---|---|---|---|---|
| 1 | Factor graphs | F. Kschischang, B. Frey, H.-A. Loeliger, "Factor Graphs and the Sum-Product Algorithm" | \|C_r(alpha)\| as an exact partition function; a fresh 1/2 per birth "would fabricate the missing bound". | capacity / potential | used |
| 2 | Certified bounds | M. Wainwright, T. Jaakkola, A. Willsky (log-partition upper bounds); T. Minka (expectation propagation) | Dominating tree messages certify, EP does not; log2 G = max H(Q). | potential | open |
| 3 | Weighted-automaton potential | Giacobbe 2021 | Shortest-path certificates. | potential | open |
| 4 | Tensor networks | W. Merbis, M. Bakker, arXiv:2406.04895 | Guarded backward message has minimal bond four; the alpha = 0^22, r = 41 test stalled (64,435·2^60), closed by UNSAT. | potential | open |
| 5 | De Bruijn graphs | Sutner | Unrestricted output language is full (`r30-tgc-four-preimages-full-output-language`). | none | settled negative |
| 6 | Correlation attack | Meier-Staffelbach 1991 §2-4 | p_alpha as joint Walsh correlations (`r30-tgc-walsh-product-fiber-probability`). | potential | used |
| 7 | Search allocation | Multiplicative weights (Theory of Computing v008a006); bandits; Bayesian optimization; Bradley-Terry | "Search performance does not establish an all-state dynamical inequality." | tooling | scoped |

Dead ends (do not recheck): energy models, embeddings, manifolds, tomography, bias-variance diagnostics, DP-SGD, Mountain Car, edge inference, M-theory, named frameworks (NOTE-ml §5) specify no certificate; rank growth, graph entropy and cryptographic mixing alone do not give the counting inequality (NOTE-tensor §4).

## Sweep of 2026-10-04 (22 files, `docs/references/literature-2026-10-04/`)

Four parallel sweeps, 198 leads, 180 verified at a primary page, each file with a dated do-not-recheck list; `INDEX.md` there ranks them. The leads that change what to do next:

| Lead | Bears on | What it gives |
|---|---|---|
| Merai-Winterhof, J. Number Theory 2018 (arXiv:1711.10764): non-periodic q-automatic sequences have Nth linear complexity of order N with jump sizes bounded by the degree of the algebraic equation (Thue-Morse: 2 floor((N+2)/4)) | p1 (control) | a bounded-jump signature the measured Rule 30 Hankel-rank profile can be tested against; non-automaticity is stronger than P1, so a failed signature is a control, not progress |
| Diem, LMS J. Comput. Math. 2012: expansion complexity E_N (least total degree of h with h(G(t), t) = 0 mod t^N) is bounded iff the sequence is automatic | p1 | a finite nullspace computation; stabilisation would exhibit an explicit algebraic equation and Christol would finish; a growing E_N is evidence only |
| Number walls (Lunnon JIS 2001; Adiceam-Nesharim-Lunnon arXiv:1806.04478; Robertson arXiv:2307.00955; Robertson-Soffer Aranov arXiv:2510.19449) | r1_zero_set | the GF(2) Hankel table of c with its square zero windows is a worked theory with frame recursions; window-side growth against depth is a certificate statistic for the marked-determinant route |
| Han arXiv:1406.1593; Liu-Xin-Zhang arXiv:2501.05182: Hankel continued fractions over F_q, ultimately periodic for quadratic series, computable in O(n log^2 n) | p3 (control) | a test of the centre against the quadratic null |
| Heinig, LAA 2001; Layman JIS 2001; Spivey-Steil JIS 2006: Chebyshev-basis moment matrices are Toeplitz-plus-Hankel and unimodularly related to the Hankel matrix; the Hankel transform is binomial-invariant | r1_zero_set | the source basis `S_N` is bookkeeping, as `r30-hl-marked-source-basis` found; no basis change carries rank information the centre lacks |
| Stembridge, Adv. Math. 83 (1990): nonintersecting paths with free endpoints are pfaffians, over F_2 perfect-matching parities | r1_zero_set | the free-source marked Hankel minor as a matching parity |
| Jalonen-Kari, LNCS 10875 (2018), Prop. 6 and the left-extension property | trace soficity (Kopra Problem 3.1.13) | one-sided expansivity does not force a sofic trace; the left-extension condition Sigma_(i,n) = Sigma_(i+m,n+m) for n >= N is a finitary test not yet run on Rule 30; a width-2 non-soficity proof answers 3.1.13, and Kopra's Thm 4.3 shows word counting alone cannot |
| Hellouin de Menibus-Salo-Törmä, AUTOMATA 2025 (arXiv:2504.06058): symbol frequencies under surjective CA; a full-support ergodic measure can lose full support in the limit | energy, matching | closes the ensemble route to P2 for non-product measures; the product case and the single-orbit statement stay open |
| Goles-Meunier-Rapaport-Theyssier, TCS 412 (2011) p.91 (read): Rule 30 "may be a candidate" for high one-round communication complexity with low prediction-matrix rank; Goles-Guillon-Rapaport, traced communication complexity | p3_fsm, p3_total_cost | the only per-rule lower-bound framework; Rule 30 is not classified there; the prediction-matrix rank is a cheap unpublished computation |
| Stephan arXiv:2607.14774v3 (Lean-verified) and Bugeaud arXiv:2608.23017: periodic windows in bin(3^m) bounded by log m / log log m; bin(3^m) not automatic | p1 (analogy) | the (p/q) twin of Kopra's repetition threshold, with a Baker-Wustholz Diophantine engine that has no Rule 30 counterpart |
| Vuillemin 1994/2000: a 2-adic integer is rational iff emitted by a finite autonomous synchronous circuit | p1 (obstruction) | why every automaton or 2-adic criterion is silent on P1: the Rule 30 generator is an infinite circuit |
| Sfairopoulos-Causer-Mair-Powell-Garrahan arXiv:2503.19572 | energy | the only physics paper since 2015 with Rule 30 dynamics as subject; its local defect variables are the energy functional in spin language |
| Kari lecture notes 2026, Ex. 24: the nilpotency transient bound is uncomputable in the rule; Bonchi-Pous 2013 bisimulation up-to | finite_all_periods, budget | no rule-uniform settling bound can be inherited; the shift-lemma certificate is a bisimulation-up-to argument with no CA-specific source |
| NKS cryptographic-properties note (read): about 2.25^t of 4^t adjacent-column pairs occur | trace_left_edge | the only published entropy figure (1.17 bits/step) for the width-2 trace |
| Gage-Laub-McGarry 2005; Tomassini-Perrenoud 2000; Karmakar-Roy Chowdhury 2012 | p3, controls | the only NIST run is on cyclic widths <= 36; no linear-complexity profile or test battery on the lone-seed column exists in print; the d-monomial test has never been applied to uniform Rule 30 |

Negative findings: Kopra 2023 has exactly two citing works (arXiv:2609.25077, arXiv:2609.09431), neither extending the width-two theorem; no claimed resolution of any prize problem has appeared since arXiv:2604.00165; no published degree of Rule 30 after t steps, no circuit lower bound, no Hashlife measurement; no one-column determination theorem for left-permutive rules; no 2D-systems treatment of CA space-time. Corrections: pre-expansivity is Gajardo-Nesme-Theyssier (TCS 816, 2020); A226463 is Rule 135; the 40-trillion-digit figure in the prize essay is about pi; the million-bit WDR deposit and the essay disagree by 298 ones at 10^6.

## Wolfram Community leads (2026-10-04)

`docs/references/literature-2026-10-04/wolfram-community.md`. Nersissian's binomial-Lucas lifting (arXiv submission 22 Feb 2026, Zenodo 9 Mar 2026) writes the centre as the parity of the binary submasks of t in a recursively generated support set S_(t+1); the recurrence reproduces the centre for every t < 256 here, the maximum index of S_m is F_(m+1) - 1, and the author states his evaluation of S_m is still recursive, so the logarithmic query is for a supplied support set and does not bound P3 (`r30-bco-nersissian-no-log-center-bit`). Chan-Lopez and Martin-Ruiz (arXiv:2604.00165 v3) compare Rule 22; their first proof of Theorem 2 treats a fair bit XOR a dependent bit as fair, which fails (X xor X = 0), the random-seed theorem has a valid second proof, and the paper does not address the singleton column. Brunnbauer (2019) gives integer-polynomial descriptions of the right diagonals with a cumulative-parity period-doubling rule, whose gap is the centre's moving selection across diagonals. Nersissian (July 2026) proposes diagonal-period classification with the test that a representation must stay exact as the window grows.

## Review of 2026-10-06: proof mechanisms for the right-half-line target

`docs/references/literature-2026-10-06/` (three external reviews, about 45 sources, recorded as reported). The best-fitting mechanisms for the open `0111` and response-periodicity targets: whole-run amalgamation, under which the unary language of zero-phase event times is regular, hence eventually periodic, while events continue and patterns depend on the seed (Anand, Schmitz, Schutze, Zetzsche, LICS 2024); regular cost functions, since the all-seed finite-return statement is equivalent to a bound `B(r)` on the H-visits of seeds of width at most `r` (Colcombet 2013); and relative termination with annotated dependency pairs, whose example `{a -> b} / {f -> d(f, a)}` shows that charging each return to a consumed object fails against a persistent event producer (Kassing, Vartanyan, Giesl, IJCAR 2024). Exact-cancellation tools: 2-adic trail divisibility (Beyne, Verbauwhede, ASIACRYPT 2024, Thm 5.1), nonlinear invariants as eigenvectors of algebraic transition matrices, and the Garsia-Milne involution principle for global matchings. Each needs a Rule 30 theorem not yet proved.

## Transfer methods

`atlas-data.json` `next.ideas.transfer`, read 2026-10-04; breadth = documents, wins = records.

| Method | Target node (problem) | Breadth / wins | Example |
|---|---|---|---|
| Composition law in a finite group or affine phase | Infinite-support xhat(y); All auxiliary frontiers die (P1) | 9 / 40 | `docs/rule30/RESULTS-r1/RESULTS-r1-doubling-latch-recurrence.md` |
| Frozen inequality survives a finite test | A bound at every capacity (P1) | 11 / 24 | `docs/rule30/REFERENCE/PATH.md` |
| Exact census with closed form or recurrence | A bound at every capacity; Repeat potential (P1) | 9 / 14 | `docs/rule30/RESULTS-other/RESULTS-defect-mask-flux.md` |
| Correlation/Fourier sufficient criterion with null | Seed matching deficit; Current sum o(T) (P2) | 5 / 11 | `docs/rule30/RESULTS-p2/RESULTS-p2-time-index-walsh.md` |
| SAT/UNSAT sweep over a finite family | Repaired binary-wedge horizon; Infinite-support xhat(y) (P1) | 5 / 29 | `experiments/rule30/r1-zero-set-attack/construction/R150-EXACT-LABEL-QUOTIENT.md` |
| Exact tensor/transfer/message factorization | Repeat potential (P1) | 3 / 8 | `docs/rule30/RESULTS-other/RESULTS-history-locality-obstruction.md` |

## How other rules were settled

`CROSS-ARCHIVE-2026-09-07.md` §4; Rule 18 citations from publication records, not read.

| Rule | How settled | What transfers |
|---|---|---|
| 90, 150, 60 | GF(2) linear algebra; Lucas/Kummer closed forms | No (obstruction B); the controls: Rule 90's centre eventually constant (`4f5660f6cde08538`); Rule 150 has a Z_2-valued law, no real one (Formenti-Kari-Taati 2011 Ex. 2). |
| 184 | Conserved particle number, ballistic particles | Half: conservation killed through width 12; particles never tried. |
| 110 | M. Cook's universality by gliders; Neary-Woods 2006 | Method only: background subtraction, classify collisions. |
| 18 | K. Eloranta, E. Nummelin (1992, J. Stat. Phys.): the kink is a random walk with independent increments and delays; Eloranta's defect-ensemble follow-up | Nearest precedent; a blind spot before 2026-09-07. Needs an invariant background, which Rule 30's doubling ordered region is not; `RESULTS-spacetime-tiling.md`: coupled branch at 0.4995 of sites, "no defect gas". Read P. Grassberger on Rule 18 diffusion and Lind's conjectures first. |
| 210 | Orbit equals Rule 90's; centre 1,0,0,... | Counterexample to "no density theorem for a specific nonlinear orbit". |
| 158, 190 | Rule 158 shares the Rule-30-then-150 shutdown property with a periodic centre; Rule 190 has infinite marked Hankel rank, ord >= 2(N-4) | Controls (`r30-hl-source-formula-rule190-control`). |
| 30R | Centre identically 1 from (0, delta_0) | Destroys the object. |

## Publication and venue facts

Checked 2026-08-31 (`PUBLICATION-VENUE.md`).
- All three prizes open and unclaimed, $10,000 each; `rule30prize.org` canonical; committee unnamed; a "technical research paper, suitable for publication" is required; no policy on partial or negative results ("silence, not exclusion").
- No survey exists: arXiv `abs:"rule 30"` 11 results; OpenAlex 83 (mostly FRCP Rule 30); the prize bibliography stops at 2019 and invites additions.
- No public attempt log exists (HAL 1 unrelated, Zenodo 2); models: Polymath's "negative insights" norm, T. F. Bloom's erdosproblems.com (not primary-verified).
- Zenodo is the wrong front door: no precedent for a negative-results register in mathematics or TCS; the namespace holds the unreviewed claimed resolutions (Fradkin: OpenAlex `is_accepted: false`). Recommendation: arXiv state-of-the-problem paper, versioned register URL, Zenodo supplement, Community post, prize-bibliography submission.
- Wolfram Community: contest thread t/1802242 (Todd Rowland, 22.6K views, 14 replies) and Nersissian's t/3647733 (Staff Pick); external links are settled practice.
- Prerequisites: reconcile the split register (PATH.md §7.1 rows 1-72, 76 vs FINDINGS.md §3 rows 73-90); rename `eps_30` (collides with arXiv:2604.00165) and the fuel instrument; read the two unassessed 2026 claimants.
- The zero-tail note is D. L. Condrey, arXiv:2609.09431 (math.DS); theorem `72eeb498d347f11a`.

---

# Slice A1: p1-period2-invariant, status "proved" (251 records)

Scope: exact identities, uniform lemmas, exhaustive censuses; 37 heading stubs omitted. PT2 pins the centre to 0101...; hard-core = no 11; I(e) the inverse-terminal cut; P the Peel map; RW = no constant-cut run of n+2 steps at scale n; D_n(c) the deepest run with tail c in {2,3}.

- **Endpoint, Peel.** P(I(sigma e)) = sigma^2 I(e); positive finite Peel rank drops by one per step and excludes eventual periodicity; eventually periodic hard-core endpoints have infinite rank; every rank-zero counterexample has inverse cut eventually constant 2 or 3 (`18fcbc79a13be514`); census to support cutoff 23.
- **Forward chart.** (L1): column -1 equals 1 at every odd time; halving theorem, 2^(k+1) partial seeds at level 2k+2 (`r30-fhl-halving-theorem`); PT2 iff xhat(y) has infinite support for every finite right seed (`r30-rsm-prefix-lemma`); eventually periodic rho(y) has no finite left partner.
- **Trace language R.** rho avoids 11 and 00000 (`c227f1a19f95bfdf`); |R_60| = 103,220, new forbidden factors at every length 9 to 49; h(R) <= 0.124, h(R) = 0 open (`r30-rst-entropy-sft-bound`); joint run on R is 3 to 7 for n = 13..41 against n+2.
- **RW, seams.** RW needed only on endpoints avoiding 11 and 22222; D_n >= D_(n-1) - 2; uniform guard iff sup_n D_n(c) < m (`r30-shg-uniform-guard-equivalent-to-bounded-run`); no DLP witness n = 1..20; wedge census to n = 29; D_n(c) = 13 to 16 at n = 35..38.
- **PSI, alternating family.** After (12)^k the endpoint state is one period-28 sequence, cut cells 896-periodic; PSI holds on the measure-zero alternating family; no constant-Psi source for 7 <= n <= 18; ANF degree of Delta = n for 4 <= n <= 15 without forcing unbounded memory (`r30-degree-state-correction`).
- **Retained-bit-form lemma.** Exact adjacent-column identity in the four-state kernel (`cfeeb1b91abff6a9`); implies none of RW-alpha, RW, SEP, PT2, P1.
- **Driven LHP column -1.** Aperiodic for finite y and periodic drive, also Rule 90, Lean (`c4526cb8dfb7eb13`); R1 = P1 (`23894e5200c348d9`).
- **Proof complexity.** PC degree = w-2 for w <= 14, axiom floor through 27 (see controls).
- **Non-regularity.** Every DFA for L_1(c) has >= 2^18 states; wall-trace sections >= n+1, exact to depth 22.
- **Spectral heuristics.** Null eigenvalue phi/4; transfer bounds off by >100x near extinction.
- **Miscellany.** OR makes front degree grow (fails for Rule 90); column memory ceil((d+1)/2).

Ten most important:
1. `r30-rsm-prefix-lemma`: PT2 is infinite support of xhat(y) for every finite right seed.
2. `4bc4bfd6350822ec`: eventually periodic hard-core endpoints have infinite Peel rank.
3. `48804b15c1950d0e`: positive finite Peel rank excludes eventual periodicity.
4. `c4526cb8dfb7eb13`: driven LHP column -1 aperiodic (Lean).
5. `23894e5200c348d9`: R1 equivalent to P1.
6. `r30-rsm-eventually-periodic-traces-safe`: settling right seeds carry no period-two counterexample.
7. `d91e5e702b1dee5e`: reduction to rank zero with eventually constant cut tail.
8. `c227f1a19f95bfdf`: the right trace avoids 11 and 00000.
9. `r30-shg-uniform-guard-equivalent-to-bounded-run`: seam descent = bounded deepest run.
10. `r30-fhl-halving-theorem`: exact uniform halving isolates the free phase.

---

# Slice A2: p1-period2-invariant, non-proved (509 records)

Scope: 328 conditional, 92 refuted, 47 retracted, 40 conjectured. Most conditional records hold under the period-two counterexample assumption; the target is PT2, which settles no higher period.

- **Proof-state DAG, SEP, RW, DLP.** Chain TP2 counterexample -> Gray/OR frontier -> finite Peel rank -> rank-zero endpoint -> cut with tail c^omega -> source orbit meets I(HC), each arrow proved, resting on SEP (`6fa94d8216174480`). Open: SEP (`r30-sep-open`); the RW/DLP finite-word exclusion (n >= 1, r in {0,1,2}, c in {2,3}); the rank-zero separator; DLP CNF agreeing with enumeration through n = 7. Killed: periodicity shortcuts ((12)^omega has inverse-cut period 28; eventually-2 endpoints have the accepted cut 121212...), generic Cartier/Ore induction, the restart cocycle.
- **Scale telescoping, C3.** Aim s_2(W) <= n, s_3(W) <= n+1; C3 implies it, unproved (`14502001b53e811c`). Open: the telescoping charge to length 22 (`7e9e68b85826c37d`); the zero-prefix greedy lemma, 242,783 cases, exhaustive to 23, adversarial to 135, random to 2000; max S_j >= j on 44,205 rows to length 20. Killed: rank certificates at length 21 (rank 10 against 11); C3/C3ab localization (hold through n = 20, 21 but never local); parent-only halving morphs.
- **Constant-tail queue, pulls, retreats.** Aim: a well-founded rank on the reversed-dependency queue. Open: retreat distance d(r) -> infinity, d(1..6) = 2,5,8,12,18,18 (`ae7ba770b8634b24`); the pull-depth bridge. Killed: the pull-exhaustion trap by 3001 0^m 2 at m = 62 and 382 after 215,972 queues passed; the retreat budget by a length-36 queue after 2,404,842 passed; additive potentials of width 1 to 4 on 3,719 queues; the D8-collapse escapes.
- **Counting, extinction at phi/4.** The null transfer matrix matches only the pooled average (`2776d1a094aabfac`). Open: uniform rho < 1/2 would give extinction, measured about phi/4 (`b6039102b64cf764`). Killed: equidistribution, lambda_max < 2 (vacuous), fixed-width transfer certificates, Markov output models, contraction rates below the 1.0 bits per level needed, the union bound (expected count 0.69).
- **Binary wedge, seams, charge injection.** BWH+ implies period two (`c0da072b2c493370`). Open: BWH+, M_c(n) <= n+1 through n = 30 (`r30-bwh-plus`); RW-alpha near 0.75; SUB_5 to n = 38; rho <= tau + pi on 8.4M sources. Killed: M_c(n) <= n (n = 15); guarded seams through n = 18; charge-injection shapes; k_E(3) <= 5 (k = 144 mod 224).
- **Forward boundary, mortality.** LE would imply the target (`r30-left-edge-trace-target`). Open: entropy of R about 0.15 bits, POLYEXP 0.04 (`r30-rxg-entropy-upper-estimate`); a linear mismatch budget. Killed: filtered mortality (length 30); additive energies of locality 1 to 4; free(w) <= 11 (reaches 18 at w = 39); three h(R) proof attempts.
- **R1 audits.** The lone-seed probe is trivial, no period <= 64 with onset <= T/2 at T = 20000 (`1241bcf9e68ce3a1`); a cited Fibonacci-source bound does not reproduce.

Ten most important:
1. `r30-sep-open`: SEP, sufficient for PT2 and not for P1.
2. `r30-rw-open`: the RW/DLP finite-word exclusion, weakest explicit target for SEP.
3. `1abf80089e6b5d82`: the rank-zero separator.
4. `6fa94d8216174480`: the full reduction chain, each arrow proved, resting on SEP.
5. `r30-bwh-plus`: BWH+ holds through n = 30, open beyond.
6. `7e9e68b85826c37d`: the scale-telescoping charge, certified to length 22.
7. `37f5516a354c929b`: the zero-prefix greedy lemma, 242,783 cases without failure.
8. `7101e4d24bdd22f4`: the pull-exhaustion trap, killed by 3001 0^m 2.
9. `48341dec9b1ea95b`: the retreat budget, killed after 2,404,842 held-out queues.
10. `r30-sbc-no-finite-width-certificate`: no fixed-width transfer certificate.

---

# Slice B: P1 outside the period-two thread (1,270 records)

Scope: 958 proved, 119 refuted, 39 conjectured, 20 retracted, 22 conditional; largest source docs/rule30/RESULTS-other (386).

- **1. Finite configurations.** Trace plus right half determine the left half; no column of a nonzero finite orbit is eventually constant (`72eeb498d347f11a`); H(1,w) = w+2 sharp, H(2,w) >= w, exhaustive for w <= 10.
- **2. Driven LHP, adjacent columns.** S1 = P1 via Kopra; Lean: column -1 aperiodic, rate L+1 <= T+P+W (`r30-lean-driven-lhp-theorem`); adjacent observers at any rational speed in (-1, 1) (`r30-rational-moving-adjacent-obstruction`).
- **3. Half-line settling, residual words.** Per-word exclusion, phase and shift lemmas (Lean); zero-run wall lowered 22 to 21 (`r30-uniform-21-wall-entry`); (Q v^k)^infinity (`r30-reset-return-composition-word-language`); window certificates cannot carry seed finiteness. Killed: density-and-latch; single-pair entry below b*(a); relaxed source waves.
- **3a. Right-realisability and fixed strips, 2026-10-12.** Theorem 7 eliminates the arbitrary right environment; the second pin is at column -4, and (C+) remains open from left width 114. Depth 4 is exactly avoidance of 00 and 11111 and excludes left widths through 24. The generator has no suffix-window localisation on the checked range. See the frontier changes above for scope and record ids.
- **4. Sustain, period four, 2026-10-04 additions.** Sustain time = width + longest zero run of a left completion (not machine-checked); census figures in the measured-limits table. At 0111 a zero-phase sample is bad exactly when the row begins 00010, 00001 or 00011; component A is entered at most once (`r30-bw-component-reduction`); relay block 0100110 commutes with four driven updates unless damaged. Under drive 01 the even-time trace is aperiodic for 252 of 256 finite odd-support prefixes (`r30-ldf-even-trace-aperiodic`). Hankel-lift: see the P1 page.
- **4a. Complete period-four origin, 2026-10-09 to 12.** Onsets through 64 are excluded with full singleton prehistory. Two 0011 relay/cap families are uniformly captured by block 209. All-onset compatibility forces A0 entry and repeated lawful births with origin-dependent deadlines; it still lacks a contradiction or a surviving birth rank. The escape audit additionally requires recurrent gaps >= 9; its source theorem does not close the larger-gap cases.
- **5. Lean chain.** As in the P1 page; BWH+ exhaustive 7 <= n <= 30.
- **6. Capacity.** Uniform capacity-17 mortality, N <= 24, D <= 14 sharp (`r30-cap17-mortality`); capacity-18 seams 5, 12, 27 closed, 8, 15, 23, 34 open; Haar determination, finite quotients and closed-object lifting fail.
- **7. Repeat budget.** r+N+1 <= 2^(D+1)(r+2); (C) for D <= 6 and tapes <= 9 symbols; exhaustive (C) and mortality for r <= 20; the 4^D, 3^D and two-bit normalizations fail.
- **8. Alternating fiber, gaps.** Neighbour period p <= 30 lies in {4, 6, 10, 14}; 4,716 of 4,720 rho necklaces through h = 15 excluded; all nine alt-trace-fiber lemmas retracted.
- **9. Wave sources.** F_(k+1) = 3F_k + D_k; growing poles do not imply nonperiodicity.
- **10. Entropy rigidity.** An invariant SFT containing a nonzero finite row is the full shift; a periodic centre forces e_+ < h_*, the route needing the unproved e_+ >= h_*.
- **11. Rule 90 filter.** None of the 82 load-bearing P1 records uses the OR as separator; details in the controls table.
- **12. Automaticity.** No finite prefix implies non-automaticity (Theorem O); ARM6 kernel bounds match the Bernoulli null.
- **13. Inverse trace, masks.** Mask degree envelope ceil(k/4) through depth 13; bounded-index 1-Lipschitz encodings exist exactly when P1 fails.
- **14. Statistical bounds.** Figures in the measured-limits table; Topal, a Collatz conditional and a conservation law refuted.
- **Excluded by word** (counts in the P1 page): the 22 exactly closed words are 1^2 0^b (b = 8..21), 1^1 0^b (b = 10..15), 1^4 0^12, 1^8 0^16; no cone exists for 1^1 0^2, 1^1 0^3, 1^2 0^2, 1^3 0^11, 1^4 0^1, 1^6 0^13, 1^7 0^3.

Ten most important:
1. `72eeb498d347f11a`: no column of a nonzero finite orbit is eventually constant.
2. `r30-lean-driven-lhp-theorem`: driven LHP column -1 never eventually periodic, Lean.
3. `r30-rational-moving-adjacent-obstruction`: adjacent observers at every rational speed in (-1, 1).
4. `r30-uniform-21-wall-entry`: every nonconstant word with cyclic zero runs >= 21 excluded.
5. `r30-reset-return-composition-word-language`: (Q v^k)^infinity excluded at every onset.
6. `r30-bw-component-reduction`: period-four settling at 0111 reduced to the A-stay lemma.
7. `r30-si-0011-0001-settling-proved-width-26`: seed-by-seed settling at 0011 and 0001 to width 26.
8. `r30-cap17-mortality`: uniform capacity-17 mortality with sharp bounds.
9. `r30-hl-divisor-profile-order-65`: marked Hankel rank within 4 of N through order 65.
10. `r30-ldf-no-constant-one-time-target`: no per-phase-constant one-time target survives width 14.

---

# Slice C: P2 (516 records)

Scope: 421 proved, 27 refuted, 15 conjectured, 13 conditional, 1 retracted. N = 2^k, shell k = [N, 2N), M_k shell maximum, H_k ordered energy, V_(k,j) block energy. No record proves P2.

- **1. Shells, Lean bridge.** P2 iff M_k/2^k -> 0 iff H_k/2^(2k) -> 0 (`63cdb3829037abc9`), iff F_k = min_j(V_(k,j) + 4^(j-k)) -> 0; Lean 4.33.1 bridge for every Boolean sequence (`r30-lean-p2-bridge-equivalences`); M_k^2 <= (k+1)H_k; exact M_k for k = 10..28, within 1.73 of random. Killed: M_k <= C sqrt(2^k) for C < 2.4555, first at k = 10 with M = 36 > 32.
- **2. Fixed-window recurrence.** P2-C: V_(k,j+l) <= (1-eta)V_(k,j) + C 2^(-j); V_(j+2) <= (1 - Theta_j/2)V_j universally; strictly stronger than P2 (`ed8bae2f15256b6e`); Theta >= 1/4 on 169 pairs k = 4..28. Killed: uniform quarter loss (delta_(20,4) = 17/84), l = 1 with C = 0.
- **3. Walsh, OR pairing.** M <= J W + 2^(k-J) - 1 (`babddbe10678a104`); W_k = o(2^k) suffices; W <= 2 max(D, S). Open: min(D_k, S_k) >= eps N/2 eventually.
- **4. Seed matching.** M <= U + R; packing bound (`3d05f972790014e7`); no universal preset radius. Conditional: D_+(R_k) + D_-(R_k) = o(R_k).
- **5. Spatial identity, bilateral current.** A(T) - T/2 = P_T + sum_(t<T)(K_t - 1/2) (`0e974aca4fb8f4f5`); |P_t| <= floor((t+3)/4), saturated by (0100)^Z; the potential bound is free on all controls (`r30-filter-p2-spatial-current-only`); local corrections refuted or vacuous at T = 2^20; 3C <= T + 5A + 3, so density 1/2 needs source density >= 1/10.
- **6. Quarter-wave coherence.** |P_t|/t <= sqrt(V_(t,L)) + (L-1)/t; seed loss census 16 <= t <= 65536 with one sub-quarter loss 17/84 at t = 20 (`r30-qw-seed-loss-census-t65536`); mass growth fails at n = 85.
- **7. Thue-Morse split.** c_t = theta(t) XOR R_t (`0081391386ad06b3`); mask variation exponent log2(1+sqrt5). Open: |sum (-1)^(theta(t)+R_t)| = o(T).
- **8. Dyadic translates.** liminf Lambda_m = 0 on the lags {2^a - 2^b} implies P2 and excludes every eventual period (`r30-sdc-subquadratic-translate-energy`); powers of two alone do not suffice ((110100010000)^inf); no drift to 2^29.
- **9. Nonclosure.** No pair projection closes (Rules 90/150 have exactly three); every nonzero local additive functional grows in width (`r30-additive-interaction-width-all-lengths`).
- **10. Invariant measures.** Fair Bernoulli is the only full-support stationary finite-order Markov invariant (`r30-markov-gibbs-all-order-rigidity`); 0 <= e_+ - e_- <= log2(7/5); full support still permits bias.
- **11. Seed geometry.** Any future word is realizable by some finite row; the origin deficit vanishes exactly on the singleton orbit (`1ab45b018dfc0b22`). Open: (C), (S), Q_j nondecreasing to j = 64.
- **12. Needle attack.** m(n+1) >= m(n) - 2 is the wrong direction (`r30-femb-bound-wrong-direction`); no cross-n state family exists.
- **13. Statistical nulls.** Random-walk law k = 10..28; no distinguisher at 2^21 (`r30-a18-cryptanalytic-battery-no-distinguisher-at-2e21`); 11-density 1/4 to 2^18.

Ten most important:
1. `r30-lean-p2-bridge-equivalences`: density iff M_k = o(N) iff F_k -> 0, Lean.
2. `63cdb3829037abc9`: P2 iff M_k/2^k -> 0 iff H_k/2^(2k) -> 0.
3. `0e974aca4fb8f4f5`: A(T) - T/2 = P_T + sum_(t<T)(K_t - 1/2).
4. `r30-filter-p2-spatial-current-only`: the potential bound is free on all controls.
5. `r30-quiet-source-sharp-count-bound`: 3C <= T + 5A + 3, Lean-checked.
6. `0081391386ad06b3`: c_t = theta(t) XOR R_t.
7. `r30-sdc-subquadratic-translate-energy`: subquadratic translate energy implies P2 and P1.
8. `r30-markov-gibbs-all-order-rigidity`: fair Bernoulli is the only full-support Markov invariant.
9. `r30-short-return-entropy-gradient`: 0 <= e_+ - e_- <= log2(7/5) < 1/2.
10. `r30-p2-shell-maximum-sqrt-scale-screens-refuted`: sqrt-scale shell screens fail on the centre column.

---

# Slice D: P3 (337 records tagged P3; selected untagged support is also discussed)

Scope: 17 P3 nodes; statuses as recorded.

- **Scope and cost model.** Pointwise T(n) = o(n) with construction charged, not Omega(n) (`r30-p3-scope-operational-target`); circuit and decision-tree measures are trivial on the fixed seed; the apparatus is column-blind and a closing lemma must fail for Rule 210 (`r30-control-rule-family`). Cost instruments: fuel counts bit-exact, an 84x bit-packing gain uncredited.
- **Sections (proved).** A = (A,C), B = (A,C)swap, C = (B,C)swap give an exact evaluator from n (`r30-p3-dyadic-sections-machine`); the group is automaton 2369 with a defect kernel of unbounded derived length and no faithful finite-dimensional representation (`r30-p3-defect-derived-series-tits`). Killed: affine conjugacy and every shortcut on the ordered corrections (N = 8: 25712 vs 25636).
- **Itinerary (proved).** Base-four conjugacy Phi; c_(2h+e) = bit_e digit_(h-1)(B^(h+1+e)(0)) (`r30-p3-actual-b-query-center`); no finite-state realization; P_m >= m+1 (`r30-p3-autonomous-profile-bound-profile`).
- **Scans, rise chains (proved; `p3_summary_failure` refuted).** One B step is two conditionally affine scans, still O(m) per pass (`r30-p3-two-affine-scans-direct`); the rise/Gray summary collides at times 0 and 4; rises are dense.
- **Supplied shortcuts (proved).** Power-of-two periods at each width through 30, no global period; balanced defects in O(d) against length (7*4^d-4)/3 (`r30-p3-balanced-defect-normal-form-cost`); every spatial closure of these annotations fails on saved data.
- **Summary, extension, decoders (conjectured).** Product-only, invertible and rank-one transports collapse. A causal decoder exists iff P_k divides P_(2k)/2, delay in {1,2} for k >= 12 through s = 36 (`r30-p3-actual-orbit-decoder-causality-criterion`); the radius-8 window decoder collides at indices 1863, 2011; bounded renormalization would make c 2-automatic (`r30-p3-two-channel-bounded-renormalization-automaticity`).
- **Regeneration transfer (2026-10-08).** The phase-only decoder has an exact six-label minimum; allowing full metadata and directory/stack inputs admits a four-label fit on the nine certified cases. The uniform exact eager six-state constructor has a proved n/2 initialization lower bound for every dyadic n >= 4. These are different domains; none is an all-algorithm time lower bound. See the P3 overview for the three records.
- **Local coordinate obstruction (proved).** Universal finite-window autonomous coordinates are constant, Lean (`r30-finite-window-autonomous-factor-no-go`); every row-parity word realizable; a nonlocal Cantor-plane model exists.
- **Degree, ANF (refuted node).** ANF degree of f_t is 2t-1 for t >= 3, inert for P3 (`r30-anf-degree-theorem-inert-for-p3`); degree-implies-state and Smolensky/AC0 inferences fail; k_min(4) = 5, k_min(5) >= 7.
- **Automaticity (`p3_fsm`).** 8191 residuals through depth 12, rank 512 at depth 9, reproduced by Bernoulli noise (`r30-arm6-kernel-bounds-match-bernoulli-null`); digit-action predictors excluded through class four; K_B^l exponential in states, path visits O(l).
- **Newton, total cost (`p3_total_cost`).** Exact residual, error wedge [2k, 2t-k], centre exact by round floor(n/2)+1 (`r30-p3-global-newton-residual`); Fibonacci cutoff O(n^2 log n); support waves Theta(t^2 log t). Killed: Newton doubling and four log schedules.
- **Measured complexity.** Simulation exponents 1.998 and 1.968; Hashlife n^1.57 against n^0.142 for Rule 90 (`98afc5e2b6a751a5`); ROBDD base 1.88; quadtree DAG 1.367; T^2/2 bandwidth wall.
- **Bounds.** Positive: macroblocks O(n^2/log^2 n) in the specified word-RAM model, tables charged (`r30-p3-macroblocks-upper`). Lower bounds are model-restricted: local lazy derivation, Omega(n^2/log^2 n) macrotable tiling (`r30-p3-macroblocks-barrier`), no matchgate basis, resolution width reads arity.

Ten most important:
1. `r30-p3-scope-operational-target`: P3 is pointwise o(n) exclusion with construction charged.
2. `r30-p3-dyadic-sections-machine`: exact Mealy section evaluator from n.
3. `r30-p3-actual-b-query-center`: c_n is one base-four digit of a B power.
4. `r30-p3-macroblocks-upper`: O(n^2/log^2 n) word-RAM work, matched by the restricted tiling barrier; this is not a Turing-machine bound.
5. `r30-p3-defect-derived-series-tits`: no faithful finite-dimensional linear representation.
6. `r30-finite-window-autonomous-factor-no-go`: universal finite-window coordinates are constant (Lean).
7. `r30-p3-autonomous-profile-bound-profile`: P_m >= m+1 rules out bounded autonomous profiles.
8. `r30-p3-two-channel-bounded-renormalization-automaticity`: bounded renormalization makes c 2-automatic.
9. `r30-anf-degree-theorem-inert-for-p3`: the ANF degree theorem is inert for P3.
10. `r30-arm6-kernel-bounds-match-bernoulli-null`: kernel counts sit at the Bernoulli null.
