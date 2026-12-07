# Pre-registration: structure of the right trace language R (item 2 of the 2026-09-16 prompt)

Date: 2026-09-16, written before the runs. Directory `r-structure/` (script
`r_structure.py`, log `r_structure.log`, record `r_structure.json`, theory panel under
`r-structure/theory/`). Report `RESULTS-R-STRUCTURE.md`.

## Objects

`R` is the trace language of the right half-line `i >= 1` driven by `s(t,0) = t mod 2`:
`R_m` the words `rho_0..rho_(m-1)`, `rho_k = s(2k,1)`, realizable by some right seed (a length-`m`
prefix reads cells `1..2m-1`, so `R_m` is the same for finite and infinite seeds and `R` is
the language of the trace subshift). `R` is factor-closed. The exact record
`uc/r1-hardcore/r_exact_language_m60.json` has `|R_m|` for `m <= 60`, the 4,189 minimal
forbidden factors (MFF) through length 60, and the 103,220 words of `R_60`. The proved
uniform MFFs are `11` and `00000`. Known: `R_60` contains the purely periodic words of
periods 2, 3, 5, 7 and no others up to period 12.

Null language `R^null`: a random factor-closed language with the same counts `|R_m|`,
built length by length: candidates at length `m` are the words `wb` with `w` and `(wb)[1:]`
in the null's length-`(m-1)` set, and a uniformly random subset of size `|R_m|` is kept
(seeded; if fewer candidates than `|R_m|` exist the construction reports it and stops).

## Hypotheses and kills

(S1) Follower sets. `N_p(q) = #` distinct sets `{v in {0,1}^q : wv in R_(p+q)}` over
`w in R_p`, for `q = 8, 12, 16` and `p` up to `60 - q`. A sofic `R` has finitely many
follower sets, so `N_p(q)` is bounded in `p` for each `q`. Hypothesis (finite-state
structure): `N_p(16)` stops growing before `p = 44` (`N_44(16) <= 1.05 N_36(16)`), and the
ratio `N_p(16) / |R_p|` is below 0.5 at `p = 36..44` while the null's is above 0.9. Kill:
`N_p(16)` grows by more than 5 percent per unit `p` on `p = 36..44`, or its ratio to
`|R_p|` stays above 0.9 as in the null. Either outcome is reported; growth is evidence, not
a proof, of non-soficity.

(S2) Generation of the MFFs. Per-length MFF counts `c_m` and their growth ratio. Pumping:
for each MFF `f` of length `35..53` containing a square `vv` of one of the period blocks
`v in {01, 001, 00001, 1010000}` (any rotation), `f` is *pumpable* if the word with `vvv`
in place of `vv` is again a minimal forbidden factor (decidable, length `<= 60`).
Hypothesis (rule-generated): at least 50 percent of such `f` are pumpable, against at most
5 percent in the null. Kill: fewer than 10 percent are pumpable.

(S3) Rigorous entropy bounds. `h(R) <= log2 lambda_L` where `lambda_L` is the spectral
radius of the transition graph of the shift of finite type avoiding the MFFs of length
`<= L` (Aho-Corasick automaton, power iteration), for `L = 2, 5, 13, 30, 48, 60`. These are
theorems by finite computation (`R` is inside each such SFT). Expectation: the sequence
decreases and `log2 lambda_60 <= 0.35`. Nothing here can show `h(R) = 0`; a bound at or
below the local growth `0.15` at `m = 48` would be reported as a surprise, not a proof of
zero entropy. Gate: `log2 lambda_2 = 0.6942` (golden mean) and `log2 lambda_5 = 0.6174`
(the value `right_seed_margin.log` prints for null N3).

(S4) Theory panel (no experiment): three independent written attempts, each with a
refuter: (a) a rigorous entropy inequality from the OR-masking of leftward information;
(b) a non-soficity argument for the trace subshift from an explicit MFF family; (c) a
mechanism for zero entropy. Pre-registered expectation: no attempt survives its refuter as
a proof; anything that survives is re-derived in the main session before it is cited.
