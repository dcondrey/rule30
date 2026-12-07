# Control-rule filter, target A: the 28 most-depended-on proved P1 records

Date: 2026-09-29. Protocol: `PROTOCOL.md` in this directory. Target: the first 28 ids of
`high_indegree_proved_p1` in `targets.json`, the proved P1-relevant records with the highest
in-degree in the catalog's `depends_on` graph. Controls: Rule 90 (g = r), Rule 150 (g = q XOR r),
Rule 210 (g = NOT q AND r), all with a false P1. Every classification below was made from the
cited source section, not from the catalog text. Paths are relative to `13-rule30/`; `D` stands
for `docs/rule30/RESULTS-other/`, `E` for `experiments/rule30/`.

One structural fact organises the table. Writing g_30(q,r) = q OR r = q + (1+q)r and
g_210(q,r) = (1+q)r over F_2, Rule 30 and Rule 210 differ by exactly the centre bit: g_30 = q + g_210.
So every identity in which the right neighbour enters only through the mask (1+q)r, "a shared 1
hides the differing right neighbour", holds for Rule 210 verbatim or up to a known additive term.
Such identities are shared by a rule whose centre column is 1 then all zeros; they are not the OR.
The OR proper is the absorbing forward property g(1,r) = 1, that is r' = r OR x_2 = 1 whenever r = 1
under a zero centre, and its consequences (01 absorbing under a constant-one wall, the nine-step
capture, the 0^d 1^(g-d) neighbour shape on zero runs, the distance-one and distance-two mask laws).
Under Rule 210, g(1,r) = 0, so a 1 at the right neighbour is erased rather than kept, and each of
those consequences fails.

## Table

