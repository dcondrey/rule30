# P2 through the OR: candidate intermediate statements, run lemmas, and where each one stops

Date: 2026-10-12. Preregistration: `PREREGISTRATION.md`. No P2 statement and no
rung of the P2 ladder is proved. Two exact Rule 30 lemmas are proved (with
exhaustive checks and failing Rule 90/150 controls); the candidate
statements are computed on the singleton through t < 2^22 and located
against open catalogued statements.

Scripts: `orbit_cols.c` (bit-packed singleton orbit for Rules 30, 90, 150,
210; columns -1..2 and the quarter-wave P_t, K_t), `check_gates.py`
(independent big-integer simulation and regression gates, `gates.json`),
`run_lemmas.py` (exhaustive lemma checks, `run-lemmas.json`), `analyze.py`
(shell statistics, `shells.json`). Logs `orbit_r*.log`.

## 1. Which candidates survive the control requirement

All-time control facts: the Rule 90 and Rule 210 singleton centres are
1,0,0,... (`4f5660f6cde08538`, `r30-rule210-width-growth-control`). For Rule
150, the proved orbit formulas of `r30-filter-p2-spatial-current-only`
(P_t = sin(pi t/2), K_t = (0,2,2,0)[t mod 4]) put the identity
A(T) - T/2 = P_T + sum(K_t - 1/2) at T/2 + O(1), so A(T) = T + O(1) and the
centre has only finitely many zeros. The simulator in section 4 shows it is
identically one for t < 2^20, which is calibration, not the all-time
argument.

- One-sided density bounds are not OR-dependent statements. liminf A(T)/T >= eps
  holds on Rule 150 and limsup A(T)/T <= 1-eps holds on Rules 90 and 210. Only
  the two-sided form S1 (eps <= liminf <= limsup <= 1-eps) fails on all three.
- The Thue-Morse form is not an intermediate: theta(t) XOR R_t = c_t
  (`0081391386ad06b3`), so sum (-1)^(theta(t)+R_t) = T - 2A(T) and its o(T)
  statement is P2 verbatim.
- The literal centre source c_t(1-x_1^t) is the defect of Rule 30 against
  Rule 90. On linear rules the corresponding defect is identically zero, so
  "the source is not eventually zero" (S2) fails on the controls only by
  definition. The literal c(1-r) evaluated on the controls is reported in
  section 4.
- The current-sum bound |sum_(t<T)(K_t-1/2)| <= (1/4-eps)T + o(T) implies S1
  (section 3) but is not implied by P2 unless P_T = o(T) as well, so it is not
  an intermediate in the sense of requirement (a).

## 2. Two exact run lemmas (proved)

Notation: c_t = x_0^t, any full Rule 30 space-time diagram (no seed
hypothesis), T any time, L >= 1.

**Lemma R1 (ones runs are left checkerboards).** c_T = ... = c_(T+L-1) = 1
if and only if x_(-j)^T = [j even] for 0 <= j <= L-1.

Proof. (=>) From c_(t+1) = x_(-1)^t XOR (c_t OR x_1^t) and c_t = c_(t+1) = 1,
x_(-1)^t = 0 on [T, T+L-2]. Inductively, the inverse gate
x_(j-1)^t = x_j^(t+1) XOR (x_j^t OR x_(j+1)^t) gives column -j equal to
[j even] on [T, T+L-1-j]. (<=) The alternating word is fixed by Rule 30 in
its interior; the centre cell sees (x_(-1), x_0) = (0, 1), so its update is
0 XOR (1 OR x_1) = 1 whatever the right half holds. The alternating block
loses one cell per step on the left only, so c stays one for L steps.
This is the finite-time form of the all-one fiber theorem
(`19766d9ca09f1f2d`, `fd1afc7c97082d28`; Theorem "All-one fiber" and the
one-horizon theorem of `docs/papers/Finite Configurations Cannot Generate a
Constant Trace in Rule 30/zero-tail-note.tex`), not a new statement; the
right-side independence is the OR absorbing x_1.

**Lemma R0 (zero runs are a zero block followed by a checkerboard).** If
c_T = ... = c_(T+L-1) = 0, then x_1 is nondecreasing on [T, T+L-1],
x_(-1)^t = x_1^t on [T, T+L-2], and with a the first offset in [0, L-2] at
which x_1 equals one (a = L-1 if there is none),

    x_(-j)^T = 0                         for 1 <= j <= a,
    x_(-j)^T = 1 iff (j odd or j = a+1)   for a < j <= L-1.

