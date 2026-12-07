# P2 weak density: Theorem A re-derived, its sharpness, and a stripe-persistence improvement

Dated 2026-10-12. Problem P2 (density of ones in the Rule 30 singleton centre column
c_t = x_t(0)). Inputs: `r30-pss-theorem-a-counting-rate`
(docs/rule30/early-reports/RESULTS-p2-single-seed.md:13); the zero-tail note
(docs/papers/Finite Configurations Cannot Generate a Constant Trace in Rule 30/zero-tail-note.tex):
`lem:cone`, `lem:finite`, `thm:fiber`, `thm:onefiber`, `thm:horizon`, `thm:onehorizon`; the
catalog record "Sharp finite horizon for the zero-center trace". Pre-registration:
PREREGISTRATION.md, including the addendum for Section 4.

STATUS: Theorem A is re-derived (proved). The stated 1-run bound is 2 looser than
`thm:onehorizon`, but it is not wrong, and it still yields the stated N_0 inequality once the
base case c_2 = 0 is used. Sharpness
over arbitrary finite rows was already proved, and is replayed here as validation. A
singleton-specific improvement is proved for 1-runs: L <= (3T+14)/5, so
N_0(T) >= log_{8/5} T - O(1). For 0-runs the improvement is conditional on the centred
zero-triangle width. Both changes are log-base only, and neither is progress toward density.

## 1. Theorem A from first principles (proved)

Notation: e is the singleton row. F^T(e) has support exactly [-T, T], because
x_T(-T) = x_T(T) = 1 by induction on the edge cells. The row is nonzero.

**Fiber facts used.** These are `thm:fiber` and `thm:onefiber`, re-read here and short
enough to re-check.

- **Zero trace.** A row with x_0 = 0, a nonzero right half and first right-hand one at m has
  exactly one left half compatible with an all-zero trace. It is P_m(j) = 0 for j < m,
  P_m(m) = 1, and P_m(j) = j mod 2 for j > m. With a zero right half, that left half is zero.
- **One trace.** A row with x_0 = 1 has the checkerboard Q(j) = [j even, j >= 1] as its
  compatible left half.

**Exact run formula (proved; second implementation).** Take a row x with x_0 = 0 and nonzero
right half. Let j* be the least depth j >= 1 with x(-j) != P_m(j). Then the centre is 0 at
times 0..j*-1 and 1 at time j*. In other words, the zero run from time 0 has length exactly j*.

Proof:
1. The fiber completion y agrees with x at every coordinate >= 0 and at depths 1..j*-1.
2. By `lem:cone`, the traces of x and y agree through time j*-1, and y's trace is all zero.
3. By left permutivity, the discrepancy at depth j* travels along the diagonal and flips the
   centre at time j*. This is the argument of `lem:finite`.

The same argument with Q gives the length of a 1-run. A zero right half has the zero row as
its completion, and the run then ends at the first nonzero left depth. That case never arises
for the singleton, because x_T(T) = 1. This agrees with
Lemmas R0 and R1 of the parallel track (experiments/rule30/p2-or-current/RESULTS.md, lines 46
and 62).

**Run bounds.** Let w = T, applied to the row F^T(e).

- **0-run.** Let c_T = 0 and let q be the least odd integer > T (q = 2*ceil(T/2)+1). If
  m < q, then P_m(q) = q mod 2 = 1, while x_T(-q) = 0 because q > T is outside the support,
  so j* <= q. If m >= q > T, then P_m(T) = 0, while x_T(-T) = 1, so j* <= T < q. Either way
  the 0-run from T has length at most 2*ceil(T/2)+1. This is Theorem A's 0-run bound, and it
  is `thm:horizon` at w = T.
- **1-run.** The first even depth past T is outside the support, while Q(q) = 1, so the
  1-run from T has length at most q = least even integer > T (T+2 or T+1). This is
  `thm:onehorizon` at w = T.

**Base case.** T = 0 has radius 0, outside the w >= 1 range of the theorems. It is taken
directly: c_0 = c_1 = 1 and c_2 = 0.

