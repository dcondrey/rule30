# Scope: termination of the period-three zero-tail duals through the integer signature

Date: 2026-09-29. Target node: `period3`. Directory: `experiments/rule30/tp3-termination-signature/`.

## Question

The period-three active core (`docs/rule30/RESULTS-other/RESULTS-period3-active-core.md`
sections 4-5) is semiconjugate, through the finite carry signature `S`, to the partial map
on nonnegative integers

    H_c(x) = (x >> 1) XOR (x OR (x << 1)) XOR c * (1 - low(x)),
    pin: c_t = 1  =>  low(x_t) = 1 - c_(t+1),

driven by the periodic centre word `c = (001)` or `(011)`. Record
`r30-controlled-signature-finite-image-entry` makes all-integer mortality under each
schedule and phase equivalent to finite-core mortality; records
`r30-tp3-001-four-branch-zero-tail-dual`, `r30-tp3-001-unconditional-residual-absorption`
and `1afc245729e6eb60` give the zero-tail duals whose termination is the open statement.
This directory asks whether the integer map itself has a provable escape mechanism.

1. Write the integer macro (three pinned `H_c` steps from phase 0) for `001` and `011`
   explicitly, and check that the number of accepted macros from `I(u) = S(J(u))` equals
   the zero-tail dual lifetime `tau(u)` for every word `u` over `{0,1,2}` of length at most 12.
2. Exhaustively compute the pinned lifetime of every start `x < 2^24` under both schedules
   and all three phases. Record the maximum lifetime `L(n)` over `x < 2^n` and test
   candidate descent measures on every accepted transition: bit length, highest set bit,
   popcount, number of one-blocks, 2-adic valuation of `x`, of `x+1`, of `x XOR (x>>1)`.
   Extend `L(n)` beyond the census by SAT (pysat) on the unrolled circuit.
3. Decide whether "the low bit must become zero within bit-length steps" is a theorem of
   `H_0`: compute the longest all-ones parity run from any `x < 2^n`, and the longest
   pinned survival relative to `n`, and compare with the finite-entry bound.
4. Run the same computations for the Rule 210 map
   `H'_c(x) = (x >> 1) XOR (NOT x AND (x << 1)) XOR c * (1 - low(x))`, whose pin is
   `c_t = 1 => low(x_t) = c_(t+1)`.

## Pre-registered outcomes

- (1) Success: exact equality of macro counts and dual lifetimes on all words through
  length 12 for both schedules, and equality of the one-step map with
  `period3_signature.signature_driven_step` on all `x < 2^16`. Any mismatch is a kill for
  the integer formulation used here and is recorded as such.
- (2) A measure is a candidate rank only if it is nonincreasing on every accepted
  transition for every `x < 2^24` and strictly decreases at least once in every window of
  bounded length. Bit length is expected to fail (it rises by one per step, signature-wall
  audit (9)). If no listed measure passes, the outcome is a refutation list, and the
  computed deliverable is `L(n)` with its growth rate; the conjecture
  `L(n) <= a*n + b` is recorded with the fitted `(a,b)` and is not a theorem.
- (3) Success would be a proof that every accepted orbit fails a pin by a time bounded in
  the bit length. Kill: an explicit family `x_n < 2^n` with lifetime `>= n + f(n)` for
  unbounded `f` makes any "escape within bit length" argument false as stated; the
  all-ones run census is then a negative result.
- (4) Control (admissibility test, `docs/rule30/REFERENCE/ATTACK-REFORMULATION.md` section
  1). The Rule 210 outcome to be recorded is whether an immortal finite integer exists
  under either period-three schedule. If Rule 210 has immortal orbits, a Rule 30 mortality
  proof must use (A) the absorbed value, (B) `F(1^Z)=0`, or (C) `11` creation, since the
  latch and the non-injective inverse are shared. If Rule 210 is also mortal, period-three
  core mortality is column-blind and a proof of it is support, not a closing step. The
  `x OR (x << 1)` term is the OR; the Rule 210 map replaces it by `NOT x AND (x << 1)`.

## Kill criteria and budget

Computation: `uv run --no-project python`, at most two processes, every run under a
timeout, total under three hours. The exhaustive census is vectorised; the SAT extension
stops at the first `n` whose maximum-lifetime search exceeds 300 seconds. A negative
result (no rank found, no proof) is the expected class and is written up as such.
