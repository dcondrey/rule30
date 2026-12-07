Lazy recursive Duhamel evaluation of the Rule 30 centre is quadratic
Date: 2026-10-13. Status: NO. Within the evaluator family the closure is
Theta(n^2) cells and at least that much work. Two of the bounds are proved
(fixed factor orders, every restart policy), and the measurements cover
n <= 16384. The bound is a restricted-model barrier. It fails the Rule 210
control, so it is not a P3 lower bound.

Preregistration: PREREGISTRATION.txt (written and amended before any
measurement). Files in this directory: duhamel_demand.c (evaluator, demand
set and certificate), run_grid.py (grid and independent centre check),
analyze.py, grid.jsonl (810 rows), analysis.txt (per-group tables).

0. Identity used
   Catalog 497877870cf1b045, docs/rule30/RESULTS-followup/
   RESULTS-followup-bilinear-rank.md line 28: "Using the true Rule 150
   propagator K150_n(j) and exponent n=t-1-s (instead of t-s), the corrected
   Duhamel decomposition of the Rule 30 center column holds exactly." The
   source document's verification paragraph reads "true Rule 150 propagator
   **and** corrected exponent `n = t-1-s` ... 0 mismatches out of 220". The
   refuted literal form 5b2e2dd0cf18f00a is not used. The evaluator applies
   the identity with initial row r:
     x_t(i) = sum_j K150_(t-r)(j) x_r(i+j)
            + sum_(s=r)^(t-1) sum_j K150_(t-1-s)(j) x_s(i+j) x_s(i+j+1).
   [computed] For every demanded cell of every run in grid.jsonl the
   bottom-up re-evaluation from this identity equals direct simulation:
   mism = 0 and viol = 0 over all 810 rows. Here viol counts reads outside
   the demand set and the free facts. This certifies the r > 0 form at each
   evaluated cell. The kernels come from sparse products over the binary
   digits of m with mod-2 cancellation, and they match the simulated Rule
   150 / Rule 90 rows for m <= 300 (kbad = 0).

1. Evaluator and charges
   Cell (t,i) chooses a restart r < t. It then evaluates every row-r term
   in supp K_(t-r), because XOR cannot be skipped. For each source pair it
   evaluates one factor, and evaluates the second only when the first does
   not kill the product. Every value is memoized. Free facts are those of
   r30-p3-local-evaluation-barrier-quadratic: row 0, |i| > t, and the edges
   |i| = t. N(n) counts distinct nonfree cells evaluated for c_n = x_n(0).
   W(n) charges 1 per cell, 1 per kernel-support element enumerated, and 1
   per second-factor read. The O(log) trinomial cost per coefficient
   (df16f1a5ae73a8a4) is not multiplied in; the kernel-construction cost
   Wbuild is in grid.jsonl.
   Restart policies:
     p0      r = 0
     p1      r = t-1
     p2a2    r = t-4
     p2a4    r = t-16
     p3      r = t with its top bit cleared
     p4      r = t - lowbit(t); this equals t-1 at odd t
   Factor orders:
     L       left factor first
     R       right factor first
     Z       zero-first using true values. Z is a heuristic adaptive order,
             not a lower envelope.
   The demand set is exact: memoization makes every evaluated value true,
   so the set touched by the recursive evaluator is computed row by row from
   the true values and then certified as described in section 0.
   Independent check [computed]: for every Rule 30 row, c_n matches a
   separate big-integer Rule 30 simulation. Rule 90 and Rule 210 rows return
   c_n = 0 for n > 0. Zero failures.

