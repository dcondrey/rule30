# Three unmeasured P3 quantities: decoder valuations, refutation width, grouped cancellation

Date: 2026-09-29. Pre-registration: [SCOPE.md](SCOPE.md), frozen before any
computation. Independent re-check: [verify.py](verify.py), result in
`verification.json`.

Any omega(log n) lower bound for P3 would imply P1. Nothing below is a lower
bound for P3, and no section claims one. Parts (a) and (c) are measurements;
part (b) is a short proof plus controls. Each section separates proved,
computed-and-verified, conjectured and refuted content.

## (a) Causal-decoder valuations to s = 36

**Return-valuation inequality holds with linearly growing slack through s = 36.**
For the ABC itinerary automaton K (state C,
`experiments/rule30/p3_itinerary_conjugacy.py`) and
alpha_s = v_4(K^(2^s)(0)), inequality (8) of
`docs/rule30/RESULTS-p3/RESULTS-p3-actual-orbit-decoder-causality.md`,
alpha_s <= 2 alpha_(s-1) + 1, holds for every s = 1, ..., 36. Equality occurs
only at s = 1. For s >= 2 the slack 2 alpha_(s-1) + 1 - alpha_s is at least 1;
for every s >= 9 it is at least 11 and exceeds s.

Computed and verified. K was iterated 2^36 times on the zero residue modulo
4^64 by `a_kstep.c` (exact: output digit j of K depends only on input digits
0..j). Gates passed before any new number was used:
1. The saved table is reproduced: P_1..P_11 = 2, 8, 16, 32, 64, 64, 64, 256,
   256, 256, 256 and alpha_0..alpha_8 = 0, 1, 1, 2, 3, 4, 7, 7, 11.
2. The C stepper equals Python `k_digits` digit for digit over the first 2^16
   steps at 32 digits (`a_crosscheck.json`).
3. Every first return of every depth m <= alpha_36 occurs at a power of two,
   and P_m = min{2^s : alpha_s >= m}.
4. M(k) is computed from the first-return table and from the identity
   M(k) = alpha_(log2 P_k) + 1; they agree at every k.

No valuation is censored: the largest, alpha_36 = 41, sits well below
the 64-digit precision.

```text
      s   0   1   2   3   4   5   6   7   8   9  10  11  12
alpha_s   0   1   1   2   3   4   7   7  11  12  13  14  16

      s  13  14  15  16  17  18  19  20  21  22  23  24  25
alpha_s  17  18  19  20  21  23  24  25  26  27  28  29  31

      s  26  27  28  29  30  31  32  33  34  35  36
alpha_s  31  32  34  34  35  36  38  39  39  40  41
```

Slack 2 alpha_(s-1) + 1 - alpha_s, s = 1..36:

```text
0 2 1 2 3 2 8 4 11 12 13 13 16 17 18 19 20 20 23 24 25 26 27 28 28 32 31 31 35 34 35 35 38 40 39 40
```

**Decoder delay M(k) is k + O(1) on the measured range.**
The delay M(k) = min{m : P_m >= 2 P_k} of (4a) is known exactly for
k = 1, ..., 41. M(k) <= 2k at every such k, so condition (5),
P_(2k) > P_k, holds for k = 1, ..., 41. The ratio M(k)/k equals 2 only at
k = 1 (M(1) = 2). The excess M(k) - k is 1, 1, 1, 1, 3, 2, 1, 4, 3, 2, 1 for
k = 1..11 and lies in {1, 2} for every k = 12, ..., 41. Equivalently, from
depth 12 on the zero-orbit period modulo 4^m doubles at least once every two
digits: no plateau of P_m beyond depth 11 is longer than two.

```text
      k   1   2   3   4   5   6   7   8   9  10  11  12  13
   M(k)   2   3   4   5   8   8   8  12  12  12  12  13  14

      k  14  15  16  17  18  19  20  21  22  23  24  25  26
   M(k)  15  17  17  18  19  20  21  22  24  24  25  26  27

      k  27  28  29  30  31  32  33  34  35  36  37  38  39
   M(k)  28  29  30  32  32  33  35  35  36  37  39  39  40

      k  40  41
   M(k)  41  42
```

Measured growth. alpha_s - s is 0 at s = 0, reaches 3 at s = 8, and stays
between 3 and 6 for every s = 8..36 (it is 5 at s = 36). Equivalently, for
m <= 41, log2 P_m is m minus a small offset: the orbit of 0 modulo 4^m has
period near 2^m, not near 4^m. This is a finite observation. No growth law is fitted or claimed.

Conjectured, not proved. Inequality (8) at every s, equivalently M(k) <= 2k at
every k. The measured slack gives no reason to expect a violation, but finite
data cannot establish the universal statement. The stronger pattern
M(k) <= k + 2 for k >= 12 is recorded as an observation, not as a conjecture
with support beyond the range.

