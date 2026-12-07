import Std.Tactic

namespace DelayMetric

def val (b : Bool) : Nat := if b then 1 else 0
def count (f : Nat → Bool) : Nat → Nat
  | 0 => 0
  | n+1 => count f n + val (f n)

def threshold (a t : Nat) : Bool := decide (a ≤ t)
def disagreement (a b t : Nat) : Bool := xor (threshold a t) (threshold b t)

theorem threshold_count (a b n : Nat) (hab : a ≤ b) :
    count (disagreement a b) n = min n b - min n a := by
  induction n with
  | zero => simp [count]
  | succ n ih =>
      rw [count, ih]
      by_cases ha : a ≤ n
      · by_cases hb : b ≤ n
        · simp only [disagreement, threshold, ha, hb, decide_true, Bool.xor_self,
            val, Bool.false_eq_true, if_false]
          omega
        · simp only [disagreement, threshold, ha, hb, decide_true, decide_false,
            Bool.xor_false, val, if_true]
          omega
      · have hb : ¬ b ≤ n := by omega
        simp only [disagreement, threshold, ha, hb, decide_false, Bool.xor_self,
          val, Bool.false_eq_true, if_false]
        omega

theorem hamming_delay (a b g : Nat) (hab : a ≤ b) (hb : b ≤ g) :
    count (disagreement a b) g = b-a := by
  rw [threshold_count a b g hab]
  omega

theorem xor_commute : ∀ a b : Bool, xor a b = xor b a := by decide

theorem hamming_delay_unordered (a b g : Nat) (ha : a ≤ g) (hb : b ≤ g) :
    count (disagreement a b) g = (a-b)+(b-a) := by
  by_cases hab : a ≤ b
  · rw [hamming_delay a b g hab hb]
    omega
  · have hba : b ≤ a := by omega
    have he : disagreement a b = disagreement b a := by
      funext t
      exact xor_commute (threshold a t) (threshold b t)
    rw [he, hamming_delay b a g hba ha]
    omega

theorem xor_reorder : ∀ a b c d : Bool,
    xor (xor a b) (xor c d) = xor (xor a c) (xor b d) := by decide

theorem threshold_derivative (a t : Nat) :
    xor (threshold (a+1) t) (threshold (a+1) (t+1)) = decide (t=a) := by
  by_cases h : t < a
  · have h1 : ¬ a+1 ≤ t := by omega
    have h2 : ¬ a+1 ≤ t+1 := by omega
    have h3 : t ≠ a := by omega
    simp [threshold, h1, h2, h3]
  · by_cases he : t = a
    · subst t; simp [threshold]
    · have h1 : a+1 ≤ t := by omega
      have h2 : a+1 ≤ t+1 := by omega
      simp [threshold, h1, h2, he]

theorem two_endpoints (a b t : Nat) :
    xor (disagreement (a+1) (b+1) t)
      (disagreement (a+1) (b+1) (t+1)) =
      xor (decide (t=a)) (decide (t=b)) := by
  unfold disagreement
  rw [xor_reorder (threshold (a+1) t) (threshold (b+1) t)
    (threshold (a+1) (t+1)) (threshold (b+1) (t+1))]
  rw [threshold_derivative, threshold_derivative]

theorem impulse_count (a n : Nat) :
    count (fun t => decide (t=a)) n = if a < n then 1 else 0 := by
  induction n with
  | zero => simp [count]
  | succ n ih =>
      rw [count, ih]
      by_cases he : n=a
      · subst n; simp [val]
      · by_cases ha : a < n
        · have hn : a < n+1 := by omega
          simp [val, he, ha, hn]
        · have hn : ¬ a < n+1 := by omega
          simp [val, he, ha, hn]

theorem disjoint_count (f g : Nat → Bool) (n : Nat)
    (hd : ∀ t, f t = true → g t = false) :
    count (fun t => xor (f t) (g t)) n = count f n + count g n := by
  induction n with
  | zero => rfl
  | succ n ih =>
      have hv : val (xor (f n) (g n)) = val (f n) + val (g n) := by
        cases hf : f n
        · cases g n <;> decide
        · have hg := hd n hf
          simp [hg, val]
      simp only [count, ih, hv]
      omega

theorem two_event_count (a b g : Nat) (ha : a ≤ g) (hb : b ≤ g)
    (hne : a ≠ b) :
    count (fun t => xor (disagreement (a+1) (b+1) t)
      (disagreement (a+1) (b+1) (t+1))) (g+1) = 2 := by
  have heq : (fun t => xor (disagreement (a+1) (b+1) t)
      (disagreement (a+1) (b+1) (t+1))) =
      (fun t => xor (decide (t=a)) (decide (t=b))) := by
    funext t
    exact two_endpoints a b t
  rw [heq, disjoint_count]
  · rw [impulse_count, impulse_count]
    have ha' : a < g+1 := by omega
    have hb' : b < g+1 := by omega
    simp [ha', hb']
  · intro t ht
    have hta : t=a := by simpa using ht
    have htb : t ≠ b := by omega
    simp [htb]

theorem count_split (f : Nat → Bool) (k n : Nat) :
    count f (k+n) = count f k + count (fun t => f (k+t)) n := by
  induction n with
  | zero => simp [count]
  | succ n ih =>
      rw [show k+(n+1) = (k+n)+1 by omega, count, ih, count]
      omega

def variation (x : Nat → Bool) : Nat → Nat :=
  count (fun t => xor (x t) (x (t+1)))

theorem bit_triangle : ∀ a b c : Bool,
    val (xor a c) ≤ val (xor a b) + val (xor b c) := by decide

theorem endpoint_distance (x : Nat → Bool) (n : Nat) :
    val (xor (x 0) (x n)) ≤ variation x n := by
  induction n with
  | zero => simp [variation, count, val]
  | succ n ih =>
      have ht := bit_triangle (x 0) (x n) (x (n+1))
      simp only [variation, count] at *
      omega

theorem two_transitions (x : Nat → Bool) (n k : Nat)
    (hk : k ≤ n) (h0 : x 0 = false) (hn : x n = false)
    (hmid : x k = true) : 2 ≤ variation x n := by
  have hleft := endpoint_distance x k
  have hright := endpoint_distance (fun t => x (k+t)) (n-k)
  have he : k+(n-k) = n := by omega
  simp [h0, hmid, he, hn, val] at hleft hright
  have hsum : variation x n = variation x k +
      variation (fun t => x (k+t)) (n-k) := by
    unfold variation
    have h := count_split (fun t => xor (x t) (x (t+1))) k (n-k)
    simpa [he, Nat.add_assoc] using h
  omega

#print axioms hamming_delay
#print axioms hamming_delay_unordered
#print axioms two_endpoints
#print axioms two_event_count
#print axioms two_transitions

end DelayMetric