2. Proved lower bounds (any restart policy, chosen per cell)
   Lemma 1 [proved]. Let (t,i) be a demanded nonfree cell.
     (a) The s = t-1 source has kernel K_0 = delta, so its pair
         x_(t-1)(i), x_(t-1)(i+1) is always read.
     (b) If r = t-1, the row term reads (t-1, i-1), (t-1, i) and
         (t-1, i+1), since K_1 contains -1, 0 and +1 for Rule 150, and -1
         and +1 for Rule 90.
     (c) If r <= t-2, the s = t-2 source has K_1(-1) = 1, so the pair
         at y = i-1 is read: cells (t-2, i-1) and (t-2, i).
     (d) Right-first order with the Rule 90 kernel and r = t-1: the row
         term reads (t-1, i-1). If that cell is nonfree, its own
         evaluation has a source at time t-2 with kernel K_0 = delta. That
         source's pair at y = i-1 has right factor (t-2, i), which is read
         first. This holds for any restart r' < t-1 chosen at (t-1, i-1).
     (e) Right-first order, leftward step: if r = t-1, the row term reads
         (t-1, i-1). If r = t-2, the row term reads (t-2, i-2), since
         K_2(-2) = 1. If r <= t-3, the s = t-3 pair at y = i-2 is read, and
         its right factor is (t-3, i-1).
     Consequently:
       Left-first order: (t-1, i) is demanded, and so is (t-1, i-1) or
         (t-2, i-1).
       Right-first order: (t-1, i) or (t-2, i) is demanded, except when
         (t-1, i-1) is a free edge cell, i.e. t = |i| + 2 with i <= 0. It
         also demands (t-1, i-1), (t-2, i-2) or (t-3, i-1). The vertical
         step uses K_1(0) for Rule 150, and (c) or (d) for Rule 90.
   Theorem 2 [proved]. For n >= 1 and every restart policy, the left-first
   evaluator has
     N(n) >= sum_(k=0)^(floor((n-1)/3)) (n-3k) = n^2/6 + O(n).
   The right-first evaluator has
     N(n) >= sum_(j=0)^(floor((n-1)/5)) (ceil((n-5j)/2) - 1) = n^2/20 - O(n).
   W(n) >= N(n) in both cases.
   Proof, left-first. By the vertical step, column 0 is demanded from time
   n down to time 1. Suppose column -k is demanded at every time s with
   k < s <= T_k, where T_k >= n-2k > k. Its top cell then demands (T_k - 1,
   -k-1) or (T_k - 2, -k-1). That cell is nonfree while n-2k-2 > k+1, and
   the vertical step fills column -k-1 down to time k+2. So T_(k+1) >=
   T_k - 2 and column -k holds at least n-3k cells. The columns are
   disjoint, so the counts add.
   Proof, right-first. Within a column c, consecutive demanded cells are at
   most 2 apart in time, down to the free boundary. The only exception is
   the edge case above, which can end the chain at most one cell early. So
   a column whose top is T holds at least ceil((T - |c|)/2) - 1 demanded
   nonfree cells. From the top cell of a column, the next column (1 or 2
   further left) is entered at most 3 steps lower. After j moves the
   column index is at most 2j and its top is at least n-3j. Summing over
   these distinct columns gives the bound.
   The argument uses the kernel taps K_0(0), K_1(-1) and K_2(-2), and for
   Rule 150 also K_1(0). It applies to both kernels and uses no cell
   values. Machine check: every L and R row with sources in grid.jsonl
   satisfies even the stronger sum without the -1 (analyze.py: 0
   violations).
   Not proved: a bound for every adaptive factor order. The local barrier's
   pair argument does not carry over directly, because different restarts
   give children with time drops of 1, 2 or 3. [conjectured] Theta(n^2)
   holds for every adaptive order. The Z data support this.

3. Measurements [computed; exact counts; n as listed]
   n in {256, 511, 512, 1000, 1023, 1024, 2047, 2048, 3000, 4095, 4096,
   6000, 8191, 8192}, plus 16384 for p1. For p0 and p3,
   n in {128, 255, 256, 384, 511, 512}, plus p3/L at 768, 1023 and 1024.
   These two policies are capped because W reached 2e10 at n = 1024.
   Rule 30 (Rule 150 kernel), N / cone at the largest n:
     p1   L/R/Z                         1.0000 exactly, at every n tested
     p2a2 L/R/Z                         0.9999
     p2a4 L/R/Z                         0.9999
     p4   L/R                           0.9998
     p4   Z                             0.937
     p0   L/R                           0.997
     p0   Z                             0.872
     p3   L                             0.9986
     p3   Z                             0.899
   Here "cone" is the exact number of nonfree cells in the backward
   dependency cone of (n,0), sum_s (2 min(s-1, n-s) + 1), which is about
   n^2/2. Dyadic-doubling slopes of N lie between 1.993 and 2.008 in every
   group. N/n^2 varies by less than 1% across each group's range, with no
   downward trend (largest decrease: p0/Z 0.4379 -> 0.4356, n = 256 -> 512),
   so the kill condition for H did not fire.
   Plain simulation costs n^2 cell updates. N(n) is at least 0.87 of the
   cone in every Rule 30 run.
   Work, Rule 30, with the doubling slope over the last measured doubling:
     p1                W/n^2 = 2.75
     p2a2              W/n^2 = 11.0
     p2a4              W/n^2 = 98
     p4                W ~ n^2.69 (slopes 2.67 -> 2.692)
     p0 and p3         W ~ n^3.69 (slopes 3.68 -> 3.692)
   [conjectured] The extra 0.69 is the growth of the window cost
   sum_(m<L) |K150_m|, about L^(log2(1+sqrt 5)) with log2(1+sqrt 5) = 1.694.
   Under p4 it is the average of lowbit(t)^1.694 over t. This is an
   interpretation of the slopes, not derived here.
   Every policy with a long window is strictly worse than simulation.
   The Rule 30 analog with the Rule 90 kernel (Rule 30 = Rule 90 +
   x(i)(1 + x(i+1))) gives N/cone >= 0.85 in every run, with N slopes about
   2.00. Under p1 and p2a its W/n^2 is lower than Rule 30's by a constant
   factor: 2.25, 8.25 and 62 against 2.75, 11 and 98. Under p0 and p3 its W
   slopes are 3.58 to 3.59, and under p4 they are 2.58. These are smaller
   exponents than the Rule 150 kernel's, consistent with the sparser
   Pascal-mod-2 support (log2 3 = 1.585).