Scope. This extends the saved check from s <= 8 (six causality depths) to
s <= 36 (41 causality depths). The report's own caveats are unchanged:
even an all-depth proof of (8) gives only the existence of a causal map on the
actual orbit closure. It gives no finite-state realization, no efficient
evaluation, and no inverse readout from coarse to fine digits. The measured
k + O(1) delay does not change that. It says only that a decoder of the
specified rate is not obstructed by the return periods in this range.

Reproduction: `cc -O3 -o a_kstep a_kstep.c && ./a_kstep 16 37 > a_kstep_D64_s37.jsonl`
(the saved log stops at s = 36; the run was stopped there because s = 37 would
have needed roughly as long again as everything before it),
then `python -B a_crosscheck.py ./a_kstep` and
`python -B a_analyze.py a_kstep_D64_s37.jsonl`.

## (b) Resolution width of the wrong-centre CNF

**Refutation width is pinned at arity plus one.**
Let F_n be the a4/a13 encoding: one variable per cell of
D_n = {(t,x) : |x| <= min(t, n-t)}, the seed unit, and for each cell with t >= 1
the truth-table clauses over its in-diamond essential parents. Add the unit
asserting the wrong value of s(n,0). Let a be the number of essential parents
of the rule. Then for every n >= 2:
- the minimum resolution refutation width is exactly a + 1;
- the minimum over refutations of the largest derived (non-axiom) clause width
  is exactly a.
That gives 4 and 3 for Rules 30, 150 and 128, and 3 and 2 for Rules 90 and 160.
The values are independent of n.

Prior work, not redone here. Three frontier-attack arms (none cataloged)
already bound the length on the same light-cone diamond encoding:
- `experiments/overnight-arms/frontier_attack/a4_p3_resolution/` gives a unit
  derivation of floor(3n^2/2) steps with every step checked. It also gives the
  leaf bound: length >= mu(n) - 1, where mu is the minimum sufficient cell set.
  mu is exact for Rule 30 only at n = 4, 6, 8, and n = 10 hit a wall.
- `.../a13_p3_upper_bound/` gives an n^2/2 + n derivation that is tree-optimal
  at n <= 3. It also records the DRUP trap: CDCL refutes at decision level 0
  and logs zero lemmas, so solver proof logging measures nothing here and was
  not used.
- `.../a16_pc_degree/` shows that polynomial-calculus degree is exactly 2 at
  every n and equals the ANF degree of the rule. The constant-column Rules 160
  and 128 tie Rule 30 or exceed it.

Proof. Upper bound: resolving the true values forward cell by cell is a
unit-resolution refutation. It uses axioms of width at most a + 1, and each
derived clause is an axiom with some parent literals removed, so its width is
at most a. Lower bound: the apex cell (n,0) is a parent of no cell of D_n. If
its clauses are dropped, s(n,0) is constrained only by the wrong-value unit.
The true values of all other cells then satisfy what is left, so the remainder
is satisfiable. Every refutation therefore uses an apex clause. For n >= 2 all
essential parents of the apex lie in D_n, so every apex clause has width
a + 1. Any resolvent with an apex clause as a premise keeps its a non-pivot
literals and so has width at least a. QED.

Computed and verified (`b_width.py`, `b_width.json`):
- the unit refutation is replayed step by step for n = 2..16, 24, 32, 48 and
  64, and its derived width equals a at every n;
- the apex-dropped formula is SAT and the full formula is UNSAT (pysat);
- width-bounded saturation at derived width a - 1 fails to refute at every
  n <= 8.

The step counts reproduce a4's floor(3n^2/2) (Rule 30, 150, 128) and
2 floor(n^2/2) (Rule 90, 160), plus the final step. The independent verifier
re-derives unit-propagation refutation, apex-dropped satisfiability and apex
width with its own encoding for all five rules at n = 2..12.

Reading, pre-registered in SCOPE.md: the prediction held and the kill did not
fire. Width is constant in n and reads off the rule's arity:
- Rule 150 (linear) ties Rule 30 at width 4;
- Rule 128 (centre column 1, 0, 0, ...) ties it too;
- Rule 90 ties Rule 160 (centre column 1, 0, 0, ...).
Width is therefore a function of the local rule table and not of the centre
column. The same holds for PC degree (a16).

**Fixed-input proof measures other than length are inert on the light-cone encoding.**
Record r30-p3ca-fixed-input-category-error names derivation length, resolution
width and polynomial-calculus degree as the sound fixed-input measures. On
this encoding two of the three are constants set by the local rule:
- width: a + 1, proved above;
- degree: the ANF degree, per a16.
Length alone varies with n. It is sandwiched between mu(n) - 1 and n^2/2 + n
(a4, a13), and the Theta(|F_n|) cap means no length bound over this encoding
can exceed the axiom count. A superlinear-width or superconstant-degree
programme on this encoding has nothing to prove. Changing the encoding
(extension variables, other cone cuts) is outside this statement.

