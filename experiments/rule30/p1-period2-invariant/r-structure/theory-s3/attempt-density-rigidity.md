# Attempt (Angle C): rigidity of the demand under finiteness

Date 2026-09-16. Labels: U proved here or in the cited document, C finite computation, CONJ conjecture. Scripts and logs under `scripts/`, prefix `density-rigidity_`.

## Target

S3-hc5 on the zero-wall half-line, by pushing the near-wall structure that (L1) and hard-core impose out to the left edge of a finite seed. Outcome: not proved. Proved: three families of near-wall identities, an aligned-pair density bound on even rows to depth 8, a single-column periodicity lemma, the settled shape of the left edge from time 12, and the exact depth at which each of these stops carrying information (pair bound: cell 8; edge frame: cell 37; all local constraints: cell 25). Nothing here narrows (PT2).

## Setting and notation

`E_m(rho_k..rho_{k+floor((m-1)/2)}) := s(2k,-m)` and `O_m(rho_{k+1}..rho_{k+floor(m/2)}) := s(2k+1,-m)` are the even- and odd-time values of column `-m`, reconstructed by left-permutivity from `col_0 = 0` and the (L1) column (`s(2k,-1) = 1 - rho_k`, `s(2k+1,-1) = 1`). Shift invariance in `k` is the period-2 form of column `-1`. `xhat(rho) := (E_1, E_2, ...)` at `k = 0`. `D_d(t) = s(t, -w-t+d)` are the left diagonals of a width-`w` seed.

## Argument

1. (U) Reformulation. The reconstructed array satisfies the rule at every cell (the defining equation of `col_{-m}[t]` is the rule at `(t+1, -(m-1))`) and has the zero wall as column 0, so it is the zero-wall evolution of its own time-0 row `xhat(rho)`, with demand `rho` and (L1) for all `k`. Conversely a finite `W` keeping (L1) forever is `xhat(rho(W))`. Hence S3 is "`xhat(rho)` has infinite support for every `rho`", S3-hc5 the same over admissible `rho` (no `11`, no `00000`). This is the prefix lemma with the boundary removed.

2. (U) No fresh bit. At time `2i` the cell `-(2(j-i)+1)` is `E_{2(j-i)+1}(rho_i..rho_j)`, affine with coefficient 1 in `rho_j` (halving lemma, `RESULTS-FORWARD-HALVING-LEMMA.md` Lemma 2 transposed). For a width-`w` seed it is beyond the edge, hence 0, iff `i < (2j+1-w)/4`. So `rho_j = G_{i,j}(rho_i, ..., rho_{j-1})` for every such `i`; taking the largest, the demand at index `j` is a fixed function of its last `j/2 + w/4 + O(1)` symbols. This is the rigidity the angle is named for: determinism with memory growing like `j/2`, not a finite-type constraint.

3. (U) Columns are sliding block codes of `rho` (windows `floor((m+1)/2)` and `floor(m/2)`), permutive in the last symbol for `E_m` with `m` odd and `O_m` with `m` even. Lemma F below: if any permutive-parity column is eventually periodic then `rho` is, and the eventually-periodic lemma kills the seed. So the column route needs a permutive-parity column forced periodic, which by Lemma F means `rho` forced periodic, which admissibility does not do (the blocks `10, 100, 1000, 10000` concatenate freely, so non-periodic admissible `rho` exist). Non-permutive parity: (C) to depth 16 the only columns constant on hard-core windows are `O_1 = 1`, which is (L1), and `E_4 = 0`, the hypothesis itself; `E_2, E_6, O_2, O_3, O_5` are `rho` up to shift and complement (Lemmas A, B), periodic iff `rho` is. Column periodicity is not forced anywhere.

4. (U) Near-wall identities. Lemma A ((L1) alone): `O_4 = rho_{k+2}`, `O_5 = 1 - rho_{k+1}`, `E_6 = rho_{k+2} OR rho_k rho_{k+1}`. Lemma B (hard-core): `O_6 = (1-rho_{k+2})(1-rho_{k+3}) XOR (1-rho_{k+1})`, `O_7 = 1 - (1-rho_{k+1})(1-rho_{k+2}) rho_{k+3}`, `E_7 = (1-rho_{k+2})(1-rho_{k+3})`, `E_8 = rho_{k+1} rho_{k+3}`. Lemma C (pocket): `rho_{k+1} = 1` forces row `2k` on cells `-8..-1` to read `(rho_{k+3}, 1-rho_{k+3}, 0, 0, 0, 0, 0, 1)`: a wall pair, five zeros, a fresh wall pair.

5. (U) Aligned-pair bound, Lemma D: at even times, under hard-core, `E_{2j-1} + E_{2j} <= 1` for `j = 1..4`, with `P_1 = 1`, `P_2 = P_3 = 1 - rho_{k+1}`. (C) `P_5 = 2` at `rho_k..rho_{k+4} = 00101` (`E_9 = E_10 = 1`), and `P_j = 2` for every `j = 5..29`.