4. Controls
   Rule 150 and Rule 90, no sources [computed]. Under p0, N = 1 (the root
   only) at every n, with W <= 10924 at n = 8191 and W = 4 at n = 2^k: the
   cost of one kernel-support enumeration. Under p3, N <= 13. Under p4, N
   is about 2n at n = 2^k - 1 and N = 1 at n = 2^k. Under fixed windows the
   controls are quadratic without any sources, as the amendment predicted:
     p2a2   N/cone = 1/16 (Rule 150) and 1/32 (Rule 90)
     p2a4   N/cone = 1/256 and 1/512
     p1     N/cone = 1 and 1/2
   So only p0, p3 and p4 were candidate leads, and on Rule 30 all three
   are quadratic in N and worse in W. The proof in section 2 fails on these
   controls as it should, because step (a) needs a source.
   Rule 210 = Rule 90 + x(i)x(i+1) (ANF computed) [computed]. This fits the
   template. On the singleton every source is 0, since the Rule 90 orbit has
   no adjacent ones. Its centre is therefore the Rule 90 centre, 0 for
   n > 0, and costs O(log n) by the Frobenius argument in section 4 of the
   barrier document. The evaluator is nonetheless quadratic on Rule 210
   under every policy and order. Under L and Z, N/cone >= 0.91 in every
   run. Under R, N/cone is about 1/2 at odd n (0.500 to 0.502 for every
   policy) and between 0.76 and 1 at even n (0.76 at n = 1000, 0.88 at 384,
   0.90 at 3000 and 6000, 1.00 at n = 2^k). Theorem 2 covers Rule 210, since
   it uses only the Rule 90 kernel taps. The barrier therefore fails the
   Rule 210 control.
   property of evaluating every source factor cell by cell, not of Rule 30
   (the same pattern as r30-kr-p3-restricted-model-power-control-comparison
   for the Rule 90 control).

5. Relation to the catalogued barriers [proved by inspection of premises]
   r30-p3-local-evaluation-barrier-quadratic covers one-generation gates
   u(t,x) = f(parents) only. It excludes "an additional identity relating
   distinct seed-reachable cells". Its premise therefore covers policy p1
   only. The p1 Duhamel step is a one-generation gate that forgoes the OR
   short-circuit, and it gives N = cone exactly, stronger than that
   barrier's n^2/8. Every policy with r <= t-2 uses a multi-generation
   linear identity and lies outside that premise. Theorem 2 extends the
   quadratic exclusion to these policies for fixed factor orders.
   r30-p3-macroblocks-barrier (table tiling) does not apply to this
   evaluator.
   r30-p3-global-newton-residual is a different object. It certifies a
   whole query cone through matched-time adjacent products. It is
   consistent with the finding that the source products, read cell by
   cell, must cover the cone.
   For scale: sub-quadratic generic simulation already exists, at
   O(n^2/log^2 n) on a word RAM (4f6bbdaa2d0f0f37). Hashlife memoized calls
   were measured near n^1.57 (98afc5e2b6a751a5). The Duhamel evaluator is
   below neither, so it offers no algorithmic lead.

6. What remains outside the premise
   - Aggregate evaluation of a whole source sum,
     sum_j K(j) q_s(i+j), without obtaining the individual q_s values.
     This is the same exclusion as r30-p3-local-evaluation-barrier-aggregate.
   - Seed-specific identities among source terms.
   - An all-adaptive-order proof of Theorem 2.
   None of these is addressed here.
