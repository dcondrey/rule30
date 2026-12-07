Constraint ablation on the necklace cone sieve
Date: 2026-10-13. Pre-registration: PREREGISTRATION.txt. Setting and conventions as in
../two-sided-pin-sieve/RESULTS.md (canonical rotation, drive from phase 0, right cells 1.., Rule 30
x' = l XOR (m OR r)). All counts below are for that rotation and phase.

Summary
- The premise that free-residue witnesses are wide rows holds for a minority. Of the 178 free zero residues of
  the 66 open words of period 2..8, the empty right row's own trace on the class shows no period q <= 64 class
  steps on the second half of [0, H] for 147 at H = 3000 and 152 at H = 6000 [computed]. All 147 still show no
  period q <= (second half)/3 at H = 20000 (empty_check_H20000.jsonl). The detector is horizon-relative in both
  directions. Five residues (01111 r0, 0001101 r0, 00110111 r0,1,4) look periodic at 3000 and break by 6000,
  the same phenomenon as the 01111 finding below. 00011101 r0..2 go the other way, from unsettled to settled.
  On 13 residues a seed of width <= 12 differs from the empty row at a time >= H - 200 or does not settle. On 13
  every seed of width <= 12 agrees with it [computed, W <= 12, H = 6000].
  Control: under Rule 210 the same detector gives 164 agree, 8 empty-unsettled and 6 narrow-late
  (screen_r210_*.jsonl). The 14 exceptions all have last change at 4088..4094 ~ 2^12, which suggests
  power-of-two periods beyond the horizon [conjectured]. So the detector does not manufacture aperiodicity.
  Words whose every free residue agrees, stably at both horizons through W = 20: 0111, 00011111, 00111111.
  00011101 is horizon-unstable: r6 has unsettled seeds at W = 20, H = 6000.
- D(W) is bounded in W exactly when the residue is cone-forced [proved, below], so it is unbounded at every
  free residue. The measured growth is plateau-wise, L_v(W)/W between about 9 and 125 at W = 16..23; no law is
  fitted [computed, W <= 20 or 23].
- On the one fully forced period-8 word, 00000011, freeing the drive on one class (a fresh variable at each
  time of the class) leaves at most 2 of 6 residues forced at depth 64 [computed, depth 64 only].
- Under Rule 210 the D(W)-tabulated residues are forced at once, at every width [computed control].
- A side finding limits a catalog statement to a horizon. In r30-dhs-closure-criterion-period-multiple, the
  empty seed of 01111 is residue-constant at P = 10 only through t = 3294; the alternation breaks at times
  3299..4619 [computed, two implementations].

1. Constraints of "residue r of w is forced at depth T"
 C1 the right row: arbitrary (infinite allowed). The exclusion needs only finite rows.
 C2 the drive: cell 0 equals w(t mod p) at every t >= 0.
 C3 a single residue class mod p. Moduli kp add nothing for one cell: proved in ../two-sided-pin-sieve sec. 1.
 C4 a single depth T, extended by the shift lemma (T -> T + p).
 C5 Rule 30's local map.
 C6 one-sided rows. The left half enters only through the pin
    x_(-1)(t) = c(t+1) XOR (c(t) OR x_1(t)) and the finiteness of the left row (Route B).

2. Ablation table

constraint | relaxed / restored statement | verdict | what it reveals
C1 | width <= W instead of arbitrary; D(W) = least depth from which every width-<=W row agrees with the empty row on the class | PROVED: sup_W D(W) < inf iff the residue is cone-forced. COMPUTED: D(W) table (sec. 3) | Bounded only when the cone already forces the residue, so the width restriction cannot close a free residue uniformly. Finite D(W) for each W is the per-seed settling statement (sec. 4).
C1 (screen) | does the empty row (W = 0) settle on the free class? | COMPUTED: no period on 152/178 free residues of periods 2..8 (H = 6000, W <= 12; screen_r30_p8_W12_H6000.jsonl); still none at H = 20000 for all 147 tested at H = 3000 (empty_check_H20000.jsonl) | For these words the free residue is free already for the empty finite row. Route A's hypothesis (every finite seed eventually periodic on Z) fails at the empty seed itself, unless aperiodicity breaks beyond the horizon. No right-only constraint closes them.
C1 at 001 r1 | same | COMPUTED: the empty row is periodic (7 class steps, period 21 in t), but seed 1 settles to a shifted periodic trace (differs from the empty row at t = 5998, H = 6000) and seed 2 is unsettled at H = 3000 and 6000; 3,448 of 4,096 width-<=12 seeds are unsettled at H = 6000 | The residue is free with width-1/2 witnesses. This is consistent with r30-actrow-no-settling-advantage-periods-two-three.
C1 at 011 r0 | same | COMPUTED: empty row aperiodic; all 4,096 width-<=12 seeds unsettled at H = 6000 | Free at W = 0.
C2 | drive free (fresh variable per time) on one class s, word 00000011, depth 64 | COMPUTED (freedrive_00000011_T64.jsonl): with the full drive all six zero residues are forced. With s in {0,1,2,3,5,6,7} free, none is. With s = 4 free, only residues 3 and 4 stay forced | Freeing class s frees residue s+1 trivially, since x_1(T) = x_0(T-1) XOR (x_1 OR x_2)(T-1). The non-trivial content is that the other residues are freed too, at depth 64. Deeper depths were not tested; residue 0 needs depth 40 even under the full drive. One word, one depth.
C3 | modulus kp | PROVED in the sieve (sec. 1): adds nothing for one cell | (prior result, cited)
C4 | per-row eventual forcing instead of single depth | see C1. The shift lemma does not preserve width (a width-W row has width up to W + p after p steps), so D(W) has no single-depth certificate | Per-row statements need an argument other than the cone's.
C5 | Rule 210 in place of Rule 30 | COMPUTED: L_v(W) = 0 for every W <= 20 at 0111 r0, 0011111 r0 and 00111111 r0, and at 011 r0 (W <= 16); 1 at 001 r1 (H = 3000) | Under Rule 210 these residues are forced at once, at every width. The slow, width-growing forcing is specific to Rule 30. Rule 210 forcing is trivially immediate, so the control separates the rules but supplies no failing control for a closure.
C6 | two-sided rows, left unbounded | PROVED: no change. x_1(t) depends only on cells >= 0 at earlier times, and cell 0 is pinned to w. For any right row, the pin determines column -1, and left permutivity determines every further left column, so some left row realises the centre w on [0, T]. That row has width T, since the triangle closes at column -T at t = 0. The reachable set of x_1(T) is the one-sided set | Left finiteness constrains nothing at depth T unless the left width is below T. It acts only asymptotically, so a closure using it must be an eventual (mortality-type) statement. That is the coupled triangle of ../two-sided-pin-sieve sec. 3 (no closure through N = 60, cited, not recomputed).

3. D(W) tables [computed; exhaustive over all 2^W seeds; L_v(W) = last class time <= H at which some seed of
   width <= W has x_1 different from the empty row; D(W) = L_v(W) + p; identical at H = 3000 and 6000 unless
   marked; "*" = some seed unsettled at that horizon]

W:            1    2    4    6    8   10   12   14   16   18   20   21   22   23
0111 r0       8    8  288  288  288  288  404  460  520  732  780    -    -    -   (validation: catalog 404/460/520/684/732/780)
00111111 r0  24   24   32   80  128  128  232  232  248  360  360  424  424  448
0011111 r0    0    0    0   14   35   49  140  161  259  280  385  385  413  483   (residue 1 of this word: empty row aperiodic)
00011111 r0   0    0   16   16   64   64   64  160  272  272  272    -    -    -
00011111 r1  17   17   89  129  273  385  417  465  617  617  657    -    -    -
00011111 r2   2    2   10   82  170  370  394  394  554  570  602    -    -    -
0001 r0       4   44   44   44   48   92  140  140  140  156  276    -    -    -
0001 r1       5   69  109  197  349  533  533  725  725  973 1025    -    -    -   (residue 2: seeds settle to another value)
010111 r2    50   50   50   50   50   98  116  152  206  242  296    -    -    -   (residue 0: empty row aperiodic)
00011101 r6  -1   -1   -1   14  318  558 1294 1798 1798 2022 2502/3190*  (H = 3000 / 6000; horizon-sensitive)

Shape [computed range only]: nondecreasing plateaus. Increments are irregular: 0111 is flat from W = 4 to 10, then
rises 116 over W = 10..12; 0001 r0 is flat from W = 11 to 17. Across rows L_v(W) / W lies between about 9
(0001 r0) and 125 (00011101 r6) at W = 16..23. This is consistent with linear growth and with faster growth; nothing here distinguishes linear,
polynomial or other.
Proved lower bound: if the residue is free at depth T, a witness row of width <= T + 1 exists, because x_1(T) reads
cells 1..T+1. So D(T + 1) > T, i.e. D(W) >= W for every free residue. The measured values exceed this
bound by a factor of about 9 to 125.

Least witness width W*(T) [SAT, exact: UNSAT at W* - 1, SAT witness at W* replayed by plain-list simulation;
wstar_a.log, wstar_b.log]:
  00111111 r0: T = 80: 5, 160: 11, 240: 16, 320: 17; T = 400: unresolved (a query hit the 600 s timeout; the
  census gives a width-21 seed differing at t = 424, so witnesses of width <= 21 exist at depth >= 400).
  0111 r0: T = 400: 14 (validation: catalog value 14); T = 600: unresolved (timeout; catalog value 20).
  SAT at depth >= 400 is beyond a 600 s budget per query; the exhaustive census is the usable instrument there.

4. What a finite D(W) for every W would and would not give
- Would [proved implication]. Let w be a word where every zero residue is either cone-forced or has
  D(W) < infinity for every W, with the empty row's trace on Z eventually periodic. Then every finite right seed
  has an eventually periodic Z-trace, and r30-dhs-per-word-exclusion-general-period (Route A, via the driven
  left half-plane theorem c4526cb8dfb7eb13) excludes w as an eventual centre column of nonzero finite rows.
  Route B of the sieve's Theorem 1 is not automatic here: it needs a per-word computed left pair cycle, and
  with a kp-periodic empty trace column 0 is only kp-periodic. The weaker per-seed statement "every finite
  seed's class trace is eventually periodic" already suffices. Agreement with the empty row is not needed, so
  0001 (residue 2 settles to seed-dependent values) is not ruled out by D_v = infinity.
- Would not: it gives no uniform depth, hence no finite certificate. It says nothing about the 57 of 66
  period-<=8 words that have a residue whose empty-row trace showed no period to the horizon. If that trace is
  aperiodic (computed to H = 20000, not proved), Route A's hypothesis fails at R = empty. Then no right-half
  statement built from C1..C5 can close those words.
- The candidates for a per-row settling theorem at period <= 8 are therefore 0111, 00011111 and 00111111,
  plus 0001 in the settling (not agreement) form; 00011101 is horizon-unstable. At 0111 and 0001 this is the
  existing period-four settling programme (r30-po-period-four-settling-census-exhaustive,
  r30-dhs-0111-bounded-forgetting-onset). 00011111 and 00111111 are new instances.

5. Conclusion: which constraint a closure proof must use
- C2 (the exact drive at every phase) is load-bearing for every forced residue: one freed class kills it.
- C1 (finiteness of the right row) is the only right-half constraint that can turn a free residue into an
  eventual one, and it helps only on the minority of residues whose empty row settles.
- For most open words (57/66 at period <= 8) the empty right row shows no settling to H = 20000. If that holds
  for all time, a closure must use C6 in its finite form: the finiteness of the left row through the pins, i.e. the (M_F)-type
  mortality lemma of ../tp3-001-forced-phase/ and section 8 of the sieve. No right-cone strengthening can
  substitute for it there.

6. Horizon limit on a catalog statement (side finding)
r30-dhs-closure-criterion-period-multiple and ../driven-halfline-settling/RESULTS.md (line ~663) state that the
empty seed of 01111 (rotation 11110, residue 4) is residue-constant at P = 10, so Z alternates. The alternation
holds through t = 3294 and breaks at 118 class times in [3299, 4619] (sim.py). enum_width.c finds no period
q <= 400 class steps on the second half at H = 6000 or 24000, for either rotation. The statement holds to about
t = 3294 only [computed, two implementations].

7. Checks
- enum_width.c reproduces the catalog's 0111 onsets 288..780 (W 4..20) and seeds 2125, 9042, 30442 exactly.
- 154 maximising seeds (all Rule 30 H = 3000 files, widths >= 8) are replayed on sim.py with no mismatch
  (replay_max.py).
- Two bugs in earlier builds of enum_width.c were fixed. (a) A buffer was not reset between lanes, which gave
  wrong maxima. (b) The period test accepted periods with too few comparisons on the second half, a vacuous pass
  for large q; it now requires three repeats. Every data file here postdates both fixes; r30_H3000_W16.jsonl
  was regenerated.
- Second-instrument agreement: the SAT values W*(80, 160, 240, 320) = 5, 11, 16, 17 for 00111111 r0 are
  consistent with the census. L_v(4), L_v(10), L_v(15) and L_v(16) are 32, 128, 232 and 248, each below the
  corresponding T, so the census alone implies W* >= 5, 11, 16 and 17.
- The 00111111 r0 value at W = 14 (232) equals seed-probe.json's width-14 value.
- Every SAT witness is replayed by simulation (assert in sat_run.py). Every SAT query runs in a subprocess with a
  hard timeout.

Files: enum_width.c (exhaustive census), sim.py (plain-list simulator), screen.py, empty_check.py, dtable.py,
replay_max.py, sat_one.py / sat_run.py (SAT with timeouts), summarize.py; data in dw/, screen_*.jsonl,
empty_check_H20000.jsonl, freedrive_00000011_T64.jsonl, r30_H3000_W16.jsonl, wstar*.log.
Prior-art overlap: the empty-row non-settling of 1^L 0 for L = 5, 6 (011111, 0111111;
../driven-halfline-settling/RESULTS.md sec. 14) and the undetermined actual-row verdicts at 01, 001 and 011
(r30-actrow-no-settling-advantage-periods-two-three) are reproduced here. The census over all 178 free residues
of period <= 8 and the D(W) rows other than 0111 are new.
Reproduce: cc -O3 -o enum_width enum_width.c; ./enum_width WORD RES W H RULE [Q]; uv run python dtable.py.