So the left segment of length L-1 takes at most L values.

Proof. With c = 0, x_1^(t+1) = 0 XOR (x_1^t OR x_2^t) is nondecreasing
(the eventual form is `r30-cgr-eventual-zero-centre-prune`), and the
centre update gives x_(-1)^t = x_1^t. Write u = t - T - a. Induction on the
inverse gate gives, inside the backward triangle, column -(2i+1) = [u >= -2i]
and column -2i = [u = -(2i-1)]: the step from j = 2i+1 to 2i+2 is
[u >= -2i-1] XOR ([u >= -2i] OR [u = -2i+1]) = [u = -2i-1], and from 2i+2 to
2i+3 is [u = -2i-2] XOR ([u = -2i-1] OR [u >= -2i]) = [u >= -2i-2]. At
row T, u = -a, which is the displayed form.

Prior art. R0 is the finite-time form of the zero-trace fiber theorem
(`6ef82ebba0c7ca06`, `324c07337ff5b95d`; same note): for a zero trace the left
half is L_j = 0 (j < m), L_m = 1, L_j = j mod 2 (j > m), with m the first
one of the right half. R0 states the same zero-block, single one,
checkerboard shape over a finite run, with the cut point given by the time a
at which column 1 turns on (m = a + 1) instead of the spatial first one. Both
lemmas are restatements with an independent derivation and check, not new
results.

Exhaustive check (`run_lemmas.py`, `run-lemmas.json`): every row on the
determining window [-(L+1), L+1], L = 1..10 (up to 8,388,608 rows), zero
violations of R1, of the monotonicity, of x_(-1) = x_1 and of the explicit
form of R0; exactly L distinct left segments occur for each L.

Controls. Rules 90 and 150 have the same x_(-1) = x_1 under a zero centre,
but column 1 is free: at L = 10 they show 512 = 2^(L-1) distinct left
segments, 8,032 decreasing column-1 windows and 16,352 R1 violations each.
On the Rule 150 singleton, c_3..c_6 = 1 while x_(-3)^3 = 1, so R1 fails on
an actual control orbit. The lemmas depend on the OR.

Consequence (a translation already implicit in the fiber theorems). The longest
temporal run of either symbol starting at time T is controlled by a spatial
object in row T: the 1-run from T is exactly the length of the alternating
block x_(-j)^T = [j even] starting at j = 0, and a 0-run from T of length L
forces the left segment of length L-1 into the L words above, a zero block
next to the centre followed by a checkerboard. Temporal runs of the centre
are traces of the two Rule 30 fixed points (0^Z and (01)^Z) sitting just
left of the centre. Since x_(-T)^T = x_(-T+1)^T = 1, R1 gives the 1-run
bound L <= T for T >= 1 in two lines. Theorem A
(`r30-pss-theorem-a-counting-rate`) is the sharp-horizon theorem of the same
note applied to the singleton row of width T; nothing here improves its order.

## 3. Reductions locating each candidate (proved implications)

Each implication below is elementary; its value is in placing the
candidate relative to open statements.

1. P2 => S1, S2, S3. For S2: P2 and 3C <= T + 5A + 3
   (`r30-quiet-source-sharp-count-bound`) give source lower density >= 1/10.
   For S3: a run of length eps T starting at T moves A(T)/T by order eps.
2. liminf (source density) >= eps => liminf A(T)/T >= eps, since
   a_t <= c_t. This gives only the lower half of S1; the lower half alone
   holds on Rule 150.
3. |sum_(t<T)(K_t-1/2)| <= (1/4-eps)T + o(T) => S1. By the identity
   (`0e974aca4fb8f4f5`) and |P_T| <= floor((T+3)/4),
   |A(T)-T/2| <= (1/2-eps)T + o(T). Controls: the family identity of
   `r30-filter-p2-spatial-current-only` has K_t = (0,2,2,0)[t mod 4] on
   Rule 150, so the current sum is T/2 + O(1), and K_t = 0 on Rules 90 and
   210, so it is -T/2; the hypothesis fails on all three.
