# Sustain time of every periodic centre word of period 2 to 8

Measured 2026-10-15 and 2026-10-16 on a 22-worker Linux host under `PREREGISTRATION.txt` (written before any run, amended before the second pass). Instrument: `../finite-row-sustain/sustain_sat.py`, unchanged. `analyse_all.py` computes every figure below from `allwords.out` (first pass) and `ext_results.jsonl` (second pass); its output is `analysis.txt`.

## 1. Measurement

For a periodic word c and phase f, T_c(W, f) is the largest T for which some finite row supported in [-W, W] has centre column c(t + f) for all t in [0, T]. T_c(W) is the maximum over phases. A word is excluded as an eventual centre column of a nonzero finite orbit exactly when T_c(W) is finite for every W.

**First pass.** All 69 primitive necklaces of period 2 to 8, every phase, widths 0 to 70: 33,370 solver calls, every one exact (no budget rows). The start-of-run gates passed (112 brute-force agreements, 39 mutation disagreements).

**Second pass.** Widths 71 to 77, restricted to phases whose T at width 70 lies within 4 of the word's best phase (382 of 470 word-phase chains, 69 words). It returned 2,325 rows: 1,950 exact and 375 budget, all budget rows at widths 75 to 77 (1.5 hours per step). The reported pass logged no worker error and uses the fork start method. An earlier launch died on a reset worker connection under the forkserver start method (`ext_crash1.log`).

**Overhang at width 70.** T_c(70) - 70 lies between 3 and 19 over the 69 words. The maximum, 19, belongs to the period-three word 001. Fifteen words sit at 13, ten at 11 and ten at 14.

**Growth.** The least-squares slope of T_c(W) on W over the upper half of the widths with every phase exact ranges from 0.879 to 1.258 across the 69 words; 63 words have slope above 1. By period the slope ranges are: period 2, 1.073; period 3, 1.002 to 1.027; period 4, 1.034 to 1.058; period 5, 1.045 to 1.258; period 6, 0.931 to 1.141; period 7, 0.879 to 1.149; period 8, 0.950 to 1.209. The largest is the period-five word 01111, with T_c(75) = 94.

## 2. Reading

The three readings registered in advance are not separated by these data. No single linear bound a·W + b with common constants appears (the slopes differ by word, reading b), and 63 words have a slope above 1 over a range of at most 40 widths (reading c), so a structure outliving the exterior is not excluded. Nested witnesses across widths were not examined, so no counterexample lead is established either. The kill condition, a word with a witness at every width up to the cap together with a nested family, was not met in the range measured.

## 3. Scope

Finite measurements to width 70 for every word and phase, and to widths 75 and 76 for the retained phases. They prove T_c(W) finite for no word at any width beyond those reached and exclude no word at any period. The 375 budget rows are recorded as budget, never as unbounded. The second pass can miss a pruned phase that overtakes a kept one, as stated in the amendment. A slope estimated over at most 40 widths does not bound the asymptotic growth rate.
