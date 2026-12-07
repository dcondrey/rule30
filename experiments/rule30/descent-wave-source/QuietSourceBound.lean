import Std.Tactic

/-!
A temporal density inequality at one fixed Rule 30 column.
Only the exact updates of the first two right neighbors are required.
The source is the run end c && !r. No trajectory prefix is sampled.
-/

namespace QuietSourceBound

def bit (b : Bool) : Int := if b then 1 else 0

def potential (c r s : Bool) : Int :=
  -bit (s && !r) - 2 * bit r - bit (c && r && !s)

theorem potential_bounds (c r s : Bool) :
    -3 ≤ potential c r s ∧ potential c r s ≤ 0 := by
  cases c <;> cases r <;> cases s <;> decide

theorem local_inequality (c r s u nextC : Bool) :
    3 * bit c - 1 - 5 * bit (c && !r) ≤
      potential nextC (xor c (r || s)) (xor r (s || u)) - potential c r s := by
  cases c <;> cases r <;> cases s <;> cases u <;> cases nextC <;> decide

def count (f : Nat → Bool) : Nat → Int
  | 0 => 0
  | t+1 => count f t + bit (f t)

theorem telescope (c r s u : Nat → Bool)
    (hr : ∀ t, r (t+1) = xor (c t) (r t || s t))
    (hs : ∀ t, s (t+1) = xor (r t) (s t || u t)) (T : Nat) :
    3 * count c T ≤ (T : Int) + 5 * count (fun t => c t && !r t) T
      + potential (c T) (r T) (s T) - potential (c 0) (r 0) (s 0) := by
  induction T with
  | zero => simp [count]
  | succ t ih =>
      have step : 3 * bit (c t) - 1 - 5 * bit (c t && !r t) ≤
          potential (c (t+1)) (r (t+1)) (s (t+1)) - potential (c t) (r t) (s t) := by
        rw [hr t, hs t]
        exact local_inequality (c t) (r t) (s t) (u t) (c (t+1))
      simp only [count]
      omega

theorem density_bound (c r s u : Nat → Bool)
    (hr : ∀ t, r (t+1) = xor (c t) (r t || s t))
    (hs : ∀ t, s (t+1) = xor (r t) (s t || u t)) (T : Nat) :
    3 * count c T ≤ (T : Int) + 5 * count (fun t => c t && !r t) T + 3 := by
  have h := telescope c r s u hr hs T
  have hT := potential_bounds (c T) (r T) (s T)
  have h0 := potential_bounds (c 0) (r 0) (s 0)
  omega

theorem count_zero (f : Nat → Bool) (hf : ∀ t, f t = false) (T : Nat) :
    count f T = 0 := by
  induction T with
  | zero => rfl
  | succ t ih => simp [count, hf t, ih, bit]

theorem quiet_bound (c r s u : Nat → Bool)
    (hr : ∀ t, r (t+1) = xor (c t) (r t || s t))
    (hs : ∀ t, s (t+1) = xor (r t) (s t || u t))
    (quiet : ∀ t, (c t && !r t) = false) (T : Nat) :
    3 * count c T ≤ (T : Int) + 3 := by
  have h := density_bound c r s u hr hs T
  have hz := count_zero (fun t => c t && !r t) quiet T
  rw [hz] at h
  omega

#print axioms local_inequality
#print axioms density_bound
#print axioms quiet_bound

end QuietSourceBound
