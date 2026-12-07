# Period two: what the cataloged exclusion proofs consume at the alternating centre

2026-12-06. Analytical reading of three cataloged proofs against the centre word `01`, with one consistency check
(section 2) and a Lean formalization of the core statements (section 5). No survival computation was run.

Setting. The centre is `c(t) = (t + f) mod 2`, `f` in {0, 1}. The zero-phase trace of column 1 is
`h(s) = x_1(2s + f)`. In a configuration whose centre column equals `c`, the pin identity (`r30-lean-pin-identity`)
gives `x_(-1)(t) = 1` at one-times and `x_(-1)(2s + f) = 1 XOR h(s)` at zero-times. A finite configuration has left
part `y` with leftmost one at `-W`. The empty left part becomes nonempty within two steps, which shifts the phase.

## 1. Step (c) consumes one overlap of large excess

**Step (c) at the drive 01 is an excess bound on h.** The per-word exclusions through
`r30-dhs-per-word-exclusion-general-period` run (a) right forcing, (b) eventually periodic column -1, (c) a
contradiction with a finite left row, `c4526cb8dfb7eb13`. Its rate form `r30-lean-driven-lhp-rate` (kernel-checked)
states:

- `c` is `P`-periodic, the leftmost one of `y` is at `-W` with `W >= 1`, and column -1 satisfies `l(t + P) = l(t)`
  on `[T, T + L)`;
- then `L + 1 <= T + P + W`.

The proof uses periodicity only on that window.

At the drive 01 take `P = 2Q`. A factor `h[sigma, sigma + n)` with period `Q` and `n = m + Q` makes `l` `2Q`-periodic
on `[2 sigma + f, 2 sigma + f + 2m)`: at zero-times through `h`, and at one-times because both values are 1. The rate
bound gives `2m + 1 <= 2 sigma + f + 2Q + W`. So every finite configuration with nonzero left part of width `W` and
centre `c` for all `t >= 0` satisfies

    n - 2Q <= sigma + floor((W + f - 1) / 2)    for every factor of h at sample sigma with period Q.

The left part of the inequality is the excess of the overlap. The bound is conservative: starting the window one step
earlier improves it by 1 when `2 sigma + f >= 1`. Tightness at the alternating centre was not examined.

This is the period-two instance of the same pin-identity reading that `r30-po-rate-census-wide-left-exclusion`
applies at period four. Eventual periodicity of `h` is one way to supply an overlap that breaks the bound, but the
proof needs only one overlap whose excess exceeds `sigma + floor((W + f - 1) / 2)`. The required excess grows with
the width and with the sample.

The bound cannot be weakened to a shift-invariant hypothesis without restating the open lemma. Given `c`, a finite
left part is fixed by its column -1 prefix (`r30-dac-unique-left-completion`), and the zero exterior forces every
later bit of `l`. For a subshift `X` with no high-excess overlap, refuting "column -1 lies in `X`" is the claim
that no forced continuation of a prefix stays in `X` forever. That is mortality relative to `X`.

Open, not proved. It is not known whether the response language at 01 forces an overlap of excess above
`sigma + W/2` on every row: the frozen factors, the gap laws, or membership in the window-graph component A20 of
`r30-w01-a20-closed-component-reduction`. A20 has positive entropy. The conjecture that it contains points of bounded
excess rests on that alone. No point of bounded excess has been constructed and none has been checked.

## 2. Rule 90 control: the inverse rule, the moving edge and finite support cannot exclude zero entropy

**Under Rule 90 the driven column -1 is 2-automatic.** Let `y` be finite and `c` eventually periodic. Let `s` be the
driven left half-plane of Rule 90: column 0 equal to `c`, columns `<= -1` updated by
`s(t+1, x) = s(t, x-1) XOR s(t, x+1)`.

Column -1 is linear over F_2 in `(y, c)`:
`L(z) = sum_k y_k G_(-1,-k)(z) + z C(z) G_(-1,-1)(z)`.

- `G_(j,k)` counts, mod 2, the plus-or-minus-one paths from `k` to `j` that stay at or below -1.
- By reflection over the integers `G_(j,k) = P_(j-k) - P_(j+k)`, where `P_d` is the free path series. Mod 2,
  `P_d = rho^|d|`: the central binomial coefficients are even, and `rho`, the Catalan series
  `sum Cat_n z^(2n+1)` reduced mod 2, satisfies `z rho^2 + rho + z = 0`. Each `G_(j,k)` is algebraic over F_2(z).
- `C(z)` is rational.

`L` is therefore algebraic, and column -1 is 2-automatic (`r30-ext-christol-1980-algebraic-automatic`). It has linear
subword complexity and zero entropy. `c4526cb8dfb7eb13` holds verbatim for Rule 90, and `r30-lean-rule90-barrier`
checks the two properties it uses, so the column is not eventually periodic whenever `y != 0` or `c` has a one.

