# The period-two left obligation: per-width cost through width 70, a junction-periodicity lemma, and every finite checkerboard row losing the pin at most sixteen steps after half its width

Dated 2026-10-07. Setting: the left half of a period-two counterexample, as reduced in
`r30-fbc-left-obligation-reduction` (`p1-period2-invariant/RESULTS-FORWARD-BOUNDARY-CENSUS.md`) and
`p1-period2-invariant/RESULTS-RIGHT-SEED-MARGIN.md` section 1. Nothing here changes the status of P1
or of the period-two rung (PT2). The left-only statement S3 is not proved; it is verified for every
seed of width at most 70 and proved for explicit infinite families of seeds of unbounded width.

## 0. Pre-registration

Fixed from the research question and coded into the scripts before any number was read:

* Q1. State the cleanest left-side statement, its exact relation to PT2 with the catalog record for
  each implication, and its event.
* Q2. Per-width cost `B_L(r)` = maximum number of (L1) steps survived over seeds of width at most
  `r`, exhaustively; reproduce the archive's census through width 62 field by field and extend it
  only if the cost is minutes per width. Criterion: a seed alive at the 126-step cap of
  `bl_census.c` is a counterexample candidate and is re-run; none is reported unless re-run.
* Q3. Producer: classify each step of the free phase of the extremal seeds and of uniform
  controllable-phase survivors by whether a checkerboard block (shield) sits at the wall, and compare
  the shares with the fair-coin values (`rho = 0` share 1/2, two-period shield share written as
  about 1/4; that null was miscomputed, the value for independent fair cells given a live wall pair
  is 1/8, and section 6 uses 1/8).
* Q4. Ranks: a candidate `Phi` is killed by one descent violation (`Phi(F^2 x) > Phi(x) - 1` on a
  surviving step) or one domination violation (`Phi(x) < K(x)`) on the stated domain; an additive
  class is killed by LP infeasibility with a Farkas certificate.
* Q5. An exact string rewriting encoding with an event rule, checked to reproduce `K` on test seeds;
  a prover run only if a relative-termination prover is installed.
* Q6. An infinite-family claim is made only with a complete argument and an independent check.

Not pre-registered: the checkerboard-tail and ether-tail families of sections 4 and 5 came from
inspecting `K(v (01)^j)` after the census. Their claims are computer-assisted proofs, so the post hoc
origin affects which families were examined, not the validity of what is stated about them.

## 1. Prior art

Catalogue search (`data/research-metadata/rule30_research_db.jsonl`, all problems) for S3, zero
wall, pin, left half, mortality, capacity, SEP, separator, budget, rank, termination, well-founded,
cost, free phase, controllable phase, xhat, demand, producer, BWH, RW/DLP, checkerboard, shield,
junction, 2-adic. The records this work builds on:

* `r30-fbc-left-obligation-reduction`: under the pin the left half is autonomous; the left obligation
  is (L1), `s(2k+1,-1) = 1` for every `k`, equivalently `s(2k,-2) != s(2k,-1)`; S3 implies PT2.
* `r30-rsm-prefix-lemma`: PT2 is exactly "`xhat(y)` has infinite support for every finite right
  seed `y`" (the pin holds through `T` iff the left row agrees with the reconstruction through `T`).
* `r30-fhl-halving-theorem`, `r30-fhl-survivor-rho-prefix-bijection`: the controllable phase spends
  one free seed bit per step; level survivors are in bijection with free `rho` prefixes. This is
  what makes the exhaustive census cost `2^(w/2)` per width.
* `r30-s3-wall-trace-full-shift-conjugacy`: the wall trace conjugates the zero-wall step to the full
  one-sided 2-shift, so the rows keeping (L1) forever form a Cantor set in bijection with all demand
  sequences; S3 says no finite row is in it.
* `r30-fsw-free-phase-unbounded-kill` and the S3 hunt (`r-structure/theory-s3/attempt-counterexample-hunt.md`):
  the census through width 62, free phase growing about `0.38 w`, effective trials `2^(0.42 w)`,
  `K - w <= +2`, `free_hc5 <= 12`, coin-like cluster collapse.
* `42631811e7474f41` (five consecutive zero-phase zeros of `rho` impossible) and
  `r30-hcad-left-half-plane-determined-by-rho` (hard-core): the two right-side constraints of S3-hc5.
* `r30-rsm-eventually-periodic-traces-safe`, `r30-lean-driven-lhp-theorem`, `r30-lean-driven-lhp-rate`:
  an eventually periodic demand has no finite left row; a drive-periodic stretch of column -1 is
  shorter than its start time plus the width (kernel-checked).
