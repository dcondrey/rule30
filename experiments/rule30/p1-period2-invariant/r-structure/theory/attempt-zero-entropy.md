# Attempt (c): a mechanism for h(R) = 0

Date: 2026-09-16. Theory panel, no code run. Labels: U = proved here, C = finite computation cited from the archive, CONJ = conjecture. The spec is the definitions block of the panel prompt; `R`, `rho`, the pin and the light cone are as there.

## Claim

Neither direction is proved. The document proves four structural lemmas about the pinned half-line, reduces `h(R) = 0` to one statement, the short-witness property (W), and shows why the two standard routes to `h(R) > 0` (insulating walls, far-seed interleaving) cannot be closed with what is provable. The weakest step is (W) itself, CONJ in both directions.

## Setting and notation

`s(t,i)` is the right half-line, `i >= 1`, with `s(t,0) = t mod 2` never updated. `tau_t = s(t,1)` is the full column-one trace and `rho_k = tau_(2k)`. `R_m` is the set of length-`m` words `rho_0..rho_(m-1)` over all seeds; a length-`m` prefix reads seed cells `1..2m-1` only (light cone), so finite and infinite seeds give the same `R_m` and `R` is factor-closed. Counts and the 4,189 minimal forbidden factors through `m = 60` are in `uc/r1-hardcore/r_exact_language_m60.json` (C). Proved uniform forbidden factors: `11` and `00000` (archive, `PREREGISTRATION-R-STRUCTURE.md`; `11` is re-proved in Step 1). An *alternating block* at time `t` is an interval `[q,p]` with `s(t,j) = 1` iff `p - j` is even, so its right end is a 1.

## Argument

**Step 1 (U). The trace is a 000-detector.** Write `a = s(2k,2)`, `b = s(2k,3)`. The rule gives `s(2k+1,1) = rho_k OR a`, `s(2k+1,2) = rho_k XOR (a OR b)`, and `rho_(k+1) = 1 XOR ((rho_k OR a) OR (rho_k XOR (a OR b)))`. If `rho_k = 1` the inner OR is 1 and `rho_(k+1) = 0`; if `rho_k = 0` it is `a OR b`. Hence

    rho_(k+1) = [ s(2k,1) = s(2k,2) = s(2k,3) = 0 ].

So `rho` records exactly the even times at which the three cells nearest the pin are empty, and `11` is forbidden. Odd-time values are `tau_(2k+1) = rho_k OR s(2k,2)`.

**Step 2 (U). OR-masked reading.** `tau_(t+1) = pin(t) XOR s(t,2)` when `tau_t = 0`, and `tau_(t+1) = 1 - pin(t)` when `tau_t = 1`. The trace is a function of `tau_0` and the column-two bits at the zero times of column one; column two at its own zero times is read from column three, and so on. This is the whole content of "OR masking", and alone it gives only Step 3: each level of the regress has its own free bits and the regress does not terminate.

**Step 3 (U from C). Gap-alphabet bound.** With `11` and `00000` forbidden, every word of `R` is a factor of a concatenation of the blocks `10, 100, 1000, 10000`. The growth rate `lambda` of that block language satisfies `lambda^5 = lambda^3 + lambda^2 + lambda + 1`, `lambda = 1.5342`, so `h(R) <= log2 lambda = 0.6174` bits per symbol, the archive's `log2 lambda_5` (C). The local rate at `m = 60` is `0.130` bits.

**Step 4 (U). Wall lemma: an alternating block is a perfect leftward insulator.** Let `[q,p]` be an alternating block at time `t`. Interior cells see neighbours `(0,1,0)` or `(1,0,1)` and are fixed by the rule; cell `p` has left neighbour 0 and value 1, so `s(t+1,p) = 0 XOR (1 OR x) = 1` for either `x = s(t,p+1)`; cell `q` and every cell left of it are updated from cells `<= p`. Hence `[q+1,p]` is an alternating block at `t+1` and no cell `<= p` at time `t+1` depends on any cell `> p` at time `t`. By induction, as long as the block has not been consumed, nothing to its right influences column one. The block can only be shortened from the left, at most one cell per step, and only by the pin-driven pattern.

**Step 5 (U). No wall survives.** Suppose the block `[q,p]` is intact at all times `t >= t0` with the same `q`. Then `s(t+1,q) = s(t,q-1) XOR 1` (the OR term is 1 whether the block has length 1 or more), so `s(t,q-1)` is constant for `t >= t0`; that constant is `NOT s(q)`, so `s(q-1) OR s(q) = 1` and `s(t,q-2)` is constant; inductively every cell `1..q-1` is constant for `t >= t0`. Then `s(t+1,1) = pin(t) XOR (s(t,1) OR s(t,2))` alternates while `s(t,1)` is constant, a contradiction (if `q = 1` the same line applies to cell 1 directly). So the left end `q_t`, which is non-decreasing by Step 4, is not eventually constant, and the block is consumed in finite time. Corollary: no trace is eventually periodic by insulation; the period-2, 3, 5, 7 words in `R_60` and the vacuum's period-7 stretch `k = 2..154` (both C) are transients or non-insulating regimes.

