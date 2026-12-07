import Std.Tactic

namespace PrefixPreimage

abbrev Pair := Bool × Bool
def back (y : Bool) (q : Pair) : Pair := (xor y (q.1 || q.2), q.1)

theorem back_gate : ∀ y a b : Bool,
    xor (back y (a,b)).1 (a || b) = y := by decide

def cycle (n : Nat) : Pair :=
  if n % 3 = 0 then (false,false)
  else if n % 3 = 1 then (true,false) else (false,true)

theorem cycle_step (n : Nat) : back true (cycle n) = cycle (n+1) := by
  have hm : n % 3 = 0 ∨ n % 3 = 1 ∨ n % 3 = 2 := by omega
  rcases hm with h | h | h
  · have hn : (n+1) % 3 = 1 := by omega
    simp [cycle, back, h, hn]
  · have hn : (n+1) % 3 = 2 := by omega
    simp [cycle, back, h, hn]
  · have hn : (n+1) % 3 = 0 := by omega
    simp [cycle, back, h, hn]

def ones : Nat → Pair → Pair
  | 0, q => q
  | n+1, q => back true (ones n q)

theorem ones_cycle (n k : Nat) : ones n (cycle k) = cycle (n+k) := by
  induction n with
  | zero => simp [ones]
  | succ n ih =>
      simp only [ones, ih, cycle_step]
      congr 1
      omega

theorem ones_succ (n : Nat) (q : Pair) :
    ones (n+1) q = ones n (back true q) := by
  induction n with
  | zero => rfl
  | succ n ih =>
      change back true (ones (n+1) q) = back true (ones n (back true q))
      rw [ih]

def tailPair (L : Nat) (q : Bool) : Pair :=
  if L % 3 = 1 then (true,false) else (false,q)

def afterSuffix (L : Nat) (q : Bool) : Pair :=
  back false (back false (back q (tailPair L q)))

theorem suffix_equal (L : Nat) (q : Bool) :
    afterSuffix L q = if L % 3 = 1 then (true,true) else (false,false) := by
  by_cases h : L % 3 = 1
  · cases q <;> simp [afterSuffix, tailPair, h, back]
  · cases q <;> simp [afterSuffix, tailPair, h, back]

theorem center_zero (L : Nat) (hL : 1 ≤ L) (q : Bool) :
    (ones L (afterSuffix L q)).1 = false := by
  rw [suffix_equal]
  by_cases h : L % 3 = 1
  · simp only [h, ite_true]
    have he : L = (L-1)+1 := by omega
    rw [he, ones_succ]
    change (ones (L-1) (cycle 2)).1 = false
    rw [ones_cycle]
    have hm : ((L-1)+2) % 3 = 2 := by omega
    simp [cycle, hm]
  · simp only [h, ite_false]
    change (ones L (cycle 0)).1 = false
    rw [ones_cycle]
    have hm : L % 3 = 0 ∨ L % 3 = 2 := by omega
    rcases hm with hm | hm <;> simp [cycle, hm]

#print axioms back_gate
#print axioms cycle_step
#print axioms ones_cycle
#print axioms suffix_equal
#print axioms center_zero

end PrefixPreimage