* Refuted rank classes in neighbouring settings: `r30-bw-ranks-refuted` (fifteen ranks on the 0111
  first-return relation), `6955b6a12d24974b`, `a617753e8f1db024`, `e586f73aa86e8990`,
  `51f05c0b0346405e`, `r30-rw-lex-obstruction`, `r30-paired-trace-translation-invariant-rank-no-go`.
  None is on the zero-wall (L1) relation itself; the ranks of section 7 are new tests, not retries.

No record mentions checkerboard tails at the wall, a junction profile, or 2-adic periodicity of `K`
in the tail length (searches: checkerboard, alternating block, shield, junction, 2-adic, ether).

## 2. The statement and its event (Q1)

Zero-wall half-line: cells `-1, -2, ...`, row `x` with `x_m = s(0,-m)`, finite support, width `w`
(leftmost one at `-w`). Rule 30 with the wall cell `s(t,0) = 0`:

    s(t+1,-m) = s(t,-m-1) XOR (s(t,-m) OR s(t,-m+1)),     m >= 1.

Read the other way (left permutivity), the left neighbour is determined by the centre pair and the
output: `s(t,-m-1) = s(t+1,-m) XOR (s(t,-m) OR s(t,-m+1))`. Under the pin `s(t,0) = t mod 2` the
left half evolves exactly as this zero-wall half-line while the pin holds (zero-wall lemma,
`RESULTS-RIGHT-SEED-MARGIN.md` section 1): at even `t` the boundary is 0, at odd `t` the pin forces
`s(t,-1) = 1`, which saturates the OR.

**(L1) at step `k`:** `s(2k+1,-1) = 1`, equivalently `s(2k,-1) != s(2k,-2)`.
`K(x) = min{k : (L1) fails at step k}`.

**S3.** `K(x) < infinity` for every finite row `x`.

Relations, each with the record that proves it:

1. PT2 is equivalent to: no finite left row `x` keeps (L1) forever with demand
   `s(2k,-1) = 1 - rho_k(y)` for some finite right seed `y` (`r30-rsm-prefix-lemma` with the
   zero-wall lemma). This is the exact left-side equivalent; it is not a left-only statement.
2. S3 implies PT2 (`r30-fbc-left-obligation-reduction`): S3 drops the demand constraint.
3. S3-hc5 (also kill at `s(2k,-4) = 1` or at five consecutive `s(2j,-1) = 1`) sits between: S3
   implies S3-hc5 implies PT2, since a counterexample's demand obeys hard-core
   (`r30-hcad-left-half-plane-determined-by-rho`) and the five-zero law (`42631811e7474f41`).
4. No converse of 2 or 3 is known. S3 is a strengthening of PT2 and is used here because it is the
   only one of the three that is a statement about a finite left row alone.

**Event.** The analogue of an H-visit is a passed (L1) test. Each double step tests (L1) once, so a
surviving orbit is an unbroken sequence of events and failure is the first missed one. The first
`ceil(w/2)` events of a width-`w` seed are paid by free seed bits (halving theorem; the archive's
convention also counts the step `k = ceil(w/2) - 1`, decided by the fixed leftmost one or the zero
beyond it, in this phase); the events after it, `free(x) = K(x) - ceil(w/2)` of them, are supplied by the row without a
free bit: these are the forced events a finite left row must supply. Unlike the 0111 setting there
are no background steps between events: in relative-termination terms the background relation is
empty after one sweep, and S3 is plain termination of the surviving double step on finite rows
(section 8).

## 3. Per-width cost `B_L(r)` (Q2)

`bl_census.c` enumerates the `rho`-prefix tree of the halving theorem depth first: anti-diagonal `d`
(cells with `m + t = d`) is computed from diagonals `d-1`, `d-2` and the seed bit `x_d` by one
prefix-XOR (`a[t+1] = a[t] XOR (D1[t] OR D2[t])`), `C_k` is the last bit of diagonal `2k+2`, and
flipping `x_d` complements diagonal `d`, so each level costs a constant number of word operations.
Every width-`w` seed passing the controllable phase is a tree node of level `floor((w-1)/2)` completed
by its leftmost one. `N_w`, `max K`, free, `free_hc5` agree with the archive's exhaustive census at
every width 2 to 62 (61 widths, field by field, against `hunt_s3.log`,
`counterexample-hunt_exh53-58.log` and the `exh59-62` records); the argmax seed of every width 2 to
70 was re-simulated by a separate Python big-integer simulator. Widths 63 to 70 are new. No seed reached the cap.