**Step 6 (U). Short-witness reformulation.** For `w in R_m` let `d(w)` be the least `d` such that some seed supported on cells `1..d` realises `w`; `d(w) <= 2m - 1`. Since `w` is a function of a `d(w)`-bit string, `|R_m| <= 2^(D(m)+1)` with `D(m) = max_w d(w)`. Hence

    (W)  D(m) = o(m)   implies   h(R) = 0,

and conversely `h(R) > 0` implies `D(m) >= h(R) m - 1` for large `m`. (W) says a far part of a seed never does anything to the first `m` trace symbols that a narrow seed could not do.

**Step 7 (CONJ). The mechanism.** (W) holds because the pin-driven layer is an *effective* insulator: by Step 1 the boundary triple empties at every `rho`-one, and between ones (at most four `rho`-steps, Step 3) the layer's own pattern, not the far seed, decides whether the next reading (Step 2) is open. Far bits arrive only through zero channels of a pattern the near seed already controls, so whatever collision pattern a far seed induces, a near seed induces directly. With `D(m) = O(m^beta)`, `beta < 1`, the count is at most `2^(O(m^beta))` times the ways to place the arrivals, `exp(O(m^beta log m))`, a stretched exponential, the form the archive's fits cannot separate from `0.03`-`0.04` bits (C, `RESULTS-R-EXACT-GROWTH.md`).

## Where it fails

Step 7 is the weakest step; it is a gap with a proof sketch around it. Three facts stand against it.

1. Static insulation is impossible (Step 5). Any insulation must be dynamical: a periodic regime of the layer whose zeros never line up into a leftward channel. Nothing in Steps 1-6 constrains the layer's regime.
2. The vacuum's own trace breaks at `k = 154` (C). The empty seed has no far part, and still a leftward-moving signal from the layer's chaotic front reaches column one. The layer transports information leftward at a positive rate for at least one seed, so the regime the mechanism needs is not the layer's generic state.
3. The "near seed mimics the far seed" clause is a leftward controllability statement for Rule 30. Rightward control is free (left-permutivity, which is why the two-sided column trace is the full shift); leftward control is what the OR gate denies. Proving it means controlling the states a Rule 30 collision leaves near the boundary, i.e. the chaotic region, and nothing in the archive controls that region.

The `h(R) > 0` direction fails for mirror reasons. Free concatenation of trace blocks needs a state reset between blocks. The only exact leftward barrier is the alternating block (Step 4), and it is transient (Step 5); the 000 event of Step 1 resets three cells, not the tail. Interleaving two seeds far apart is not enough: the far seed's first possible influence is at the light-cone time, realised only if the anti-diagonal between it and column one is all zeros, and that anti-diagonal lies in the pin-driven pattern, which is chaotic (C, vacuum break). A wall in between fixes *when* the far influence can begin (delay at least the wall length after first contact, Step 4) but not *what* arrives, and the wall's consumption schedule depends on the same chaotic pattern. Injectivity cannot recover distinctness: `|R_13| = 156` from `2^25` light-cone seeds (C).

What would move Step 7 without a theorem: compute `D(m)` from the `m60` record, one SAT query per word with cells `> d` assumed zero, `d` bisected. `D(60)` near 119 kills (W) at these lengths; `D(m)` growing like `m^beta` with `beta` well below 1 on `m = 20..60` would be the first evidence for the form the fits favour, and would give the theorem a target: a pushing lemma that shortens any witness by a bounded amount per boundary-triple emptying.

## What is actually proved

- U: `rho_(k+1) = [s(2k,1..3) = 000]`; `11` forbidden; `tau_(2k+1) = rho_k OR s(2k,2)` (Step 1).
- U: an alternating block with right end 1 blocks all leftward influence past it and is shortened only from the left, at most one cell per step (Step 4).
- U: no alternating block survives forever under the pin; every one is consumed in finite time (Step 5).
- U: `h(R) <= 0.6174` bits by the block-language derivation (Step 3); `h(R) = 0` iff `D(m) = o(m)`, up to the one-sided constants of Step 6.
- Nothing about the value of `h(R)`. Step 7 is CONJ, the fits cannot separate zero from `0.04` bits (C), and the only rigorous handle found, the alternating wall, is proved transient and cannot be the mechanism.
