# Control-rule filter: route `p3-scope` (2026-09-29)

Target: route `p3-scope` in `data/research-metadata/research_routes.json`, all `p3_*` nodes of
`research_synthesis.json`. Prize statement: an exact uniform algorithm computing the singleton
centre `c_n` in o(n) total charged work, or a lower bound excluding one. Controls: Rules 90, 150
(linear; `c_n` by Lucas or trinomial carries in O(log n)) and 210 (nonlinear table; `c_n` is 1 then
0 in O(1)). Protocol: `PROTOCOL.md` in this directory. Replays: `p3_control_mealy.py`,
`p3_control_two_channel.py`, outputs `p3_control_mealy.json`, `p3_control_two_channel.json`.

## 0. The P3 form of the filter

Rule 30 is `p XOR g(q,r)` with `g = OR`. The three controls share every hypothesis the route's
all-input lemmas actually quote: left-permutivity (`p` enters by XOR), radius one, `g(0,0)=0`
(quiescent background, zeros beyond the edges stay zero) and `g(0,1)=1` (speed-one edge, the top
bit of every `H` orbit is preserved). Two consequences fix the P3 form of the filter.

**Lower-bound side (a hard test).** A step that would bound the work for `c_n` from below is
false for every control, because the control centres are computed in O(log n) or O(1). A
lower-bound argument that goes through for a control is therefore wrong, and the only place it
can legitimately fail for all three is a use of `g(1,0)=g(1,1)=1`. The two halves of that
property are separately shared: `g(1,1)=1` holds for Rule 90 (`g=r`) and `g(1,0)=1` holds for
Rule 150 (`g=q XOR r`); `g(1,0)=g(1,1)` (the middle input absorbs) holds for Rule 210, whose
absorbed value is 0. A step that uses only "the middle input absorbs" is shared with Rule 210,
whose centre is O(1). A step that uses only nonlinearity of the rule table is also shared with
Rule 210. What distinguishes Rule 30 is that the absorbing value is 1 and that the absorbing
reads occur on the actual orbit: the singleton orbit of Rule 210 never contains two adjacent ones
(`p3_control_mealy.json`: `(1,1)` reads 0, and the Rule 210 singleton orbit equals the Rule 90
orbit cell for cell through t = 2000, because `NOT q AND r = r` whenever `q=1` forces `r=0`),
whereas Rule 30 reads `(q,r)=(1,1)` 10177 times and `(1,0)` 9990 times in its first 200 rows.

**Upper-bound side (a diagnostic).** An algorithmic construction that runs unchanged on a control
is column-blind machinery: it cannot be the step that produces o(n) for Rule 30, because for the
controls the o(n) comes from a closure that Rule 30 lacks. On the itinerary route that closure
is explicit. The output-driven Mealy machine `K_B` exists for every control (section 1); for
Rules 90 and 150 all its states are affine translates of the linear map `G`, so `B^L` is affine
over F2, `digit_(h-1)(B^(h+1)(0))` is a Lucas-type sum over the binary digits of `h`, and the
two-channel blocking step re-closes to a fixed affine transducer at every level (a bounded
renormalization in the sense of r30-p3-two-channel-bounded-renormalization-automaticity). For
Rule 210 the machine has a non-affine state, but the singleton orbit never enters it (edge digit
sequence constant 1), so the orbit is the Rule 90 orbit and closes the same way. For Rule 30 the
machine is non-affine (300 of 300 random affinity tests fail) and the orbit enters the non-affine
state `C` at every odd time. The open obligation of the route, a bounded or cheap renormalization
of the blocking step, is exactly the step at which Rule 30 must differ from every control; every
step before it is shared.