`B_L(w)` is the maximum of `K` over all seeds of width at most `w` (width 1: the seed `1` has
`K = 3`, so `B_L(1) = 3`).

| w | N_w | max K | free | K - w | free_hc5 | B_L(w) |
|---|---|---|---|---|---|---|
| 12 | 25 | 14 | 8 | +2 | 0 | 14 |
| 20 | 455 | 18 | 8 | -2 | 8 | 18 |
| 30 | 16,485 | 26 | 11 | -4 | 4 | 26 |
| 32 | 32,647 | 32 | 16 | 0 | 4 | 32 |
| 40 | 524,159 | 36 | 16 | -4 | 5 | 38 |
| 44 | 2,096,689 | 43 | 21 | -1 | 8 | 43 |
| 50 | 16,757,427 | 48 | 23 | -2 | 6 | 48 |
| 58 | 268,367,811 | 54 | 25 | -4 | 9 | 54 |
| 60 | 536,981,831 | 54 | 24 | -6 | 10 | 54 |
| 62 | 1,073,532,381 | 54 | 23 | -8 | 12 | 56 |
| 63 | 1,073,800,025 | 55 | 23 | -8 | 8 | 56 |
| 64 | 2,147,378,375 | 60 | 28 | -4 | 10 | 60 |
| 65 | 2,147,417,315 | 57 | 24 | -8 | 9 | 60 |
| 66 | 4,295,278,591 | 60 | 27 | -6 | 12 | 60 |
| 67 | 4,295,198,898 | 57 | 23 | -10 | 11 | 60 |
| 68 | 8,590,948,427 | 61 | 27 | -7 | 12 | 61 |
| 69 | 8,588,454,746 | 62 | 27 | -7 | 11 | 62 |
| 70 | 17,181,160,137 | 64 | 29 | -6 | 12 | 64 |

Every width is in `bl_census.json` (with the survivor profile and one argmax seed per width).
Through width 70: `max K <= w + 2`, with equality only at `w = 1` and `w = 12`; `K - w <= -1` for
every `w >= 33`; the free phase reaches 29 at `w = 70` (28 at 64), about `0.4 w`, in line with the
archive's fits; under the two right-side kills the free phase stays at most 12 through width 70.
These are finite computations. They say S3 and S3-hc5 hold for every seed of width at most 70 and
nothing about wider seeds.

## 4. Checkerboard tails: a junction-periodicity lemma and two family theorems (Q6)

The checkerboard `b`, `b_m = m mod 2` (cell `-1` is 1), is a fixed point of the zero-wall step
that keeps (L1) forever: for `m >= 1`, `b_(m+1) XOR (b_m OR b_(m-1)) = b_(m+1) XOR 1 = b_m`, and the
wall value `0 = b_0`. Write seeds in spatial order, leftmost cell first, so `v (01)^j` is a word `v`
(leading 1) followed by `2j` checkerboard cells ending at the wall. The demand of such a seed starts
with `rho = 0^j`.

### 4.1 Lemma J (junction periodicity)

Let `v` be a word, `j >= 0`, `x = v (01)^j`, `s` its zero-wall evolution, `m_F(t) = 2j + 1 - t`.

(a) `s(t, m) = b_m` for `0 <= m <= 2j - t`. Induction on `t`: the three cells read by cell `m` at
time `t+1` are `m+1 <= 2j - t`, `m`, `m-1 >= 0`, all checkerboard (or the wall) at time `t`.

(b) Define the junction profile `P_t(delta) = s(t, m_F(t) + delta)` for `delta >= 0`. For
`t <= 2j - 1`, cell `m_F(t) - 1 + delta` at time `t+1` reads cells `m_F(t) + delta`,
`m_F(t) - 1 + delta`, `m_F(t) - 2 + delta` at time `t`, so

    P_(t+1)(delta) = P_t(delta) XOR (P_t(delta-1) OR P_t(delta-2)),

with `P_t(-1) = b(m_F(t) - 1)`, `P_t(-2) = b(m_F(t) - 2)` by (a); these are `t mod 2` and
`(t+1) mod 2`, independent of `j`. `P_0` is `v` read from its right end. Hence `P_t = Q_t` for
`t <= 2j`, where `(Q_t)` is one orbit that does not depend on `j`. Depth `delta` is updated from
depths `<= delta` only, so every truncation `Q_t|[0, D]` is itself an orbit of a map on
`{0,1}^(D+1)` (with the parity of `t`). That map is a bijection (depth `delta` of the preimage is
recovered from depth `delta` of the image and depths `< delta` of the preimage), so
`t -> (Q_t|[0,D], t mod 2)` is purely periodic; call its period `Per_v(D)`.