**Counting (proved).** Let t_1 = 0 < t_2 < ... be the times of the ones. The zeros after t_k
form a 0-run starting at t_k + 1, so t_{k+1} <= t_k + 1 + (t_k + 3) = 2 t_k + 4,
because the run bound at time s is at most s+2. This gives t_k + 4 <= 2^(k+1). Hence N_1(T) >= the largest k
with 2^(k+1) - 4 <= T, which is floor(log2(T+4)) - 1.

For zeros, with z_1 = 2 and z_{k+1} <= z_k + 1 + (z_k + 3) = 2 z_k + 4, the sharp 1-run bound
gives z_k + 4 <= 3*2^k. Hence N_0(T) >= floor(log2((T+4)/3)), which is at least
floor(log2(T+6)) - 2 for every T >= 1.

**What the run bound depends on.** Four inputs:
1. locality (`lem:cone`);
2. left permutivity (`lem:finite`);
3. the Rule-30-specific shape of the constant-trace fibers, which put a 1 at every odd depth
   past m (zero trace) or at every even depth (one trace);
4. the row at time T having support radius T and being nonzero.

Nothing else about the singleton enters. In particular the argument never uses the fact that
the row at time T is an image of earlier rows.

**Base case of the N_0 count (computed; nothing refuted).** The stated 1-run bound
2*ceil((T+1)/2)+2 is at most s+4 at time s, so z_{k+1} + 6 <= 2(z_k + 6). With z_1 = 2, i.e.
c_2 = 0, this gives z_k + 6 <= 2^(k+2), which is exactly floor(log2(T+6)) - 2. With only c_0 = 1
as the base, the first zero could sit at 4, and the formula then fails at 174,777 values of
T <= 2^20 (first at T = 2, 3, 10). Three exact checks to 2^20, all with 0 violations:
- the stated bound with base 2 against the stated N_0 formula (tight at 873,823 values of T);
- the sharp bound against floor(log2((T+4)/3));
- the singleton data against floor(log2((T+4)/3)).

The N_1 formula is exactly the sparsest sequence the 0-run bound admits (ones at 2^(k+1) - 4),
so that bound alone cannot improve it. Log: counting_recurrence.log.

**Computed checks (exact, T <= 2^20 = 1,048,576; theorem_a_check.c, log
theorem_a_check_2p20.log).**
- Support of every row is exactly [-T, T].
- No violation of N_1 >= floor(log2(T+4)) - 1 or N_0 >= floor(log2(T+6)) - 2.
- No violation of the 0-run bound, of the stated 1-run bound, or of the sharp 1-run bound, for
  runs starting at every T (not only maximal runs).
- The exact run formula matches the directly measured run length at all 1,048,577 times
  (0 mismatches).
- The centre column agrees with an independent big-integer simulation to t = 100,000
  (centre_crosscheck.log).
- Longest 0-run 19 (T = 32198), longest 1-run 22 (T = 731772); this reproduces
  `r30-pss-observed-run-extremes`.
- N_1(2^20) = 524,976 and N_0(2^20) = 523,601.

## 2. Sharpness over arbitrary finite rows (proved earlier; validated here)

`thm:horizon` already states it. The maximum zero-centre horizon over nonzero rows of radius w
with x_0 = 0 is 2*ceil(w/2), so the run length is 2*ceil(w/2)+1, and exactly 2^w - 1 rows
attain it. Each of those rows has the fiber pattern installed to depth w and an arbitrary
nonzero right half. The T-scale bound is therefore attained exactly, not just up to a
constant, by finite rows of width 2T+1. Any improvement has to use something about the
singleton beyond "radius T, nonzero".

Replays, labelled as validation and not discovery:
- **Exhaustive (ancestry_runs.c, r = 1..11).** Both horizon maxima and both extremizer counts
  (2^r - 1 and 2^r) match the theorems exactly.
- **SAT (sat_horizon.py, CaDiCaL 1.5.3 via pysat, w = 1..60).** SAT at H = 2*ceil(w/2) and
  UNSAT at H+1 for every w (sat_horizon.log).

The singleton row never attains the bound for T <= 2^20; its minimum slack against
2*ceil(T/2)+1 is 2 (computed). This is an additive gain only.

