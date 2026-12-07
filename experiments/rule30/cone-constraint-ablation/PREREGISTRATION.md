Constraint ablation on the necklace cone sieve: pre-registration
Date: 2026-10-13. Written after the calibration run of enum_width.c on 0111 (validation only, listed below) and
before any measurement on the target words.

Setting (../two-sided-pin-sieve/RESULTS.md sections 0-2, 8). A necklace w of period p, drive c(t) = w(t mod p) from
phase 0 on cell 0 of the right half-line, Rule 30. Residue r (a zero time class mod p) is "forced at depth T" when
x_1(T) takes one value v over every right row; the shift lemma then forces T + kp. A word is excluded when every
zero residue is forced (Route B), or more weakly when every finite right seed has an eventually periodic trace on
Z(c) (Route A, r30-dhs-per-word-exclusion-general-period; no period fixed in advance,
r30-dhs-closure-criterion-period-multiple).

Constraints of "residue r of w is forced at depth T":
 C1 the right row is arbitrary (the cone drops finiteness; the exclusion only needs finite rows)
 C2 the drive equals w on cell 0 at every time from 0
 C3 one residue class mod p (moduli kp add nothing for one cell: proved in the sieve, section 1)
 C4 a single depth T plus the shift lemma (T -> T + p)
 C5 Rule 30's local map
 C6 one-sided (right) rows; the left half enters only through the pin x_(-1)(t) = c(t+1) XOR (c(t) OR x_1(t))

Relaxations / restorations measured:
 R1 (C1) restrict to rows of width <= W. Quantities, exhaustive over all 2^W seeds, horizon H, two horizons:
    L_v(W): last class time at which some seed's x_1 differs from the empty seed's x_1;
    L_settle(W): last class time at which some seed's class trace breaks its own eventual period (q <= 64);
    unsettled(W): seeds with no period q <= 64 on the second half of the trace.
    D(W) := L_v(W) + p is the least depth from which the residue is forced over width-<=W rows (within H).
    SAT side: W*(T), least width of a row with x_1(T) != v, at sampled class times T (lower bound on D(W*)).
 R2 (C2) the drive on one residue class s is free (an independent variable at each time of that class), on the
    fully forced word 00000011 at depth 60: which forced residues survive.
 R3 (C6) two-sided rows: argued (left cells do not reach x_1; an unbounded left realises any centre).
 R4 (C5) Rule 210 in place of Rule 30: R1 repeated (control).

Words and residues (free residues of cones.json): 001 r1, 011 r0 (the period-three open words), 00001011 r0 and
00001111 r0 (period eight, exactly one free zero residue, random rows witness them at depth 400), 00111111 r0
(period eight, one free residue, seeds of width <= 14 agree after 232, cone two-valued to ~400), 01 r0 (period two).
Calibration 0111 r0 against r30-po-0111-onset-growth-and-depth-700.

Hypotheses and kill conditions:
 H1 (premise of the task: free-residue witnesses are wide rows). Kill: a seed of width <= 20 that is unsettled at
    H, or settles to a class trace different from the empty seed's, on that word. Then the residue is not forced
    even over narrow finite rows and D(W) = infinity at that W (computed, horizon H; not a proof of non-settling).
 H2 For words passing H1, L_v(W) is finite for every W measured and nondecreasing. No growth law will be fitted:
    finite data give a computed table only. "Unbounded" can be asserted only via a proof, not from the table.
 Control: under Rule 210 the same quantities are computed; any claimed mechanism must distinguish the two.

Calibration (validation, not discovery): enum_width.c at 0111 r0, H = 3000, reproduces the catalog's exhaustive
maxima 288 (W 4-10), 404 (W 12, 13; seed 2125), 460 (W 14; seed 9042), 520 (W 15; seed 30442), 684 (W 17), 732
(W 18). An earlier build of enum_width.c reused an unreset buffer between lanes and gave wrong maxima; it was fixed
before this calibration.