4. S2 is at least as hard as an open P1 subcase. The quiet invariant branch
   of the driven 0001 certificate has identically zero centre source
   (RESULTS-QUIET-SOURCE.md section 6), and its finite-left exclusion is
   recorded open (RESULTS-QUIET-0001-LEFT.md; period-four tails are
   excluded only through onset 64, `r30-period4-actual-origin-onsets64`). A
   proof of S2 for the singleton excludes that branch for the singleton.
   Conversely, a failure of S2 forces, eventually, upper centre density at
   most 1/3, no word 11 and infinitely many 000 (quiet-source report), none
   of which contradicts anything proved.
5. S3 is equivalent, by section 2, for ones runs to "the alternating block
   at the left of the centre in row T has length o(T)", and is implied, for
   zero runs, by "the zero-block-then-checkerboard prefix at the left of the
   centre in row T has length o(T)". Both are statements about the interior
   of the singleton row, and neither is proved. Per the preregistered stop
   rule, the attempt to push S3 below Theorem A ends here: the left-edge
   diagonals (`r30-ldf-left-diagonal-reset-law`) control only a bounded
   number of cells at the cone edge, giving additive-constant improvements,
   and nothing is proved about the frequency or complexity of the singleton
   row segments next to the centre. Each run length L admits only L of the
   2^(L-1) possible left segments, so a long run needs a rare spatial
   word; turning that into a bound needs exactly such a row statement.
6. S1 implies no P1 statement (any periodic word of density in (0,1)
   satisfies it), so it is purely a P2-side statement; no finite-window
   certificate can prove it (obstruction 1 of
   `docs/rule30/early-reports/RESULTS-p2-single-seed.md`, `ba5bc613b4cf103e`).

## 4. Measurements (computed, Rule 30 singleton, t < 2^22 = 4,194,304)

Gates (`gates.json`, `shells.json`): the independent big-integer simulation
matches columns -1..2, P_t and K_t for t < 600 on all four rules; at
T = 131,072, 2A(T)-T = -138, 2 sum K - T = -382, P_T = 122, as in
RESULTS-quarter-wave-current-target.md; the identity
A(T)-T/2 = P_T + sum(K_t-1/2) holds at every T < 2^22; the centre equals
`rule30_center_8388608.bin` (little-endian bits) on all 4,194,304 times;
D_12 = 1068, S_12 = 980 as in the OR-pairing report.

Shell statistics, start times in [2^(k-1), 2^k) (D, S on [2^k, 2^(k+1))):

| k | c density | source density | min A(T)/T | max A(T)/T | longest 0-run | longest 1-run | longest source gap | min(D,S)/2^(k-1) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 0.4492 | 0.1934 | 0.4759 | 0.5078 | 9 | 6 | 25 | 0.4727 |
| 12 | 0.5010 | 0.2456 | 0.4854 | 0.4975 | 9 | 7 | 16 | 0.4785 |
| 14 | 0.5094 | 0.2551 | 0.4990 | 0.5065 | 14 | 12 | 22 | 0.4968 |
| 16 | 0.4990 | 0.2481 | 0.5010 | 0.5046 | 12 | 21 | 32 | 0.4968 |
| 18 | 0.5029 | 0.2519 | 0.4993 | 0.5015 | 15 | 17 | 28 | 0.4999 |
| 20 | 0.5006 | 0.2503 | 0.5004 | 0.5009 | 18 | 22 | 40 | 0.4997 |
| 21 | 0.4999 | 0.2500 | 0.5003 | 0.5009 | 19 | 23 | 39 | 0.4997 |
| 22 | 0.5000 | 0.2500 | 0.5001 | 0.5004 | 20 | 22 | 41 | (needs 2^23) |

All shells k = 8..22 are in `shells.json`. Sliding-window density over
[0, 2^22): length 2^10 in [0.4326, 0.5723], 2^12 in [0.4690, 0.5337],
2^14 in [0.4854, 0.5139], 2^16 in [0.4936, 0.5055], 2^18 in [0.4979, 0.5022].
Largest source gap anywhere: 52 (shell 19). Current: for 1024 <= t < 2^22,
|sum_(s<t)(K_s-1/2)|/t <= 0.0468 and |P_t|/t <= 0.0397; max |P_t| = 3612.
At T = 2^22 - 1: 2A-T = 1417, P = 1133, 2 sum(K-1/2) = -849.

