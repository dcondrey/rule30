import Std.Tactic

/-!
All-time nonlinear control for the Rule 30 interaction-width argument.
The Rule 210 singleton orbit equals the Rule 90 singleton orbit and has
center false at every positive time. No finite trajectory is sampled.
-/

namespace Rule210SeedControl

abbrev Row := Int → Bool

def f210 (a b c : Bool) : Bool := xor a ((!b) && c)
def F210 (x : Row) (i : Int) : Bool := f210 (x (i-1)) (x i) (x (i+1))
def F90 (x : Row) (i : Int) : Bool := xor (x (i-1)) (x (i+1))
def singleton (i : Int) : Bool := decide (i = 0)

def orbit (F : Row → Row) : Nat → Row
  | 0 => singleton
  | t+1 => F (orbit F t)

def ParitySupported (t : Nat) (x : Row) : Prop :=
  ∀ i, x i = true → (i - (t : Int)) % 2 = 0

theorem singleton_parity : ParitySupported 0 singleton := by
  intro i hi
  have hz : i = 0 := by simpa [singleton] using hi
  subst i
  decide

theorem adjacent_not_both (t : Nat) (x : Row) (h : ParitySupported t x) (i : Int) :
    ¬(x i = true ∧ x (i+1) = true) := by
  intro ⟨h0,h1⟩
  have a := h i h0
  have b := h (i+1) h1
  omega

theorem F210_eq_F90 (t : Nat) (x : Row) (h : ParitySupported t x) : F210 x = F90 x := by
  funext i
  have hn := adjacent_not_both t x h i
  simp only [F210, f210, F90]
  cases h0 : x i <;> cases h1 : x (i+1) <;> simp_all

theorem F90_parity (t : Nat) (x : Row) (h : ParitySupported t x) :
    ParitySupported (t+1) (F90 x) := by
  intro i hi
  have hp : x (i-1) = true ∨ x (i+1) = true := by
    cases ha : x (i-1) <;> cases hb : x (i+1) <;> simp_all [F90]
  rcases hp with hp | hp
  · have hh := h (i-1) hp
    omega
  · have hh := h (i+1) hp
    omega

theorem orbit90_parity (t : Nat) : ParitySupported t (orbit F90 t) := by
  induction t with
  | zero => exact singleton_parity
  | succ t ih => exact F90_parity t (orbit F90 t) ih

theorem orbit210_eq_orbit90 (t : Nat) : orbit F210 t = orbit F90 t := by
  induction t with
  | zero => rfl
  | succ t ih =>
      simp only [orbit, ih]
      exact F210_eq_F90 t (orbit F90 t) (orbit90_parity t)

def Symmetric (x : Row) : Prop := ∀ i, x (-i) = x i

theorem singleton_symmetric : Symmetric singleton := by
  intro i
  simp [singleton]

theorem F90_symmetric (x : Row) (h : Symmetric x) : Symmetric (F90 x) := by
  intro i
  have h1 : -i-1 = -(i+1) := by omega
  have h2 : -i+1 = -(i-1) := by omega
  simp only [F90, h1, h2, h (i+1), h (i-1)]
  exact Bool.xor_comm _ _

theorem orbit90_symmetric (t : Nat) : Symmetric (orbit F90 t) := by
  induction t with
  | zero => exact singleton_symmetric
  | succ t ih => exact F90_symmetric (orbit F90 t) ih

theorem orbit90_center_positive (t : Nat) : orbit F90 (t+1) 0 = false := by
  have hs := orbit90_symmetric t 1
  simp only [orbit, F90]
  change xor (orbit F90 t (-1)) (orbit F90 t 1) = false
  rw [hs]
  cases orbit F90 t 1 <;> decide

theorem orbit210_center_positive (t : Nat) : orbit F210 (t+1) 0 = false := by
  rw [orbit210_eq_orbit90]
  exact orbit90_center_positive t

theorem orbit210_center_zero : orbit F210 0 0 = true := by decide

#print axioms orbit210_eq_orbit90
#print axioms orbit210_center_positive
#print axioms orbit210_center_zero

end Rule210SeedControl