## 3. How much ancestry buys: the interpolation Z(r, s) (computed)

Z(r, s) is the maximum, over all nonzero rows y of radius r, of the length of the centre
0-run that starts at time s. The row F^s(y) has radius at most r+s, so
Z(r, s) <= 2*ceil((r+s)/2)+1. The singleton is r = 0.

Exhaustive for r <= 11 and s < 200, with K = 256 simulated steps and no truncated runs
(ancestry_runs_r1-10.log, ancestry_runs_r11.log, ancestry_summary.log):
- The bound is attained only for s <= 2.
- For 3 <= s <= 7, Z(r, s) <= r + 3.
- Z(r, s) - r then grows slowly in s. Over s in [128, 199] the maximum is between 5 and 12.

Ancestry of depth 1 or 2 gains nothing; deeper ancestry pulls the maximal run down to about
r plus a slowly growing term.

**Conjectured, not proved:** Z(r, s) <= r + O(log s) uniformly in r. At r = 0 this is the
singleton log-run conjecture, so it is at least as hard as P2-level run control. It is
recorded as a target, not as a route.

## 4. Singleton-specific improvement: stripe persistence

**Lemma S (proved).** For any Rule 30 row x: if F(x) is alternating on [a, e], then x is
alternating on [a-1, e-4]. The statement is vacuous when e - a < 4.

Proof. The cells of x on [a-1, e+1] are fixed by the two free cells x_{e+1}, x_e through
x_{i-1} = y_i XOR (x_i OR x_{i+1}), read right to left. As soon as two consecutive outputs are
produced from states other than (0,0), every later output is x_{i-1} = NOT y_i, which
alternates. A case analysis over the 4 free-cell states and the 2 phases of y shows this
happens within the first 5 output cells (x_{e+1}..x_{e-3}). The analysis is transcribed in
preimage_closure.py, which finds that the only periodic preimage class of (01) is (01) itself,
with maximum transient G = 5. Because the transducer reads from the right, its output is
prefix-stable, so the bound holds for every block length. Lemma S was also checked exhaustively
on all 2^14 words of length 14: 0 failures in 14,344 windows (stripe_lemma_check.log). It is a
finite-block, quantitative relative of e0fb3b8af757a971 (unique checkerboard preimage tail).

**Corollary C (proved, singleton).** Let the singleton row T contain an alternating block
[a, e] of length k >= 2 whose left end has depth d = a + T >= 0 inside the light cone, with
a <= T - 2. Then k <= 1 + 3*ceil((d+2)/2).

Proof:
1. By Lemma S, row T-s is alternating on [a-s, e-4s], of length k - 3s.
2. Cells left of -(T-s) are zero.
3. At s = ceil((d+2)/2) <= T, the two cells a-s and a-s+1 lie outside the cone, and two equal
   cells are not alternating. So k - 3s <= 1.

Checked on every maximal alternating block of the singleton rows T <= 3000: 0 violations, and
the tightest block sits 4 below the bound.

**Control (Rule 90).** Rule 90 violates Corollary C on 750 blocks. Its row at T = 2047 is
alternating with k = 4095 at d = 0. Lemma S fails for Rule 90 because the preimage closure of
(01) is not finite: periods double (2, 4, 8, ...), 6,839 classes appear before the
period-256 cap, and the transient is G = 0. Rule 150 behaves the same way (5,486 classes, not
closed). Logs: stripe_lemma_check.log, preimage_closure.log.

**1-run bound (proved).**
1. A 1-run of length L from T means row T is alternating on [-(L-1), 0] (the exact run
   formula with Q), with d = T - L + 1.
2. For T >= 4, `thm:onehorizon` and Corollary C at d = 0 give L <= T+1.
3. Corollary C then gives L <= 1 + 3*ceil((T-L+3)/2), so **L <= floor((3T+14)/5)** for
   T >= 4. It also holds at T = 0..3 (computed: runs 2, 1, -, 3).

Against the singleton this bound has 0 violations for 4 <= T <= 2^20.

**Consequence (proved).** z_{k+1} <= z_k + 1 + (3(z_k+1)+14)/5 = (8 z_k + 22)/5, with
z_1 = 2. This gives

  N_0(T) >= floor(1 + log_{8/5}((3T+22)/28)) for T >= 2,