Consequence. An argument that uses only the inverse rule, the advancing edge and finite support also applies to
Rule 90, and there it would contradict a true column. No such argument can exclude column -1 from a zero-entropy
subshift. A step (c) stronger than the rate bound must use the OR.

Scope: Rule 90 has no one-time pins, so the control says nothing about positive-entropy targets, about the pinned
language at 01, or about A20.

Consistency check (`rule90_kernel.py`, `rule90_kernel.out`). Six random left parts of width 4 to 16 were run in both
phases with `N = 65,536` steps, counting the distinct kernel subsequences `a(2^k n + r)`, `k <= 8`, truncated to 256
terms.

- Rule 90: the count stops growing at 11 to 23 by `k = 6`.
- Rule 30: the count is the maximal 511 for every seed.

A prefix count is evidence of a finite kernel, not a proof of one. `check_rule90_formula.py`
(`check_rule90_formula.out`) checks the algebra itself: `P_d = rho^d` mod 2 for `d < 8`, and the formula for `L`
against direct simulation on 40 random `(y, f)` to 400 steps.

## 3. At 01 no single-value certificate exists at any depth

**At the drive 01 no zero residue is forced at any depth.** At period two the only zero residue is the whole trace
`h`. A single-value certificate at depth `T` asserts `x_1(T) = v` for every right row, finite or infinite. By the
shift lemma (`r30-dhs-shift-lemma-single-depth-certificate`) it then holds at `T + 2k` for every `k`, which makes `h`
eventually constant. Five equal values in a row are excluded on every right row from sample 0:
`00000` by `42631811e7474f41`, and `11` by the frozen factors (`r30-tpsn-gap-reformulation-of-frozen-factors`). So
every right row takes both values of `h` in every five consecutive samples, and no such certificate exists.

This makes the `0 / 1` period-two row of the forcing table in `../two-sided-pin-sieve/RESULTS.md` (cones to depth 200)
structural rather than a horizon effect. For `p >= 3` a zero residue is a proper subsequence of the zero-time trace,
and forcing it leaves the other residues free. The claim
covers single-value certificates on a zero residue only. These are what the shift lemma consumes, and what the
wall-entry certificates of `r30-uniform-21-wall-entry` and `r30-shorter-wall-necklace-thresholds` supply. All-row
statements of other shapes, such as the frozen factors, do hold at 01.

What remains is `r30-dhs-per-word-exclusion-general-period`, which needs RP01: every finite seed's trace on the zero
set is eventually periodic. RP01 has the following status:

| Component | Status |
|---|---|
| S and P5 | proved (`r30-w01-a20-closed-component-reduction`) |
| B20 and C20 | open, with the period-7 and period-2 seeds known by census only |
| A20 | open and unsupported (`r30-w01-response-periodicity-unsupported`) |

## 4. The doubling latch does not reach the lag-2 defect

**The doubling latch does not reach a finite left row under the alternating centre.** The doubling-latch lemma
(`45ee4323bf08e1b7`, with `2e28cacaa30504c6`) works in the moving frame `K(a)_i = a_(i-2) XOR (a_(i-1) OR a_i)`. Its
mechanism has five steps:

1. prefix autonomy;
2. one-bit maps that are constant, the identity or negation;
3. a doubling forces the OR partner to be zero at every phase;
4. the update `Y' = X OR Y` is monotone;
5. recurrence puts the latched one at time 0 against the zero exterior.

For a finite left row under `c`:

- Steps 1 to 4 apply only to the left-edge prefixes. A prefix `[0, j]` reads the drive only up to time `j - W`. After
  that it is autonomous, which gives the classical periodicity of the left diagonals and nothing at the centre.
- Step 5 fails. A periodic centre supplies no K-recurrence, because the centre is a different K index at every time.
  With an arbitrary right half there is also no downstream zero exterior.

The lag-2 defect `Delta(t) = x(t) XOR x(t+2)` does not fit steps 3 and 4.

- At zero-times `Delta_(-1)(2s + f) = h(s) XOR h(s+1)`, the `q = 2` case of `r30-bw-matched-halves-transport-gap`.
  This is 1 at least once in every four consecutive zero-times on every right row: four zeros would make five equal
  values of `h`, which section 3 excludes. The partner zero that step 3 needs at every phase is absent.
- `Delta_x(t+1) = Delta_(x-1)(t) XOR B`. With background `(a, b) = (x_x(t), x_(x+1)(t))` and `d = Delta`, the term
  `B` is:

| Background | `B` |
|---|---|
| `(0, 0)` | `d_x OR d_(x+1)` |
| `(0, 1)` | `(NOT d_x) AND d_(x+1)` |
| `(1, *)`, `d_x = 0` | `0` (the latch of `9d4433eb486996b2`, shared with Rule 210) |
| `(1, *)`, `d_x = 1` | `NOT (b XOR d_(x+1))` |

  The monotone form of step 4 holds only cell by cell on a `00` background. At a fixed coordinate it persists only
  outside the support, where it reproduces the speed-1 left edge.
