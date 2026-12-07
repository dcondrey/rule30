# Attempt (Angle D): constructive hunt for a counterexample to S3

Date: 2026-09-16. Labels: U = proved here or in the cited document, C = finite computation, CONJ = conjecture. Script `scripts/hunt_s3.py` (log `scripts/hunt_s3.log`, record `scripts/counterexample-hunt_record.json`; census extensions `scripts/counterexample-hunt_exh53-58.log`, `_exh59-60.log`, `_exh61-62.log` via `--only-exh`); `scripts/counterexample-hunt_neff.py`. All exit 0.

## Target

The hunt for a counterexample to S3 (left-only: on the zero-wall half-line no finite seed keeps `s(2k+1,-1) = 1` for all `k`). Nothing is proved for all `W`. Status: **no-counterexample**. `K(W) = min{k : s(2k+1,-1) = 0}`; a counterexample has `K = infinity`; detection criterion `K >= 3w + 40`. Archive conventions: controllable phase = steps `0..ceil(w/2)-1`, `N_w` = width-`w` seeds keeping all of them, `free(w) = max K - ceil(w/2)`, seed strings in spatial order (leftmost cell first).

## Argument

1. (U, zero-wall lemma) `K(W)` is the same under the driven boundary and under the zero wall: while (L1) holds the two half-lines agree cell for cell, and the first failing odd time reads `s(2k,-2) XOR (s(2k,-1) OR s(2k,0))` with `s(2k,0) = 0` in both. So the zero-wall hunt is gated against the driven census `RESULTS-FORWARD-SURVIVOR-W40.md`: `N_w`, `M(w)` and every survivor profile agree at every `w <= 40`, and the four archive argmax strings reproduce `M+1` (C).
2. (U, halving lemma) Width-`w` seeds keeping the first `floor(w/2)` conditions are in bijection with `rho` prefixes of length `ceil(w/2)` with `W_w = 1`, `W` reconstructed by left-permutivity from the (L1)-trace `c_(2j) = 1 - rho_j`, `c_odd = 1`. The census of every width-`w` seed past the controllable phase therefore costs `2^(ceil(w/2)-1)` simulations, not `2^(w-1)`, which carries the exhaustive range from 40 to 62. Gates: every reconstructed seed's forward even trace equals `1 - rho` and `K >= floor(w/2)` (asserted, never fired); the `rho` census equals the all-seeds census at `w = 12, 17, 22`.
3. (U, trivial) A counterexample of width `w <= 62` would sit in the census as a seed alive at the pass cap (`floor(w/2) + 65` steps) and survive the re-run to `2(3w+40) + 200` steps. No seed of any width reached the cap.
4. Null. After the controllable phase each condition is a fair coin, `P(free >= f) = 2^-f`; over `N` independent trials `P(max free >= f) = 1 - (1 - 2^-f)^N`, `E[max] ~ log2 N + 1.3`. With `N = N_w ~ 2^(w/2-1)`: `free(w) ~ w/2 - 0.9`, `max K - w ~ +0.3`.
5. (U, left-permutivity) Cluster lemma: two seeds whose wall traces agree on `[T, T+m-1]` have identical cells `-1..-m` at time `T`, because `col_(-m)[T]` is a function of `col_(-1)[T..T+m-1]` and the wall. Seeds sharing the forced tail `rho_ceil(w/2)..rho_(ceil(w/2)+j-1)` have merged on a near-wall window of width `2j` at time about `w`: the independent trials at depth `j` are the `D_j` distinct tails, not the `n_j` seeds.
6. Families (C). Greedy leftward extension (append the bit keeping (L1) longest, ties append 0) of the 64 best rows of width `<= 16`, and a beam `B = 65536` over all such rows, both to length 128. Periodic near-wall rows: `xhat` reconstructed from `rho = u^inf` for every `u` of period `p <= 14` (32,766 sequences), truncated at every `w <= 300` with `xhat_w = 1` (4,883,161 seeds); the same with one `rho` symbol flipped at `d < 50`, `p <= 7`, `w <= 200` (12,700 sequences, 1,245,978 seeds). Samples: `2^20` uniform seeds per width `24..40`; `2^20` uniform `rho` prefixes per width `53..84` and `2^22` at `w = 64, 80, 96, 128` (uniform on the seeds past the controllable phase).

## Result