which is about 1.47 log2 T, against Theorem A's log2 T - 2. At T = 2^20 the new bound is 25
and Theorem A's is 18 (the actual count is 523,601). There are 0 violations against the
sparsest admissible sequence and against the data to 2^20 (n0_improved.log).

**Control (Rule 150).** The Rule 150 centre is constant 1, so its 1-runs are infinite. The
chain breaks at the one-trace fiber, which for Rule 150 contains a finite row (the singleton),
and at Lemma S, whose closure is not finite.

**0-runs (proved conditional form, plus the obstruction).** Let a maximal 0-run start at T,
so c_{T-1} = 1, with first right-hand one at m.
- By the exact formula, row T is zero on [-(m-1), m-1] (the dependency cone gives
  length >= m), carries a 1 at -m, and alternates on [-(len-1), -(m+1)].
- Corollary C on that block gives **5 len <= 3T + 2m + 16 whenever m < len <= T+1**. There
  are 0 violations to 2^20. A block shorter than 2 gives the same inequality directly. In the
  edge case len = T+2 (T odd), the sub-block [-T, -(m+1)] has d = 0, which forces T - m <= 4,
  so **5 len <= 3T + 2m + 21 holds whenever len > m**.
- So a linear-factor 0-run improvement reduces to bounding m, the half-width plus one of a
  centred zero triangle at a run start, by mu*T with mu < 1.

That bound is not obtained here:
- Of 262,429 maximal 0-runs to 2^20, 196,925 have len = m, meaning the whole run is the zero
  triangle. The largest m is 18, at T = 196196.
- The backward route used for stripes fails for zero triangles, as far as was computed. Row
  T-1 carries a ones block on [-m, 0], and the preimage closure of the class (1) does not close
  under a period cap of 24. The pre-registered cap-256 run did not finish within 600 s. Its chain is
  1 -> 001 -> 011 -> 000101 -> 010111 -> 001011 -> 000111 -> {000001, 001111} -> ...
  Periods double, transients grow to G = 30 by period 24, and 241 classes appear before the
  period-24 cap (closure_r30_1.json, preimage_closure.log).
- The zero class itself is consistent with the empty cone exterior, so zero blocks can never
  be refuted by the cone alone.

**Scope.** Every gain in this section changes a log base or an additive constant. None gives
L(T) = o(T), and none bears on density. The pre-registered target (L = O(T^(1-delta))) is not
reached.

## 5. Controls summary (controls.log)

| Rule | Left-permutive | Singleton centre (to 4096) | Max zero-centre horizon, w = 1..7 (cap 120) | Fails at |
|---|---|---|---|---|
| 30 | yes | not eventually constant | 2, 2, 4, 4, 6, 6, 8 (= thm:horizon) | — |
| 90 | yes | 1 only at t = 0 | 120 at every w | zero fiber contains finite rows; Lemma S closure infinite |
| 210 | yes | 1 only at t = 0 | 120 at every w | zero fiber contains finite rows |
| 150 | yes | constant 1 | 120 at every w | one fiber contains finite rows; Lemma S closure infinite |

Every Theorem-A-type statement and every Section 4 statement fails on at least one control, at
the named step.

## Files

- theorem_a_check.c: C simulation to 2^20 with all inequality checks and the run formula.
- centre_crosscheck.py: independent simulation.
- counting_recurrence.py: sparsest admissible sequences.
- ancestry_runs.c, summarize_ancestry.py: exhaustive Z(r, s) and horizon replay.
- sat_horizon.py: SAT replay.
- stripe_preimages.py: backward stripe tree for s <= 9; with a period cap of 8, the minimum
  periodic prefix loses 3 per step.
- preimage_closure.py and closure_*.json: exact periodic preimage closures and transients.
- stripe_lemma_check.py: Lemma S exhaustive check and Corollary C scan, with the Rule 90
  control.
- n0_improved.py: the improved N_0 bound. It reads the centre column written by
  `./theorem_a_check 1048576 <out.bin>`.
- controls.py: the four-rule control table.
- Logs: *.log beside each script.
