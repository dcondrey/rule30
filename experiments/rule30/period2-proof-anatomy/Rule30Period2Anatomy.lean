import Std.Tactic

/-!
Kernel-checked parts of `RESULTS.md` in this directory (the period-two proof anatomy).

Indexing.
* `lp φ a b d = a XOR φ b d` is a left-permutive rule with left neighbour `a`; Rule 30 is
  `φ = r30` (`b OR d`) and Rule 90 is `φ = r90` (`d`).
* `lhp φ y c t n` is the driven left half-plane, cell `s(t, -n)`, as in
  `../formal-barriers/Rule30DrivenLHP.lean`: index `0` is the drive `c`, `y n` the initial value at
  index `n ≥ 1`.
* `ev : Nat → Int → Bool` with `IsEvolution ev` is a two-sided Rule 30 space-time diagram.
* `hl c R t i` is the driven right half-line of `../formal-barriers/Rule30ShiftLemma.lean`, cell
  `i + 1` at time `t`; `step l r` is one step of a right row with left input `l`, and
  `S = step true ∘ step false` is the two steps from a zero-time to the next under the drive `01`.
* `alt fph t = decide ((t + fph) % 2 = 1)` is the alternating centre; its zero-times are
  `2 s + fph` and the zero-phase trace is `h(s) = x_1(2 s + fph)`.

Section 1 (`excess_bound_at_01`): in a Rule 30 diagram whose centre alternates up to time
`2 (σ + n) + fph`, whose left part has leftmost one at `-W`, a factor `h[σ, σ + n)` of period `Q`
has `n ≤ 2 Q + σ + (W + fph - 1) / 2`. It is the windowed rate bound
`column_one_period_window_bound` applied through the pin identity.

Section 2: the driven left half-plane theorem (`c4526cb8dfb7eb13`) and its rate hold for every
left-permutive rule with `φ false false = false` and `φ false true = true`, so for Rule 90 as well
(`rule90_column_one_not_eventually_periodic`). Column `-1` of Rule 90 is linear in `(y, c)`
(`rule90_lhp_linear`). The generating function, its algebraicity and Christol's theorem are not
formalized here.

Section 3: on every right row at a zero-time of the drive `01`, `h = 1` forces the next sample to `0`
(`no_eleven`) and five zero samples in a row are impossible (`no_five_zeros`), so `h` takes both
values in every five consecutive samples (`hl_both_values_in_five`) and no zero-time value is the
same on every right row (`no_single_value_certificate`, through the shift lemma).

Section 4: the lag-two defect `Δ_x(t) = x_x(t) XOR x_x(t + 2)` obeys
`Δ_x(t + 1) = Δ_(x-1)(t) XOR B` (`delta_update`) with the table `B_00`, `B_01`, `B_1_0`, `B_1_1`;
at column `-1` and a zero-time it is `h(s) XOR h(s + 1)` (`delta_left_at_zero_time`), and it is `1`
at least once in every four consecutive zero-times (`delta_one_in_every_four`).

No `sorry`, `native_decide`, added axiom or imported certificate.
-/

namespace Rule30Period2Anatomy

/-! ## Rules and the driven left half-plane -/

/-- A left-permutive local rule `a XOR φ b d`, `a` the left neighbour. -/
def lp (φ : Bool → Bool → Bool) (a b d : Bool) : Bool := xor a (φ b d)

/-- Rule 30: `φ b d = b OR d`. -/
def r30 (b d : Bool) : Bool := b || d

/-- Rule 90: `φ b d = d`. -/
def r90 (_b d : Bool) : Bool := d

/-- Driven left half-plane: `lhp φ y c t n = s(t, -n)`. -/
def lhp (φ : Bool → Bool → Bool) (y c : Nat → Bool) : Nat → Nat → Bool
  | t, 0 => c t
  | 0, n + 1 => y (n + 1)
  | t + 1, n + 1 => lp φ (lhp φ y c t (n + 2)) (lhp φ y c t (n + 1)) (lhp φ y c t n)

theorem lhp_col_zero (φ : Bool → Bool → Bool) (y c : Nat → Bool) (t : Nat) :
    lhp φ y c t 0 = c t := by
  cases t <;> rfl

theorem lhp_succ_succ (φ : Bool → Bool → Bool) (y c : Nat → Bool) (t n : Nat) :
    lhp φ y c (t + 1) (n + 1) =
      lp φ (lhp φ y c t (n + 2)) (lhp φ y c t (n + 1)) (lhp φ y c t n) := rfl

/-- Inverse rule: the left neighbour is recovered from the update. -/
theorem inverse_step (φ : Bool → Bool → Bool) (y c : Nat → Bool) (t n : Nat) :
    lhp φ y c t (n + 2) =
      xor (lhp φ y c (t + 1) (n + 1)) (φ (lhp φ y c t (n + 1)) (lhp φ y c t n)) := by
  have key : ∀ a x : Bool, a = xor (xor a x) x := by decide
  rw [lhp_succ_succ]
  exact key _ _

/-- Rows keep finite support. -/
theorem finite_support (φ : Bool → Bool → Bool) (h00 : φ false false = false)
    (y c : Nat → Bool) (hy : ∃ M, ∀ n, M ≤ n → y n = false) :
    ∀ t, ∃ M, ∀ n, M ≤ n → lhp φ y c t n = false := by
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
    show xor false (φ false false) = false
    rw [h00]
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

