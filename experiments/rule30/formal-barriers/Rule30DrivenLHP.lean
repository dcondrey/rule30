import Std.Tactic

/-!
Kernel-checked driven left half-plane theorem for Rule 30.

Rule 30 is `f a b d = a XOR (b OR d)`, applied as
`s(t+1,x) = f (s(t,x-1)) (s(t,x)) (s(t,x+1))`. The driven left half-plane
`LHP_y(c)` (definition D2 of
`../p1-period2-invariant/uc/r1-r1zero-prove-driven-lhp-column-minus-one-aperiodic-direct/PROOF.md`)
is the unique `s` on times `t ≥ 0` and cells `x ≤ 0` with `s(0,x) = y_x` for
`x ≤ -1`, `s(t,0) = c_t`, and Rule 30 at every cell `x ≤ -1`.

Indexing. `lhp y c t n` is `s(t, -n)`: index `n` is cell `-n`. Index `0` is
column 0 and always reads the drive, `lhp y c t 0 = c t`; index `1` is column
`-1`. The initial row is `y n = y_{-n}` for `n ≥ 1`; `y 0` is never read
(cell 0 at time 0 is `c 0`). At index `n + 1` the left neighbour is index
`n + 2` and the right neighbour is index `n`.

`driven_lhp_column_minus_one_not_eventually_periodic` (sections 0 and 3 of
PROOF.md): if `y` has finite support, `c` is eventually periodic with some
period `p ≥ 1`, and (N) some `y_n = 1` (`n ≥ 1`) or some `c_t = 1`, then
column `-1` has no eventual period `q ≥ 1`.

The proof follows PROOF.md:
* `inverse_step` is the inverse rule I1 in this indexing;
* `edge_exists` and `edge_moves` are Lemma A (moving edge): some time `t0`
  has a one at index `e0` (the leftmost one, cell `-e0`) with zeros at every
  larger index, and that edge advances one index per step forever. Instead
  of PROOF.md's two-case choice of a minimal `t0`, `edge_exists` takes any
  time whose row, drive cell included, holds a one ((N) supplies it) and the
  last one of that finitely supported row;
* `columns_periodic` is Lemma B: if columns `0` and `-1` share the period
  `P` from `T`, every column does, by induction with the inverse rule;
* the contradiction compares the edge at `t0 + T` and `t0 + T + P` at index
  `e0 + T + P`.

No `sorry`, `native_decide`, added axiom or imported certificate.
-/

namespace Rule30DrivenLHP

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

/-- Rows keep finite support. -/
theorem finite_support (y c : Nat → Bool) (hy : ∃ M, ∀ n, M ≤ n → y n = false) :
    ∀ t, ∃ M, ∀ n, M ≤ n → lhp y c t n = false := by
  intro t
  induction t with
  | zero =>
    obtain ⟨M, hM⟩ := hy
    refine ⟨M + 1, fun n hn => ?_⟩
    obtain ⟨m, rfl⟩ : ∃ m, n = m + 1 := ⟨n - 1, by omega⟩
    exact hM (m + 1) (by omega)
  | succ t ih =>
    obtain ⟨M, hM⟩ := ih
    refine ⟨M + 1, fun n hn => ?_⟩
    obtain ⟨m, rfl⟩ : ∃ m, n = m + 1 := ⟨n - 1, by omega⟩
    rw [lhp_succ_succ, hM (m + 2) (by omega), hM (m + 1) (by omega), hM m (by omega)]
    rfl

/-- A finitely supported row with a one has a last one. -/
theorem last_one (row : Nat → Bool) (M : Nat) (hM : ∀ n, M ≤ n → row n = false)
    (n0 : Nat) (h : row n0 = true) : ∃ e, row e = true ∧ ∀ n, e < n → row n = false := by
  induction M with
  | zero =>
    rw [hM n0 (Nat.zero_le _)] at h
    exact absurd h (by decide)
  | succ M ih =>
    cases hr : row M with
    | true => exact ⟨M, hr, fun n hn => hM n (by omega)⟩
    | false =>
      apply ih
      intro n hn
      by_cases he : n = M
      · rw [he]
        exact hr
      · exact hM n (by omega)