| # | id | classification | where the OR enters, or why it does not | control replay |
|---|----|----------------|------------------------------------------|----------------|
| 1 | r30-gtb-survivor-mass-lemma | HOLDS-VERBATIM | `D/RESULTS-guarded-two-block-lift.md:496,499`: "Every group element commutes with adding (1,0)." and "translation maps each guard line to the parallel one, which is its complement". Uses only the entry-supply, balanced-guard and triangular-extension lemmas (rows 2, 4, 16) and the (1,0)-fixing affine group, which every radius-one left-permutive rule produces (see row 16). | none needed; see row 3 for what the same engine does under Rule 210 |
| 2 | r30-gtb-entry-supply-lemma | HOLDS-VERBATIM | `…lift.md:365-368,371`: the proof reads "by group elements that depend only on the shared lower column, by the triangular extension lemma" and "Every group element has linear part fixing (1,0)". No table fact enters; the entry-type table is a property of a subgroup of the (1,0)-fixing affine group, which exists for every g. | none |
| 3 | r30-cap18-index15-guarded-lift-depth15 | FINITE-ONLY | A survivor table for Rule 30's family 213(13)^a1213(13)^b03; the engine hard-codes the OR at `E/two_block_column_orbit.cpp:35-36,72-73` (`v = (pair & 1) ^ (previous \| b); u = (pair >> 1) ^ (v \| a)`). | `lbA_two_block_family_certificate.py` on `lbA_two_block_column_orbit_210A/B.cpp`. Rule 30 reproduces the record (62, 125 survivors at depths 8, 12; cap at 16). Rule 210, operand order A (middle = first operand): survivors 1, 1, 0 at depths 4, 8, 12, joint states 16, 88, 256, family uniformly mortal at depth 12. Order B: mortal at depth 4 with 2 joint states. Qualitatively different: the open Rule 30 family closes trivially under Rule 210. |
| 4 | r30-gtb-balanced-guard-recurrence | HOLDS-VERBATIM | `…lift.md:139-140` writes the scan as `v <- v XOR constant; u <- u XOR (v OR constant)`, but the proof uses only that the second map is affine in v ("The final condition u=v pulls back to either a=constant or a+b=constant", 140-141). For any g, v -> g(v, constant) is a one-variable Boolean function, hence affine over F_2, so exactly two of four lifts pass and the accepted set is one of the four lines. Under Rule 90 only the a+b = constant type occurs, which is still "one of" the four. | none |
| 5 | r30-gtb-guarded-lift-lemma | HOLDS-VERBATIM | `…lift.md:94-95`: "Both block maps are bijections on the fixed-A_0 slices. Thus a finite closed reachable graph is a union of cycles". The exact-cover proof (110-120) is closure bookkeeping in a permutation graph; bijectivity on slices follows from the affine triangular form, which holds for every g. | none |
| 6 | r30-mask-two-sided-finite-origin-gluing | HOLDS-FOR-SOME (210 verbatim up to a known term; 90, 150 with the full right column in place of Z) | `E/local-manifold-coordinates/RESULTS-MASK-FIBERS.md:97`: `C_(t+1) = ell_B^C(t) + C_t + (1+C_t) r_P^C(t)`, the OR rewritten as XOR plus mask. Under Rule 210 the same line reads `C_(t+1) = ell + (1+C_t) r`, so alpha_C loses its `+C` term and the gluing criterion alpha_C(B) = beta_C(P) is unchanged in form. The control paragraph (122-140, "r(t+1) = r(t) OR x_2(t)" at 134) uses the absorbing OR and is the only USES-OR sentence in the section. | none |
| 7 | r30-cap18-language-audit | FINITE-ONLY (all-length statement proved by finite closure of Rule 30's inverse-count automaton) | The language is defined by the Rule 30 preimage scan, `E/bounded_capacity_language.py:40-42` (`vv = v ^ (p \| b); uu = u ^ (vv \| a); if V ^ (u \| vv) != VV …`). | not replayed: the automaton is an inverse count with Rule 30 birth-suffix conventions (legal origins 2, 3; tail symbol 3-s; guard u = v) whose Rule 210 analogue is not a one-line patch. A concurrent script `cap18_capacity_control.py` in this directory addresses this and is not evidence for this report. |
| 8 | r30-cap18-joint-three-closed | FINITE-ONLY | Same engine as row 3. | Rule 30 reproduces all three: index 5 dies at depth 24 (1048576 joint states), index 12 at 4, index 27 at 16. Rule 210 order A: index 5 dies at depth 12 (16 states), index 12 at 4, index 27 never dies through depth 24 (a fixed 4-state orbit with 2 survivors at every depth 4..24). Order B: all three die by depth 8. The closure depths and, for index 27, the mortality verdict itself change with the rule. |
| 9 | r30-tfs-four-adic-recurrence-identity | HOLDS-VERBATIM | `D/RESULTS-third-frequency-scale-target.md:99-102`: "It is also an identity for arbitrary binary sequences after defining b_t = s_t*tau_t; its validity alone provides no Rule-30-specific estimate." The record's own scope says the same. | none |
| 10 | r30-mask-initial-left-triangular-bijection | HOLDS-FOR-SOME (210 verbatim with A_1 = sigma C + Z; 90, 150 with the full right column R in place of Z and 2^n in place of 2^(zeros)) | `RESULTS-MASK-FIBERS.md:25-26`: `A_0 = C, A_1 = sigma C + C + Z, A_k = sigma A_(k-1) + A_(k-1) + A_(k-2) + A_(k-1) A_(k-2)`; the bijection uses only 41-43, "only A_(k-1)(t+1) contains the newest bit Z_(t+k-1), again with coefficient one", which is left-permutivity. The mask Z = (1+C)R is sufficient boundary information exactly when g(1,r) is constant in r, true for 30 and 210, false for 90 and 150. | none |
| 11 | r30-activation-delay-event-metric | USES-OR | `E/activation-delay-defects/RESULTS.md:37-41`: "During a zero boundary update the right-neighbor rule is r_(t+1) = r_t OR x_2(t). (2) … the observed word is uniquely 0^(d) 1^(g-d). (3)". Absorbing 1. Under Rule 210 the zero-boundary update is r_(t+1) = (1-r_t) x_2(t), which turns a 1 off, so the neighbour word on a zero run is not of the form 0^d 1^(g-d); Rules 90 and 150 have r_(t+1) = x_2 and r_t + x_2. | none |
| 12 | r30-mask-reduced-degree-packing-bound | USES-OR | `RESULTS-MASK-AFFINITY.md:348-350` rewrites every product at distance one or two by the laws of row 20, and 372-382 proves the zero-run identity by "the right neighbor starts at one and remains one through all intervening zero-driven updates". Absorbing 1; fails for all three controls (row 20). Only the triangular term Z_(k-1) at 352 is generic. | none |
| 13 | r30-cap18-idx34-ordered-defect-dictionary | USES-OR (in the derived operators; the commutation algebra is generic) | `E/cap18-prefix-relations/RESULTS-ORDERED-DEFECT.md:19-24`: `c = previous OR b, V = v XOR c, U = u XOR (V OR a)`, and 61. Identity (3) at 109-112 is formal group algebra from `A S = S D E` (51), but E, S, P and P(0) = 100(3322)^infinity (125) are computed from this scan and are Rule 30 data. | none |
| 14 | r30-fed-endpoint-triangle-is-half-plane-chart | HOLDS-FOR-SOME (210 with the odd-time pin l_t = 0; fails for 90, 150) | `E/p1-period2-invariant/RESULTS-FORWARD-ENDPOINT-DICTIONARY.md:54-55`: "c_(t+1) = l_t XOR (c_t OR r_t) forces l_t = 1 at odd t"; 59: the inverse step. The chart is a coordinate change between two objects built from one pair-step (`carry_action`, `dyadic_periodicity_analyzer.py:38-42`) and goes through for any rule's pair-step. The pin determines column -1 from the centre only when g(1,r) is constant in r: Rule 210 gives l_t = 0 at odd t; Rules 90 and 150 leave l_t + r_t or l_t + 1 + r_t and no chart. | none |
| 15 | r30-s3-section-count-unbounded-not-finite-state | HOLDS-VERBATIM | `…/r-structure/theory-s3/refute-knot-theory.md:48` (U-a uses only injectivity of c, "left-permutivity"); 50 (U-b): "reads (x_(p+t+2), x_(p+t+1), x_(p+t)) = (0,0,1), and 0 XOR (0 OR 1) = 1" and "three zeros, so it stays 0". Only g(0,0) = 0 (quiescence) and the left-permutive form are used; the right edge of a finite row moves right by exactly one for every rule p XOR g with g(0,0) = 0. | none |
| 16 | r30-gtb-triangular-extension-lemma | HOLDS-FOR-SOME (affine form for all; dihedral group of order 8 with order-4 elements for 150 and 210; Rule 90 gives the Klein four-group) | `…lift.md:51-55`: "put c = p OR B. The new pair satisfies v = b + c, u = a + (v OR A) = a + (1+A)*b + A + (1+A)*c". For general g: v = b + g(p,B), u = a + g(v,A), and g(v,A) is affine in v, so the form (a + t b + e, b + c) holds for every rule. Rule 210 gives t = A, Rule 150 t = 1, Rule 90 t = 0; the "orders 1, 2, 4" and "period ratio 1, 2 or 4" clauses (69-70) need t = 1 to occur and fail only for Rule 90. | none |
| 17 | 7254f7ae936e59b6 (binary-wedge census) | FINITE-ONLY | Exhaustive census through n = 29 in the endpoint-symbol formalism; the kernel is a hand-derived bit-sliced Rule 30 identity, `E/p1-period2-invariant/constant_tail_bitsliced_derivative.py:27-30` (`activity = left_high \| left_low` …), not a rule table. | not replayed here: a faithful Rule 210 kernel needs the bit-sliced identities re-derived in the pair alphabet, beyond a five-minute patch. A concurrent `wedge_control_census.py` in this directory addresses this and is not evidence for this report. |
| 18 | r30-cap18-guarded-lift-reproduces-two-closed-seam-certificates | FINITE-ONLY | Machinery control; engine `E/two_block_guarded_lift.cpp:62,68` (`v=(pair&1)^(previous\|b), u=(pair>>1)^(v\|a)`). | the joint-column engine replay of row 8 covers the same two families: under Rule 210 index 5 closes at depth 12 (order A) or 4 (order B) instead of 24, and index 27 either never closes (order A) or closes at 8 (order B) instead of 16. |
| 19 | r30-trace-tail-normal-form-reversibility | USES-OR | `E/p1-period2-invariant/RESULTS-TRACE-LEFT-EDGE.md:52-53`: "in the potentially affected O seam, the shared center value 1 masks the differing right neighbor", and 59-60: "The Rule 90 control fails already after one step for {0} versus {0,1}". The masking is shared with Rule 210, but the rewrite also needs the successor tails 11/101 and 01/011 (46-49), which are table data. | `lbA_tail_rewrite_control.py` (300 random prefixes u, both rewrites, 120 steps): diverging centre traces in 0 of 600 pairs for Rule 30, 96 of 600 for Rule 210, 600 of 600 for Rules 90 and 150. The rewrites fail for all three controls. |
| 20 | r30-mask-four-column-affine-reconstruction | USES-OR | `RESULTS-MASK-AFFINITY.md:73-74`: "When Z_j = 1, the actual right neighbor has r_j = 1 and C_j = 0. Consequently r_(j+1) = 1 and r_(j+2) = 1 + C_(j+1)". Absorbing 1 under a zero centre. Under Rule 210, r_j = 1 and C_j = 0 give r_(j+1) = 0, so the distance-one law becomes Z_j Z_(j+1) = 0 and the displayed identities are false; Rules 90 and 150 have no law of this shape. | none |
| 21 | r30-mask-depth-nine-essential-cubic | FINITE-ONLY | z3 witness with the OR hard-coded, `E/local-manifold-coordinates/mask_degree_nine_cube.py:23-30`. | `lbA_mask_degree_nine_cube.py` (mask (1+C) x_1 kept, first column and column recurrence rewritten with the rule's g, 60 s solver limit). Rule 30: sat, reproduces centre 0110010010 and the eight masks, output parity odd. Rule 210: unsat at depths 9, 10, 11 and 12 (each a definite unsat, not a timeout). Qualitatively different: no eight-mask cube with odd output parity exists under Rule 210 at any of these depths. |
| 22 | r30-paired-front-exact-renewal-law | HOLDS-FOR-SOME (210 verbatim; 90, 150 with the gate g_t replaced by the unconditional right disagreement) | `E/p1-period2-invariant/RESULTS-PAIRED-FRONT-RETURN.md:31-33` (1) and 37-40 use left-permutivity and speed one; 45: "The center equation gives delta(t,-1) = g_t" with g_t = (1-c_t) delta(t,1) (22); 65-68: "A one there masks that propagation". g(c,r) - g(c,r') = (1-c)(r-r') for both Rule 30 and Rule 210, so the gate and the renewal law are identical under 210. | none |
| 23 | r30-tp3-unconditional-residual-absorption | UNCLEAR | The theorem (`E/tp3-ordered-language/RESULTS.md:52-129`) is finite-state algebra on the generators a, b, c of 27-34 with `ROOT_XOR = (0,1,1)` (`period3_011_zero_tail_dual.py:27-33`). The generators come from `D/RESULTS-period3-active-core.md:47-53`: "Raw symbols 10 and 11 are indistinguishable: both have first bit one, OR-value one … 00 -> 0, 01 -> 1, {10,11} -> 2". Rule 210 makes the same merge (g(1,0) = g(1,1) = 0) with root flip 0 for c instead of 1, so it has an analogous dual with different generators; Rules 90 and 150 make no merge. Decided by rebuilding the 011 zero-tail dual with Rule 210's flips and rerunning `verify.py`; not done here. | none |
| 24 | r30-constant-wall-uniform-checkerboard-invasion | USES-OR | `E/one-way-rise-wave/RESULTS-PERIODIC-DRIVE-INVASION.md:96-99`: "00 -> 10 or 11; 01 -> 01; 10 -> 00 or 01; 11 -> 00. (2) In particular 01 is absorbing", the no-five-zero theorem at 107-110, and 193-198: "The OR gate is essential. Rule 90 has a fixed infinite right row 101101101... under the constant-one wall … the universal capture conclusion fails." Under Rule 210 with wall 1 the pair 01 maps to 00, so 01 is not absorbing either. | none (the source's own Rule 90 control at `verify_periodic_drive_invasion.py:121-127`) |
| 25 | r30-reset-mask-periodic-word-families | USES-OR | `E/long-zero-basin-entry/RESULTS.md:80`: "Under a zero boundary, x_1' = x_1 OR x_2", the nine-step capture inherited from row 24, the return chain 110 `10101 -> 00101 -> 11101 -> 00001 -> 10011 -> 01110 (4)` and 128-129 "every zero block of length at least 22 restores 10101". Absorbing 1 and table data; 193-195 records the source's own Rule 90 substitution control. | none (source's `verify_entry.py:81`, `out = (l^(c\|r)) if rule==30 else (l^r)`) |
| 26 | r30-nonstationary-reverse-kernel-rigidity | HOLDS-FOR-SOME (structure for Rule 90 by the source's own statement; constants are Rule 30's) | `E/nonstationary-entropy-rigidity/RESULTS.md:138,142`: "The final two output bits are exactly (b XOR d_0, d_0 OR d_1)" and the pair images "{00,01,11} and {10,11,01} (6)", giving the 5d peel at 127-128 and 5^ceil(M/2) at 177; 236-243: "the same proof structure also applies to Rule 90 … the last two output bits vary bijectively", with G90 and sign (-1)^(z_1). The entropy identity, left translation limit and left-permutive coding are generic; 5 and 1/sqrt(5) are not re-derived for any control. | none |
| 27 | r30-cap17-mortality | FINITE-ONLY (uniform statement by finite classification of Rule 30's counted automaton) | `E/bounded_capacity_language.py:40-42` (as row 7) and `E/six_ancestor_family_orbit.cpp:18` (`v=(pair&1)^(previous\|b), u=(pair>>1)^(v\|a)`); N = 24 and D = 14 are Rule 30 data. | not replayed, same reason as row 7. |
| 28 | r30-cap18-language-frontier | FINITE-ONLY | `E/capacity_language_decomposition.py --cap 32` over the same counted automaton (row 7). | not replayed, same reason as row 7. |

Counts: HOLDS-VERBATIM 6 (rows 1, 2, 4, 5, 9, 15), HOLDS-FOR-SOME 6 (rows 6, 10, 14, 16, 22, 26), USES-OR 7 (rows 11, 12, 13, 19, 20, 24, 25), FINITE-ONLY 8 (rows 3, 7, 8, 17, 18, 21, 27, 28), UNCLEAR 1 (row 23); total 28.

## Control replays run

| script (this directory) | replays | Rule 30 result | Rule 210 result |
|---|---|---|---|
| `lbA_two_block_family_certificate.py` with `lbA_two_block_column_orbit_210A.cpp`, `…210B.cpp` (log `lbA_two_block_family.log`, JSON `lbA_two_block_family_{rule30,210A,210B}.json`) | rows 3, 8, 18: joint-column orbits of families 5, 12, 27, 15 at depths 4..24, 90 s per family | families 5, 12, 27 mortal at depths 24, 4, 16; family 15 reaches 125 survivors at depth 12 and the 2,000,000 state cap at 16 | order A: mortal at 12, 4, never (2 survivors, 4 states at every depth), 12; order B: mortal at 4, 4, 8, 4 |
| `lbA_mask_degree_nine_cube.py` (JSON `lbA_mask_degree_nine_cube_{30_d9,210_d9..d12}.json`) | row 21 | sat, the recorded witness | unsat at depths 9-12 |
| `lbA_tail_rewrite_control.py` (log `lbA_tail_rewrite_control.log`) | row 19 | 0 of 600 pairs diverge | 96 of 600 diverge (90 and 150: 600 of 600) |

The two operand orders for Rule 210 exist because the engines write the scan with the symmetric OR,
so the source does not record which operand is the middle cell; both orders were run and both give a
qualitative change, in opposite directions for family 27. The Rule 30 runs reproduce the catalog
numbers exactly, which validates the driver. No verifier was run on the Rule 210 outputs because
`verify_two_block_family.py` and `panel/cert33.py` hard-code Rule 30.

## OR entry point

The 28 records do not form one chain; they are the supports of three chains and a few leaves.

Capacity and guarded-lift chain (rows 1, 2, 4, 5, 16, then 3, 7, 8, 18, 27, 28, 13): no all-n step
uses the OR. The five guarded-lift lemmas hold for every radius-one left-permutive rule because a
one-variable restriction of g is affine over F_2, and the whole eight-element group with its
(1,0)-fixing structure is the affine group of that form. The OR appears only in the finite
computations (rows 3, 7, 8, 18, 27, 28) and in the numerical operators of row 13. The replay of
rows 3 and 8 shows where the table content actually lives: under Rule 210 the first-star orbits stop
growing (family 15: 8, 16, 32 states at depths 4, 8, 12 against Rule 30's 16, 128, 256, and joint
states 16, 88, 256 against 128, 15104, 441088) and the family dies at depth 12. The period-doubling
and survival that the lemmas organise, not the lemmas, are Rule 30's.

Mask chain (rows 10, 6, then 20, 12, 21): the OR enters at row 20,
r30-mask-four-column-affine-reconstruction, `RESULTS-MASK-AFFINITY.md:73-74`, "When Z_j = 1, the
actual right neighbor has r_j = 1 and C_j = 0. Consequently r_(j+1) = 1". Everything before it
(the triangular bijection and the two-sided gluing) is shared with Rule 210 up to the additive
centre term, and the degree-nine cube (row 21) is a Rule 30 census whose Rule 210 counterpart is
empty through depth 12.

Wall and basin leaves (rows 24, 25, 11, 19): each is USES-OR at the absorbing forward update,
r' = r OR x_2, quoted per row. They are leaves here: none of the other 24 records depends on them.

Standalone column-blind leaves: rows 9, 14, 15, 22, 26.

## Verdict

OR ENTERS AT r30-mask-four-column-affine-reconstruction (`RESULTS-MASK-AFFINITY.md:73-74`) for
the mask chain. OR ENTERS ONLY IN CENSUSES for the capacity and guarded-lift chain: every all-n
statement there (rows 1, 2, 4, 5, 16) is column-blind, the OR appears only in Rule 30 computations
(rows 3, 7, 8, 18, 27, 28) and in row 13's derived operators, and that chain has no candidate all-n
mechanism that Rule 210 would fail. The wall and basin records (rows 11, 19, 24, 25) are genuine
OR-using components, but they enter no chain among the 28.

## Column-blind records among the 28

A route whose only Rule 30 content is drawn from these records is column-blind: every one of them
holds, as written or with the rule's own g substituted, for a control whose P1 is false.

Hold for all three controls (HOLDS-VERBATIM):

- r30-gtb-survivor-mass-lemma
- r30-gtb-entry-supply-lemma
- r30-gtb-balanced-guard-recurrence
- r30-gtb-guarded-lift-lemma
- r30-tfs-four-adic-recurrence-identity
- r30-s3-section-count-unbounded-not-finite-state

Hold for Rule 210 (HOLDS-FOR-SOME; the shared mechanism is g(1,r) constant in r, not the OR):

- r30-gtb-triangular-extension-lemma (also Rule 150; Rule 90 loses the order-4 elements)
- r30-mask-two-sided-finite-origin-gluing
- r30-mask-initial-left-triangular-bijection
- r30-fed-endpoint-triangle-is-half-plane-chart
- r30-paired-front-exact-renewal-law
- r30-nonstationary-reverse-kernel-rigidity (structure shared with Rule 90 by the source's own statement; constants not re-derived)

Not column-blind (USES-OR): r30-activation-delay-event-metric, r30-mask-reduced-degree-packing-bound,
r30-cap18-idx34-ordered-defect-dictionary, r30-trace-tail-normal-form-reversibility,
r30-mask-four-column-affine-reconstruction, r30-constant-wall-uniform-checkerboard-invasion,
r30-reset-mask-periodic-word-families.

Finite Rule 30 computations (FINITE-ONLY, no all-n mechanism of their own):
r30-cap18-index15-guarded-lift-depth15, r30-cap18-language-audit, r30-cap18-joint-three-closed,
7254f7ae936e59b6, r30-cap18-guarded-lift-reproduces-two-closed-seam-certificates,
r30-mask-depth-nine-essential-cubic, r30-cap17-mortality, r30-cap18-language-frontier. The three
that were replayed (rows 3, 8, 21) all change qualitatively under Rule 210, so the OR is present in
them, but as data, not as a step any route can cite.

Undecided: r30-tp3-unconditional-residual-absorption.