(c) At time `2j`, `m_F = 1`, so the row is `s(2j, m) = Q_(2j)(m - 1)`. The tests at steps `k < j`
read cells 1 and 2 at time `2k <= 2j - 2`, checkerboard by (a), and pass. The test at step `j + i`
reads cells 1, 2 at time `2j + 2i`, which depend only on cells `1 .. 2i + 2` at time `2j`, that is on
`Q_(2j)|[0, 2i+1]`.

Therefore, with `D = 2 tau + 1`: **`min(K(v (01)^j) - j, tau + 1)` is a fixed function of
`Q_(2j)|[0, D]`, hence periodic in `j >= 0` with period `Per_v(D)/2`, and a table of
`Per_v(D)/2` values, computed from one orbit, gives it for every `j >= 0`.** If no table entry is
`tau + 1`, then `K(v (01)^j) <= j + max(table)` for every `j`. QED.

The same argument with a periodic background replaces the checkerboard by any wall-compatible
periodic row (section 5).

### 4.2 Theorem C1 (finite checkerboards)

For every `j >= 0`: `K(1 (01)^j) = j + d(j mod 2048)`, where `d` takes the values
1, 2, 3, 4, 7, 8, 10, 12, 13, 14, 15, 16 on 1024, 512, 256, 128, 64, 32, 16, 8, 4, 2, 1, 1 residues.
In particular every finite checkerboard row of odd width `2j + 1` loses (L1) by step `j + 16`, and its
free phase `K - ceil(w/2) = d - 1` is at most 15. The maximum is attained exactly at
`j = 2028 mod 2048`.

Proof: Lemma J with `v = 1`, `tau = 16`, `D = 33`; the truncated orbit returns to its start at
`t = 4096` (so the table has 2048 entries), and no entry is 17 (`junction_profile 16 1 -l 1`; the
Python implementation `checkerboard_tail.py` gives the same table). QED.

Independent check (`verify_junction.py`, cell lists, no code shared with the two table programs;
`verify_junction.json`, VERDICT PASS): (V1) the profile cells of `1 (01)^j` computed by direct
simulation are the same for `j = 40, 77, 130` through `t = 80`; (V2) the cell-list recurrence has
return time 4096 and reproduces the directly simulated profile through `t = 260`; (V3) the table
rebuilt by plain zero-wall simulation of the truncated row at time `2j` equals the direct `K - j` of
the full seed for all 8,192 values `j < 8192` (four periods; direct values from `cb_direct.c`, an
independent multiword simulator); direct simulation at `j = 2^n - 20`, `n = 14 .. 17` (seeds of width
up to 262,105) gives excess 16 each time.

The 2-adic structure seen in the data before the lemma (excess growing along `j -> -20` in the
2-adic integers through `j < 2048`) stops at 16: the branch `j = 2^n - 20` has excess 16 for every
`n >= 11`, which the lemma turns from an observation into a theorem.

### 4.3 Theorem C2 (cores of length at most 12)

For every word `v` with leading 1 and `|v| <= 12` (4,095 words), Lemma J was evaluated at
`tau = 16`, then at 20, 26, 31 for the words with an entry `tau + 1` (`junction_profile.c`, escalation
in `checkerboard_tails.json`; periods `Per_v(D)` are powers of two up to `2^33`).

* For 4,034 words: **`K(v (01)^j) <= j + B_v` for every `j >= 0`**, with `B_v <= 31` given per word
  (`decided_words`, with the full excess histogram and a `j*` attaining `B_v`). Mean `B_v` 5.7 to
  6.2 at each length 4 to 12; maximum 16, 13, 17, 14, 18, 25, 25, 29, 27, 30, 31, 31 at lengths 1 to 12.
* For 61 words (`open_words`: lengths 6, 8, 9, 10, 11, 12 occur 1, 3, 1, 11, 10, 35 times):
  `K(v (01)^j) <= j + 31` for every `j` outside at most 9 residue classes modulo
  `Per_v(63)/2`, which is between `2^25` and `2^32`; on those classes the excess exceeds 31 and is
  undecided here.