- The only column of `Delta` that is identically zero is the centre. Step 4 needs the zero cell as an XOR input. The
  centre is the XOR input of column 1 only, so the collapse it produces lies in the right half.

## 5. Kernel-checked parts

`Rule30Period2Anatomy.lean` (2026-12-06) is self-contained core Lean 4.33.1, pinned by `lean-toolchain` here, and
also checks under 4.35.0. A bare `lean Rule30Period2Anatomy.lean` checks it, with empty output
(`replay-Rule30Period2Anatomy.txt`). The file contains no `sorry`, `native_decide`, added axiom, `instance` or
`notation`. `#print axioms` on each of its 19 headline theorems (`axioms-Rule30Period2Anatomy.txt`) reports at most
`propext` and `Quot.sound`. `check_lean_statements.py` (`check_lean_statements.out`) tests every statement
numerically in the file's own indexing.

Indexing. `ev : Nat → Int → Bool` is a two-sided Rule 30 space-time diagram, `alt fph t = (t + fph) mod 2` is the
alternating centre, and `h(s) = ev(2s + fph, 1)`. `left_eq_lhp` identifies the left half of a diagram with the driven
left half-plane of its centre column.

**The excess bound at 01 is kernel-checked.** `excess_bound_at_01`: in a Rule 30 diagram whose centre equals
`alt fph` up to time `2 (sigma + n) + fph` and whose left part has its leftmost one at `-W` with `W >= 1`, a factor
`h[sigma, sigma + n)` with period `Q >= 1` has `n <= 2Q + sigma + floor((W + fph - 1) / 2)`.

- The centre has to alternate only up to the end of the factor, not for every `t`, so the bound applies at finite
  horizons.
- The proof applies `column_one_period_window_bound` through the pin identity (`left_at_zero_time`,
  `left_at_one_time`). That theorem is the rate bound of `r30-lean-driven-lhp-rate`, with the drive periodic only
  on the window.
- The numerical check found no violation in 42,626 factor cases on finite configurations (`W <= 6`, right part up to
  9 cells), and no case attained the bound.

**The driven left half-plane theorem holds for every left-permutive rule with a moving edge, Rule 90 included.**
`driven_lhp_not_eventually_periodic` proves `c4526cb8dfb7eb13` for every rule `a XOR phi(b, d)` with
`phi(0, 0) = 0` and `phi(0, 1) = 1`. `column_one_period_window_bound` gives the rate for the same rules.

- `rule90_column_one_not_eventually_periodic` instantiates the theorem at Rule 90 (`phi(b, d) = d`), and
  `rule30_column_one_not_eventually_periodic` at Rule 30.
- `rule90_lhp_linear` shows that the Rule 90 half-plane is linear over F_2 in `(y, c)`.

Not formalized: the path-count formula for `L(z)`, its algebraicity, and the 2-automaticity through Christol's
theorem (section 2).

**No single-value certificate at 01 is kernel-checked.** On the driven right half-line under the alternating drive,
for every right row, finite or infinite:

- a one at a zero-time is followed by a zero at the next (`no_eleven`);
- five successive zero-time values of `x_1` are never all zero (`no_five_zeros`). This is `42631811e7474f41`,
  reduced by locality to a finite check over the nine cells that the fifth value reads;
- so `h` takes both values in every five consecutive samples (`hl_both_values_in_five`);
- for every zero-time `T` and value `v`, some right row has `x_1(T) != v` (`no_single_value_certificate`, through
  `shift_lemma`).

**The lag-two defect update and its table are kernel-checked.** `delta_update` proves
`Delta_x(t + 1) = Delta_(x-1)(t) XOR B` with `B = (a OR b) XOR ((a XOR d_x) OR (b XOR d_(x+1)))`, and `B_00`,
`B_01`, `B_1_0` and `B_1_1` prove the four rows of the table in section 4.

- At column -1 and a zero-time, `Delta_(-1) = h(s) XOR h(s + 1)` (`delta_left_at_zero_time`).
- On a diagram whose centre alternates up to time `2 (s + 4) + fph + 1`, `Delta_(-1)` is 1 at least once among the
  four zero-times `2 (s + j) + fph`, `j < 4` (`delta_one_in_every_four`).

Which steps of the doubling latch apply at 01 remains the reading of section 4, not a theorem.

## Reproduction

From this directory, with the standard library only:

- `python3 rule90_kernel.py 16 8 6` (about 7 s) reproduces `rule90_kernel.out`;
- `python3 check_rule90_formula.py` (under a second) reproduces `check_rule90_formula.out`;
- `lean Rule30Period2Anatomy.lean` (Lean 4.33.1, about 3 s) prints nothing, as `replay-Rule30Period2Anatomy.txt`
  records. Appending `#print axioms Rule30Period2Anatomy.<name>` for each theorem listed in
  `axioms-Rule30Period2Anatomy.txt` to a copy reproduces that file;
- `python3 check_lean_statements.py` (about a minute) reproduces `check_lean_statements.out`.

Every other statement here is derived from the cited records.
