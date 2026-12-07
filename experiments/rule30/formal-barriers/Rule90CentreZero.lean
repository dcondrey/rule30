import Std.Tactic

/-!
Kernel-checked facts about two-sided Rule 90 from a single cell.

Rule 90 is `g a b d = a XOR d`, applied as
`r90 (t+1) x = r90 t (x-1) XOR r90 t (x+1)`, from `r90 0 x = [x = 0]`.

Purpose. Rule 90 shares two properties with Rule 30: it is left permutive
(`left_permutive`: `a = g a b d XOR d`, the analogue of Rule 30's inverse
rule `a = f a b d XOR (b OR d)`), and from a lone seed its left edge advances
one cell per step (`left_edge`, `left_of_edge`). Yet its lone-seed centre
column is `1, 0, 0, 0, ...` (`centre_zero`), which is eventually periodic.
So no argument that uses only left permutivity and the advancing left edge
can prove that Rule 30's centre column is not eventually periodic (P1). The
Lean content below is only the facts; the barrier reading is this remark.

No `sorry`, `native_decide`, added axiom or imported certificate.
-/

namespace Rule90Barrier

/-- Rule 90 local rule. -/
def g (a _b d : Bool) : Bool := xor a d

/-- Two-sided Rule 90 from the single cell at the origin. -/
def r90 : Nat → Int → Bool
  | 0, x => x == 0
  | t + 1, x => xor (r90 t (x - 1)) (r90 t (x + 1))

theorem left_permutive : ∀ a b d : Bool, a = xor (g a b d) d := by
  intro a b d
  cases a <;> cases d <;> rfl

theorem symm (t : Nat) (x : Int) : r90 t x = r90 t (-x) := by
  induction t generalizing x with
  | zero =>
    show (x == 0) = (-x == 0)
    rw [Bool.eq_iff_iff, beq_iff_eq, beq_iff_eq]
    omega
  | succ t ih =>
    show xor (r90 t (x - 1)) (r90 t (x + 1)) = xor (r90 t (-x - 1)) (r90 t (-x + 1))
    have h1 : -x - 1 = -(x + 1) := by omega
    have h2 : -x + 1 = -(x - 1) := by omega
    rw [h1, h2, ← ih (x + 1), ← ih (x - 1), Bool.xor_comm]

theorem centre_zero (t : Nat) (ht : 1 ≤ t) : r90 t 0 = false := by
  obtain ⟨s, rfl⟩ : ∃ s, t = s + 1 := ⟨t - 1, by omega⟩
  show xor (r90 s (0 - 1)) (r90 s (0 + 1)) = false
  have h : (0 + 1 : Int) = -(0 - 1) := by omega
  rw [h, ← symm s (0 - 1)]
  cases r90 s (0 - 1) <;> rfl

theorem left_of_edge (t : Nat) (x : Int) (hx : x < -(t : Int)) : r90 t x = false := by
  induction t generalizing x with
  | zero =>
    have h : x ≠ 0 := by omega
    simp [r90, h]
  | succ t ih =>
    show xor (r90 t (x - 1)) (r90 t (x + 1)) = false
    rw [ih (x - 1) (by omega), ih (x + 1) (by omega)]
    rfl

theorem left_edge (t : Nat) : r90 t (-(t : Int)) = true := by
  induction t with
  | zero => rfl
  | succ t ih =>
    show xor (r90 t (-((t + 1 : Nat) : Int) - 1)) (r90 t (-((t + 1 : Nat) : Int) + 1)) = true
    have h : -((t + 1 : Nat) : Int) + 1 = -(t : Int) := by omega
    rw [left_of_edge t _ (by omega), h, ih]
    rfl

end Rule90Barrier