Every row is `v (01)^s` with `s` the number of checkerboard periods at the wall (its shield), so
C2 proves S3 for every row whose core `v` has at most 12 cells, apart from the listed classes of 61
cores, whatever the width.

Checks (`verify_junction.py`, `verify_junction.json`, VERDICT PASS). (V4) For 60 random words decided
at `tau = 16`, `B_v` is never exceeded at 20 random `j < 100` each, and it is attained at `j*` in the
54 cases with `j* <= 1200` that were simulated. (V5) The deeper code path (`tau = 20, 26, 31`,
`D` up to 63, a full 64-bit profile) reproduces, for `v = 1`, `v = 10` and 50 random words decided at
`tau = 16`, the same maximum and every histogram count multiplied by the period ratio. (V6) For 122
of the 313 words decided at `tau >= 20`, direct simulation (`cb_direct.c`) at `j*` gives exactly
`B_v`; the other 191 have `j* > 60000` and were not simulated. For the open words the smallest
exceptional representative is `v = 110011100000`, `j = 578401` (width 1,156,814): direct simulation
gives excess 32, above 31 as the table says, and the seed does lose (L1); the other 60 open words
have their first exceptional `j` above `10^6` and were not simulated.

### 4.4 What the checkerboard theorems do and do not give

* For S3: an infinite family of finite left rows of unbounded width is proved to lose (L1), with an
  explicit bound `j + B_v`. The census bound (width 70) and C2 (core 12) are complementary: open S3
  cases now have width at least 71 and core at least 13 (or lie in the listed classes).
* For PT2: nothing beyond S3-hc5. A shield of `s` periods at an even time forces `rho = 0^s` from then
  on, which the five-zero law forbids for `s >= 5`; so every row `v (01)^j` with `j >= 5` is already
  excluded from being a PT2 counterexample by `42631811e7474f41`, and the families matter only for the
  left-only strengthening.
* The exchange rate is exact: a shield of `j` periods buys exactly `j` events (one per two cells, the
  controllable-phase rate), and what the junction adds is a bounded, `j`-periodic remainder.

## 5. Ether tails (Q6, partial)

A wall-compatible periodic row ("ether") is `E = xhat(rho^omega)` for a periodic demand: it keeps
(L1) forever, `F^(2p) E = E`, and for the four demands examined every time slice is spatially
periodic with one period `q` from one cell `m0` on (`ether_table.py`): `rho = 0`, the checkerboard
(`2p = 2`, `q = 2`, `m0 = 1`); `rho = 1`, the other checkerboard phase (`2p = 2`, `q = 2`,
`m0 = 2`); `rho = 01`, the left partner of the right response `(01)` (`2p = 4`, `q = 7`, `m0 = 1`,
the row `1000000` repeated); `rho = 00001`, the left partner of the right side's dominant period-5
regime (`2p = 10`, `q = 155`, `m0 = 1`).

Why the finite check in `ether_table.py` covers every cell and every time. Write `col_m[t] =
s_E(t, m)`. The wall column is `col_0 = 0` and `col_1` is the demand column (`1` at odd `t`,
`1 - rho_(k mod p)` at `t = 2k`), both `2p`-periodic in `t`; the reconstruction relation
`col_(m+1)[t] = col_m[t+1] XOR (col_m[t] OR col_(m-1)[t])` (Rule 30 solved for the left neighbour)
commutes with the time shift, so by induction every column is `2p`-periodic: `F^(2p) E = E` cell by
cell. The pair `(col_m, col_(m+1))` of `2p`-periodic columns determines `col_(m+2)`, so the column
pairs form a deterministic orbit, and one repeat `(col_(m0), col_(m0+1)) = (col_(m0+q),
col_(m0+q+1))` forces `col_(m+q) = col_m` for every `m >= m0`. The script compares all time slices
`t < 2p` at every cell from `m0` to beyond 1,300, which includes that repeat (with time periodicity, the
`2p` slices are the whole columns), and the slices are exact there because the truncated row is
simulated for fewer than `2p` steps beyond a depth margin of `2p + 2`. For `rho = 1` the same
conclusion is visible by hand: cells `m >= 2` keep the alternating interior, a Rule 30 fixed point in
either phase, and cell 1 flips at every step. Lemma J carries over with the inputs `Q_t(-1) = s_E(t, L - t)`,
`Q_t(-2) = s_E(t, L - 1 - t)`, which depend on `t mod lcm(2p, q)` and `L mod q`: for each phase
`phi = L mod q` the truncated profile orbit is purely periodic, and `min(K(v E[1..L]) - floor(L/2),
tau + 1)` is periodic in `L` within each phase (`ether_profile.c`; cells below `m0` are taken from
the table explicitly and the orbit only reads cells at or beyond `m0`; gated against direct
simulation for the four ethers, five words each and every `L < 400`: no mismatch). Unlike the two
checkerboards, the ethers of `rho = 01` and `rho = 00001` are compatible with both right-side
constraints, so their long tails are PT2-relevant long-lived left rows.