/-- Lemma A, start: under (N) some row has a one with only zeros beyond it. -/
theorem edge_exists (y c : Nat → Bool) (hy : ∃ M, ∀ n, M ≤ n → y n = false)
    (hN : (∃ n, 1 ≤ n ∧ y n = true) ∨ (∃ t, c t = true)) :
    ∃ t0 e0, lhp y c t0 e0 = true ∧ ∀ n, e0 < n → lhp y c t0 n = false := by
  obtain ⟨t, n0, h⟩ : ∃ t n0, lhp y c t n0 = true := by
    rcases hN with ⟨n, hn, hyn⟩ | ⟨t, hct⟩
    · obtain ⟨m, rfl⟩ : ∃ m, n = m + 1 := ⟨n - 1, by omega⟩
      exact ⟨0, m + 1, hyn⟩
    · exact ⟨t, 0, by rw [lhp_col_zero]; exact hct⟩
  obtain ⟨M, hM⟩ := finite_support y c hy t
  obtain ⟨e, he, hz⟩ := last_one (lhp y c t) M hM n0 h
  exact ⟨t, e, he, hz⟩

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

/-- Lemma B: two adjacent periodic columns `0` and `-1` make every column periodic. -/
theorem columns_periodic (y c : Nat → Bool) (P T : Nat)
    (h0 : ∀ t, T ≤ t → lhp y c (t + P) 0 = lhp y c t 0)
    (h1 : ∀ t, T ≤ t → lhp y c (t + P) 1 = lhp y c t 1) :
    ∀ n t, T ≤ t → lhp y c (t + P) n = lhp y c t n := by
  have pair : ∀ n, (∀ t, T ≤ t → lhp y c (t + P) n = lhp y c t n) ∧
      (∀ t, T ≤ t → lhp y c (t + P) (n + 1) = lhp y c t (n + 1)) := by
    intro n
    induction n with
    | zero => exact ⟨h0, h1⟩
    | succ n ih =>
      obtain ⟨hA, hB⟩ := ih
      refine ⟨hB, fun t ht => ?_⟩
      show lhp y c (t + P) (n + 2) = lhp y c t (n + 2)
      have e : t + P + 1 = (t + 1) + P := by omega
      rw [inverse_step y c (t + P) n, inverse_step y c t n, e, hB (t + 1) (by omega),
        hB t ht, hA t ht]
  exact fun n => (pair n).1

/-- Iterating an eventual period. -/
theorem iterate_period (u : Nat → Bool) (p t0 : Nat) (h : ∀ t, t0 ≤ t → u (t + p) = u t) :
    ∀ k t, t0 ≤ t → u (t + k * p) = u t := by
  intro k
  induction k with
  | zero => intro t _; simp
  | succ k ih =>
    intro t ht
    have e : t + (k + 1) * p = (t + k * p) + p := by
      rw [Nat.succ_mul]
      generalize k * p = m
      omega
    have hle : t0 ≤ t + k * p := Nat.le_trans ht (Nat.le_add_right _ _)
    rw [e, h _ hle, ih t ht]

/-- The driven left half-plane theorem. -/
theorem driven_lhp_column_minus_one_not_eventually_periodic (y c : Nat → Bool)
    (hy : ∃ M, ∀ n, M ≤ n → y n = false)
    (hc : ∃ p, 1 ≤ p ∧ ∃ t0, ∀ t, t0 ≤ t → c (t + p) = c t)
    (hN : (∃ n, 1 ≤ n ∧ y n = true) ∨ (∃ t, c t = true)) :
    ¬ ∃ q, 1 ≤ q ∧ ∃ t1, ∀ t, t1 ≤ t → lhp y c (t + q) 1 = lhp y c t 1 := by
  rintro ⟨q, hq, t1, hl⟩
  obtain ⟨p, hp, t0', hcp⟩ := hc
  have hPpos : 1 ≤ p * q := Nat.mul_le_mul hp hq
  have h0 : ∀ t, t0' + t1 ≤ t → lhp y c (t + p * q) 0 = lhp y c t 0 := by
    intro t ht
    rw [lhp_col_zero, lhp_col_zero]
    rw [Nat.mul_comm]
    exact iterate_period c p t0' hcp q t (by omega)
  have h1 : ∀ t, t0' + t1 ≤ t → lhp y c (t + p * q) 1 = lhp y c t 1 := fun t ht =>
    iterate_period (fun t => lhp y c t 1) q t1 hl p t (by omega)
  have hall := columns_periodic y c (p * q) (t0' + t1) h0 h1
  generalize p * q = P at hPpos hall
  generalize t0' + t1 = T at hall
  obtain ⟨t0, e0, he1, he0⟩ := edge_exists y c hy hN
  have hA := edge_moves y c t0 e0 he1 he0
  have hz := (hA T).2 (e0 + (T + P)) (by omega)
  have ho := (hA (T + P)).1
  have hper := hall (e0 + (T + P)) (t0 + T) (by omega)
  have e : t0 + T + P = t0 + (T + P) := by omega
  rw [e, ho, hz] at hper
  exact absurd hper (by decide)

end Rule30DrivenLHP