(C) Table 1, every seed of width `w`: coin = `E[max free | N_w]`, `P = P(coin max <= observed)`, `hc5` = `free` under the two right-side kills (`s(2k,-4) = 0`, no five consecutive `s(2k,-1) = 1`), the (PT2)-relevant column.

| w | N_w | free | K-w | coin | P | hc5 |
|---|---|---|---|---|---|---|
| 40 | 524159 | 16 | -4 | 19.3 | 0.018 | 5 |
| 41 | 524133 | 16 | -4 | 19.3 | 0.018 | 5 |
| 42 | 1045189 | 17 | -4 | 20.3 | 0.019 | 7 |
| 43 | 1047675 | 14 | -7 | 20.3 | 1e-14 | 6 |
| 44 | 2096689 | 21 | -1 | 21.3 | 0.61 | 8 |
| 45 | 2100922 | 16 | -6 | 21.3 | 1e-7 | 6 |
| 46 | 4183655 | 19 | -4 | 22.3 | 0.019 | 6 |
| 47 | 4202741 | 19 | -4 | 22.3 | 0.018 | 6 |
| 48 | 8371821 | 17 | -7 | 23.3 | 1e-14 | 6 |
| 49 | 8383793 | 21 | -3 | 23.3 | 0.14 | 8 |
| 50 | 16757427 | 23 | -2 | 24.3 | 0.37 | 6 |
| 51 | 16772467 | 20 | -5 | 24.3 | 3e-4 | 8 |
| 52 | 33557613 | 21 | -5 | 25.3 | 3e-4 | 10 |
| 53 | 33558718 | 18 | -8 | 25.3 | <1e-15 | 7 |
| 54 | 67067991 | 21 | -6 | 26.3 | 1e-7 | 10 |
| 55 | 67118860 | 19 | -8 | 26.3 | <1e-15 | 8 |
| 56 | 134175169 | 22 | -6 | 27.3 | 1e-7 | 8 |
| 57 | 134165617 | 22 | -6 | 27.3 | 1e-7 | 7 |
| 58 | 268367811 | 25 | -4 | 28.3 | 0.018 | 9 |
| 59 | 268352622 | 23 | -6 | 28.3 | 1e-7 | 7 |
| 60 | 536981831 | 24 | -6 | 29.3 | 1e-7 | 10 |
| 61 | 536985584 | 25 | -5 | 29.3 | 3e-4 | 10 |
| 62 | 1073532381 | 23 | -8 | 30.3 | <1e-15 | 12 |

Widths `2..39` are in the log. `K - w = +2` at `w = 12` (seed `110100010101`, `K = 14`) is the largest `K - w` of every seed tested; on `w = 39..62` it is `-1` to `-8`, trending down. Deepest free phases: 25 at `w = 58` (`K = 54`, `1111100100011010101011011000111101001001010101010101010101`) and `w = 61` (`K = 56`, `1100110110011010000000010111001110110000000000100101001010101`), 24 at `w = 60`, 23 at `w = 50, 59, 62` and at `w = 260` in the periodic family. Most argmax rows end at the wall in an alternating block `...0101`, a run of `rho = 0` that the right side forbids at length five; under the right-side kills `free_hc5 <= 12` on every `w <= 62`.

(C) Coin comparison. At every width `24..62` except `32` the observed `free(w)` is at or below the coin median for `N_w` trials; at 20 of the 23 widths of Table 1 `P < 0.02`; no width exceeds the coin at `P < 0.05`. Fits: `free(w) = 0.445 w - 1.9` on `30..52` and `0.380 w + 0.7` on `40..62`, against the coin's `0.500 w - 0.9`.

