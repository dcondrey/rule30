# Control-rule filter: route `p1-repeats` (bound total repeats using ordered history)

Date: 2026-09-29. Protocol: [PROTOCOL.md](PROTOCOL.md). Target: for every initial
length r some finite B(r) bounds D on every successful legal Z-frontier history;
unlocks N <= 2^(B(r)+1)(r+2)-r-1 and, through the proved reconstruction, the
period-two rung. Nodes budget, mortality, potential, rank_control, count_control,
episode_toolkit.

Controls are the three rules p XOR g(q,r) of [control_family.json](control_family.json)
with g(0,0)=0, g(0,1)=1 other than OR: Rule 90 (g=r), Rule 150 (g=q XOR r),
Rule 210 (g=NOT q AND r). Their singleton centres are 1000..., 1111..., 1000...

## How the Z-frontier statements were replayed

The Z scan (composition report, section 1) is `v' = v XOR (alpha OR b_i)`,
`u' = u XOR (v' OR a_i)`, survival iff the final u and v agree, append
`(1, 1 XOR s)`. Along the anti-diagonal pair of RESULTS-alt-trace-fiber.md
("PROVED: the survivor automaton") the two ORs are `o_j = A_j OR B_(j-1)` and
`P_j = C_j OR A_(j-1)`, i.e. g(q,r) with q the memory bit (alpha, then v') and r
the input bit (b_i, then a_i). The **patched Z** of a control replaces both ORs
by that g and keeps the guard and the appended symbol. `repeats_zscan.py` with
g = OR reproduces the catalog exactly: N_max(1..11) = 2,1,3,3,7,7,10,9,13,12,12
and B(1..11) = 0,0,1,1,2,3,4,3,6,7,6 (`r30-rbc-c-exhaustive-r1-20`), the
plateaus C_3(0)=C_3(00) (8) and C_6(101)=...=C_6(1011100) (36), the ten
post-synchronisation repeat edges through r=11 with minimum (C) margin 1.80 at
r=9 (`r30-ebb-post-sync-repeat-census`), zero descent violations of the phase
rank and refill J = 4k on `3 2^(4k-1)`.

Caveat on the patched Z. The guard `u = v` and the appended `(1, 1 XOR s)` were
derived (panel/transcript.md, the reversed-form proof: "O_1 = 1, C_1 = C_2 XOR 1,
P_1 = C_1, ... D_1 = 1 is equivalent to D_2 = C_2") from the absorption
`A_1 OR B_0 = A_1 OR 1 = 1` and from the pin l_t = 1, which is the zero-set
reduction of RESULTS-alt-trace-fiber.md lines 28-31: "`l_t = c_(t+1) XOR (c_t OR
r_t)`, so `l_t` depends on `r_t` only at times with `c_t = 0`". For Rule 90,
l_t = c_(t+1) XOR r_t is never forced, so no pinned feed exists and the auxiliary
zero-cost problem has no faithful Rule 90 instance; for Rule 210 the pin exists
(g(1,r) = 0 for both r) but pins l_t to c_(t+1) = 0, and the boundary constants
become O_1 = g(A_1,1), P_1 = g(C_1,0). The patched Z is therefore the protocol's
"replace the update line" control on the transducer, not a re-derived control
reconstruction. Every replay below is a statement about the transducer.

Replays: `repeats_zscan.py --rmax 11 --cap 200 --k2 150 --rank-rmax 8` (all
2^(2r-1) legal starts per r <= 11, four rules, 11 s), `repeats_fibres.py`
(suffix fibres n <= 12, four rules), `repeats_orbit.py` (finite seeds R <= 7,
T = 160). Outputs `repeats_zscan.json`, `repeats_fibres.json`, `repeats_orbit.json`,
log `repeats_zscan.log`.

## Table

| id / step | class | where the OR enters, or why it does not | control replay |
|---|---|---|---|
| Z-frontier object itself (alt-trace-fiber.md 28-31; composition report section 1) | USES-OR | Pin and zero-set reduction: "`l_t` depends on `r_t` only at times with `c_t = 0`" (lines 28-31); reversed-form guard from `O_1 = A_1 OR 1 = 1` (transcript). Rule 90 has no pinned feed at all. | Patched Z defined for all three; the guard is inherited, not re-derived. |
| ef2daf141008234d survival inequality r+N+1 <= 2^(D+1)(r+2) | USES-OR (proof); conclusion replays true | Block partition and doubling (lower-bound doc lines 42-58) are generic. The input "alternating run beginning at length a has length at most a+3" is proved by the period-28 reconstruction `f_(d+1)=f_d XOR (g_d OR sigma(f_(d-1)))`, `g_(d+1)=g_d XOR (sigma(f_d) OR sigma(g_(d-1)))` (lines 117-119) and the symbol exclusions "Neither cyclic sequence contains four equal non-dash symbols" (line 133). | 0 violations on every accepted prefix, all three controls, r <= 11. Max alternating-run excess L-a: 30: 1, 90: 2, 150: 1, 210: 3 (bound 3 holds for all). |
| 47a5943b29de6de9 D >= ceil(log2((r+N+1)/(r+2)))-1 | HOLDS-VERBATIM given (1) | Rearrangement (line 22-24). | Same as (1). |
| fb8a1de9bc3cd596 finite B(r) => N <= 2^(B(r)+1)(r+2)-r-1 | HOLDS-VERBATIM given (1) | Arithmetic from (1) (lines 65-70). | Same as (1). All 2^(2r-1) starts of all four rules are mortal for r <= 11 (cap 200 never reached), so a finite B(r) exists at these r for every control. |
| 4c1df2449b45ee39 depth-threshold reconstruction (composition 224-243) | HOLDS-VERBATIM | Thresholds (5) follow by induction on the dependency shape of the backward equations (4); the OR is only the g inside them. | Synchronisation (single endpoint per class once |alpha| >= r) holds for all three controls at every r <= 11. |
| 82ea177bb96b266e episode bound L <= r-1 (s=0), L <= r (s=1) | USES-OR | Composition lines 245-246: "each OR in (4) joins complementary consecutive values, so it equals one and proves (6) inductively". | Fails for 90 (L = r+1 at s=0, r = 3, 6, 9) and 150 (L = r+1 both phases, r = 3, 9); holds for 210 (max L-r <= -2). HOLDS-FOR-SOME in effect. |
| edcec9bc6f6fe816 phase-rank descent H(Zw) >= H(w)+2 | USES-OR | Phase-reset line 75: "Each relevant OR joins complementary alternating bits, hence equals one." | Descent fails at 100 % of repeat steps for 90 (10,837/10,837) and 210 (700/700), 50 % for 150 (5,350/10,700), r <= 8. Reset 1->0 to H=2 fails on every switch of all three; reset 0->1 to H=1 fails on every switch of 150 and 210. |
| b2d3cce57d7f715c, 6f69b41b265c856e accounting identity rho_N = rho_1 - D - E + sum J | HOLDS-VERBATIM | Telescoping definition; carries no dynamics. | 0 identity violations on all four rules. Its content (descent, resets) is the row above. |
| 09283ca40a8e136c unbounded switch refill `3 2^(4k-1)` | USES-OR | Phase-reset lines 121-123: "The two formulas follow by direct scan"; the scan is the OR scan and H = R-1 at the source needs the alternating `30` output. | 90, 210: the family dies at its first update for every k. 150: survives only odd k with J = 2 (bounded). The unboundedness is Rule 30's. |
| eaf345cb7e12de9b C_3(0) = C_3(00), 8 members | FINITE-ONLY | Rule 30 census. | 90: 8 vs 2; 150: 8 vs 4; 210: 8 vs 0. The plateau does not occur; the free repeat edge is a Rule 30 (absorption) phenomenon at r = 3. |
| 6abd607d44158977 C_6(101)=C_6(1011)=C_6(10111), 36 | FINITE-ONLY | Rule 30 census. | 90: 32, 8, 2; 150: 32, 8, 2, 1, 1; 210: 16, 0. No plateau. Yet post-synchronisation zero-cost repeat edges exist for 90 (1,4,4,16,16,0,128,128,256 at r = 3..11) and 150 (4,0,0,16,0,0,256,0,0): free repeats after synchronisation are column-blind; the pre-sync plateaus are not. 210 has none. |
| 525ca695230b2b67 |C_r| 4^D <= 2^(2r-1) is false | FINITE-ONLY | Rule 30 counterexample (excess 4.2 at r=9). | Also false for 90 and 150 (tape 0000 at r=3, excess 1.0), true for 210 through r=9 (max excess -2). |
| r30-repeat-k2-family-sweep-r1000 | FINITE-ONLY | Family `2^p 0 2^(r-p-1)` evolved by the OR scan. | r <= 150: 30 max D=8 (r=132); 90 max D=2 (r=6, then the family dies within 4 steps); 150 max D=10 (r=12, tape 1^11, a constant run); 210 max D=0. Qualitatively different on all three. |
| r30-finite-ancestry-suffix-fibers |C(n,h,r)| = 2^max(0,n+r-2h-1), bijection (5) | HOLDS-VERBATIM | Its own scope: "(2)-(7) also hold for Rule 90". The proof uses the rightmost-disagreement transport (2) (left-permutivity), endpoint motion by one per step, and the free-coordinate count; the only Rule 30 sentence is the sharpness family's "Every nonzero finite Rule 30 image begins with `11`" (line 158). | Count, bijection, endpoint motion and sharpness (a member with exactly h finite predecessors at h = floor(n/2)-1) pass for 30, 90, 150, 210, all n <= 12, h <= n, r in {0, -1, 1, n/2}: 345 fibres per rule. Sharpness holds for the controls by brute force although their x^1 = 101 breaks the `11` argument. |
| r30-ebb-fibre-repeat-blindness (A1) | HOLDS-VERBATIM | Proof (ebb RESULTS lines 55-60) uses the bijection and locality "(Fy)_j depends only on y_(j-1), y_j, y_(j+1)". | 10,912 prescribed classes per rule, all of size 2^(N-k) with one common column-1 word, for all four rules. |
| r30-ebb-z-intertwining-obstruction | HOLDS-FOR-SOME | Finite injectivity of F^q is left-permutive (blind); the obstruction needs Z to merge legal words, and merging is absorption. | r = 3: 30 merges 20 survivors into 4 images (fibre 8); 210 merges 12 into 4 (fibre 4; g(1,.) = 0 absorbs too); 90 and 150 are injective (16 into 16), so the obstruction is void there. |
| r30-ebb-sync-reduction | HOLDS-VERBATIM given synchronisation | One line from C_r(alpha beta) in {empty, C_r(alpha)}. The synchronisation proof's item 1-2 thresholds use "the next input's preceding high bit is one" (weighted-endpoints line 139, absorption a_0 OR b_1 = 1), but item 3 is what the reduction needs. | Single endpoint per class once |alpha| >= r on all three controls, every r <= 11. |
| r30-ebb-post-sync-repeat-census | FINITE-ONLY | Rule 30 census. | (C) has 0 violations for all four rules, r <= 11. Minimum (C) margin with D >= 1: 30: 1.80 (r=9); 90 and 150: exactly 3.0 at every r >= 4; 210: 4.56 at r=11 and falling. Post-sync repeat edges: 30 ten; 90 553; 150 276; 210 none. |
| r30-ebb-refill-flux-mismatch | FINITE-ONLY | Singleton-orbit certificate. | The defect is supported on the lag mismatch set m_t = x^t_0 XOR x^(t+p)_0. On the controls that set is empty for t >= 1 (mismatch counts 0 at p = 1, 2, 4 over t <= 160, `repeats_orbit.json`), so eps is identically zero and the certificate question is vacuous. |
| r30-formalization-ledger, r30-closure-certificate-program | UNCLEAR (no argument) | Program and ledger records; no mathematical step to classify. | none |

Counts: USES-OR 5 (Z object, survival-inequality proof, episode bound, descent, refill
family); HOLDS-VERBATIM 7 (two corollaries of (1), depth thresholds, accounting
identity, suffix fibres, blindness, sync reduction); HOLDS-FOR-SOME 1
(intertwining); FINITE-ONLY 7; UNCLEAR 2.

## OR entry point

The first step of the route's intended chain that is USES-OR is the step
before any counting begins: the construction of the auxiliary Z-frontier
problem from the alternating-trace fibre, RESULTS-alt-trace-fiber.md lines 28-31,
"`l_t = c_(t+1) XOR (c_t OR r_t)`, so `l_t` depends on `r_t` only at times with
`c_t = 0`", which is what makes the pinned feed and hence the guard of Z exist.
Rule 90 and Rule 150 have no pinned feed; Rule 210 pins to a different constant.
This is the same step as the route's `unlocks` clause "connect through the proved
reconstruction to the period-two rung": the reconstruction is the OR-using
component, and it is already proved.

Inside the counting chain the first written USES-OR step is the alternating-run
bound feeding `ef2daf141008234d` (lower-bound doc lines 117-119). Its conclusion,
and everything derived from it, replays as true on the patched controls: the
survival inequality, (C), synchronisation, the fibre count and blindness all hold
with zero violations. The OR is used in those proofs but is not needed for their
truth on the transducer.

## Verdict

**OR ENTERS AT the Z-frontier construction (zero-set reduction / pin), before
step 1 of the counting chain.** Everything the route counts after that point is
column-blind support:

* the survival inequality and its two corollaries hold on all three patched
  controls with no violation (proof OR-specific, statement not);
* the suffix-fibre count 2^max(0,n+r-2h-1), its bijection and the repeat-blindness
  identity are left-permutivity counts and pass on Rule 30, 90, 150 and 210 alike;
* synchronisation, the sync reduction and (C) hold on the controls;
* the target itself, a finite B(r), is a mortality statement about the transducer
  whose control analogues are true through r = 11 for every start (all mortal,
  budgets 0..10), so a proof of it need not, and on this evidence cannot be
  expected to, use the OR.

What is Rule 30-specific in the route is the obstruction material, not the
support: the pre-synchronisation plateaus C_3(0)=C_3(00) and C_6(101)=..., the
phase-rank descent and its resets, the unbounded switch refill, and the
intertwining obstruction (shared with 210 only). These describe why the
particular Rule 30 potentials fail; they do not close anything.

The open obligation must therefore be attacked as a column-blind transducer
statement (finite B(r) for every r) whose separating power is supplied entirely
by the already-proved reduction from Z-mortality to the period-two rung. Two
consequences for the route's `next_action`:

1. A closure certificate for B(r) should be sought with the OR removed, i.e.
   on the family of patched transducers at once; a certificate that works only
   for OR is using the absorption somewhere it is not needed, and one that fails
   on the controls but succeeds on OR would be the first genuinely
   OR-dependent counting step on this route. The controls' behaviour differs in
   kind: the linear rules 90 and 150 have (C) margin pinned at exactly 3.0 and
   hundreds of free post-sync repeats, while 210 has D <= 2 and no free repeat
   edge through r = 11.
2. The period-two rung the route unlocks is itself not P1-separating on this
   evidence: the longest strictly alternating centre window over all finite
   seeds of radius R <= 7 grows slowly for every control (90: 2,5,5,7,8,8,8,13;
   150: 1,7,7,13,13,13,13,25; 210: 2,5,4,7,8,7,8,13; Rule 30: 7,10,10,12,15,15,
   24,24 at T = 160), and for Rule 90 no finite seed has an eventually alternating
   centre (x^(2^k) = shift(2^k) XOR shift(-2^k) forces c = 0 at t = 2^k and
   2^k+1). The separation of P1 from the controls lies in the period-one
   (eventually constant) case, which this route does not address.

## Scope

All control replays are on the patched transducer for r <= 11 (Z census), n <= 12
(fibres), r <= 150 (k=2 family), R <= 7 and T = 160 (orbit windows). No
all-length control theorem is claimed; the patched Z is a transducer control and
not a re-derived zero-cost reconstruction for the control rules (see the caveat
above). Rule 30 numbers were checked against the catalog records named in each
row before any control was run.