Results (partial; `ether_profile.c`, escalation as in section 4.3; raw tables in
`ether_tails.json`):

* **Phase-0 checkerboard, `rho = 1`** (`2p = 2`, `q = 2`, spatially periodic from cell 2: the
  walled checkerboard with cell -1 = 0 flips cell -1 at odd times and keeps (L1)). The seed
  `(10)^j` is `v E[1..L]` with `v = 1`, `L = 2j - 1`. In the table for `v = 1` the phase `phi = 1`
  (odd `L`) has period `2^12` at `tau = 16` and every entry equal to 1, and `L = 1` gives 1 directly
  (the same at `tau = 31`, period `2^26`), so **`K((10)^j) = j` for every `j >= 1`**. Together
  with C1 this covers both phases: every finite row whose support is one alternating block, `1(01)^j` or `(10)^j`, loses (L1), at step
  `j + d(j mod 2048) <= j + 16` or exactly at step `j`. The `rho = 1^omega` demand violates hard-core,
  so this family too is PT2-irrelevant.
* **Period-7 ether, `rho = 01`**, the left partner of the right response `(01)`; its demand is
  hard-core and has no five zeros, so `v E[1..L]` is compatible with both right-side constraints for
  as long as the ether lasts. Over the 255 words `|v| <= 8`: 179 are decided, `K(v E[1..L]) <=
  floor(L/2) + B_v` for every `L >= 0` with `B_v <= 26` (75 at `tau = 16`, 47 at 20, 57 at 26; per
  length 1/1, 1/2, 1/4, 4/8, 10/16, 21/32, 47/64, 94/128 decided); 76 keep classes with excess above
  26 (periods up to `3.8 * 10^9`). `v = 1` has `B_v = 16`, `v = 1101` has 12.
* **Period-5 ether, `rho = 00001`** (`q = 155`), the left partner of the right side's dominant
  regime: all 15 words `|v| <= 4` keep exceptional classes at `tau = 16` (44 to 103 classes among
  about `10^7` per word) and all 15 still do at `tau = 20` (26 to 89 classes each).

So the junction method proves boundedness of the excess for most short cores in front of the
checkerboard and the period-7 ether, and for none yet in front of the period-5 ether. Whether the
open classes have bounded excess at larger `tau` (as the 2-adic branch of the pure checkerboard did,
saturating at 16) is not known.

## 6. Producer (Q3)

Two mechanisms supply events past the controllable phase.

* **Shields.** A checkerboard block at the wall supplies one event per two cells, deterministically
  (section 4.1(a)), and the junction behind it adds a bounded remainder (C1, C2). Inside the free
  phase a step with a shield of at least one period is exactly a step with `rho_k = 0`.
* **Coin-like supply.** For the census argmax seeds of widths 40 to 70 (31 seeds), the share of free
  steps with `rho_k = 0` is 0.515 (range 0.35 to 0.65), the share carried by a shield of at least two
  periods is 0.26, and the shield present at the first free step is 0 periods for 19 of them and at
  most 4 for all; the longest `rho = 0` run inside the free phase is 2 to 8. For 20,000 uniform
  controllable-phase survivors at each of widths 30 and 40, split by free-phase length, every group of
  at least 100 seeds (free 1 to 5) has `rho = 0` share 0.47 to 0.54 and two-period shield share 0.11
  to 0.19 (0 at free 1 by construction: a two-period shield at the last surviving step would force
  one more); the smaller groups scatter between 0.27 and 0.64 (`producer.json`, `producer.log`).
  The `rho = 0` share is the fair-coin 1/2 throughout. The shield share is near the 1/8 of
  independent fair cells in the samples and about twice it in the argmax seeds (0.26): conditioning
  on a long survival enriches shields, but they carry about a quarter of the extremal free events.

