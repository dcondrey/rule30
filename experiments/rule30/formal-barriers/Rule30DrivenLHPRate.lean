import Std.Tactic

/-!
Kernel-checked quantitative form of Lemma B for the Rule 30 driven left
half-plane: a window of column `-1` periodicity has bounded length.

Definitions `f`, `lhp`, `lhp_col_zero`, `lhp_succ_succ`, `inverse_step` and
`edge_moves` are copied verbatim from `Rule30DrivenLHP.lean` (same indexing:
`lhp y c t n = s(t, -n)`, index `0` is the drive `c`, `y n` is the initial
value at index `n ≥ 1`).

`column_one_period_window_bound`: let `P ≥ 1`, `c` be `P`-periodic from time
`0`, and `y W = true` with `W ≥ 1` and `y n = false` for `n > W`. If column `-1`
satisfies `s(t+P,-1) = s(t,-1)` for every `t` with `T ≤ t < T + L`, then
`L + 1 ≤ T + P + W`, i.e. `L ≤ T + P + W - 1`.

Proof: `window_columns_periodic` (windowed Lemma B) gives
`s(t+P,-k) = s(t,-k)` whenever `T ≤ t` and `t + k ≤ T + L`, the window
shrinking by one per column through the inverse rule; `edge_moves` from the
edge at index `W` at time `0` makes index `k = T + P + W` false at time `T`
and true at time `T + P`, which contradicts the windowed period once `k ≤ L`.

No `sorry`, `native_decide`, added axiom or imported certificate.
-/

namespace Rule30DrivenLHPRate

/-- Rule 30 local rule. -/
def f (a b d : Bool) : Bool := xor a (b || d)

/-- Driven left half-plane: `lhp y c t n = s(t, -n)`. -/
def lhp (y c : Nat → Bool) : Nat → Nat → Bool
  | t, 0 => c t
  | 0, n + 1 => y (n + 1)
  | t + 1, n + 1 => f (lhp y c t (n + 2)) (lhp y c t (n + 1)) (lhp y c t n)

theorem lhp_col_zero (y c : Nat → Bool) (t : Nat) : lhp y c t 0 = c t := by
  cases t <;> rfl

theorem lhp_succ_succ (y c : Nat → Bool) (t n : Nat) :
    lhp y c (t + 1) (n + 1) = f (lhp y c t (n + 2)) (lhp y c t (n + 1)) (lhp y c t n) := rfl

/-- Inverse rule I1: the left neighbour is recovered from the update. -/
theorem inverse_step (y c : Nat → Bool) (t n : Nat) :
    lhp y c t (n + 2) = xor (lhp y c (t + 1) (n + 1)) (lhp y c t (n + 1) || lhp y c t n) := by
  have key : ∀ a b d : Bool, a = xor (f a b d) (b || d) := by
    unfold f
    decide
  rw [lhp_succ_succ]
  exact key _ _ _

/-- Lemma A, step: the edge advances one cell to the left per step. -/
theorem edge_moves (y c : Nat → Bool) (t0 e0 : Nat)
    (h1 : lhp y c t0 e0 = true) (h0 : ∀ n, e0 < n → lhp y c t0 n = false) :
    ∀ k, lhp y c (t0 + k) (e0 + k) = true ∧ ∀ n, e0 + k < n → lhp y c (t0 + k) n = false := by
  intro k
  induction k with
  | zero => exact ⟨h1, h0⟩
  | succ k ih =>
    obtain ⟨ha, hb⟩ := ih
    show lhp y c ((t0 + k) + 1) ((e0 + k) + 1) = true ∧
      ∀ n, (e0 + k) + 1 < n → lhp y c ((t0 + k) + 1) n = false
    constructor
    · rw [lhp_succ_succ, hb (e0 + k + 2) (by omega), hb (e0 + k + 1) (by omega), ha]
      rfl
    · intro n hn
      obtain ⟨m, rfl⟩ : ∃ m, n = m + 1 := ⟨n - 1, by omega⟩
      rw [lhp_succ_succ, hb (m + 2) (by omega), hb (m + 1) (by omega), hb m (by omega)]
      rfl

/-- Windowed Lemma B: with `c` periodic and column `-1` periodic on `[T, T + L)`,
column `-k` is periodic at every `t ≥ T` with `t + k ≤ T + L`. -/
theorem window_columns_periodic (y c : Nat → Bool) (P T L : Nat)
    (hc : ∀ t, c (t + P) = c t)
    (h1 : ∀ t, T ≤ t → t < T + L → lhp y c (t + P) 1 = lhp y c t 1) :
    ∀ n t, T ≤ t → t + n ≤ T + L → lhp y c (t + P) n = lhp y c t n := by
  have pair : ∀ n,
      (∀ t, T ≤ t → t + n ≤ T + L → lhp y c (t + P) n = lhp y c t n) ∧
      (∀ t, T ≤ t → t + (n + 1) ≤ T + L → lhp y c (t + P) (n + 1) = lhp y c t (n + 1)) := by
    intro n
    induction n with
    | zero =>
      refine ⟨fun t _ _ => ?_, fun t ht hw => h1 t ht (by omega)⟩
      rw [lhp_col_zero, lhp_col_zero]
      exact hc t
    | succ n ih =>
      obtain ⟨hA, hB⟩ := ih
      refine ⟨hB, fun t ht hw => ?_⟩
      show lhp y c (t + P) (n + 2) = lhp y c t (n + 2)
      have e : t + P + 1 = (t + 1) + P := by omega
      rw [inverse_step y c (t + P) n, inverse_step y c t n, e, hB (t + 1) (by omega) (by omega),
        hB t ht (by omega), hA t ht (by omega)]
  exact fun n => (pair n).1

/-- Quantitative Lemma B with the moving edge: a window of column `-1`
periodicity starting at `T` has length at most `T + P + W - 1`. -/
theorem column_one_period_window_bound (y c : Nat → Bool) (P W T L : Nat)
    (hP : 1 ≤ P) (hc : ∀ t, c (t + P) = c t)
    (hW : 1 ≤ W) (hyW : y W = true) (hy : ∀ n, W < n → y n = false)
    (h1 : ∀ t, T ≤ t → t < T + L → lhp y c (t + P) 1 = lhp y c t 1) :
    L + 1 ≤ T + P + W := by
  apply Nat.gt_of_not_le
  intro hL
  have h0 : ∀ n, W < n → lhp y c 0 n = false := by
    intro n hn
    obtain ⟨m, rfl⟩ : ∃ m, n = m + 1 := ⟨n - 1, by omega⟩
    exact hy (m + 1) hn
  have hW0 : lhp y c 0 W = true := by
    obtain ⟨m, rfl⟩ : ∃ m, W = m + 1 := ⟨W - 1, by omega⟩
    exact hyW
  have hA := edge_moves y c 0 W hW0 h0
  have hz := (hA T).2 (W + (T + P)) (by omega)
  have ho := (hA (T + P)).1
  have hper := window_columns_periodic y c P T L hc h1 (W + (T + P)) T (Nat.le_refl _) (by omega)
  have e1 : 0 + T = T := by omega
  have e2 : 0 + (T + P) = T + P := by omega
  rw [e1] at hz
  rw [e2] at ho
  rw [ho, hz] at hper
  exact absurd hper (by decide)

end Rule30DrivenLHPRate