Against the preregistered predictions: S1 (A(T)/T in [0.49, 0.51] for
T >= 2^14; windows of 2^14 in [0.45, 0.55]) held; S3 (no run longer than 3k
in shell k) held, with runs growing roughly like k; S4 (min(D,S)/2^(k-1)
>= 0.4 for k = 10..21) held; the S2 band [0.2, 0.3] for source density was
missed at k = 8 (0.3047) and k = 10 (0.1934), shells of 128 and 512 times,
and held for k = 11..22; the source-gap prediction (< 64) held. No kill
condition fired. These are finite statements on the stated range only.

Controls (same simulator, t < 2^20): Rules 90 and 210 have c = 1,0,0,...,
so A(T) = 1, a single 0-run of length 2^20 - 1 from t = 1, and S1, S3 fail;
Rule 150 has c identically one (one 1-run of length 2^20), so S1, S3 fail.
The literal c(1-x_1) on Rule 150 has density 0.6667 in every shell from
k = 14, so the literal-source form of S2 holds on Rule 150; S2 is
OR-dependent only through the definition of the source as Rule 30's
defect against Rule 90.

Independent agreement: through 2^20 the longest runs here are 19 (zeros)
and 22 (ones), the extremes reported in
`docs/rule30/early-reports/RESULTS-p2-single-seed.md` from separate code.

## 5. Status

| Statement | Label | Evidence |
|---|---|---|
| Lemma R1 (1-run iff left checkerboard) | proved (finite form of the all-one fiber theorem, prior art); exhaustive L <= 10; fails on Rules 90, 150 | section 2, `run-lemmas.json` |
| Lemma R0 (0-run forces monotone x_1 and an L-word left segment) | proved (finite form of the zero-trace fiber theorem, prior art); exhaustive L <= 10; fails on Rules 90, 150 (2^(L-1) segments) | section 2 |
| Reductions 1-6 | proved (elementary) | section 3 |
| S1 two-sided density | conjectured; computed: A(T)/T in [0.4726, 0.5451] for 2^8 <= T <= 2^22, in [0.4990, 0.5084] for T >= 2^13 | `shells.json` |
| S2 centre source not eventually zero | conjectured; at least as hard as the open quiet-0001 branch; source density 0.2500 in shell 22 | sections 3, 4 |
| S3 runs o(T) | conjectured; equivalent to a spatial row-interior statement; longest runs 20 (zeros), 23 (ones) through 2^22 | sections 2-4 |
| One-sided density bounds | refuted as OR-dependent candidates (hold on a linear control) | section 1 |
| Thue-Morse residual cancellation | identical to P2, not an intermediate | section 1 |

No statement strictly weaker than P2 and failing on the controls was
proved. The run-to-fixed-point translation of section 2 (prior art in the
fiber theorems) locates the obstruction: any proof of S3, and hence of the run part of
S1, must show that the singleton row does not carry a checkerboard or a
zero-block-then-checkerboard of linear length immediately left of the
centre. That is a statement about the row interior, not the cone edge,
and is where the attempt stops.

Ladder nodes. The preregistration omitted the required mapping to ladder
statements; it is given here. No node's closing condition changes.
`spatial_current`: reduction 3 is a note that a current bound below
(1/4 - eps)T already yields the two-sided density bound S1, though not P2.
`p2`: S1, S3 and the run lemmas are notes on intermediate statements whose
proofs reduce to the row-interior statement above; the measured shell table
is finite data only.

Reproduction (from `13-rule30`):

    cc -O2 -o SCRATCH/orbit_cols experiments/rule30/p2-or-current/orbit_cols.c
    SCRATCH/orbit_cols 30 4194304 4194304 SCRATCH/r30_22      # 11 min wall, one core (2026-10-12)
    for r in 90 150 210; do SCRATCH/orbit_cols $r 1048576 0 SCRATCH/r${r}_20; done
    SCRATCH/orbit_cols 30 131072 131072 SCRATCH/r30_17
    for r in 30 90 150 210; do SCRATCH/orbit_cols $r 4096 4096 SCRATCH/small$r; done
    uv run python experiments/rule30/p2-or-current/check_gates.py SCRATCH
    uv run python experiments/rule30/p2-or-current/analyze.py SCRATCH
    uv run python experiments/rule30/p2-or-current/run_lemmas.py

The binary outputs (36 MB) are not kept in this directory.