**2-kernel / automaticity form.** Every control centre is 2-automatic: the ARM6 residual census
replayed on the control centres gives cumulative kernel sizes 2, 1, 2 (Rules 90, 150, 210) at
every depth 0 to 6, against Rule 30's `2^(d+1)-1` (1, 3, 7, 15, 31, 63, 127), the same values a
Bernoulli(1/2) sequence gives. Hence: (i) a proof that the Rule 30 centre is not 2-automatic is
column-blind iff it never uses the OR, and a proof that goes through for a control is wrong; the
generic ingredients of the `p3_fsm` node (Cobham's kernel criterion, Shallit-Breitbart
automaticity, Hadamard closure, Rowland-Yassawi, Theorem O) are all column-blind by construction
and are recorded in the catalog as obstructions, not proofs; (ii) a proof that the Rule 30 centre
is 2-automatic, which would give O(log n) and refute the no-sublinear target, cannot be assembled
from column-blind pieces alone, because for the controls the automaticity is supplied by
affineness or the no-11 collapse and neither holds for Rule 30; (iii) non-automaticity is not a
P3 lower bound (12067813fff0fe90), so even a USES-OR non-automaticity proof would close only the
O(log n) class, not the o(n) target.

**The B Mealy machine for Rule 210.** The construction of RESULTS-p3-itinerary-conjugacy.md
section 2 generalizes verbatim. For `x = 4y + e`, `H(g(x)) = G(y)` with bit 0 corrected by
`g(e_1,e_0)` and bit 1 by `g(y_0,e_1) XOR g(y_0,0)`; the next state depends only on the emitted
digit `e`, so the machine has at most four states for every rule of the family, with `e=0` the
state `A=G`. Replay (`p3_control_mealy.py`, 60 random 96-bit inputs, 30 digits, four start
states, zero conjugacy failures for every rule):