/-- Moving edge, start: some row has a one with only zeros beyond it. -/
theorem edge_exists (φ : Bool → Bool → Bool) (h00 : φ false false = false)
    (y c : Nat → Bool) (hy : ∃ M, ∀ n, M ≤ n → y n = false)
    (hN : (∃ n, 1 ≤ n ∧ y n = true) ∨ (∃ t, c t = true)) :
    ∃ t0 e0, lhp φ y c t0 e0 = true ∧ ∀ n, e0 < n → lhp φ y c t0 n = false := by
  obtain ⟨t, n0, h⟩ : ∃ t n0, lhp φ y c t n0 = true := by
    rcases hN with ⟨n, hn, hyn⟩ | ⟨t, hct⟩
    · obtain ⟨m, rfl⟩ : ∃ m, n = m + 1 := ⟨n - 1, by omega⟩
      exact ⟨0, m + 1, hyn⟩
    · exact ⟨t, 0, by rw [lhp_col_zero]; exact hct⟩
  obtain ⟨M, hM⟩ := finite_support φ h00 y c hy t
  obtain ⟨e, he, hz⟩ := last_one (lhp φ y c t) M hM n0 h
  exact ⟨t, e, he, hz⟩

/-- Moving edge, step: the edge advances one cell to the left per step. -/
theorem edge_moves (φ : Bool → Bool → Bool) (h00 : φ false false = false)
    (h01 : φ false true = true) (y c : Nat → Bool) (t0 e0 : Nat)
    (h1 : lhp φ y c t0 e0 = true) (h0 : ∀ n, e0 < n → lhp φ y c t0 n = false) :
    ∀ k, lhp φ y c (t0 + k) (e0 + k) = true ∧
      ∀ n, e0 + k < n → lhp φ y c (t0 + k) n = false := by
  intro k
  induction k with
  | zero => exact ⟨h1, h0⟩
  | succ k ih =>
    obtain ⟨ha, hb⟩ := ih
    show lhp φ y c ((t0 + k) + 1) ((e0 + k) + 1) = true ∧
      ∀ n, (e0 + k) + 1 < n → lhp φ y c ((t0 + k) + 1) n = false
    constructor
    · rw [lhp_succ_succ, hb (e0 + k + 2) (by omega), hb (e0 + k + 1) (by omega), ha]
      show xor false (φ false true) = true
      rw [h01]
      rfl
    · intro n hn
      obtain ⟨m, rfl⟩ : ∃ m, n = m + 1 := ⟨n - 1, by omega⟩
      rw [lhp_succ_succ, hb (m + 2) (by omega), hb (m + 1) (by omega), hb m (by omega)]
      show xor false (φ false false) = false
      rw [h00]
      rfl

