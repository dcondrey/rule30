# Attempt: the edge meets the wall

Date: 2026-09-16. Angle A of the S3 panel. Labels: U = proved here or in the cited document, C = finite computation, CONJ = conjecture. Scripts and logs in `scripts/edge-meets-wall_*` (all exit 0). Notation as in the panel prompt: zero-wall half-line `i <= -1`, `s(t,0) = 0`, seed `W` with leftmost 1 at `-w_L`, demand `rho_k = 1 - s(2k,-1)`, diagonals `D_d(t) = s(t, -w_L - t + d)`.

## Target

S3-hc, with S3 as the stronger reading. Not proved. The route is reduced to one exact statement (Z) about the diagram reconstructed from `rho` (step 8), (Z) is proved sufficient, and (Z) is false for every non-periodic demand tested (step 9). The route closes nothing beyond `w_L <= 4`.

## Argument

1. (U) Birth coordinates. Diagonal `d = w_L + e` is born at the wall at time `e + 1`; write `A_e(a) = D_{w_L+e}(e+1+a) = s(e+1+a, -(a+1))` for its value at age `a`. The reset chain `D_d(t+1) = D_{d-2}(t) XOR (D_{d-1}(t) OR D_d(t))` reads `A_e(a+1) = A_{e-2}(a+2) XOR (A_{e-1}(a+1) OR A_e(a))`, and the birth value is `A_e(0) = A_{e-2}(1) XOR A_{e-1}(0)`. (L1) is `A_{2k}(0) = 1` for all `k`: every diagonal born at an odd time is born as 1.

2. (U) The young part of every diagonal is explicit in the demand. From the near-wall identities, plus two that hold under (L1) alone (lemma L2 below): for `e = 2k` the ages 0..4 are `1, rho_{k+1}, 1 - rho_{k+2}, rho_{k+2} rho_{k+3}, 1 - rho_{k+3}`; for `e = 2k+1` they are `1 - rho_{k+1}, rho_{k+2}, 1 - rho_{k+3}, rho_{k+4}, s(2k+6,-5)`. So a birth reads the two youngest diagonals at ages 1 and 0, and those are `rho` symbols, not reset-chain blocks.

3. (C) The periodic regime never reaches the wall in the zero-wall system either. `edge-meets-wall_transients.py` (single cell and three random width-20 seeds, `T = 4096`, `d <= 1000`): `tau_d / d = 1.21..1.29`, the first depths with periods 2, 4, 8, 16 are 3, 8, 29, 400 for all four seeds, and the regular depth at `t = 512, 1024` is `406..454` and `795..829` (0.78 to 0.81 of `t`), while the diagonal at the wall has depth `w_L + t - 1`. A birth at time `t` therefore reads diagonals about `0.2 t` deeper than the last periodic one. Angle A as stated dies here, for the reason `RESULTS-DIAGONAL-TRANSIENTS.md` gave for generator 1: no statement about periodic blocks of the reset chain constrains a single birth value.

4. (U) What "the edge meets the wall" can mean. The only contradiction the moving edge can supply is against an empty region that must stay empty. Lemma L1: column `-m` is an exact zero wall for the half-line `i <= -m-1` (that half-line evolves as if `s(t,-m)` were 0) iff column `-m` has no two consecutive 1s in time. This also re-proves the zero-wall lemma: the pin column `t mod 2` has no 11.

5. (U) Under (L1) and hard-core, column `-4` is `0` at even times and `rho_{k+2}` at odd times, hence has no 11, hence is a zero wall (lemma L3). The half-line `i <= -5` is an autonomous zero-wall system whose wall column is `c'_{2k} = (1 - rho_{k+1})(1 - rho_{k+2})`, `c'_{2k+1} = 1 - rho_{k+1}`, and whose seed is `W` cut at cell `-5`. Consequences: S3-hc holds for `w_L <= 4` (the cut seed is empty, the region stays empty, the edge enters it at time `5 - w_L`); and S3-hc is equivalent to "no finite seed of the zero-wall system has wall column `c'(rho)` for a hard-core `rho`".

6. (U) Edge-meets-wall lemma (L4). If column `-J` has no 11 for `t >= t_0` and `J >= w_L + t_0`, then no finite seed of width `w_L` produces that diagram: the region `i <= -J-1` is empty at time `t_0` and autonomous from then on, so it is empty forever, but the leftmost 1 sits at `-(w_L + t)` and enters the region at time `J + 1 - w_L >= t_0 + 1`. Equivalently: for `J >= w_L` column `-J` always carries the edge's 11 at times `J - w_L, J - w_L + 1` (`D_0 = D_1 = 1`).

