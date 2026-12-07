# Control-rule filter, batch B (2026-09-29)

Target. Records 29 to 55 of `high_indegree_proved_p1` in `targets.json` (27 records, marked H
below) and the 55 records of `already_mention_control` that are not in `high_indegree_proved_p1`
(marked A). For every A record the self-declared control invariance was checked against the cited
source section; the failures are listed after the table. Classification follows `PROTOCOL.md`;
control replays are the `lbB_*.py` scripts in this directory, run with
`uv run --no-project python` (all under one minute each; the longest, `lbB_driven_lock.py`, about
two minutes). Line numbers are those of the cited source files on 2026-09-29.

Two structural facts used throughout.

1. Rule 210 is Rule 30 with the centre-one output complemented: `30 XOR 204 = 210`, so
   `g210(0,r)=r=g30(0,r)` and `g210(1,r)=0` where `g30(1,r)=1`. Every argument that uses only the
   *latch* (a one in the centre makes the update ignore the right input) holds for Rule 210 with the
   absorbed value changed from 1 to 0. Only arguments that use the absorbed value itself, or the
   consequence `F(1^Z)=0^Z`, separate Rule 30 from Rule 210.
2. The inverse pair maps `T_y(b,c)=(y XOR g(b,c), b)` are bijections for Rules 90 and 150
   (`T_0=[0,2,1,3]`, `[0,2,3,1]`) and non-injective for Rule 210 (`T_0=[0,2,1,1]`,
   `T_1=[2,0,3,3]`, shortest reset word `011`) as for Rule 30 (`[0,2,3,3]`, `[2,0,1,1]`, reset
   `0010`) (`lbB_inverse_pairs.py`). Every inverse-reset, finite-fiber, or ambiguity-core mechanism
   therefore fails for the linear controls and transfers to Rule 210, whose centre is eventually
   zero. Such a step is HOLDS-FOR-SOME and cannot be the separating step.

Replay calibration on Rule 30: `lbB_sampled_words.py` reproduces the absence of `11`, `00000`,
`100` and `010`; `lbB_horizon_cover.py` reproduces the SMT horizon table `H(p,w)` for `w<=5`
exactly and the failure of the two-branch cylinder cover; `lbB_driven_lock.py` reproduces
11 locking drives of 69; `lbB_driven_0001.py` reproduces the three-prefix invariant and the 7/16
basin; `lbB_mask_affinity.py` reproduces the first depth-five affinity failure at centre `011000`
and the Rule 90 period-6 driven tail.

## Table