## (c) ARM5 cancellation under carry-DP and spatial groupings

**No coordinate grouping of the surviving error events cancels beyond either the pre-registered Bernoulli null or a Rule 30 null.**
Setting: the superposition identity of `docs/rule30/ARCHITECTURE/ARM5-superposition.md`,
s_n(0) = rule150_center(n) XOR the parity of
{(t,x) : E(x,t) = 1, T(n-1-t, |x|+n-1-t) = 1}.
Group the kernel-surviving cells of the bulk by each of the following keys:
- the carry-DP entry class (d mod 2^j, k mod 2^j), j = 1..8,
  with d = n-1-t and k = |x|+d;
- the high-bit class (d >> j, k >> j), j = 1..8;
- the column x;
- the reflected column |x|;
- dyadic x-blocks of width 2^j, j = 1..8;
- the time row t, which reproduces ARM5.
At every n in {200, 1070, 2475, 4045, 5725} and under every key, the number of
groups with odd E-parity is not below the pre-registered Bernoulli null: the
most negative of the 135 z-scores is -2.47, and every large deviation is
positive, which is the anti-cancellation direction. No grouping meets the
pre-registered cancellation criterion, z < -4 at every n. The same holds
against a Rule 30 random-initial-condition null.

Computed and verified (`c_cancel.py`, `c_cancel_n*.json`).
- Groups are functions of (t, x) only.
- The ordered left wall (x + t <= 30) and the right edge (t - x <= 8) are
  excluded from the main count and reported separately.
- ARM5's numbers are reproduced exactly: N_eff = 1088, 19203, 79848, 339919 at
  n = 200, 1070, 2475, 5725, and nonzero rows = 523, 1266, 1998, 2889 at
  n = 1070, 2475, 4045, 5725. The superposition identity holds at every n.
- The kernel is spot-checked against an independent carry DP.
- The verifier recomputes five groupings at n = 1070 from scratch, with big-int
  Rule 30 and the carry DP.

Nulls. The pre-registered null is analytic Bernoulli: each group is odd with
probability (1 - prod(1 - 2 p_t))/2, with p_t the bulk density of row t. It is
checked against 20 Bernoulli draws. Against it, the 135 z-scores (27 groupings
by 5 n) lie in [-2.47, +11.87]. No z-score is below -2.5.

Post-hoc control, not pre-registered. It was added after the first run showed
positive Bernoulli deviations. E is taken from Rule 30 run on 20 uniformly
random initial rows, which keeps every local spacetime correlation of the rule
and drops only the lone seed. Its sd is estimated from 20 seeds.
- The 135 z-scores against this null lie in [-4.08, +3.80], and 3 exceed 3 in
  absolute value.
- The most negative is the (d >> 1, k >> 1) grouping at n = 4045: 77734 odd
  groups against a null mean of 78415, ratio 0.991. The same grouping reads
  +3.80 at n = 1070 and -1.8 at n = 5725, so the criterion fails on
  consistency as well as on size.
- Among groupings with at least 100 groups, observed/null ratios lie in
  [0.90, 1.16].
- At n = 5725, row grouping gives 2848 odd of 5696 against a null of 2837.
  Column grouping gives 2888 of 5704 against 2846. The finest carry-DP class
  (j = 8) gives 5808 of 11392 against 5689.

One deviation is real and has the wrong sign. Against the Bernoulli null, the
(d >> 1, k >> 1) grouping has an excess of odd groups: z = +5 to +12 for
n >= 1070. Pairs of adjacent cells in the same 2 x 2 (d,k) block carry
correlated E values (E(x) and E(x+1) share s(x+1)). Against the Rule 30 null the same grouping
sits within about 4 sd, at ratios 0.99 to 1.03, and its sign changes across n.
This is consistent with local correlation of the rule rather than seed
structure. Either way, the deviation runs against cancellation.

Reading. ARM5 measured 1/2 by time row and by dyadic time block. The same
holds under the carry-DP classes and under spatial position: which groups
survive depends on the kernel and the coordinates, but whether a group's
parity is odd behaves like Rule 30 from a random start. The carry DP fixes
which cells survive the kernel. It carries no information about the E values
on them.

Refuted, within the tested family: cancellation beyond the null under any of
the 27 coordinate groupings at the five tested n. Not addressed: groupings
that depend on E itself or on the Rule 30 state, and n beyond 5725.

## What this does and does not imply

- (a) extends a finite check of a criterion for a decoder's existence. It is
  not a proof of the criterion. Even a proof would not give a fast algorithm.
- (b) proves that width, like degree, is a constant on this encoding. That is
  a statement about which measures carry content, not about Rule 30's
  complexity.
- (c) closes two more groupings of ARM5's cancellation escape hatch.
- None of the three bears on P1 or gives a lower bound for P3.