| rule | states | state signatures (bit0 const, bit1 corr at y0=0, at y0=1) | affine states | states entered on the singleton orbit | two-pass carriers from BB |
|---|---|---|---|---|---|
| 30 | 3 (A, B, C) | 1:(1,0,0) 2,3:(1,1,0) | A, B | B, C | 8 |
| 90 | 4 | 1:(1,0,0) 2:(0,1,1) 3:(1,1,1) | all | B | 16 |
| 150 | 4 | 1:(1,0,0) 2:(1,1,1) 3:(0,1,1) | all | B, G XOR 2 | 16 |
| 210 | 3 (A, B, C') | 1:(1,0,0) 2,3:(0,1,0) | A, B | B | 7 |

So the Rule 210 analogue exists and is finite-state: three states, of which `C'` (bit 1 corrected
by `NOT y_0` when the emitted digit is 2 or 3) is non-affine, as Rule 30's `C` is. The difference
is not in the machine but in which states the orbit exercises: Rule 210's singleton orbit stays in
`B`, Rule 30's alternates `B, C`. The digit correspondence
`c_(2h+e) = bit_e(digit_(h-1)(Phi(sigma^2 G^(h+1+e)(1))))` holds with zero mismatches for all four
rules (h <= 40, both parities); its single-generator form `sigma^2 G^L(1) = B0^L(0)` holds for
Rules 30, 90 and 210 and fails for Rule 150 at L = 2, where the truncated orbit alternates
`G XOR 1` and `G XOR 2`.

## 1. Classification table

Source lines are quoted from the cited document at the cited anchor. "Replay" names the control
computation run for this report and its result.

| id | class | where the OR enters, or why it does not | control replay |
|---|---|---|---|
| r30-p3-itinerary-conjugacy-coding | HOLDS-VERBATIM | Isometry (2) uses only "that bit reads the differing x_d exactly once, while all its other inputs agree" (itinerary-conjugacy.md:44-45), i.e. left-permutivity; `Phi H = sigma Phi` is the definition. | Phi built for 90/150/210; `Phi(g x) = K_g(Phi x)` with 0 failures. |
| r30-p3-itinerary-conjugacy-automaton (p3_itinerary) | HOLDS-VERBATIM | Line 95 "Put psi(0)=A, psi(1)=B, psi(2)=psi(3)=C": the state is the emitted digit; the low-digit action (line 107 `a XOR (e_0 OR e_1)`) is `g(e_1,e_0)` for the general rule. | 3 states for 210, 4 for 90 and 150 (table above). |
| r30-p3-actual-b-query-center | HOLDS-FOR-SOME | Formula (1) is column-blind (replay). Identity (2b) "Bit0 of HF(x) is x1 XOR(x0 ORx0)=x1 XORx0, which is bit1 of B0(x)" (actual-b-query.md:52-53) needs `g(1,1)=g(1,0)`: holds for 210, fails for 90 and 150 (110 and 104 random failures). "B0 and C0 agree on odd x" (line 49) is the same property. No step fails for all three controls. | Digit correspondence 80/80 for every rule; single-generator form holds for 30, 90, 210, fails for 150 at L=2. |
| r30-tamc-b-digit-cells | HOLDS-VERBATIM | "the comoving step G is exact at bits >=2 of a truncated row, and sigma^2 deletes the two inexact bits" (two-adic RESULTS.md:220-222): radius one and `g(0,0)=0` only. | `G^L(1)` is the exact row for all four rules, L <= 43. |
| r30-p3-b-two-channel-block-split | HOLDS-VERBATIM | The split S is a digit permutation and `F = S B^2 S^-1` is generic; "precisely these eight carriers suffice" (two-channel-block.md:121) is a count that changes with the rule but the construction does not. | Reachable carriers from BB: 8 (30), 16 (90), 16 (150), 7 (210). |
| r30-p3-two-affine-scans-direct | HOLDS-VERBATIM | "Equations (2) and (3) are simply the expansion x OR y=x+y+xy in (1)" (two-affine-scans.md:50); for `g = r + qr` (Rule 210) the same conditional-affine form arises, for 90/150 both scans are affine without a condition. The scope's "joint map remains nonlinear" fails for 90/150. | `B` affine over F2: 90, 150 yes (0/300 failures); 30, 210 no (300/300). |
| r30-p3-two-affine-scans-gray | HOLDS-VERBATIM | Pointwise linear change of basis `U=D, Z=H+D`; the Gray factorization is the same OR expansion in the other order. | as above |
| r30-p3-two-time-rise-reset-b-high | HOLDS-FOR-SOME | The reset is absorption by the middle input: "Consecutive entries of rho cannot both be1. At a site i with rho_i=1, equation (3) at i-1 therefore says Z_(i-1)=q_(i-1)+q_(i-2)" (two-time-rise-reset.md:62-63), derived from `Z = L_A C` (line 31), the Gray form of `q OR r`. Rule 210 also absorbs on `q=1` (to 0), so a reset transport exists there with a different reset value; Rules 90/150 have no product term and no reset. | Not replayed; the Rule 210 analogue is derivable from `g = r + qr` with the same scan. |
| r30-p3-two-time-rise-reset-c-center | HOLDS-FOR-SOME | Same reset scan with the C boundary plus the digit correspondence (line 191 "1+XOR Z_[k-1..i]"). | as above |
| r30-p3-rise-chain-transparency-pause | HOLDS-FOR-SOME | "Cmid_i = H_i + ((1+D_i) OR D_i) = H_i+1" (rise-chain-transparency.md:43): needs `g(1+d, d) = 1` for both d, which holds for OR and for XOR (Rule 150), fails for 90 and 210. Rule 150's centre is constant, so the identity is not distinguishing. | Not replayed (identity is a two-line truth table). |
| r30-p3-rise-chain-transparency-language | HOLDS-FOR-SOME | Certificate reads `2K-1` predecessor digits through the same guard identity; the certificate machinery is generic. | as above |
| r30-p3-triangular-core-power-period | USES-OR (off the chain) | "Proof. The top three coordinates settle to110, read from high to low." (triangular-core-power.md:97): the second coordinate is `g(1, x) = 1` for both x, i.e. `g(1,0)=g(1,1)=1`. For Rule 210 it settles to 0 and for Rule 90 it toggles. The bound `P <= 2^floor((w+5)/7)` is false for every control. The statement concerns finite-width `H` cycles, which r30-tamc-no-finite-conjugacy places on a set no conjugacy relates to the singleton query. | Max positive-cycle period by width 1..14: Rule 30 `1,1,1,2,2,2,2,2,4,...`; Rules 90 and 210 `1,1,2,2,4,4,4,4,8,...`; Rule 150 `1,2,4,4,8,8,8,8,16,...`. At w=5 the controls have P=4 > 2. |
| r30-p3-period-four-column-certificate-classification | FINITE-ONLY | Complete `H_30` attractor classification through width 30; the return-map trichotomy "If v contains a1, the return is constant" (period-four-certificate.md:98) is absorption. | Same computation on `H_210` and `H_90` (widths <= 14) returns the qualitatively different period ladder above: doubling every two widths instead of every four to five. |
| r30-p3-itinerary-repeat-transduction-repeat | HOLDS-VERBATIM | "this sequence has a transient of length mu<=1 followed by a cycle of length p<=2" (repeat-transduction.md:82-83) follows from finiteness of the state set; the constants change. | Max (transient, cycle) over all words of length <= 5: (1,2) for 30 and 210, (0,2) for 90, (0,4) for 150; at most five blocks instead of three. |
| r30-source-two-layer-spatial-scan | HOLDS-FOR-SOME | "The wave identity is `F x = B90 x XOR a(x)`" with `a_i = x_i(1-x_(i+1))` (source-observability.md:28-31). The source of Rule 90 is identically zero, of Rule 150 it is `q`, of Rule 210 it is `q AND r`; a two-layer scan exists for the nonzero sources, the layer count is rule-specific. The record's own scope says it gives no P1-P3 proof. | Not replayed. |
| r30-source-three-layer-local-closure | UNCLEAR | The eight-state decoder branches (lines 99-120) are written for `a = q(1-r)`. Decided by re-running the minimal-layer search with `a = qr` (210) and `a = q` (150); for Rule 90 zero layers close. Nothing about the centre follows either way. | Not replayed. |
| r30-finite-ancestry-suffix-fibers | HOLDS-VERBATIM | "Rule 30 is XOR-permutive in that input" (finite-ancestry-tail RESULTS.md:41); the document's own control at line 202: "Rule 90, which is left-permutive and has the same endpoint expansion". | Document's own. |
| r30-four-coordinate-graph-flatness | HOLDS-VERBATIM | The multilinear extension `f = a+b+c-bc-2ab-2ac+2abc` (geometric-wave-lift RESULTS.md:34) is a smooth graph for any Boolean gate; flattening is generic. | Not replayed. |
| r30-finite-window-autonomous-factor-no-go | HOLDS-VERBATIM | Proof uses "The identity `f(f(d,b,c),b,c)=d`" (local-manifold RESULTS.md:52), left-permutivity, and that every finite word occurs in a finite row. | Not replayed. |
| r30-nonlocal-cantor-plane-model | HOLDS-VERBATIM | Encoding (4) is rule-independent; the readout is a fixed digit; Lipschitz extension needs radius one only. | Not replayed. |
| r30-cantor-coordinate-differentiability-obstruction | HOLDS-FOR-SOME | The witness compares the successor of one added one ("ones at N-1,N,N+1", line 213) with two adjacent ones. For Rule 90 both slopes are 17/4 and the witness fails; for 150 (5.25 vs 3.25) and 210 (4.25 vs 3.45) it holds. | Hand-computed slopes from the rule tables. |
| r30-vanishing-linear-encoding-smooth-no-go | HOLDS-FOR-SOME | Identities (13)-(14) (lines 303, 310) are the nonlinear interaction of adjacent and separation-two defects; for Rules 90 and 150 the defects superpose and both right-hand sides are zero, so (15)-(16) are vacuous. Rule 210 gives a nonzero interaction with other constants. | Not replayed. |
| r30-directed-wave-two-boundary-transfer | HOLDS-VERBATIM | Formal rational identities (13)-(14) over arbitrary boundary histories; the amplitudes are inputs. | Not replayed. |
| r30-carry-signature-driven-rule30-identity | HOLDS-VERBATIM | "equations (7) are the ordinary Rule 30 updates at the negative spatial sites" (signature-wall-audit RESULTS.md:82-83): the signature is the driven half-line of whichever rule defines `g_b`. | Not replayed. |
| r30-integer-vieta-parity-lift | HOLDS-FOR-SOME | The lattice `Y' = 1 + Y_i Y_(i+1) - Y_(i-1)` projects to `p + q + r + qr` (vieta-manifold-lift RESULTS.md:30-33), the specific polynomial of OR; every rule has an integer lift of its own polynomial, but the Vieta involution belongs to this cubic form. The scalar invariant is not assembled for any rule. | Not replayed. |
| r30-p3-newton-strip-floquet-algorithm | HOLDS-VERBATIM | "a^(1)_t=(1+X+X^2)^t" (newton-strip-floquet.md:22): for Rule 150 the first round is already the exact row and for Rule 90 it is `(1+X^2)^t`; the strip Floquet powering is generic. The controls converge in one round with a Lucas digit; the growing round count is Rule 30's. | Not replayed. |
| r30-p3-lightcone-resolution-width-axiom-floor | HOLDS-VERBATIM | The document computes the controls: "That gives 4 and 3 for Rules 30, 150 and 128, and 3 and 2 for Rules 90 and 160" (p3-unmeasured RESULTS.md:114). Width is arity plus one and does not see the centre. | Document's own. |
| r30-tamc-gbc-nonconjugacy | HOLDS-VERBATIM | Periodic-point invariants: `G(0)=0` and `B0` flipping bit 0 hold for every rule; the specific cycle types ("B0 is a single 8-cycle mod 8", line 104) differ but the pairwise non-conjugacy argument is generic. | Not replayed. |
| r30-tamc-no-finite-conjugacy | HOLDS-VERBATIM | Depends on "Theorem 1 of c6667219e870b37c (Jen's theorem transferred to the driven half-plane)" (line 153); that proof states "Theorems 1 and 2 hold verbatim for Rule 90 (section 8)" (PROOF.md:54). | Document's own. |
| r30-tamc-apzero-transfer-routes-fail | HOLDS-VERBATIM | Surjectivity of `Psi_0`, the odometer counterexample and the diagonal form ("Rule 30 reads only one cell to the right", line 173) use radius one only. Concerns P1's AP-zero lemma, not P3 cost. | Not replayed. |
| r30-tamc-bridge-lemma-classification | HOLDS-VERBATIM | Logical classification; reading (b) uses Jen (verbatim for Rule 90). For the controls the hypothesis "c eventually periodic" is true and the coupled digit sequence is eventually periodic, consistent with the classification. | Not replayed. |
| ARM6 2-kernel (29b767d4f735d666, 6cc7e9ef59ae1fa6, 248740e476f5fdc1, f38e43bb4db5b1b0) | FINITE-ONLY | "any exact 2-kernel for the center sequence has at least 8191 distinct residual sequences" (ARM6-binary-kernel.md:81) is a census of the Rule 30 prefix. | Cumulative residuals depth 0-6, 32-bit LSD-first prefixes: Rule 30 1,3,7,15,31,63,127; Rules 90 and 210 1,2,2,2,2,2,2; Rule 150 1,1,1,1,1,1,1. The census separates Rule 30 from the controls and not from Bernoulli noise. |
| r30-arm6-kernel-bounds-match-bernoulli-null | HOLDS-VERBATIM | "both pre-registered kill conditions of section 2 fire on pure noise" (ARM6-binary-kernel.md:105); Shallit-Breitbart Theorem 27 is about all sequences. | Document's own Bernoulli control; control centres above sit at the automatic end. |
| r30-p3-two-channel-bounded-renormalization-automaticity | HOLDS-VERBATIM | "Call a renormalization of a(N,i) = digit_i(B^N(0)) bounded if one finite stock serves every level" (window-decoder-refuted.md:115-116); the implication bounded stock => 2-automatic is Cobham's criterion. For Rules 90/150 the stock exists (affine transducer) and for 210 by the no-11 collapse; the converse obligation is Rule 30's. | Affinity replay above. |
| 12067813fff0fe90 | HOLDS-VERBATIM | "Non-automaticity forbids nothing at O(sqrt n) or O(n / log n)" (REFUTATION-topal-transcendence.md:119-120) is a statement about all sequences. | none |

Counts: HOLDS-VERBATIM 22, HOLDS-FOR-SOME 9, USES-OR 1 (off the constructive chain), FINITE-ONLY 2,
UNCLEAR 1.

## 2. OR entry point

The route's intended chain is: itinerary conjugacy `Phi` -> three-state output-driven machine
`K_B` -> single B-power digit query `c_(2h+e) = bit_e(digit_(h-1)(B^(h+1+e)(0)))` -> two-channel
blocking `F = S B^2 S^-1` with its affine scans and rise-reset transport -> a bounded or cheap
renormalization of the blocking step -> (as the record r30-p3-two-channel-bounded-renormalization-
automaticity states) 2-automaticity and an O(log n) algorithm, or, in the weaker form the route
now names, a family of cheap decoders growing with the level. No step of this chain is USES-OR.
Steps one to four are HOLDS-VERBATIM or HOLDS-FOR-SOME with the sharing noted in the table; the
fifth step is the open obligation and is precisely where Rule 30 must differ from the controls,
since for Rules 90 and 150 it closes by affineness and for Rule 210 by the no-11 invariant of the
singleton orbit.

The single USES-OR all-n statement, r30-p3-triangular-core-power-period ("The top three
coordinates settle to110", triangular-core-power.md:97), sits in `p3_supplied_shortcuts`, is
not a step of the chain, and concerns finite-width `H` cycles that r30-tamc-no-finite-conjugacy
separates from the singleton query. The OR otherwise appears only in the finite ARM6 census and
the finite `H_30` attractor classification.

## 3. Verdict

COLUMN-BLIND ROUTE: no step of the constructive chain uses the OR; the route as constituted
cannot close its target. Every all-input lemma that the route relies on (isometric itinerary,
finite Mealy machine, digit correspondence, bijective two-channel split, conditional affine
scans, reset transport, repeat transduction, Newton strip powering) runs unchanged on a control
whose centre is O(log n) or O(1), so none of them is evidence for or against o(n) work on Rule 30.
The lower-bound direction is not attempted by any record here and is out of the route's stated
scope. What the filter isolates for the next step is a concrete criterion: the missing
renormalization must be one that a linear rule does not need and that the no-11 collapse does
not supply, which for Rule 30 means it must account for the orbit entering the non-affine state
`C` and reading `(q,r)=(1,1)` and `(1,0)` at positive density; a proposed decoder family that
would also serve Rule 210's machine (three states, seven carriers, same digit correspondence)
is column-blind and should be discarded before it is measured.

Replays run: `p3_control_mealy.py` (isometry and Mealy conjugacy for all four rules, digit
correspondence h <= 40, single-generator identity L <= 43, F-duplication identity, states
entered on the orbit, `(q,r)` read census t < 200, ARM6 residual census on 2100-step centres,
repeat-transduction transient and cycle over words of length <= 5, `H` positive-cycle periods
widths <= 14, Rule 210 = Rule 90 orbit through t = 2000) and `p3_control_two_channel.py` (two-pass
carrier counts from BB, F2-affinity of `B`). Total wall clock under four minutes.