6. (U) The settled edge, Lemma E: for `t >= 12`, `(D_0..D_10)(t) = (1, 1, 0, c, 1, c, c, 0, d, 1, c XOR d)` with `c = D_3(t)` alternating in `t`, `d = D_8(t)` of period 4, zeros beyond `D_0`. (C) Gate G1: 300 random seeds of width 1..30, 20,100 `(seed, t)` checks at `t = 14..80`, 0 failures.

7. (U) What 5 and 6 would have given. If Lemma D held for every `j`: an even width puts `(D_1, D_0) = (1,1)` on an aligned pair of every even row `t >= 2`; an odd width puts `(D_4, D_3) = (1, c)` and `(D_10, D_9) = (c XOR d, 1)` on aligned pairs, forcing `c = 0` and `d = 0` at every even time, against the alternation of `d`. Every width would die and S3-hc would follow. Lemma D holds only to pair 4, so it excludes an edge at cells `<= 8`, i.e. nothing the census does not.

8. (C) The frame at depth. Over all 527,333 admissible words of length 30 (columns to depth 59): the 11-cell frame is realizable at no edge position `e <= 23` in either parity (odd rows: none through 28, nor at 31); sporadically for `24 <= e <= 37` (first at `e = 24`, even rows, `(c,d) = (0,1)`, 5,634 windows, and every one has `E_25 = 1`, so no zero beyond the edge); for `38 <= e <= 44` one or two of the eight (parity, `c`, `d`) combinations are missing per position; for `e >= 45` every combination is realizable, with zero runs beyond the edge reaching 17 (`e = 37`, even rows, `(1,0)`). Enforcing the phases of `c` and `d` across `t = 14..59-w` with three zeros beyond the edge kills exactly widths `1..31` and `33`; widths `32, 34..45` pass. The forward census kills `<= 40`. So this necessary condition is strictly weaker than the census from width 32 on.

9. (C) No local constraint survives depth 25. The number of 6-bit patterns that never occur as `(E_m..E_{m+5})` over admissible words is 59 at `m = 1`, 26 at `m = 14`, 6 at `m = 20`, and 0 for every `m >= 26` (odd rows: 0 for every `m >= 25`). Every 6-bit word occurs at every position past 25, in both parities. The reconstructed rows carry no position-independent forbidden pattern.

10. (C) Density. Over admissible windows the mass of the first `n` even-row cells ranges from `min = 2` to `max = 10` at `n = 16`, and the near-wall pair sums are `1, 1-rho_{k+1}, 1-rho_{k+1}, <= 1`. The demands of the deepest survivors sit in the period-5 regime (density about 1/5, `RESULTS-RIGHT-SEED-MARGIN.md`), while `(01)^inf` (density 1/2) gives the period-7 row `(1 0^6)^inf`. Both extremes are admissible; no density is rigid.

## Where it fails

The step 7 to 8 transition. The finiteness condition on a width-`w` seed is `E_m(rho_k, ...) = 0` for `m > w + 2k`, a family of functions of about `k + w/2` symbols. Every identity proved here has a window of at most four symbols (step 4) and the pair bound stops at cell 8 (step 5); the settled frame is eleven fixed cells, and once the count of admissible windows at depth `e` (about `1.534^{e/2}`) passes the `2^{11+Z}` patterns it must avoid, it is realizable, which happens by `e = 45` (step 8), exactly the fair-coin prediction of `RESULTS-RIGHT-SEED-MARGIN.md`. Step 9 says the reconstructed rows are locally unconstrained past depth 25, so no bounded-window argument can reach the edge of a seed of width above about 30. The rigidity of step 2 is real but is determinism by the cone functions `G_{i,j}`, and the only provable property of those is the permutivity already used in step 3; it does not interact with the shift of finite type HC5 except through their values. `RESULTS-DIAGONAL-TRANSIENTS.md` closes the other end: the edge diagonals settle at `1.3 d`, after the wall condition is imposed on them, so their periodic blocks never reach the wall columns either. Weakest step: 8, a census in edge coordinates, no different in kind from the census it undercuts.

## New lemmas actually proved

Write `r_j = rho_{k+j}` and use `s(t,-m) = s(t+1,-(m-1)) XOR (s(t,-(m-1)) OR s(t,-(m-2)))` and the cited identities `E_1 = 1-r_0`, `E_2 = r_0`, `O_2 = r_1`, `E_3 = O_3 = 1-r_1`, `E_4 = r_0 r_1`, `E_5 = r_2 XOR (r_0 r_1 OR (1-r_1))`.