(C) Effective trials (`counterexample-hunt_neff.py`). The survivor profile halves for about `log2 N_w - 12` levels and then breaks: at `w = 53` the last levels are `8384, 4610, 2778, 980, 624, 136, 68, 0` (ratios `0.55, 0.60, 0.35, 0.64, 0.22, 0.50, 0`) where a binomial at these counts sits within `0.5 +- 0.02`. There the survivors share forced tails, `D_j = 271, 141, 74, 27, 14, 3, 1` distinct tails among those seeds, and the distinct tails halve like coins. At the first unsaturated deep level (`2^j >= 4 D_j`) the seeds per tail `n_j / D_j` grow from 11.5 at `w = 40` to 54 at `w = 62`, about `2^(0.09 w)`, so the trials `N_eff = D_j 2^j` grow slower than the seeds: `log2 N_eff = 0.416 w - 1.7` against `log2 N_w = 0.500 w - 1.2`. The coin with `N_eff` trials reproduces the census maxima (residuals mean `+0.2`, sd `1.6` on `40..62`, the coin's own spread; mean `-4.5` for `N_w`), and the fitted slope of `free(w)`, `0.38` (standard error `0.06` under the coin), sits on the `N_eff` line (`0.42`), not the `N_w` line (`0.50`). Read forward, `max K ~ 0.88 w`, `max K - w ~ -0.12 w`: the census maxima move away from the criterion linearly, and the coin extrapolated along either line gives all widths together an expected `2^-43` counterexamples (CONJ).

(C) Families. Greedy: best `free` on any path 8 (the start seed itself), `K - w <= -53` at length 128. Beam: `max free = 16` at `w = 32` (the census maximum there), 14 to 15 for `w = 37..125`, `K - w` from 0 down to `-50`; the beam never beats the census at the same width and behaves as `2^17` coins. Periodic: `max free = 23` at `w = 260` (`p = 14`, `u = 1407`, `K = 153`, `K - w = -107`), coin `E[max | 4.9 M trials] = 22.6`, `P(>= 23) = 0.44`; tail `#{free >= f}`, `f = 17..24`: `20, 10, 5, 2, 2, 1, 1, 0`. One-defect: `max free = 17` (coin 20.6), `max K - w = -18`. Random seeds `24..40`: `max K = 18..23` against the coin's 20.3; at most 237 of `2^20` pass the controllable phase, a blind probe. Random `rho` prefixes `53..84` (`2^19` survivors each): `max free = 17..24`, mean 19.2 against the coin's 19.3, ten of 32 widths above the coin median, none at `P < 0.03` except `w = 60` (24, `P = 0.03`; Table 1 shows 24 is the census maximum there, carried by 96 seeds in two clusters); `2^21` survivors at `w = 64, 80, 96, 128`: `max free = 20` at all four (coin 21.3), profiles halving cleanly to level 20 (`62, 25, 10, 6, 2, 2, 0` at `w = 128`).

## Where it fails

The hunt cannot prove S3 and found no counterexample; every statement about `K` above is a finite computation. (a) The criterion `K >= 3w + 40` is tested for every seed only at `w <= 62`, and for a `2^-19` to `2^-21` fraction of the seeds at `w <= 128`; a counterexample family in the untested tail beyond width 62 is excluded by nothing here. (b) The effective-trials reading (step 5 plus the measured multiplicity) accounts for the deficit of the census maxima against the naive coin, but it is a description: the per-seed tail law beyond depth 25 is unobserved, and no argument bounds `D_j` or forces a cluster to die. (c) S3-hc5 removes the alternating-block rows and has `free_hc5 <= 12` on `w <= 62`, the same reading with fewer trials, not a proof. Weakest step: the extrapolation from steps 4 and 5; the coin law is checked to depth 25 and the collapse of the clusters is measured, not derived.

## New lemmas actually proved

None beyond one-line corollaries of cited lemmas, given with proof in steps 1 (`K` invariance under the boundary), 2 (completeness of the `rho` census) and 5 (cluster lemma). The cluster lemma is the one new sentence: seeds with a common forced tail of length `j` coincide on the near-wall window of width `2j` at time about `w`, so the deep survivors of the census are a few near-wall states, each carried by 12 to 54 seeds, and the maximal free phase is a maximum over those states. Nothing bounds their number.

## What was computed

`scripts/hunt_s3.py` (numpy, seeds bit-packed 64 per uint64, zero-wall half-line on `Tmax + 1` cells with the light cone shrinking one cell per step; `K`, `K_hc`, `K_hc5` per seed): gates (archive argmax strings; 1000 reconstruct-simulate round trips at `w = 9, 16, 25, 40`); (i) all `2^(w-1)` seeds for `w <= 22`; (i') `rho`-prefix census `w = 23..52` in `hunt_s3.log` (121 s) and `53..62` in the `_exh` logs (18 minutes at `w = 62`); (ii) the families; (iii) the samples; the verdict block. `counterexample-hunt_neff.py` prints the effective-trials columns from the logs. From `r-structure/theory-s3/scripts/`:

```sh
uv run --no-project --with numpy python hunt_s3.py 52 84 > hunt_s3.log
uv run --no-project --with numpy python hunt_s3.py 58 84 53 --only-exh > counterexample-hunt_exh53-58.log
uv run --no-project --with numpy python counterexample-hunt_neff.py hunt_s3.log counterexample-hunt_exh*.log
```
