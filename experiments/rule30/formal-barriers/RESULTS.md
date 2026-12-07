# Four steps of the period chain, kernel-checked: the shift lemma, the pin identity, the driven left half-plane theorem, and the Rule 90 control

Dated 2026-10-02. Lean 4.33.1 (pinned by `lean-toolchain` here, the same version as the
repository root), core plus `Std.Tactic`, no Mathlib. Each file is self-contained and is
checked by a bare `lean <file>`; the outputs are the empty files `replay-<file>.txt`. No file
contains `sorry`, `native_decide`, an added axiom, an `instance` or a `notation` outside
comments. `#print axioms` reports only `propext` and `Quot.sound`, plus `Classical.choice`
for two Rule 90 theorems through core tactics; none depends on `sorryAx`. Each Lean file
has a Python check beside it (`check_*.py`, log `check_*.log`) that tests its statements
numerically under the file's own indexing, so a statement was never proved before it was
tested.

## The four files

**The shift lemma is kernel-checked.** `Rule30ShiftLemma.lean` defines the driven right
half-line `hl c R t i` (index `i` is cell `i + 1`, column 0 the drive `c`) and proves the
semigroup identity `hl c R (s + t) i = hl (fun u => c (s + u)) (hl c R s) t i` and

    shift_lemma : (∀ u, c (u + p) = c u) → (∀ R, hl c R T 0 = v) → ∀ R k, hl c R (T + k * p) 0 = v.

This is the step that turns one exact cone at one depth into an all-time certificate,
`r30-dhs-shift-lemma-single-depth-certificate`, on which the exclusion of 80 residual words
rests. The cones themselves are finite computations checked elsewhere; what is
machine-checked here is the passage from the cone to every later time.

**The pin identity and the inverse rule are kernel-checked.** `Rule30PinIdentity.lean`
proves, for all Booleans, that `c' = l XOR (c OR r)` gives `l = NOT c'` when `c = 1` and
`r = c' XOR l` when `c = 0`; that conversely every `(c, c', l)` obeying the first
condition admits an `r`; and the inverse rule `a = f(a, b, d) XOR (b OR d)`. These are the
local identities behind `r30-gap-pin-biconditional-eventually-periodic` and every left
completion used in `../finite-row-sustain/` and `../left-pin-forcing/`.

**The driven left half-plane theorem is kernel-checked.** `Rule30DrivenLHP.lean` proves
`c4526cb8dfb7eb13` in full:

    driven_lhp_column_minus_one_not_eventually_periodic (y c : Nat → Bool)
      (hy : ∃ M, ∀ n, M ≤ n → y n = false)
      (hc : ∃ p, 1 ≤ p ∧ ∃ t0, ∀ t, t0 ≤ t → c (t + p) = c t)
      (hN : (∃ n, 1 ≤ n ∧ y n = true) ∨ (∃ t, c t = true)) :
      ¬ ∃ q, 1 ≤ q ∧ ∃ t1, ∀ t, t1 ≤ t → lhp y c (t + q) 1 = lhp y c t 1

with `lhp y c t n` the cell `s(t, -n)`. It goes through the moving left edge (Lemma A,
`edge_exists`, `edge_moves`) and the leftward propagation of two adjacent periodic columns
(Lemma B, `columns_periodic`), as in the written proof. The one change is that the edge is
started at any time whose row holds a one, rather than at the minimal one; the docstring
records it. This theorem is the only ingredient of the per-word chain with dynamical
content, so the chain from "the right half settles" to "the word is excluded" now has its
left half machine-checked.

**Rule 90 shares both properties and fails P1.** `Rule90CentreZero.lean` proves for Rule 90
from a single cell the left permutivity `a = g(a, b, d) XOR d`, the advancing left edge
(`r90 t (-t) = true`, zero further left), the symmetry `r90 t x = r90 t (-x)`, and from it
that the centre is `false` at every `t >= 1`. So the lone-seed centre column of Rule 90 is
eventually periodic although Rule 90 has left permutivity and the advancing edge. A proof of
P1 can therefore not use only those two properties, as `c4526cb8dfb7eb13` does: it must use
something Rule 90 lacks, which in this chain is the OR of the pin.

## The rate of the left half-plane theorem, and what it buys with the census

**A periodic stretch of column -1 is shorter than its start time plus the width.**
`Rule30DrivenLHPRate.lean` (added 2026-10-02, same toolchain, empty replay, axioms `propext`
and `Quot.sound` only) proves

    column_one_period_window_bound (y c : Nat → Bool) (P W T L : Nat)
      (hP : 1 ≤ P) (hc : ∀ t, c (t + P) = c t)
      (hW : 1 ≤ W) (hyW : y W = true) (hy : ∀ n, W < n → y n = false)
      (h1 : ∀ t, T ≤ t → t < T + L → lhp y c (t + P) 1 = lhp y c t 1) :
      L + 1 ≤ T + P + W

through a windowed Lemma B, `window_columns_periodic`: periodicity of columns 0 and -1 on a
window spreads to column `-n` on a window shorter by `n`, until it meets the moving edge. The
bound is tight: `check_rate.py` and an independent test of 40,080 random cases both attain
`L + 1 = T + P + W`. It turns the qualitative theorem, column -1 is never eventually
periodic, into a rate: a stretch of column -1 that repeats with the drive's period cannot
outlast its own start time plus the width of the left part.

**With the census it excludes rows far wider than any search reached.** In a finite row whose
centre column equals the drive `c` on `[0, H]`, column -1 at a zero time is
`c(t+1) XOR x_1(t)` and at a one-time is `NOT c(t+1)`, so a stretch on which column 1 of the
right half repeats with period 8 is a stretch on which column -1 does. The exhaustive census
of `../periodic-orbits/` (horizon 3000, drive phase 0) shows that every right part of width at
most `W_R` has `x_1(t+8) = x_1(t)` for every `t` from one past the recorded maximum settling
time `m` to 2991. With `T = m + 1` and `L = 2992 - T` the lemma forbids every nonzero left part
of width `W_L <= 2984 - 2T`. Hence, computed by `../periodic-orbits/rate_corollary.py`:

| Drive (phase 0) | right part | left part | `m` |
|---|---:|---:|---:|
| `0111` | at most 27 cells | 1 to 1,016 cells | 983 |
| `0001` | at most 24 cells | 1 to 716 cells | 1,133 |
| `0011` | at most 14 cells | 1 to 318 cells | 1,332 |

no finite row with those parts keeps its centre column equal to the drive on `[0, 3000]`.
The two-sided searches of `../finite-row-sustain/` reached half-width 130; the left part here
reaches 1,016. The statement rests on the kernel-checked lemma and on the census as an exact
computation, whose maxima the periodic-orbits verifier re-derives. It is not a step toward
every width: the census horizon fixes how wide a left part the stretch can beat, and a right
part that settles late, as at `0011` past width 14, needs a longer horizon.

## Reproduction

```sh
cd experiments/rule30/formal-barriers
for f in Rule30ShiftLemma Rule90CentreZero Rule30PinIdentity Rule30DrivenLHP Rule30DrivenLHPRate; do
  lean $f.lean > replay-$f.txt; done          # every replay file must be empty
for f in check_*.py; do uv run python $f; done
```