7. (U) Reconstruction form of L4. Let `c` be any wall column with a 1 at some time `>= t_0`, and suppose column `-J` of the diagram reconstructed leftward from `c` has no 11 for `t >= t_0`. Then the row at time `t_0` has a 1 at depth `> J`. Proof: otherwise the region `i <= -J-1` is empty from `t_0` on, so `col_{-J-1}(t) = 0` for `t >= t_0`; the reconstruction relation `col_{-J-1}(t) = col_{-J}(t+1) XOR (col_{-J}(t) OR col_{-J+1}(t))` then gives `col_{-J}(t+1) = col_{-J}(t) OR col_{-J+1}(t)`, so a 1 in column `-J` would be followed by a 1 (a 11); hence column `-J` is 0 from `t_0`, then column `-J+1`, and by induction every column to the right including `c`. Contradiction.

8. (U) The exact statement that would suffice. Let `L(m)` be the time of the last 11 in column `-m` of the diagram reconstructed from `c(rho)` (`L(m) = -1` if none). By step 7, `m - L(m) - 1` is a lower bound on the support of the row at time `L(m) + 1`, so for a finite seed `m - L(m) - 1 <= w_L` for all `m`. Hence:

   (Z) for every `rho` in the class, `sup_m (m - L(m) - 1) = infinity`

   implies S3 for that class (S3-hc for hard-core `rho`, S3-hc5 for hard-core with no `00000`, S3 for all `rho`). (Z) is a statement about `rho` alone; the seed enters only through the light cone. In diagonal words it says: for unboundedly many depths `J`, no two consecutive diagonals carry a 1 at age `J - 1` after some time.

9. (C) (Z) is false for every non-periodic demand tested. `edge-meets-wall_zerowall_columns.py` (`rho` of length 1800, columns to depth 600, each column checked on its full light cone `t <= 3600 - m`): for ten random hard-core, ten hard-core no-`00000`, twenty period-5-with-defects (defect rates 0.05 and 0.01) and ten unrestricted demands, the only column with no 11 is `-4` (none for unrestricted `rho`), and `max_m (m - L(m) - 1) = 4` (0 for unrestricted): over the columns `-5` to `-600` the last 11 sits a median of 2 to 3 steps before the end of the checkable window, at most 25 to 94 for the random demands and 395 for one sparse-defect demand. Since the true `L(m)` is at least the observed one, the observed bound is rigorous for these demands. Periodic demands behave as the eventually-periodic lemma predicts: `(01)`, `(001)`, `(00001)`, `(1000010)`, `(0001)` have 257, 128, 97, 29, 255 no-11 columns to depth 600 (the columns are periodic in `m`), and (Z) holds for them; they are exactly the demands already excluded.

## Where it fails

Step 9. The route needs (Z) for the demand of a hypothetical counterexample, and (Z) fails for every demand that is not eventually periodic, at every scale tested and in every class (all `rho`, hard-core, hard-core no `00000`, period-5 with sparse defects). The statement it reduces to is not merely unproved but generically false, so no argument that uses `rho` only through its factor structure can complete the route; the diagonal-periodicity input of Angle A is inert before that (step 3). What the census of zero-wall columns shows (`edge-meets-wall_saturation.py`, all `rho` words of length 20): columns that are zero walls for every demand in a class are none (all `rho`), `-4` (hard-core), `-4, -8` (gap between 1s at least 2, i.e. no `101`), `-4, -8, -12` (gap at least 3), and still only those three at gap at least 4; column `-16` carries a 11 for the window `000001000`. The chain of renormalizations stops at three levels for every non-periodic class.

## New lemmas actually proved

L1 (wall lemma, U). In any Rule 30 diagram, `s(t,-m) = 1` implies `s(t,-m-1) = 1` for all `t` iff column `-m` has no 11 in time; in that case the half-line `i <= -m-1` evolves exactly as the zero-wall system from its own initial row. Proof: `s(t+1,-m) = s(t,-m-1) XOR (s(t,-m) OR s(t,-m+1))`; when `s(t,-m) = 1` this is `s(t,-m-1) XOR 1`, so `s(t,-m-1) = 1` iff `s(t+1,-m) = 0`. The cell `-m-1` reads the boundary only through `s(t,-m-1) OR s(t,-m)`, which equals `s(t,-m-1) OR 0` whenever the implication holds. Gate: the equivalence is checked on every `rho` word of length 20 and every column to `-20` (log line 3).