/-- Two adjacent periodic columns `0` and `-1` make every column periodic. -/
theorem columns_periodic (φ : Bool → Bool → Bool) (y c : Nat → Bool) (P T : Nat)
    (h0 : ∀ t, T ≤ t → lhp φ y c (t + P) 0 = lhp φ y c t 0)
    (h1 : ∀ t, T ≤ t → lhp φ y c (t + P) 1 = lhp φ y c t 1) :
    ∀ n t, T ≤ t → lhp φ y c (t + P) n = lhp φ y c t n := by
  have pair : ∀ n, (∀ t, T ≤ t → lhp φ y c (t + P) n = lhp φ y c t n) ∧
      (∀ t, T ≤ t → lhp φ y c (t + P) (n + 1) = lhp φ y c t (n + 1)) := by
    intro n
    induction n with
    | zero => exact ⟨h0, h1⟩
    | succ n ih =>
      obtain ⟨hA, hB⟩ := ih
      refine ⟨hB, fun t ht => ?_⟩
      show lhp φ y c (t + P) (n + 2) = lhp φ y c t (n + 2)
      have e : t + P + 1 = (t + 1) + P := by omega
      rw [inverse_step φ y c (t + P) n, inverse_step φ y c t n, e, hB (t + 1) (by omega),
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

/-- The driven left half-plane theorem for every left-permutive rule with
`φ false false = false` and `φ false true = true`. -/
theorem driven_lhp_not_eventually_periodic (φ : Bool → Bool → Bool)
    (h00 : φ false false = false) (h01 : φ false true = true) (y c : Nat → Bool)
    (hy : ∃ M, ∀ n, M ≤ n → y n = false)
    (hc : ∃ p, 1 ≤ p ∧ ∃ t0, ∀ t, t0 ≤ t → c (t + p) = c t)
    (hN : (∃ n, 1 ≤ n ∧ y n = true) ∨ (∃ t, c t = true)) :
    ¬ ∃ q, 1 ≤ q ∧ ∃ t1, ∀ t, t1 ≤ t → lhp φ y c (t + q) 1 = lhp φ y c t 1 := by
  rintro ⟨q, hq, t1, hl⟩
  obtain ⟨p, hp, t0', hcp⟩ := hc
  have hPpos : 1 ≤ p * q := Nat.mul_le_mul hp hq
  have h0 : ∀ t, t0' + t1 ≤ t → lhp φ y c (t + p * q) 0 = lhp φ y c t 0 := by
    intro t ht
    rw [lhp_col_zero, lhp_col_zero, Nat.mul_comm]
    exact iterate_period c p t0' hcp q t (by omega)
  have h1 : ∀ t, t0' + t1 ≤ t → lhp φ y c (t + p * q) 1 = lhp φ y c t 1 := fun t ht =>
    iterate_period (fun t => lhp φ y c t 1) q t1 hl p t (by omega)
  have hall := columns_periodic φ y c (p * q) (t0' + t1) h0 h1
  generalize p * q = P at hPpos hall
  generalize t0' + t1 = T at hall
  obtain ⟨t0, e0, he1, he0⟩ := edge_exists φ h00 y c hy hN
  have hA := edge_moves φ h00 h01 y c t0 e0 he1 he0
  have hz := (hA T).2 (e0 + (T + P)) (by omega)
  have ho := (hA (T + P)).1
  have hper := hall (e0 + (T + P)) (t0 + T) (by omega)
  have e : t0 + T + P = t0 + (T + P) := by omega
  rw [e, ho, hz] at hper
  exact absurd hper (by decide)

theorem rule30_column_one_not_eventually_periodic (y c : Nat → Bool)
    (hy : ∃ M, ∀ n, M ≤ n → y n = false)
    (hc : ∃ p, 1 ≤ p ∧ ∃ t0, ∀ t, t0 ≤ t → c (t + p) = c t)
    (hN : (∃ n, 1 ≤ n ∧ y n = true) ∨ (∃ t, c t = true)) :
    ¬ ∃ q, 1 ≤ q ∧ ∃ t1, ∀ t, t1 ≤ t → lhp r30 y c (t + q) 1 = lhp r30 y c t 1 :=
  driven_lhp_not_eventually_periodic r30 rfl rfl y c hy hc hN

/-- `c4526cb8dfb7eb13` holds verbatim for Rule 90. -/
theorem rule90_column_one_not_eventually_periodic (y c : Nat → Bool)
    (hy : ∃ M, ∀ n, M ≤ n → y n = false)
    (hc : ∃ p, 1 ≤ p ∧ ∃ t0, ∀ t, t0 ≤ t → c (t + p) = c t)
    (hN : (∃ n, 1 ≤ n ∧ y n = true) ∨ (∃ t, c t = true)) :
    ¬ ∃ q, 1 ≤ q ∧ ∃ t1, ∀ t, t1 ≤ t → lhp r90 y c (t + q) 1 = lhp r90 y c t 1 :=
  driven_lhp_not_eventually_periodic r90 rfl rfl y c hy hc hN

/-- The Rule 90 driven left half-plane is linear over `F_2` in `(y, c)`. -/
theorem rule90_lhp_linear (y1 y2 c1 c2 : Nat → Bool) :
    ∀ t n, lhp r90 (fun k => xor (y1 k) (y2 k)) (fun u => xor (c1 u) (c2 u)) t n =
      xor (lhp r90 y1 c1 t n) (lhp r90 y2 c2 t n) := by
  have key : ∀ a1 a2 d1 d2 : Bool, xor (xor a1 a2) (xor d1 d2) = xor (xor a1 d1) (xor a2 d2) := by
    decide
  intro t
  induction t with
  | zero =>
    intro n
    cases n <;> rfl
  | succ t ih =>
    intro n
    cases n with
    | zero => rfl
    | succ n =>
      rw [lhp_succ_succ, lhp_succ_succ, lhp_succ_succ, ih (n + 2), ih n]
      unfold lp r90
      exact key _ _ _ _

/-- Windowed rate bound: with the drive `P`-periodic on `[T, T + L]` and column `-1`
`P`-periodic on `[T, T + L)`, `L + 1 ≤ T + P + W`. -/
theorem column_one_period_window_bound (φ : Bool → Bool → Bool)
    (h00 : φ false false = false) (h01 : φ false true = true) (y c : Nat → Bool) (P W T L : Nat)
    (hP : 1 ≤ P) (hc : ∀ t, T ≤ t → t ≤ T + L → c (t + P) = c t)
    (hW : 1 ≤ W) (hyW : y W = true) (hy : ∀ n, W < n → y n = false)
    (h1 : ∀ t, T ≤ t → t < T + L → lhp φ y c (t + P) 1 = lhp φ y c t 1) :
    L + 1 ≤ T + P + W := by
  have hwin : ∀ n t, T ≤ t → t + n ≤ T + L → lhp φ y c (t + P) n = lhp φ y c t n := by
    have pair : ∀ n,
        (∀ t, T ≤ t → t + n ≤ T + L → lhp φ y c (t + P) n = lhp φ y c t n) ∧
        (∀ t, T ≤ t → t + (n + 1) ≤ T + L →
          lhp φ y c (t + P) (n + 1) = lhp φ y c t (n + 1)) := by
      intro n
      induction n with
      | zero =>
        refine ⟨fun t ht hw => ?_, fun t ht hw => h1 t ht (by omega)⟩
        rw [lhp_col_zero, lhp_col_zero]
        exact hc t ht (by omega)
      | succ n ih =>
        obtain ⟨hA, hB⟩ := ih
        refine ⟨hB, fun t ht hw => ?_⟩
        show lhp φ y c (t + P) (n + 2) = lhp φ y c t (n + 2)
        have e : t + P + 1 = (t + 1) + P := by omega
        rw [inverse_step φ y c (t + P) n, inverse_step φ y c t n, e,
          hB (t + 1) (by omega) (by omega), hB t ht (by omega), hA t ht (by omega)]
    exact fun n => (pair n).1
  apply Nat.gt_of_not_le
  intro hL
  have h0 : ∀ n, W < n → lhp φ y c 0 n = false := by
    intro n hn
    obtain ⟨m, rfl⟩ : ∃ m, n = m + 1 := ⟨n - 1, by omega⟩
    exact hy (m + 1) hn
  have hW0 : lhp φ y c 0 W = true := by
    obtain ⟨m, rfl⟩ : ∃ m, W = m + 1 := ⟨W - 1, by omega⟩
    exact hyW
  have hA := edge_moves φ h00 h01 y c 0 W hW0 h0
  have hz := (hA T).2 (W + (T + P)) (by omega)
  have ho := (hA (T + P)).1
  have hper := hwin (W + (T + P)) T (Nat.le_refl _) (by omega)
  have e1 : 0 + T = T := by omega
  have e2 : 0 + (T + P) = T + P := by omega
  rw [e1] at hz
  rw [e2] at ho
  rw [ho, hz] at hper
  exact absurd hper (by decide)

/-! ## Two-sided diagrams and the pin identity -/

/-- A two-sided Rule 30 space-time diagram. -/
def IsEvolution (ev : Nat → Int → Bool) : Prop :=
  ∀ t x, ev (t + 1) x = lp r30 (ev t (x - 1)) (ev t x) (ev t (x + 1))

/-- The left half of a diagram is the driven left half-plane of its centre column. -/
theorem left_eq_lhp (ev : Nat → Int → Bool) (hev : IsEvolution ev) :
    ∀ t n : Nat, ev t (-(n : Int)) =
      lhp r30 (fun k => ev 0 (-(k : Int))) (fun u => ev u 0) t n := by
  intro t
  induction t with
  | zero =>
    intro n
    cases n with
    | zero => rfl
    | succ n => rfl
  | succ t ih =>
    intro n
    cases n with
    | zero => rfl
    | succ n =>
      rw [hev, lhp_succ_succ, ← ih (n + 2), ← ih (n + 1), ← ih n]
      have e1 : -((n + 1 : Nat) : Int) - 1 = -((n + 2 : Nat) : Int) := by omega
      have e2 : -((n + 1 : Nat) : Int) + 1 = -((n : Nat) : Int) := by omega
      rw [e1, e2]

/-- The alternating centre `c(t) = (t + fph) mod 2`. -/
def alt (fph t : Nat) : Bool := decide ((t + fph) % 2 = 1)

theorem alt_period (fph u : Nat) : alt fph (u + 2) = alt fph u := by
  unfold alt
  have e : (u + 2 + fph) % 2 = (u + fph) % 2 := by omega
  rw [e]

theorem alt_add_two_mul (fph u k : Nat) : alt fph (u + 2 * k) = alt fph u := by
  unfold alt
  have e : (u + 2 * k + fph) % 2 = (u + fph) % 2 := by omega
  rw [e]

theorem alt_succ (fph u : Nat) : alt fph (u + 1) = !alt fph u := by
  unfold alt
  rcases Nat.mod_two_eq_zero_or_one (u + fph) with h | h
  · have h' : (u + 1 + fph) % 2 = 1 := by omega
    rw [h, h']
    rfl
  · have h' : (u + 1 + fph) % 2 = 0 := by omega
    rw [h, h']
    rfl

theorem alt_zero_time (fph s : Nat) : alt fph (2 * s + fph) = false := by
  unfold alt
  have : (2 * s + fph + fph) % 2 = 0 := by omega
  rw [this]
  rfl

theorem alt_one_time (fph s : Nat) : alt fph (2 * s + fph + 1) = true := by
  rw [alt_succ, alt_zero_time]
  rfl

theorem exists_true_of_four (u : Nat → Bool)
    (h : u 0 = false → u 1 = false → u 2 = false → u 3 = false → False) :
    ∃ j, j < 4 ∧ u j = true := by
  cases h0 : u 0
  · cases h1 : u 1
    · cases h2 : u 2
      · cases h3 : u 3
        · exact (h h0 h1 h2 h3).elim
        · exact ⟨3, by omega, h3⟩
      · exact ⟨2, by omega, h2⟩
    · exact ⟨1, by omega, h1⟩
  · exact ⟨0, by omega, h0⟩

theorem exists_true_of_five (u : Nat → Bool)
    (h : u 0 = false → u 1 = false → u 2 = false → u 3 = false → u 4 = false → False) :
    ∃ j, j < 5 ∧ u j = true := by
  cases h4 : u 4
  · obtain ⟨j, hj, hu⟩ := exists_true_of_four u (fun h0 h1 h2 h3 => h h0 h1 h2 h3 h4)
    exact ⟨j, by omega, hu⟩
  · exact ⟨4, by omega, h4⟩

/-- Pin identity at a one-time: the left neighbour is `1`. -/
theorem left_at_one_time (ev : Nat → Int → Bool) (hev : IsEvolution ev) (t : Nat)
    (h0 : ev t 0 = true) (h1 : ev (t + 1) 0 = false) : ev t (-1) = true := by
  have h := hev t 0
  have e1 : (0 : Int) - 1 = -1 := by decide
  have e2 : (0 : Int) + 1 = 1 := by decide
  rw [e1, e2, h0, h1] at h
  revert h
  cases ev t (-1) <;> cases ev t 1 <;> decide

/-- Pin identity at a zero-time: the left neighbour is `NOT x_1`. -/
theorem left_at_zero_time (ev : Nat → Int → Bool) (hev : IsEvolution ev) (t : Nat)
    (h0 : ev t 0 = false) (h1 : ev (t + 1) 0 = true) : ev t (-1) = !ev t 1 := by
  have h := hev t 0
  have e1 : (0 : Int) - 1 = -1 := by decide
  have e2 : (0 : Int) + 1 = 1 := by decide
  rw [e1, e2, h0, h1] at h
  revert h
  cases ev t (-1) <;> cases ev t 1 <;> decide

/-! ## Section 1: step (c) at the drive `01` is an excess bound on `h` -/

/-- In a Rule 30 diagram whose centre alternates up to time `2 (σ + n) + fph` and whose left part
has its leftmost one at `-W`, a factor `h[σ, σ + n)` of `h(s) = x_1(2 s + fph)` with period `Q`
satisfies `n ≤ 2 Q + σ + (W + fph - 1) / 2`, i.e. `n - 2 Q ≤ σ + ⌊(W + fph - 1) / 2⌋`. -/
theorem excess_bound_at_01 (ev : Nat → Int → Bool) (hev : IsEvolution ev)
    (fph σ Q n W : Nat) (hQ : 1 ≤ Q)
    (hc : ∀ t, t ≤ 2 * (σ + n) + fph → ev t 0 = alt fph t)
    (hW : 1 ≤ W) (hyW : ev 0 (-(W : Int)) = true)
    (hy : ∀ k : Nat, W < k → ev 0 (-(k : Int)) = false)
    (hfac : ∀ i, i + Q < n → ev (2 * (σ + i + Q) + fph) 1 = ev (2 * (σ + i) + fph) 1) :
    n ≤ 2 * Q + σ + (W + fph - 1) / 2 := by
  by_cases hn : n ≤ Q
  · omega
  have hl := left_eq_lhp ev hev
  have e1 : (-1 : Int) = -((1 : Nat) : Int) := by omega
  have z : ∀ j, j ≤ σ + n → ev (2 * j + fph) 0 = false := fun j hj => by
    rw [hc (2 * j + fph) (by omega), alt_zero_time]
  have o : ∀ j, j + 1 ≤ σ + n → ev (2 * j + fph + 1) 0 = true := fun j hj => by
    rw [hc (2 * j + fph + 1) (by omega), alt_one_time]
  -- column `-1` at the times of the window, by the pin identity
  have zero_t : ∀ i, i + 1 ≤ n → ev (2 * (σ + i) + fph) (-1) = !ev (2 * (σ + i) + fph) 1 :=
    fun i hi => left_at_zero_time ev hev _ (z (σ + i) (by omega)) (o (σ + i) (by omega))
  have one_t : ∀ i, i + 1 ≤ n → ev (2 * (σ + i) + fph + 1) (-1) = true := by
    intro i hi
    apply left_at_one_time ev hev _ (o (σ + i) (by omega))
    rw [show 2 * (σ + i) + fph + 1 + 1 = 2 * (σ + i + 1) + fph by omega]
    exact z (σ + i + 1) (by omega)
  have hwin : ∀ t, 2 * σ + fph ≤ t → t < 2 * σ + fph + 2 * (n - Q) →
      lhp r30 (fun k => ev 0 (-(k : Int))) (fun u => ev u 0) (t + 2 * Q) 1 =
        lhp r30 (fun k => ev 0 (-(k : Int))) (fun u => ev u 0) t 1 := by
    intro t h1 h2
    rw [← hl, ← hl, ← e1]
    rcases Nat.mod_two_eq_zero_or_one (t - (2 * σ + fph)) with hm | hm
    · obtain ⟨i, rfl⟩ : ∃ i, t = 2 * (σ + i) + fph := ⟨(t - (2 * σ + fph)) / 2, by omega⟩
      have e : 2 * (σ + i) + fph + 2 * Q = 2 * (σ + (i + Q)) + fph := by omega
      have e' : σ + (i + Q) = σ + i + Q := by omega
      rw [e, zero_t (i + Q) (by omega), zero_t i (by omega), e', hfac i (by omega)]
    · obtain ⟨i, rfl⟩ : ∃ i, t = 2 * (σ + i) + fph + 1 := ⟨(t - (2 * σ + fph)) / 2, by omega⟩
      have e : 2 * (σ + i) + fph + 1 + 2 * Q = 2 * (σ + (i + Q)) + fph + 1 := by omega
      rw [e, one_t (i + Q) (by omega), one_t i (by omega)]
  have hrate := column_one_period_window_bound r30 rfl rfl (fun k => ev 0 (-(k : Int)))
    (fun u => ev u 0) (2 * Q) W (2 * σ + fph) (2 * (n - Q)) (by omega)
    (by
      intro t h1 h2
      show ev (t + 2 * Q) 0 = ev t 0
      rw [hc (t + 2 * Q) (by omega), hc t (by omega), alt_add_two_mul])
    hW hyW hy hwin
  omega

/-! ## Section 3: right rows at the drive `01` -/

/-- One step of a right row (index `i` is cell `i + 1`) with left input `l`. -/
def step (l : Bool) (r : Nat → Bool) : Nat → Bool :=
  fun i => lp r30 (if i = 0 then l else r (i - 1)) (r i) (r (i + 1))

/-- Two steps from a zero-time of the drive `01` to the next. -/
def S (r : Nat → Bool) : Nat → Bool := step true (step false r)

/-- Driven right half-line: `hl c R t i` is cell `i + 1` at time `t`. -/
def hl (c : Nat → Bool) (R : Nat → Bool) : Nat → Nat → Bool
  | 0, i => R i
  | t + 1, i => lp r30 (if i = 0 then c t else hl c R t (i - 1)) (hl c R t i) (hl c R t (i + 1))

theorem hl_succ (c R : Nat → Bool) (t : Nat) : hl c R (t + 1) = step (c t) (hl c R t) := by
  funext i
  rfl

theorem hl_add (c R : Nat → Bool) (s t i : Nat) :
    hl c R (s + t) i = hl (fun u => c (s + u)) (hl c R s) t i := by
  induction t generalizing i with
  | zero => rfl
  | succ t ih =>
    show hl c R ((s + t) + 1) i = _
    simp only [hl, ih]

/-- The shift lemma (`r30-dhs-shift-lemma-single-depth-certificate`). -/
theorem shift_lemma (c : Nat → Bool) (p T : Nat) (v : Bool)
    (hper : ∀ u, c (u + p) = c u) (hforce : ∀ R, hl c R T 0 = v) :
    ∀ R k, hl c R (T + k * p) 0 = v := by
  have hc : (fun u => c (p + u)) = c := by
    funext u
    rw [Nat.add_comm]
    exact hper u
  intro R k
  induction k generalizing R with
  | zero => simpa using hforce R
  | succ k ih =>
    have h : T + (k + 1) * p = p + (T + k * p) := by
      rw [Nat.succ_mul]
      generalize k * p = m
      omega
    rw [h, hl_add, hc]
    exact ih _

/-- `11` is absent: a one at a zero-time is followed by a zero at the next zero-time. -/
theorem no_eleven (r : Nat → Bool) (h : r 0 = true) : S r 0 = false := by
  simp [S, step, lp, r30, h]

theorem step_local (l : Bool) (r r' : Nat → Bool) (N : Nat)
    (h : ∀ j, j ≤ N + 1 → r j = r' j) : ∀ i, i ≤ N → step l r i = step l r' i := by
  intro i hi
  unfold step
  rw [h i (by omega), h (i + 1) (by omega)]
  by_cases h0 : i = 0
  · subst h0
    rfl
  · rw [h (i - 1) (by omega)]

theorem S_local (r r' : Nat → Bool) (N : Nat) (h : ∀ j, j ≤ N + 2 → r j = r' j) :
    ∀ i, i ≤ N → S r i = S r' i :=
  step_local true (step false r) (step false r') N
    (fun j hj => step_local false r r' (N + 1) h j hj)

/-- A row given by its first nine cells. -/
def tup (b0 b1 b2 b3 b4 b5 b6 b7 b8 : Bool) (j : Nat) : Bool :=
  if j = 0 then b0 else if j = 1 then b1 else if j = 2 then b2 else if j = 3 then b3 else
  if j = 4 then b4 else if j = 5 then b5 else if j = 6 then b6 else if j = 7 then b7 else
  if j = 8 then b8 else false

theorem no_five_zeros_tup : ∀ b0 b1 b2 b3 b4 b5 b6 b7 b8 : Bool,
    ¬ (tup b0 b1 b2 b3 b4 b5 b6 b7 b8 0 = false ∧
      S (tup b0 b1 b2 b3 b4 b5 b6 b7 b8) 0 = false ∧
      S (S (tup b0 b1 b2 b3 b4 b5 b6 b7 b8)) 0 = false ∧
      S (S (S (tup b0 b1 b2 b3 b4 b5 b6 b7 b8))) 0 = false ∧
      S (S (S (S (tup b0 b1 b2 b3 b4 b5 b6 b7 b8)))) 0 = false) := by
  decide

/-- `00000` is absent (`42631811e7474f41`): five successive zero-time values of `x_1` are never
all `0`, for an arbitrary right row. -/
theorem no_five_zeros (r : Nat → Bool) :
    ¬ (r 0 = false ∧ S r 0 = false ∧ S (S r) 0 = false ∧ S (S (S r)) 0 = false ∧
      S (S (S (S r))) 0 = false) := by
  let r' := tup (r 0) (r 1) (r 2) (r 3) (r 4) (r 5) (r 6) (r 7) (r 8)
  have h8 : ∀ j, j ≤ 6 + 2 → r j = r' j := by
    intro j hj
    have : j = 0 ∨ j = 1 ∨ j = 2 ∨ j = 3 ∨ j = 4 ∨ j = 5 ∨ j = 6 ∨ j = 7 ∨ j = 8 := by omega
    rcases this with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> rfl
  have h1 := S_local r r' 6 h8
  have h2 := S_local (S r) (S r') 4 (fun j hj => h1 j (by omega))
  have h3 := S_local (S (S r)) (S (S r')) 2 (fun j hj => h2 j (by omega))
  have h4 := S_local (S (S (S r))) (S (S (S r'))) 0 (fun j hj => h3 j (by omega))
  rw [h8 0 (by omega), h1 0 (by omega), h2 0 (by omega), h3 0 (by omega), h4 0 (by omega)]
  exact no_five_zeros_tup (r 0) (r 1) (r 2) (r 3) (r 4) (r 5) (r 6) (r 7) (r 8)

/-- The rows of the driven right half-line at successive zero-times of the drive `01`. -/
theorem hl_zero_times (fph : Nat) (R : Nat → Bool) (T : Nat) (hT : alt fph T = false) :
    ∀ k, hl (alt fph) R (T + 2 * k) = Nat.repeat S k (hl (alt fph) R T) := by
  intro k
  induction k with
  | zero => rfl
  | succ k ih =>
    have e : T + 2 * (k + 1) = (T + 2 * k) + 1 + 1 := by omega
    have a0 : alt fph (T + 2 * k) = false := by rw [alt_add_two_mul]; exact hT
    have a1 : alt fph (T + 2 * k + 1) = true := by rw [alt_succ, a0]; rfl
    rw [e, hl_succ, hl_succ, ih, a0, a1]
    rfl

/-- On every right row, `h` takes both values in every five consecutive samples. -/
theorem hl_both_values_in_five (fph : Nat) (R : Nat → Bool) (s : Nat) :
    (∃ j, j < 5 ∧ hl (alt fph) R (2 * (s + j) + fph) 0 = true) ∧
      (∃ j, j < 5 ∧ hl (alt fph) R (2 * (s + j) + fph) 0 = false) := by
  have hz := hl_zero_times fph R (2 * s + fph) (alt_zero_time fph s)
  have hv : ∀ j, hl (alt fph) R (2 * (s + j) + fph) 0 =
      Nat.repeat S j (hl (alt fph) R (2 * s + fph)) 0 := by
    intro j
    rw [show 2 * (s + j) + fph = 2 * s + fph + 2 * j by omega, hz]
  constructor
  · obtain ⟨j, hj, h⟩ := exists_true_of_five
      (fun j => Nat.repeat S j (hl (alt fph) R (2 * s + fph)) 0)
      (fun h0 h1 h2 h3 h4 => no_five_zeros (hl (alt fph) R (2 * s + fph)) ⟨h0, h1, h2, h3, h4⟩)
    exact ⟨j, hj, by rw [hv]; exact h⟩
  · cases hb : hl (alt fph) R (2 * s + fph) 0 with
    | false => exact ⟨0, by omega, by rw [hv]; exact hb⟩
    | true => exact ⟨1, by omega, by rw [hv]; exact no_eleven _ hb⟩

/-- No zero-time value of `x_1` is the same on every right row: a single-value certificate at any
depth would, by the shift lemma, make `h` constant on five consecutive samples. -/
theorem no_single_value_certificate (fph T : Nat) (v : Bool) (hT : alt fph T = false) :
    ¬ ∀ R, hl (alt fph) R T 0 = v := by
  intro hforce
  have hall := shift_lemma (alt fph) 2 T v (alt_period fph) hforce
  let R : Nat → Bool := fun _ => false
  have hz := hl_zero_times fph R T hT
  have g : ∀ k, Nat.repeat S k (hl (alt fph) R T) 0 = v := by
    intro k
    have := hall R k
    rw [show T + k * 2 = T + 2 * k by omega, hz] at this
    exact this
  cases v with
  | true =>
    have h1 : S (hl (alt fph) R T) 0 = true := g 1
    rw [no_eleven (hl (alt fph) R T) (g 0)] at h1
    exact absurd h1 (by decide)
  | false => exact no_five_zeros (hl (alt fph) R T) ⟨g 0, g 1, g 2, g 3, g 4⟩

/-! ## Section 4: the lag-two defect -/

/-- The lag-two defect `Δ_x(t) = x_x(t) XOR x_x(t + 2)`. -/
def delta (ev : Nat → Int → Bool) (t : Nat) (x : Int) : Bool := xor (ev t x) (ev (t + 2) x)

/-- The update term, background `(a, b) = (x_x(t), x_(x+1)(t))`. -/
def B (a b dx dy : Bool) : Bool := xor (a || b) (xor a dx || xor b dy)

theorem delta_update (ev : Nat → Int → Bool) (hev : IsEvolution ev) (t : Nat) (x : Int) :
    delta ev (t + 1) x =
      xor (delta ev t (x - 1)) (B (ev t x) (ev t (x + 1)) (delta ev t x) (delta ev t (x + 1))) := by
  have key : ∀ p a b p2 a2 b2 : Bool,
      xor (lp r30 p a b) (lp r30 p2 a2 b2) = xor (xor p p2) (B a b (xor a a2) (xor b b2)) := by
    decide
  unfold delta
  rw [show t + 1 + 2 = (t + 2) + 1 by omega, hev t x, hev (t + 2) x]
  exact key _ _ _ _ _ _

theorem B_00 (dx dy : Bool) : B false false dx dy = (dx || dy) := by
  cases dx <;> cases dy <;> rfl

theorem B_01 (dx dy : Bool) : B false true dx dy = (!dx && dy) := by
  cases dx <;> cases dy <;> rfl

theorem B_1_0 (b dy : Bool) : B true b false dy = false := by
  cases b <;> cases dy <;> rfl

theorem B_1_1 (b dy : Bool) : B true b true dy = !(xor b dy) := by
  cases b <;> cases dy <;> rfl

/-- The rows of a diagram: index `i` is cell `i + 1`. -/
def rowR (ev : Nat → Int → Bool) (t : Nat) : Nat → Bool := fun i => ev t ((i : Int) + 1)

theorem rowR_succ (ev : Nat → Int → Bool) (hev : IsEvolution ev) (t : Nat) :
    rowR ev (t + 1) = step (ev t 0) (rowR ev t) := by
  funext i
  simp only [rowR, step]
  rw [hev]
  have e2 : (i : Int) + 1 + 1 = ((i + 1 : Nat) : Int) + 1 := by omega
  rw [e2]
  by_cases h0 : i = 0
  · subst h0
    have e1 : ((0 : Nat) : Int) + 1 - 1 = 0 := by omega
    rw [e1]
    rfl
  · have e1 : (i : Int) + 1 - 1 = ((i - 1 : Nat) : Int) + 1 := by omega
    rw [e1]
    simp [h0]

/-- `Δ_(-1)` at a zero-time is `h(s) XOR h(s + 1)`. -/
theorem delta_left_at_zero_time (ev : Nat → Int → Bool) (hev : IsEvolution ev) (t : Nat)
    (h0 : ev t 0 = false) (h1 : ev (t + 1) 0 = true)
    (h2 : ev (t + 2) 0 = false) (h3 : ev (t + 3) 0 = true) :
    delta ev t (-1) = xor (ev t 1) (ev (t + 2) 1) := by
  unfold delta
  rw [left_at_zero_time ev hev t h0 h1, left_at_zero_time ev hev (t + 2) h2 h3]
  cases ev t 1 <;> cases ev (t + 2) 1 <;> rfl

theorem xor_eq_false_eq : ∀ a b : Bool, xor a b = false → a = b := by decide

/-- On a diagram whose centre alternates up to time `2 (s + 4) + fph + 1`, `Δ_(-1)` is `1` at
least once in the four zero-times `2 (s + j) + fph`, `j < 4`. -/
theorem delta_one_in_every_four (ev : Nat → Int → Bool) (hev : IsEvolution ev) (fph s : Nat)
    (hc : ∀ t, t ≤ 2 * (s + 4) + fph + 1 → ev t 0 = alt fph t) :
    ∃ j, j < 4 ∧ delta ev (2 * (s + j) + fph) (-1) = true := by
  have z : ∀ j, j ≤ 4 → ev (2 * (s + j) + fph) 0 = false := fun j hj => by
    rw [hc (2 * (s + j) + fph) (by omega), alt_zero_time]
  have o : ∀ j, j ≤ 4 → ev (2 * (s + j) + fph + 1) 0 = true := fun j hj => by
    rw [hc (2 * (s + j) + fph + 1) (by omega), alt_one_time]
  -- the rows at the five zero-times
  have rows : ∀ j, j ≤ 4 →
      rowR ev (2 * (s + j) + fph) = Nat.repeat S j (rowR ev (2 * (s + 0) + fph)) := by
    intro j
    induction j with
    | zero => intro _; rfl
    | succ j ih =>
      intro hj
      have e : 2 * (s + (j + 1)) + fph = (2 * (s + j) + fph) + 1 + 1 := by omega
      rw [e, rowR_succ ev hev, rowR_succ ev hev, o j (by omega), z j (by omega), ih (by omega)]
      rfl
  have hval : ∀ j, j ≤ 4 →
      ev (2 * (s + j) + fph) 1 = Nat.repeat S j (rowR ev (2 * (s + 0) + fph)) 0 := by
    intro j hj
    rw [← rows j hj]
    rfl
  -- `Δ_(-1) = 0` at a zero-time makes consecutive samples equal
  have same : ∀ j, j < 4 → delta ev (2 * (s + j) + fph) (-1) = false →
      ev (2 * (s + j) + fph) 1 = ev (2 * (s + (j + 1)) + fph) 1 := by
    intro j hj hd
    have e2 : 2 * (s + j) + fph + 2 = 2 * (s + (j + 1)) + fph := by omega
    have hdl := delta_left_at_zero_time ev hev (2 * (s + j) + fph) (z j (by omega)) (o j (by omega))
      (by rw [e2]; exact z (j + 1) (by omega))
      (by rw [show 2 * (s + j) + fph + 3 = 2 * (s + (j + 1)) + fph + 1 by omega]
          exact o (j + 1) (by omega))
    rw [hd, e2] at hdl
    exact xor_eq_false_eq _ _ hdl.symm
  apply exists_true_of_four (fun j => delta ev (2 * (s + j) + fph) (-1))
  intro d0 d1 d2 d3
  have q0 := same 0 (by omega) d0
  have q1 := same 1 (by omega) d1
  have q2 := same 2 (by omega) d2
  have q3 := same 3 (by omega) d3
  have v0 := hval 0 (by omega)
  have v1 := hval 1 (by omega)
  have v2 := hval 2 (by omega)
  have v3 := hval 3 (by omega)
  have v4 := hval 4 (by omega)
  let X := rowR ev (2 * (s + 0) + fph)
  cases hb : ev (2 * (s + 0) + fph) 1 with
  | true =>
    have hr : X 0 = true := hb
    have h1 : S X 0 = false := no_eleven X hr
    have h1' : Nat.repeat S 1 X 0 = false := h1
    rw [← v1, ← q0, hb] at h1'
    exact absurd h1' (by decide)
  | false =>
    apply no_five_zeros X
    have w1 : Nat.repeat S 1 X 0 = false := by rw [← v1, ← q0, hb]
    have w2 : Nat.repeat S 2 X 0 = false := by rw [← v2, ← q1, ← q0, hb]
    have w3 : Nat.repeat S 3 X 0 = false := by rw [← v3, ← q2, ← q1, ← q0, hb]
    have w4 : Nat.repeat S 4 X 0 = false := by rw [← v4, ← q3, ← q2, ← q1, ← q0, hb]
    exact ⟨hb, w1, w2, w3, w4⟩

end Rule30Period2Anatomy
