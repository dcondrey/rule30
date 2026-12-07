import Std.Tactic

/-!
Eight observations of three consecutive run-end sources determine the
four-cell state at time one. The right exterior obeys Rule 30 as well:
discarding that hypothesis gives the explicit countercycle in the report.
-/

set_option maxRecDepth 100000
set_option maxHeartbeats 0

namespace SourceBandDecoder

abbrev State := Fin 16
def bit (x : State) (weight : Nat) : Bool := (x.val / weight) % 2 == 1
def gate (a b c : Bool) : Bool := xor a (b || c)
def step (x : State) (newC v : Bool) : State :=
  Fin.ofNat 16 (8 * newC.toNat
    + 4 * (gate (bit x 8) (bit x 4) (bit x 2)).toNat
    + 2 * (gate (bit x 4) (bit x 2) (bit x 1)).toNat
    + (gate (bit x 2) (bit x 1) v).toNat)
def obs (x : State) : Nat :=
  4 * (bit x 8 && !bit x 4).toNat
    + 2 * (bit x 4 && !bit x 2).toNat
    + (bit x 2 && !bit x 1).toNat
def code (x y : State) : Nat := 16 * x.val + y.val
def H1 (x y : State) : Prop := code x y ∈
  [0, 1, 15, 16, 17, 31, 34, 46, 51, 68, 76, 77, 85, 102,
   119, 136, 153, 170, 187, 196, 204, 205, 212, 220, 221,
   226, 238, 240, 241, 255]
def H2 (x y : State) : Prop := code x y ∈
  [0, 15, 17, 34, 46, 51, 68, 76, 77, 85, 102, 119, 136,
   153, 170, 187, 196, 204, 212, 221, 226, 238, 240, 255]
def A (x y : State) : Prop := (x = 0 ∧ y = 15) ∨ (x = 15 ∧ y = 0)
def B (x y : State) : Prop := (x = 4 ∧ y = 12) ∨ (x = 12 ∧ y = 4)
def C (x y : State) : Prop := (x = 2 ∧ y = 14) ∨ (x = 14 ∧ y = 2)
def Live (x y : State) : Prop := x = y ∨ A x y ∨ B x y ∨ C x y

instance (x y : State) : Decidable (H1 x y) := inferInstanceAs (Decidable (_ ∈ _))
instance (x y : State) : Decidable (H2 x y) := inferInstanceAs (Decidable (_ ∈ _))
instance (x y : State) : Decidable (A x y) := inferInstanceAs (Decidable (_ ∨ _))
instance (x y : State) : Decidable (B x y) := inferInstanceAs (Decidable (_ ∨ _))
instance (x y : State) : Decidable (C x y) := inferInstanceAs (Decidable (_ ∨ _))
instance (x y : State) : Decidable (Live x y) := inferInstanceAs (Decidable (_ ∨ _))

theorem prune1 : ∀ (x y : State) (a b c d : Bool),
    obs x = obs y → obs (step x a b) = obs (step y c d) → H1 x y := by decide
theorem prune2 : ∀ (x y : State) (a b c d : Bool),
    obs x = obs y → H1 (step x a b) (step y c d) → H2 x y := by decide
theorem prune3 : ∀ (x y : State) (a b c d : Bool),
    obs x = obs y → H2 (step x a b) (step y c d) → Live x y := by decide

theorem into_A : ∀ (x y : State) (a b c d : Bool),
    Live x y → A (step x a b) (step y c d) → C x y := by decide
theorem out_B : ∀ (x y : State) (a b c d : Bool),
    B x y → Live (step x a b) (step y c d) → C (step x a b) (step y c d) := by decide

theorem coupling : ∀ (x y : State) (a b c d e f g h : Bool), C x y →
    Live (step x a b) (step y e f) →
    ¬ Live (step (step x a b) c (gate (bit x 1) b d))
      (step (step y e f) g (gate (bit y 1) f h)) := by decide

theorem recover
    (x y : Nat → State) (cx cy vx vy wx wy : Nat → Bool)
    (hx : ∀ t, x (t+1) = step (x t) (cx t) (vx t))
    (hy : ∀ t, y (t+1) = step (y t) (cy t) (vy t))
    (hvx : ∀ t, vx (t+1) = gate (bit (x t) 1) (vx t) (wx t))
    (hvy : ∀ t, vy (t+1) = gate (bit (y t) 1) (vy t) (wy t))
    (ho : ∀ t, t ≤ 7 → obs (x t) = obs (y t)) : x 1 = y 1 := by
  have live_at (t : Nat) (ht : t ≤ 4) : Live (x t) (y t) := by
    have h1 : H1 (x (t+2)) (y (t+2)) := by
      apply prune1 (x (t+2)) (y (t+2))
        (cx (t+2)) (vx (t+2)) (cy (t+2)) (vy (t+2))
      · exact ho (t+2) (by omega)
      · simpa only [hx (t+2), hy (t+2), Nat.add_assoc] using ho (t+3) (by omega)
    have h2 : H2 (x (t+1)) (y (t+1)) := by
      apply prune2 (x (t+1)) (y (t+1))
        (cx (t+1)) (vx (t+1)) (cy (t+1)) (vy (t+1))
      · exact ho (t+1) (by omega)
      · simpa only [hx (t+1), hy (t+1), Nat.add_assoc] using h1
    apply prune3 (x t) (y t)
      (cx t) (vx t) (cy t) (vy t)
    · exact ho t (by omega)
    · simpa only [hx t, hy t] using h2
  have no_C (t : Nat) (ht : t ≤ 2) : ¬ C (x t) (y t) := by
    intro hc
    have hnext : Live
        (step (x t) (cx t) (vx t))
        (step (y t) (cy t) (vy t)) := by
      simpa only [hx t, hy t] using live_at (t+1) (by omega)
    have hbad := coupling (x t) (y t)
      (cx t) (vx t) (cx (t+1)) (wx t)
      (cy t) (vy t) (cy (t+1)) (wy t) hc hnext
    apply hbad
    have htwo := live_at (t+2) (by omega)
    rw [show t+2 = (t+1)+1 by omega, hx (t+1), hy (t+1), hx t, hy t, hvx t, hvy t] at htwo
    exact htwo
  rcases live_at 1 (by omega) with h | hA | hB | hC
  · exact h
  · have ha : A
        (step (x 0) (cx 0) (vx 0))
        (step (y 0) (cy 0) (vy 0)) := by
      simpa only [hx 0, hy 0] using hA
    exact False.elim (no_C 0 (by omega)
      (into_A (x 0) (y 0) (cx 0) (vx 0) (cy 0) (vy 0)
        (live_at 0 (by omega)) ha))
  · have hl : Live
        (step (x 1) (cx 1) (vx 1))
        (step (y 1) (cy 1) (vy 1)) := by
      simpa only [hx 1, hy 1] using live_at 2 (by omega)
    have hc := out_B (x 1) (y 1) (cx 1) (vx 1) (cy 1) (vy 1) hB hl
    have : C (x 2) (y 2) := by simpa only [hx 1, hy 1] using hc
    exact False.elim (no_C 2 (by omega) this)
  · exact False.elim (no_C 1 (by omega) hC)

#print axioms prune1
#print axioms prune2
#print axioms prune3
#print axioms coupling
#print axioms recover

end SourceBandDecoder