So the long free phases of the census are not produced by a structure that the instruments here can
see: extremal free phases are coin runs, consistent with the archive's effective-trials reading
(`log2 N_eff ~ 0.42 w`, maximum of that many geometric runs). Structured producers (shields, ethers)
exist and are exactly accounted for, but they are not what makes `B_L(r)` grow. Two argmax seeds are
the exception: at width 27 the whole free phase (7 steps) is carried by a 7-period shield present at
the first free step, and at width 26 a 4-period shield carries most of it (`rho = 0` share 0.88).

## 7. Ranks (Q4)

A rank is `Phi >= 0` on finite rows with `Phi(F^2 x) <= Phi(x) - 1` whenever (L1) holds at `x`. It
exists iff S3 holds (`K` is one), and any rank satisfies `Phi >= K`. Domain (`ranks.py`,
`ranks.json`, `ranks.log`): all 262,143 seeds of width at most 18 with their orbits, the 46 census
argmax seeds of widths 1 to 30 and 47 to 62, 270 checkerboard-tail seeds `v (01)^j` (`|v| <= 4`,
`j <= 119`), and 600 uniform controllable-phase survivors of widths 40, 60, 80; 297,767 surviving
steps.

| candidate | descent violations | domination violations | fate |
|---|---|---|---|
| width | all 297,767 (it grows by 2) | 7 | killed |
| number of ones | 217,476 | 1,771 | killed |
| defects (adjacent equal pairs) | 226,089 | 10,385 | killed |
| runs | 190,188 | 1,148 | killed |
| zeros inside the support | 213,983 | 2,202 | killed |
| shield `a(x)` (right-anchored block) | 140,789 | 167,904 | killed |
| half shield `ceil(a/2)` | 140,789 | 198,895 | killed |
| core `w - a` (left-anchored substructure) | 279,017 | 3,437 | killed |
| Hamming distance to the checkerboard | 208,057 | 8,644 | killed |
| count of `00` / of `11` | 228,498 / 206,679 | 78,961 / 50,313 | killed |
| first defect from the wall | 140,789 | 92,292 | killed |
| `w - 2 * defects` | 146,478 | 259,504 | killed |
| defects plus half shield | 224,876 | 3,514 | killed |

The weak variant (non-increasing everywhere, strict only past the controllable phase of the
originating seed) is violated by every candidate as well (counts in `ranks.log`).

**Additive class.** `Phi = c0 + sum_f c_f N_f(x) + d[x_1..x_6]`, with `N_f` the number of
occurrences of each factor of length at most 3 in `000x` and a one-hot right-anchored window of six
cells, required to be bounded below on all finite rows (no negative cycle in the 3-window de Bruijn
graph, via a potential on two-blocks). Without that requirement the LP is feasible on every finite
domain (`1000 - width` works below width 1000), which is why it is imposed. With it the LP is
infeasible already on the seeds of width at most 14: a Farkas certificate with 10 surviving steps
(seeds `1001110101010` step 4, `1010100111010` step 2, `1110001000001` step 0, ..., listed with
multipliers in `ranks.json`), and on the whole domain one with 6 steps. Killed.

**Generic kills.** (i) Any `Phi` that is a function of a bounded left-anchored window (the leftmost
`L` cells) is bounded on `1 (01)^j`, whose `K = j + d` is unbounded (C1). (ii) Any function of a
bounded right-anchored window is killed by the halving theorem: every wall window that starts a
surviving row extends to seeds of every larger width `w` surviving `floor((w-1)/2)` steps, so `K` is
unbounded on each window class. (iii) A size-change thread on the shield fails: the shield shrinks by
at most two cells per double step (Lemma J(a)) but regrows from the junction (it fails to drop on 140,789 steps).

No rank survives. The relative-termination framing of the literature review does not help here:
there is no background between events, so a rank must decrease at every surviving double step, and
the obstruction is the coin-like supply of section 6, not a producer that a charging argument could
isolate.

## 8. Rewriting encoding (Q5)

`srs_encoding.py` writes `srs_rules.txt`: 37 string rewriting rules over cells `0, 1`, ends `L`,
`W`, sweep markers carrying the old right neighbour (`a c M_r -> a M_c n`, `n = a XOR (c OR r)`), a
left-end rule creating the new leftmost cell, a return marker, and one event rule per parity:
`a c E W -> a c M W` exactly when `a != c` (the (L1) test). From `L 0 x E W` the number of event-rule
applications equals `K(x)` on all 212 test seeds (200 random of width up to 14 and 12 checkerboards).
S3 is local termination of this system on the regular start language `L 0 {0,1}* E W`, equivalently
relative termination of the event rule over the sweep rules on that language. It is not termination
on all strings (a string with two markers is not a row). No relative-termination or
local-termination prover is installed (AProVE, TTT2, matchbox, CiME, mu-term absent), so no prover
run was made; the rules are recorded for one.