L2 (two identities under (L1) alone, U). `s(2k+1,-4) = rho_{k+2}` and `s(2k+1,-5) = 1 - rho_{k+1}`, with no hard-core hypothesis; also `s(2k,-5) = (1 - rho_{k+1})(1 - rho_{k+2}) + rho_{k+1}(rho_k XOR rho_{k+2})`. Proof: `s(2k+2,-3) = s(2k+1,-4) XOR ((1 - rho_{k+1}) OR rho_{k+1}) = s(2k+1,-4) XOR 1` and `s(2k+2,-3) = 1 - rho_{k+2}`. Then `s(2k+2,-4) = rho_{k+1} rho_{k+2} = s(2k+1,-5) XOR (rho_{k+2} OR (1 - rho_{k+1}))`: if `rho_{k+1} = 0` the OR is 1 and the left side 0; if `rho_{k+1} = 1` the OR is `rho_{k+2}`, the left side `rho_{k+2}`. Then `s(2k+1,-4) = rho_{k+2} = s(2k,-5) XOR (rho_k rho_{k+1} OR (1 - rho_{k+1}))`, two cases on `rho_{k+1}`. The first two are checked on every `rho` word of length 20 (gate, log line 2).

L3 (column `-4` renormalization, U). Under (L1) and hard-core for all `k`, the half-line `i <= -5` is an exact zero-wall system with wall column `c'` as in step 5. Proof: column `-4` is `rho_k rho_{k+1} = 0` at even times and `rho_{k+2}` at odd times, so it has no 11; apply L1.

L4 (edge meets wall, U). Steps 6 and 7.

L5 (the next two zero walls, U by complete case analysis: by the light cone the pair `s(t,-m), s(t+1,-m)` reads at most `floor((m+1)/2) + 1` demand symbols, and every hard-core window of that length occurs among the words enumerated). Column `-8` has a 11 at `(2k, 2k+1)` iff `rho_k..rho_{k+4} = 01010` and at `(2k+1, 2k+2)` iff `rho_{k+1}..rho_{k+4} = 0101`; so column `-8` is a zero wall iff `rho` avoids `0101` from index 1 (under hard-core: no `101`). Column `-12` is a zero wall for every `rho` with gaps of at least 3 zeros between 1s. Column `-16` is a zero wall for no class that contains `000001000`. (`edge-meets-wall_col8_windows.log`, `edge-meets-wall_saturation_n20.log`.)

L6 (sufficiency of (Z), U). Step 8.

## What was computed

- `scripts/edge-meets-wall_saturation.py 20 20`, log `edge-meets-wall_saturation_n20.log` (and `_n18.log`): all `2^20` demand words, columns to `-20`, per class the count of `(word, t)` pairs at which each column carries a 11 and the earliest window. Gates: the identities of L2 and the near-wall identities on every word; L1's equivalence on every word and column. Zero-wall columns per class as listed under "Where it fails".
- `scripts/edge-meets-wall_col8_windows.py`, log `edge-meets-wall_col8_windows.log`: the exact windows behind the 11s of columns `-5..-8` over the 89 hard-core words of length 9 (column `-5`: `000`, `100` at even `t`; `-6`: `0010`, `1010`; `-7`: `0000`, `0100`, `1000`; `-8`: `01010` and `0101`).
- `scripts/edge-meets-wall_zerowall_columns.py 600 10`, log `edge-meets-wall_zerowall_columns_m600.log`: the (Z) statistic `max_m (m - L(m) - 1)` and the list of no-11 columns to depth 600 for five periodic demands and fifty sampled demands in four classes; summary lines at the end of the log.
- `scripts/edge-meets-wall_transients.py 4096 1000`, log `edge-meets-wall_transients_t4096.log`: zero-wall diagonal transients, slopes, period-doubling depths and regular depth at `t = 512, 1024` (the `t = 2048` column is capped by `DMAX = 1000` and is not a measurement).

Nothing here bounds the free phase or touches (PT2) beyond `w_L <= 4`. The one structural fact worth keeping is L1 with L3: under hard-core the pin's zero wall reproduces itself four cells in, once, and for non-periodic demands never again.