| id | class | where the OR enters, or why it does not | control replay |
|---|---|---|---|
| H r30-cap18-seam-intertwining | FINITE-ONLY | Identity inside Rule 30's guarded endpoint lift. The lift's fibre maps come from the guard `c=p OR B`, `u=a+(v OR A)` (RESULTS-guarded-two-block-lift.md:116-121); the object exists only through Rule 30's non-injective inverse. | none: no control analogue of the seam machine |
| H r30-rw-defect-exact-correction | FINITE-ONLY | Symbolic section identities of the seven-state endpoint machine, `J(22122)=22101`, `M_22122=BC^4` (RESULTS-rw-defect-cocycle.md:108-113); machine defined from Rule 30's inverse (`:16-18`). | none |
| H r30-rw-run-erasure-padding | USES-OR (definitional) | All-`k` induction inside the same machine: "The seven machine states form a closed set, each state has section `C` after reading `222`" (`:41-44`). Rules 90/150 have bijective inverse pair maps and no endpoint machine; the Rule 210 machine is not built. A coordinate identity, not a separating step. | none |
| H r30-prs-driven-lhp-mismatch-interval | HOLDS-VERBATIM | Source: "The same finite-interval proof works for Rule 90: left reconstruction and the advancing edge suffice" (RESULTS-r1-periodic-realization-scope.md:153-155). | none needed |
| H r30-bc-0001-three-state-invariant | FINITE-ONLY | 48 Rule 30 cones under drive `0001` (RESULTS-r1-0001-boundary-certificate.md:442-448). | `lbB_driven_0001.py`: Rule 210 has an analogous closed prefix set (7 of 16 four-prefixes) with the neighbour block fully determined by the prefix (no free bit); Rules 90/150 close all 16 prefixes with determined blocks. Same certificate shape on every control. |
| H r30-ob-onset-prefix-basin-ranks | FINITE-ONLY | Least-fixed-point basins of the same finite graph (`:20-27`). | `lbB_driven_0001.py`: Rule 30 7/16 certified, 9 unresolved (matches); Rule 210 16/16 in one layer; 90/150 16/16. |
| H r30-bfc-fourier-centre-current-equivalence | HOLDS-VERBATIM | Telescoping needs only a bounded local defect `D=L-F`, "`(Fx)_j=(Lx)_j-D_j(x)`, `0<=D_j<=3`" (RESULTS-bilateral-frequency-current.md:211-231); every control has one. | none needed |
| H r30-bfc-optimal-localization-frequency | HOLDS-VERBATIM | Algebra of the Green family of `L`; source scope: "Optimality of the kernel, not of Rule 30". | none needed |
| H d1b46183d52efcfe | HOLDS-VERBATIM (lemma); FINITE-ONLY (masks) | Lemma U is a start-time shift of the cone (`:150-155`) and holds for any rule. The 15 masks it is applied to are Rule 30 certificates whose mechanism is `rho_(n+1)=NOT(a_1 OR a_2 OR a_3)` (RESULTS-terminal-period-core-obstruction.md:178-181). | none |
| H c227f1a19f95bfdf (R5) | USES-OR | "`f(l,c,r)=l XOR (c OR r)` ... `(1+r_0)(1+r_1)(1+r_2)(1+r_3)(1+r_4)=0`" (RESULTS-RIGHT-FILTERED-MORTALITY.md:33-41). | `lbB_sampled_words.py`: `11` and `00000` both occur under Rules 90, 150 and 210. Genuine OR step, but a bounded-gap necessary constraint. |
| H r30-afa-carry-context-closure | HOLDS-VERBATIM (n/a) | Statement about the Rule 90 lone-seed diagram; no Rule 30 content. | none |
| H r30-rlq-additive-context-closure | HOLDS-VERBATIM (n/a) | Statement about the Rule 150 diagram; no Rule 30 content. | none |
| H r30-s3-wall-trace-full-shift-conjugacy | HOLDS-VERBATIM | "`c` is continuous ... and bijective (step 3 of the attempt, left-permutivity)" (refute-knot-theory.md:11); standard for any rule permutive in the outer coordinate. | none needed |
| H r30-cap18-index15-first-star-schedule-depth38 | FINITE-ONLY | One streaming pass over a `2^31` prefix orbit of Rule 30's endpoint machine (RESULTS-guarded-two-block-lift.md:558-563). | none: not sub-5-minute, no control analogue |
| H 7e73f8c439ee894e | HOLDS-VERBATIM | `p(n)<=r+q` for every eventually periodic sequence (`:93-98`); no rule content. | none needed |
| H r30-prs-left-finite-adjacent-period-obstruction | HOLDS-VERBATIM | Uses the inverse equation and "the leftmost one advances one site left per step" (`:100-105`); both hold for every control. | none needed |
| H r30-spatial-mask-exact-left-reconstruction | HOLDS-FOR-SOME | Gated mask `Z=(1+C)R` (`:15`, `:20`) is shared with Rule 210 (`x_(i-1)=x_i(t+1)+(1+x_i)x_(i+1)`); for 90/150 the theorem holds with `Z=R`. The time-dependence (3) is left permutivity. Not separating. | none |
| H f0f0085940347bcd | HOLDS-VERBATIM | "Standard left permutivity" (record notes; `:34-35`). | none needed |
| H r30-mask-depth-five-affinity-obstruction | USES-OR | "The last step uses `(u+v) OR (1+u)=1+uv`" (RESULTS-MASK-AFFINITY.md:126). | `lbB_mask_affinity.py`: depth-5 affinity in the gated mask fails for 4 centre prefixes under Rule 30 (first `011000`, as the source), for 0 prefixes under Rule 210, and for 56 under 90/150 where the gated mask is not the natural coordinate. A negative result; no prize content. |
| H r30-mask-depth-six-seven-symbolic-expansion | FINITE-ONLY | Bounded symbolic expansion of Rule 30's own reconstruction polynomial (`:303-315`). | none |
| H r30-mask-depth-eight-cubic-removable | USES-OR (bounded identity) | "The update `r_3=1+(r_2 OR s_2)` forces `s_2=1`" (RESULTS-MASK-CUBIC.md:134). Finite-cone identity; no all-depth content. | none |
| H r30-finite-ancestry-suffix-fibers | HOLDS-VERBATIM | "Rule 30 is XOR-permutive in that input" (`:40-41`); both endpoints advance for every rule with `g(0,1)=1` (`:89-90`); record scope already states Rule 90 has the same threshold. | none needed |
| H 463d9aac4ea2a454 | USES-OR (definitional) | The carry generators are Rule 30's: "`g_b(z)_j = z_j XOR (z_(j-1) OR z_(j-2))`" (signature-wall-audit/RESULTS.md:384). No termination proof. | none |
| H r30-carry-signature-driven-rule30-identity | USES-OR (definitional) | "`(S_next)_j = S_(j+1) XOR (S_j OR S_(j-1))`" is Rule 30 itself (`:79-83`); the height growth (`:103-106`) uses only the left edge and is column-blind. | none |
| H r30-driven-zero-origin-prefix-control-nonsynchronization | HOLDS-VERBATIM (bijection); FINITE-ONLY (witness) | Bijection by the inverse `z_(i-1)=w_i XOR (z_i OR z_(i+1))` and left permutivity (boundary-prefix-control/RESULTS.md:664-690), valid with any `g`. The witness pair uses Rule 30 cylinders `u_124,u_104`. | `lbB_driven_lock.py`: two controllers with a common 8-bit prefix then `(01)^inf`, site-one disagreements in `[132,3000)`: Rule 30 1039 (last 2974), Rule 90 333, Rule 150 1283, Rule 210 9 (last 2175, none after). Non-synchronization is column-blind for the linear controls; Rule 210 appears to synchronize. Negative result. |
| H r30-cap18-idx15-character-decomposition | FINITE-ONLY | Representation theory of the fibre group of the Rule 30 guarded lift; fibre maps `(a,b)->(a+tb+e,b+c)` derive from `c=p OR B` (RESULTS-guarded-two-block-lift.md:116-121). | none |
| H r30-finite-origin-continuous-kernel-rigidity | HOLDS-FOR-SOME | Transport needs inverse resets: "`T_y(b,c)=(y XOR (b OR c),b)` ... `T_0T_0T_1T_0=[3,3,3,3]`" (finite-origin-kernel-rigidity/RESULTS.md:108-126). | `lbB_inverse_pairs.py`: no reset word for 90/150 (bijective pair maps, transport fails); Rule 210 has reset `011`, so the theorem transfers to a rule with eventually zero centre. Not separating. |
| A 166649834cba751a | USES-OR (indirect) | The anchored step (`:251-258`) contradicts the Rule 30 population-divergence theorem of section 5; the OR enters there, not at the anchored line (UNCLEAR at line level). No control claim to check. | `lbB_mask_affinity.py`: singleton population at dyadic times is 2 (Rule 90), 3 (Rule 150), 2 (Rule 210) against 253 at `t=256` for Rule 30; divergence fails for every control. |
| A 33f295c7a2f5421e | FINITE-ONLY | Graph edges `M_(t+1)=L_t XOR (M_t OR N_t)` (RESULTS-r1-c011-seam.md:219-223). Declared Rule 90 torus control confirmed at `:253-259`. | none (conditions (1)-(3) are Rule 30 derived) |
| A 393cc1f083f6401a | HOLDS-FOR-SOME | "Every calculation below uses the OR rule, including its saturation at 1" (`:71-72`); declared Rule 90 failure correct. | `lbB_sampled_words.py`: the sampled-`100` exclusion of section 2.1 holds for Rule 210 and fails for 90/150; (1)-(3) not replayed. |
| A 42631811e7474f41 | USES-OR | "Applying `FWD[30](l,m,r)=l XOR(m OR r)` twice" and the transition table (`:86-98`). Declared Rule 90 witness `0x114` correct. | `lbB_sampled_words.py`: `00000` occurs under 90, 150 and 210. Bounded-gap constraint. |
| A 61123c467d131a0a | HOLDS-FOR-SOME | The OR pin (5) `X_j(t)=1 => X_j(t+1)=1 XOR X_(j-1)(t)` (`:63-68`) is the latch; Rule 210 has it with the complement dropped. | `lbB_sampled_words.py`: `100` absent under Rule 210, present under 90/150. Declared "specific to Rule 30's OR-pin" is overstated (see flags). |
| A 878e30eac77209af | FINITE-ONLY | Four explicit Rule 30 tori (PATH.md:440-454). Declared Rule 90 bijection confirmed at RESULTS-ladder-rung2-periodic-realizability.md:341-347. | none (torus search not sub-5-minute) |
| A 8b0d3373cef377b6 | HOLDS-VERBATIM | Declared for both rules; proof uses only the all-zero fixed point (`:56-68`). | none needed |
| A 974154e19d50eaf0 (conjectured) | FINITE-ONLY | Measurement; declared Rule 90 countercontrol confirmed (`RESULTS-lock-driven-halfline.md` table row 3). | `lbB_driven_lock.py`: locking drives of 69 primitive necklaces `p<=8`: Rule 30 11 (matches source), Rule 90 0, Rule 150 0, Rule 210 62. The Rule 210 analogue of the settling assertion mostly holds at measurement strength. |
| A 9d4433eb486996b2 | HOLDS-FOR-SOME | Pin `s(t,x)=1 => s(t,x-1)=NOT s(t+1,x)` (PATH.md:2224). Rule 210 satisfies `s(t,x)=1 => s(t,x-1)=s(t+1,x)` because `g210(1,0)=g210(1,1)`. | `lbB_inverse_pairs.py`: latch true for 30 (absorbing 1) and 210 (absorbing 0), false for 90/150. "Principal separator" holds against 90/150 only (see flags). |
| A c366b88afc4610dd | FINITE-ONLY | Measurement at `T=1400`; declared Rule 90 period-6 tail confirmed. | `lbB_mask_affinity.py`: source window (cells 78..194): Rule 30 no period `<=40`, Rule 90 period 6, Rule 150 period 24, Rule 210 period 6. The Rule 30 non-periodicity is a finite distinction from all three controls. |
| A c4526cb8dfb7eb13 | HOLDS-VERBATIM | Declared holds for Rule 90; CHECK4 gates Rules 30 and 90 (PROOF.md:74-76). | none needed |
| A d0b041a00d0b0e8d | HOLDS-VERBATIM | It is the Rule 90 control. | `lbB_inverse_pairs.py`: Rule 210 left half likewise reconstructs from (centre, right) through depth 200. |
| A eba147decdb04478 | FINITE-ONLY | SMT horizon table; declared "Rule 90 appears only as a soundness control" confirmed (`:187-189`). | `lbB_horizon_cover.py`: Rule 30 rows reproduced for `w<=5`; controls have their own finite horizons (Rule 210 `p=2`: 4,4,4,7,7; Rule 90 same; Rule 150 2,2,4,4,6). |
| A f2436cda65ef8bae | HOLDS-FOR-SOME | Reset word `f_1 o f_0 o f_1 o f_0=[1,1,1,1]` (RESULTS-r1-cylinder-cover-obstruction.md:56). | `lbB_horizon_cover.py`: the two-branch cover exists for 90 and 150 (`m=n=1`) and fails for 30 and 210 (`m=n<=4`, all 16 four-bit extensions). Declared attribution to "OR saturation" overstated (see flags). |
| A f52f83e02aff1365 | FINITE-ONLY | Rule 30 background rows and four-state inverse maps (`:106-110`); declared Rule 90 collision confirmed at `:121-126`. | none (background is Rule 30's) |
| A r30-all-iterate-nonzero-tail-return-transitivity | UNCLEAR | Zero-forcing step (`:284-288`) is column-blind; "Every A, B or C sends ... highest occupied bit `b` to `b+2`" (`:292-294`) is a property of Rule 30's carry generators. Declared Rule 90 formula (19) confirmed at `:403-419`. Decided by whether Rule 210's return actions raise the highest bit by exactly two. | none |
| A r30-ar1-parity-supported-row-radius-unsat | FINITE-ONLY | Solver runs on a Rule 90 source; nothing to transfer. | none |
| A r30-backward-gauge-absorption-refuted | HOLDS-FOR-SOME | Backward state `T_y(b,c)=(y+(b OR c),b)` (`:251`); the four-rule distinction in section 7 is explicitly Rule 30 specific. | `lbB_inverse_pairs.py`: Rule 210 has the same non-merging two-bit backward state (three preimages of `(0)^Z`, one of `(1)^Z`); 90/150 have four preimages of every periodic row. Negative result. |
| A r30-black-path-flow-singleton-bias-control | control record | Constructs the radius-two control `F*`; no invariance claim to check. | none |
| A r30-cantor-coordinate-differentiability-obstruction | HOLDS-VERBATIM | Declared Rule 90 obstruction confirmed at `:246-252`. | none needed |
| A r30-cgr-eventual-zero-centre-prune | USES-OR | "the neighbour satisfies `r(t+1) = r(t) OR s(t,2)` and is eventually constant" (`:35-37`); declared `F90(0,1,0)=0` confirmed (`:45`). Rule 210 gives `r(t+1)=(1-r(t))*s(t,2)`, not monotone, so the prune fails for all three. A necessary condition on countermodels, not a closing step. | none |
| A r30-characteristic-zero-basin-period-spectrum | HOLDS-FOR-SOME | Finiteness and periodicity of `Q_n` use left permutivity (`:189-192`, verbatim); the spectrum uses `F(1^Z)=0^Z` (`:180-181`) and the cyclic `010` reset, which fail for Rule 210 (`1^Z` is fixed) and 150. | `lbB_inverse_pairs.py`: preimage counts of periodic rows differ per rule; spectrum not recomputed. |
| A r30-cyd-exact-sharp-deadline | HOLDS-VERBATIM (mechanism); FINITE-ONLY (inputs) | Inverse equation (3) (`:89`) and left permutivity (`:117`) give the deadline for any control given a periodic-neighbour cylinder; the cylinders are Rule 30's. | none |
| A r30-deep-finite-ancestry-common-exterior-cube | HOLDS-FOR-SOME | Resets `0010`, `1010` (`:124-129`); declared Rule 90 parity failure confirmed (`:260-262`). Rule 210 has resets, mechanism transfers. | `lbB_inverse_pairs.py` (reset words) |
| A r30-descent-wave-mersenne-source | HOLDS-VERBATIM (identity) | `F(x)=Bx+a(x)` with `a_i=x_i(1+x_(i+1))` (`:19-26`) is the definition of Rule 30 as Rule 90 plus a source; every `p XOR g` decomposes this way. No separating content. | none |
| A r30-dro-uniform-reset-exclusion | FINITE-ONLY (extinction); HOLDS-VERBATIM (limit argument) | Inverse-row enumeration `x_(j-1)=y_j XOR (x_j OR x_(j+1))` with at most four preimages (`:53-63`) holds for every control; the excluded background `B_p` is Rule 30's. Declared scope (Rule 90 template not excluded) consistent. | none |
| A r30-entropy-profile-right-threshold | HOLDS-FOR-SOME | Monotone profile is left permutivity; the cap `h_*=log_2 lambda`, `lambda^3-lambda^2-2=0` (`:21-24`) is the entropy of Rule 30's four-state inverse-ambiguity core (`:219`). Declared Rule 90 mirror law confirmed (`:590`). Rule 210 has its own ambiguity core with another constant. | none |
| A r30-exponential-gibbs-rigidity | HOLDS-FOR-SOME | Source: "the same sufficient-rate Gibbs classification applies to Rule 210, whose actual singleton center is eventually zero" (`:147`). Declared control correct. | none needed |
| A r30-finite-window-autonomous-factor-no-go | HOLDS-VERBATIM | "the obstruction holds for Rule 90 as well" (`:74-76`); uses `f(f(d,b,c),b,c)=d` (`:53`). | none needed |
| A r30-five-row-no-reset-classification | HOLDS-FOR-SOME | Window census on `010` (Rule 30's reset word), the `00111` five-cycle and `F(1^Z)=0^Z` (`:37-58`) are Rule 30's; the invariant-law reduction is left permutivity. Declared "Rule 90 lacks the Rule 30 inverse resets" (`:248-251`) confirmed. | `lbB_inverse_pairs.py`: Rule 210 reset word `011`; its analogue would use a different census. |
| A r30-fixed-time-zero-wall-fiber-saturation | HOLDS-FOR-SOME | `2^T` inverse streams by `x_(j+1)=y_j XOR (x_j OR x_(j-1))` (`:97`, verbatim); the synchronizing word `1101` (`:137`) needs merging. Declared Rule 90 injective, energy `2^-T` (`:276`) confirmed. Rule 210 merges. | `lbB_inverse_pairs.py` |
| A r30-frng-rule90-filter-kills-complexity-growth | HOLDS-VERBATIM | It is the filter itself. | none |
| A r30-geom-single-column-blindness | HOLDS-VERBATIM | Density-zero argument, rule-free (`:18-21`). | none |
| A r30-invariant-sft-finite-seed-rigidity | HOLDS-FOR-SOME | Entropy preservation is left permutivity; the fair-value forcing at each period doubling of the tails `0^n w 0^inf` under Rule 30's `G` (notes) is where the specific inverse enters; the sofic form fails for Rule 90 by the duplicated-pair control (invariant-sofic-zero-rigidity/RESULTS.md:619-635). The SFT form is not decided for any control by the sources. | none |
| A r30-invariant-sofic-zero-loop-rigidity | UNCLEAR | Return actions of finite tails and Parry transport (`:376-392`) do not visibly use the OR; declared Rule 90 control (`ell=2`, `lambda=sqrt 2`, RESULTS.md:619-635) confirmed but it does not test the one-zero-loop case. Decided by a Rule 90 or 210 proper irreducible invariant support with a zero self-loop. | none |
| A r30-la3-neighbour-to-even-sample-translation | HOLDS-FOR-SOME | "This calculation uses the Rule 30 OR: replacing OR by Rule 90 removes the odd-phase pin to 1" (`:53-54`). Under Rule 210 the odd-phase pin is `col_-1(2i+1)=0` and `col_-1(2i)=1 XOR e(i)` is unchanged, so all three equivalences hold. | none (algebraic) |
| A r30-left-permutive-marked-recurrence-obstruction | HOLDS-VERBATIM | "both assertions hold for every binary radius-one cellular automaton with that property" (`:172-175`). | none needed |
| A r30-m2p-cycle-length-unsat | FINITE-ONLY | DRUP certificates; declared Rule 90 counterdiagram confirmed (`:59-64`). | none (solver) |
| A r30-msbk-exhaustive-regression-n5 | HOLDS-VERBATIM (n/a) | "No Rule 30 content" (record scope). | none |
| A r30-one-site-nonnull-continuous-corridor | HOLDS-FOR-SOME | Signed transfer `Lh=(-1)^(z0 OR z1)h(Gz)` and distant inverse resets (notes; `:211-222`); declared Rule 90 mirror law confirmed (`:367-393`). Rule 210 has resets. | `lbB_inverse_pairs.py` |
| A r30-p1ca-boundary-pin-state-cut | FINITE-ONLY | Automaton census with the pin; declared Rule 90 violations (notes) consistent with `:127-129`. Rule 210 admits the sign-flipped pin. | none |
| A r30-paired-trace-marked-mismatch-budget | HOLDS-VERBATIM | Proof uses the marked edge, left reconstruction and the centre identity (`:78-89`); Rule 90 section (`:106-125`) attains the order. | none needed |
| A r30-r90c-outcome-b-ruled-out | FINITE-ONLY | Rule 90 census control; its caveat 3 (`:772-774`) records that `carry_transducer.py`'s `use_or=False` control is Rule 150, not Rule 90. | none |
| A r30-rational-moving-adjacent-obstruction | HOLDS-VERBATIM | "Rule 30 can be solved for its left input" (`:78-82`); scope says the argument applies to Rule 90. | none needed |
| A r30-rlq-complete-label-unsat | FINITE-ONLY | DRAT certificates on a Rule 150 source. | none |
| A r30-rlq-source-independence-r8 | FINITE-ONLY | DRAT certificate on a Rule 150 source. | none |
| A r30-rule210-characteristic-positive-entropy-control | control record | About Rule 210 itself; confirms Rule 210 shares "reset structure, positive-word degree and two-bit front growth" with Rule 30 (record scope). | none |
| A r30-rule22-dependent-xor-correction | HOLDS-VERBATIM | "The same theorem holds for Rule 90" (`:60-62`). | none needed |
| A r30-short-return-entropy-gradient | HOLDS-FOR-SOME | Fiber budget and the constant `log_2(7/5)` come from Rule 30's return languages (`:13-20`, `:62-68`); the step "both eventual-zero and eventual-one tails map to eventual zero" (notes) needs `F(1^Z)=0^Z`, false for 210 and 150. Declared Rule 90 control confirmed (`:67`, `:381`). | none |
| A r30-singleton-secant-observation-controls | FINITE-ONLY | Signed secant coefficients `1-2(y_i OR y_(i+1))` on actual singleton rows (`:74-76`); declared Rule 90 reflection control confirmed (`:181`). Negative results. | none |
| A r30-sofic-common-vertex-return-groups | UNCLEAR | Transport (12f) uses only that `G` is a triangular permutation on finite right-zero words (`:510-512`, column-blind); level-transitivity of `K=<A,C>` is Rule 30's carry group. Declared Rule 90 control confirmed (RESULTS.md section 7). | none |
| A r30-src-cover-operator-theorem | HOLDS-VERBATIM (operator); HOLDS-FOR-SOME (extinction) | Compactness argument (`:24-33`) is rule-free; declared "Rule 90 has the full right-row space as an immediate fixed point" confirmed. | `lbB_horizon_cover.py`: cover exists for 90/150, fails for 30 and 210. |
| A r30-src-missing-observation-words | HOLDS-FOR-SOME | OR-identity rows: "a zero boundary followed by an odd number of ones forbids consecutive return observations one. This uses the OR nonlinearity" (`:125-128`). | `lbB_sampled_words.py`: `11` (drive `01` stride 2, drive `0111` stride 4) occurs under 90, 150 and 210; `010` (drive `0011` stride 4) occurs under 90/150 but is missing under Rule 210 (only two sampled words). `10101` at stride 8 not replayed (`2^34` cones). Declared "Rule 30-specific" overstated for the `010` row (see flags). |
| A r30-tpsn-rule90-right-cone-surjectivity | HOLDS (Rule 90 theorem) | Affine surjectivity of the Rule 90 cone (`:196-212`); consistent with the replays (every sampled word occurs under 90). | `lbB_sampled_words.py` |
| A r30-travelling-wave-finiteness-subsystem-audit | HOLDS-VERBATIM | Stated for every binary radius-one left-permutive automaton (`:15-18`). | none needed |

Counts by primary label (82 records): HOLDS-VERBATIM 31 (H 12, A 19; the A count includes the
two control records and three records with no Rule 30 content), HOLDS-FOR-SOME 18 (H 2, A 16),
USES-OR 9 (H 6, A 3; four of them definitional or bounded identities, one a refutation),
FINITE-ONLY 21 (H 7, A 14), UNCLEAR 3 (A 16, 35, 51 of the A order above).

## Self-declared control invariance that is wrong or overstated

No record that declares "holds for Rule 90" was found to rest on the OR: c4526cb8dfb7eb13,
8b0d3373cef377b6, r30-prs-driven-lhp-mismatch-interval, r30-finite-ancestry-suffix-fibers,
r30-rational-moving-adjacent-obstruction, r30-rule22-dependent-xor-correction,
r30-finite-window-autonomous-factor-no-go, r30-cantor-coordinate-differentiability-obstruction,
r30-left-permutive-marked-recurrence-obstruction, r30-travelling-wave-finiteness-subsystem-audit
and r30-paired-trace-marked-mismatch-budget all prove their Rule 90 claim in the cited section.
Every "Rule 90 fails" claim checked by replay is correct. The defects are all in the other
direction: a Rule 90 failure presented as OR-specificity when Rule 210 shares the mechanism.

- 61123c467d131a0a: scope "specific to Rule 30's OR-pin". The lemma holds under Rule 210
  (`lbB_sampled_words.py`), whose centre is eventually zero. It is latch-specific, not
  OR-specific.
- 9d4433eb486996b2: "the principal Rule 30/Rule 90 separator". Rule 210 has the identical latch
  pin with the complement removed. The pin separates Rule 30 from the linear controls only.
- f2436cda65ef8bae: notes "confirming the source is Rule 30's OR saturation". Rule 210 fails the
  same two-branch cover (`lbB_horizon_cover.py`); the source is the non-injective inverse pair map.
- r30-src-missing-observation-words: scope "Rule 90 realizes both new forbidden Rule 30 sampled
  words, so these are Rule 30-specific". The `0011`/stride-4 word `010` is missing under Rule 210
  as well.
- r30-la3-neighbour-to-even-sample-translation: scope "depends on the OR in Rule 30". The
  translation holds under Rule 210 with the odd-phase pin at 0.
- r30-tpsn-rule90-right-cone-surjectivity: "every Rule 30 mask obstruction used in this programme is
  genuinely OR-dependent" is true against Rule 90 only; Rule 210's free right cone has its own
  mask obstructions (two sampled words under `0011`/stride 4).
- r30-r90c-outcome-b-ruled-out: the source itself records that the repository's
  `carry_transducer.py` `use_or=False` control is Rule 150 mislabeled as Rule 90 (`:772-774`); any
  record that cites that control as Rule 90 inherits the defect.
- 393cc1f083f6401a (mild): the Rule 90 failure count is genuine, but the OR-pin lemma of section
  2.1 that the record's notes attribute to the OR transfers to Rule 210.

## OR entry point

Among the 82 records the steps that fail for all three controls are: c227f1a19f95bfdf (R5, `11`
and `00000` excluded from even samples), 42631811e7474f41 (five zero-phase zeros), the
OR-identity rows of r30-src-missing-observation-words (`11` under drives `01` and `0111`),
r30-cgr-eventual-zero-centre-prune, r30-mask-depth-five-affinity-obstruction (a refutation), the
population divergence behind 166649834cba751a, the Rule 30 constants `h_*`, `log_2(7/5)`,
`{1} union {3*2^k}`, `00111`, `F(1^Z)=0^Z` inside the measure-rigidity records, and the finite
non-periodicity measurements of c366b88afc4610dd and 974154e19d50eaf0. Every one of these is a
bounded local identity, a finite computation, a numerical constant, or a negative result. None is
an all-`n` mechanism that closes P1, P2 or P3; the necessary-condition records (R5, five-zero,
eventual-zero prune) are satisfied by Rule 30's actual orbit and bound gaps only.

The first USES-OR step in the H batch's intended chain is R5 (c227f1a19f95bfdf, line 33-41 of
RESULTS-RIGHT-FILTERED-MORTALITY.md); everything downstream of it in the alternating-centre
programme (d1b46183d52efcfe's masks, the endpoint machine of the RW and cap18 records, the
period-three signature) is a finite certificate or a coordinate identity on Rule 30's own machine.

## Verdict

OR ENTERS ONLY IN CENSUSES. Of the 82 records, every all-`n` statement is either column-blind
(31 records: left permutivity, advancing edge, finite support, shift or compactness arguments) or
shared with Rule 210 (18 records: inverse resets, non-injective fibers, the latch pin, the gated
mask), and the OR appears only in finite Rule 30 computations, bounded local identities and Rule
30-specific constants. The batch contains no candidate mechanism that fails for all three
controls and quantifies over all `n`.

## Column-blind list

HOLDS-VERBATIM (argument goes through for Rules 90, 150 and 210 unchanged):
r30-prs-driven-lhp-mismatch-interval, r30-bfc-fourier-centre-current-equivalence,
r30-bfc-optimal-localization-frequency, d1b46183d52efcfe (Lemma U), r30-afa-carry-context-closure,
r30-rlq-additive-context-closure, r30-s3-wall-trace-full-shift-conjugacy, 7e73f8c439ee894e,
r30-prs-left-finite-adjacent-period-obstruction, f0f0085940347bcd,
r30-finite-ancestry-suffix-fibers, r30-driven-zero-origin-prefix-control-nonsynchronization
(bijection), 8b0d3373cef377b6, c4526cb8dfb7eb13, d0b041a00d0b0e8d,
r30-cantor-coordinate-differentiability-obstruction, r30-cyd-exact-sharp-deadline (mechanism),
r30-descent-wave-mersenne-source, r30-dro-uniform-reset-exclusion (limit argument),
r30-finite-window-autonomous-factor-no-go, r30-frng-rule90-filter-kills-complexity-growth,
r30-geom-single-column-blindness, r30-left-permutive-marked-recurrence-obstruction,
r30-msbk-exhaustive-regression-n5, r30-paired-trace-marked-mismatch-budget,
r30-rational-moving-adjacent-obstruction, r30-rule22-dependent-xor-correction,
r30-src-cover-operator-theorem (operator), r30-tpsn-rule90-right-cone-surjectivity,
r30-travelling-wave-finiteness-subsystem-audit.

Column-blind against Rule 210 (HOLDS-FOR-SOME; holds for the nonlinear control whose centre is
eventually zero, fails only for the linear controls): r30-spatial-mask-exact-left-reconstruction,
r30-finite-origin-continuous-kernel-rigidity, 393cc1f083f6401a (section 2.1), 61123c467d131a0a,
9d4433eb486996b2, f2436cda65ef8bae, r30-backward-gauge-absorption-refuted,
r30-characteristic-zero-basin-period-spectrum (finiteness), r30-deep-finite-ancestry-common-exterior-cube,
r30-entropy-profile-right-threshold (mechanism), r30-exponential-gibbs-rigidity,
r30-five-row-no-reset-classification (mechanism), r30-fixed-time-zero-wall-fiber-saturation,
r30-invariant-sft-finite-seed-rigidity (mechanism), r30-la3-neighbour-to-even-sample-translation,
r30-one-site-nonnull-continuous-corridor, r30-short-return-entropy-gradient (mechanism),
r30-src-cover-operator-theorem (extinction), r30-src-missing-observation-words (`010` row).