## 9. The remaining lemma

S3 itself remains, in the following form. Proved: every row of width at most 70; every row
`v (01)^j` with core `|v| <= 12`, except `j` in at most 9 residue classes modulo `2^25 .. 2^32` for
each of 61 listed cores; every finite checkerboard row of either phase (C1, section 5). Open:

> **For every finite word `x` of width at least 71 such that either its core (the row minus its
> maximal checkerboard block at the wall) has at least 13 cells, or `x = v (01)^j` with `v` one of
> the 61 open cores of `checkerboard_tails.json` and `j` in one of that core's exceptional residue
> classes, some step `k` has `s(2k,-1) = s(2k,-2)` on the zero-wall half-line.**

The phase-0 checkerboards `(10)^j` and the decided ether-tail rows of section 5 lie inside this set
and are proved, so the box is a superset of what remains open, not a tight description of it.

For PT2 the relevant form is S3-hc5, verified through width 70 with free phase at most 12; the
checkerboard families add nothing there (section 4.4). The junction method reduces "a long
structured tail" to a finite computation per core, but it does not touch rows without a long
periodic tail, which are where the census maxima live (section 6). A proof of S3 would need control
of the coin-like supply: a uniform statement that the forced (L1) tests of a finite row cannot all
pass, which no tested rank, additive potential or window statistic provides.

## Reproduction

From this directory, `S` a scratch directory:

```sh
cc -O3 -o $S/bl_census bl_census.c -lpthread
$S/bl_census 1 30 1 0 > $S/c30.txt; $S/bl_census 31 46 8 6 > $S/c31_46.txt
$S/bl_census 47 62 10 8 > $S/c47_62.txt                 # 3 min
$S/bl_census 63 70 10 10 > $S/c63_70.txt                # about an hour on 10 cores
cc -O3 -o $S/junction_profile junction_profile.c -lpthread
$S/junction_profile 16 10 12 > $S/J16.txt               # then escalate the words with an exceptional class:
awk '$4>0{print $1}' $S/J16.txt > $S/E16; $S/junction_profile 20 10 -l $(cat $S/E16) > $S/J20.txt
awk '$4>0{print $1}' $S/J20.txt > $S/E20; $S/junction_profile 26 10 -l $(cat $S/E20) > $S/J26.txt
awk '$4>0{print $1}' $S/J26.txt > $S/E26; $S/junction_profile 31 10 -l $(cat $S/E26) > $S/J31.txt
cc -O3 -o $S/cb_direct cb_direct.c
$S/cb_direct 1 0 8191 1 > $S/cbd_v1_8191.txt; $S/cb_direct 1 list 16364 32748 65516 131052 > $S/cbd_v1_big.txt
uv run --offline --no-project python checkerboard_tail.py 16 10 $S/cbt.json     # Python cross-implementation (8 min)
uv run --offline --no-project python verify_junction.py $S/cbd_v1_8191.txt $S/J16.txt,$S/J20.txt,$S/J26.txt,$S/J31.txt 60 verify_junction.json $S
$S/cb_direct 110011100000 list 578401                                   # open-class representative, 5 min
uv run --offline --no-project python producer.py $S/c30.txt,$S/c31_46.txt,$S/c47_62.txt,$S/c63_70.txt 20000 30,40 producer.json
uv run --offline --no-project --with numpy --with scipy python ranks.py 14 18 $S/c30.txt,$S/c47_62.txt ranks.json
uv run --offline --no-project python srs_encoding.py 200
for r in 1 01 00001; do uv run --offline --no-project python ether_table.py $r 1500 > $S/F_$r.txt; done
cc -O3 -o $S/ether_profile ether_profile.c -lpthread
PHASES=1 $S/ether_profile $S/F_1.txt 16 1 -l 1 > $S/X1_16.txt; PHASES=1 $S/ether_profile $S/F_1.txt 31 1 -l 1 > $S/X1_31.txt
$S/ether_profile $S/F_01.txt 16 10 8 > $S/X2_16.txt      # escalate to 20, 26 as for junction_profile ($3 > 0 selects)
$S/ether_profile $S/F_00001.txt 16 10 4 > $S/X5_16.txt   # then 20
uv run --offline --no-project python summarize.py $S      # bl_census.json, checkerboard_tails.json, ether_tails.json
```