**Lemma A (U, (L1) alone).** `O_4 = r_2`: `s(2k+2,-3) = O_4 XOR (O_3 OR O_2) = O_4 XOR 1` and equals `1-r_2`. `O_5 = 1-r_1`: `s(2k+2,-4) = r_1 r_2 = O_5 XOR (r_2 OR (1-r_1))`; `r_1 = 0` gives `O_5 = 1`, `r_1 = 1` gives `O_5 = r_2 XOR r_2 = 0`. `E_6 = r_2 OR r_0 r_1`: `E_6 = O_5 XOR (E_5 OR E_4)`; the cases `r_1 = 0`, `(r_0,r_1) = (0,1)`, `(1,1)` give `1 XOR (1-r_2) = r_2`, `0 XOR r_2 = r_2`, `0 XOR 1 = 1`.

**Lemma B (U, hard-core).** `O_6`: `s(2k+2,-5) = (1-r_2)(1-r_3) = O_6 XOR (O_5 OR O_4) = O_6 XOR ((1-r_1) OR r_2)`, and `(1-r_1) OR r_2 = 1-r_1` since `r_1 = 1` forces `r_2 = 0`. `E_7 = O_6 XOR (E_6 OR E_5) = O_6 XOR (1-r_1) = (1-r_2)(1-r_3)`. `O_7`: `s(2k+2,-6) = (1-r_2) r_3 = O_7 XOR (O_6 OR O_5)`; `r_1 = 0` gives `O_7 = 1 XOR (1-r_2) r_3`; `r_1 = 1` gives `r_2 = 0`, `O_6 = 1-r_3`, `O_7 = r_3 XOR (1-r_3) = 1`. `E_8 = O_7 XOR (E_7 OR E_6)` with `E_6 = r_2` on hard-core words and `E_7 OR E_6 = 1 - (1-r_2) r_3`, so `E_8 = (1-r_2) r_3 ((1-r_1) XOR 1) = r_1 r_3`.

**Lemma C (U, hard-core).** `r_1 = 1` forces `r_0 = r_2 = 0`, hence `E_1..E_6 = 1,0,0,0,0,0` from the cited identities and `E_7 = 1-r_3`, `E_8 = r_3` from Lemma B.

**Lemma D (U, hard-core).** `P_1 = 1`; `P_2 = (1-r_1) + 0`; `P_3 = (1-r_1)((1-r_2) + r_2)`; `P_4 = (1-r_2)(1-r_3) + r_1 r_3`, whose two terms are supported on `r_3 = 0` and `r_3 = 1`.

**Lemma E (U).** From the reset chain with `D_0 = 1`, `D_1 = 1` (`t >= 1`), `D_2 = 0` (`t >= 2`): `D_3(t+1) = 1 XOR D_3(t)` for `t >= 2`; `D_4(t+1) = D_3 OR D_4`, so `D_4 = 1` from `t = 4`; `D_5(t+1) = 1 XOR D_3(t)`, so `D_5 = D_3` from 5; `D_6(t+1) = 1 XOR (D_3 OR D_6)`, so `D_6 = D_3` from 7; `D_7(t+1) = D_3 XOR (D_3 OR D_7)`, so `D_7 = 0` from 9; `D_8(t+1) = D_3 XOR D_8` from 9, period 4; `D_9(t+1) = D_8 OR D_9`, so `D_9 = 1` from 11; `D_10(t+1) = 1 XOR D_8(t)` from 11, i.e. `D_10 = D_8 XOR D_3` from 12.

**Lemma F (U, (L1)).** Let `m` be odd, `h = (m-1)/2`, `c_k = E_m(rho_k..rho_{k+h}) = rho_{k+h} XOR g(rho_k..rho_{k+h-1})`. If `c` has period `p` from `K` on, then `(rho_k..rho_{k+h-1}, k mod p)` evolves by a fixed map on a finite set for `k >= K`, so `rho` is eventually periodic; columns `-1` and `0` are then eventually periodic and the eventually-periodic lemma excludes every finite `W`. Same for `O_m`, `m` even.

**Lemma G (U).** Steps 1 and 2 above.

## What was computed

`scripts/density-rigidity_columns.py 16 12` (log `density-rigidity_columns_M16_L12.log`, exit 0, `ALL_CHECKS_PASS`): all 4,096 windows `rho_0..rho_11`; per column and parity the dependency set, constancy and last-variable permutivity under (L1), hard-core and hard-core plus no-`00000`; truth tables to depth 10; the nine identity checks of Lemmas A, B and the `O_6, O_7` forms; pocket rows; pair maxima `P_1..P_8`; cumulative mass. `scripts/density-rigidity_frames.py HC5 30` (log `density-rigidity_frames_HC5_L30.log`, exit 0): 527,333 admissible words, columns to depth 59, gate G1, frame realizability per position and phase with zero runs beyond, the width kill-list, `P_1..P_29`, missing 6-bit patterns per position, longest zero run 17 inside depth 59 (`rho = 000101010101010100100100101000`, after `E_37 = 1`).
