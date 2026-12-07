import Std.Tactic

namespace IsolatedPulse

def gate (a b c : Bool) : Bool := xor a (b || c)

theorem zero_image_from_one : ∀ a b c d e : Bool,
    gate true a b = false → gate a b c = false →
    gate b c d = false → gate c d e = false →
    a = true ∧ b = true ∧ c = true := by decide

-- No center equation is assumed. Only the four right-column equations enter.
theorem pulse_obstruction (c r s u v w : Nat → Bool)
    (er : ∀ t, r (t+1) = gate (c t) (r t) (s t))
    (es : ∀ t, s (t+1) = gate (r t) (s t) (u t))
    (eu : ∀ t, u (t+1) = gate (s t) (u t) (v t))
    (ev : ∀ t, v (t+1) = gate (u t) (v t) (w t))
    (hc0 : c 0 = false) (hc1 : c 1 = false) (hc2 : c 2 = true)
    (hc3 : c 3 = false) (hc4 : c 4 = false) (hc5 : c 5 = false)
    (hr0 : r 0 = false) (hr1 : r 1 = false)
    (hr3 : r 3 = false) (hr4 : r 4 = false)
    (hr5 : r 5 = false) (hr6 : r 6 = false) : False := by
  have hs3 : s 3 = false := by simpa [gate, hc3, hr3, hr4] using (er 3).symm
  have hs4 : s 4 = false := by simpa [gate, hc4, hr4, hr5] using (er 4).symm
  have hs5 : s 5 = false := by simpa [gate, hc5, hr5, hr6] using (er 5).symm
  have hu3 : u 3 = false := by simpa [gate, hr3, hs3, hs4] using (es 3).symm
  have hu4 : u 4 = false := by simpa [gate, hr4, hs4, hs5] using (es 4).symm
  have hv3 : v 3 = false := by simpa [gate, hs3, hu3, hu4] using (eu 3).symm
  have hpred := zero_image_from_one (r 2) (s 2) (u 2) (v 2) (w 2)
    (by simpa [hc2, hr3] using (er 2).symm)
    ((es 2).symm.trans hs3) ((eu 2).symm.trans hu3) ((ev 2).symm.trans hv3)
  have hr2 := hpred.1
  have hs0 : s 0 = false := by simpa [gate, hc0, hr0, hr1] using (er 0).symm
  have hs1 : s 1 = true := by simpa [gate, hc1, hr1, hr2] using (er 1).symm
  have hu0 : u 0 = true := by simpa [gate, hr0, hs0, hs1] using (es 0).symm
  have hu1 : u 1 = true := by simpa [gate, hs0, hu0] using eu 0
  have hu2 : u 2 = false := by simpa [gate, hs1, hu1] using eu 1
  simp [hu2] at hpred

-- A zero during a zero-boundary stretch forces the preceding neighbor zero.
theorem zero_predecessor : ∀ a b : Bool, gate false a b = false → a = false := by
  decide

abbrev Front := Bool × Bool × Bool × Bool
def frontStep (q : Front) : Front :=
  (q.1, q.1 || q.2.1, gate q.1 q.2.1 q.2.2.1,
    gate q.2.1 q.2.2.1 q.2.2.2)
def stable (b : Bool) : Front := (true,true,false,b)
def single : Front := (true,false,false,false)
def triple : Front := (true,true,true,false)

theorem stable_step : ∀ b : Bool, frontStep (stable b) = stable (!b) := by decide
theorem single_two : frontStep (frontStep single) = stable false := by decide
theorem triple_two : frontStep (frontStep triple) = stable true := by decide

theorem arbitrary_front_two : ∀ a b c : Bool,
    frontStep (frontStep (true,a,b,c)) = stable (a && (b || c)) := by decide

theorem prehistory_front_two : ∀ q h k : Bool,
    frontStep (frontStep (true,q,q || h,xor q (h || k))) = stable q := by decide

def run : Nat → Front → Front
  | 0, q => q
  | n+1, q => run n (frontStep q)

theorem run_stable (n : Nat) (b : Bool) :
    run n (stable b) = stable (if n % 2 = 0 then b else !b) := by
  induction n generalizing b with
  | zero => rfl
  | succ n ih =>
      rw [run, stable_step, ih]
      by_cases hn : n % 2 = 0
      · have hs : (n+1) % 2 ≠ 0 := by omega
        simp [hn, hs]
      · have hs : (n+1) % 2 = 0 := by omega
        simp [hn, hs]

theorem run_two (n : Nat) (q : Front) :
    run (n+2) q = run n (frontStep (frontStep q)) := rfl

def seed (p : Nat) : Front := if p % 2 = 0 then single else triple

theorem arrival (p : Nat) (hp : 3 ≤ p) :
    run (p-1) (seed p) = stable true := by
  have hlen : p-1 = (p-3)+2 := by omega
  rw [hlen, run_two]
  by_cases he : p % 2 = 0
  · have hn : (p-3) % 2 ≠ 0 := by omega
    simp [seed, he, single_two, run_stable, hn]
  · have hn : (p-3) % 2 = 0 := by omega
    simp [seed, he, triple_two, run_stable, hn]

theorem arrival_from_two (p : Nat) (hp : 3 ≤ p) (q : Front)
    (hq : frontStep (frontStep q) = stable (if p % 2 = 0 then false else true)) :
    run (p-1) q = stable true := by
  have hlen : p-1 = (p-3)+2 := by omega
  rw [hlen, run_two, hq, run_stable]
  by_cases he : p % 2 = 0
  · have hn : (p-3) % 2 ≠ 0 := by omega
    simp [he, hn]
  · have hn : (p-3) % 2 = 0 := by omega
    simp [he, hn]

theorem pulse_response (c r s u v w : Nat → Bool)
    (er : ∀ t, r (t+1) = gate (c t) (r t) (s t))
    (es : ∀ t, s (t+1) = gate (r t) (s t) (u t))
    (eu : ∀ t, u (t+1) = gate (s t) (u t) (v t))
    (ev : ∀ t, v (t+1) = gate (u t) (v t) (w t))
    (hc0 : c 0 = true) (hc1 : c 1 = false)
    (hc2 : c 2 = false) (hc3 : c 3 = false)
    (hr0 : r 0 = true) (hs0 : s 0 = true)
    (hu0 : u 0 = false) (hv0 : v 0 = true) :
    r 1 = false ∧ r 2 = false ∧ r 3 = false ∧ r 4 = true := by
  have hr1 : r 1 = false := by simpa [gate, hc0, hr0, hs0] using er 0
  have hs1 : s 1 = false := by simpa [gate, hr0, hs0, hu0] using es 0
  have hu1 : u 1 = false := by simpa [gate, hs0, hu0, hv0] using eu 0
  have hv1 : v 1 = true := by simpa [gate, hu0, hv0] using ev 0
  have hr2 : r 2 = false := by simpa [gate, hc1, hr1, hs1] using er 1
  have hs2 : s 2 = false := by simpa [gate, hr1, hs1, hu1] using es 1
  have hu2 : u 2 = true := by simpa [gate, hs1, hu1, hv1] using eu 1
  have hr3 : r 3 = false := by simpa [gate, hc2, hr2, hs2] using er 2
  have hs3 : s 3 = true := by simpa [gate, hr2, hs2, hu2] using es 2
  have hr4 : r 4 = true := by simpa [gate, hc3, hr3, hs3] using er 3
  exact ⟨hr1, hr2, hr3, hr4⟩

#print axioms pulse_obstruction
#print axioms zero_predecessor
#print axioms run_stable
#print axioms arrival
#print axioms arbitrary_front_two
#print axioms prehistory_front_two
#print axioms arrival_from_two
#print axioms pulse_response

end IsolatedPulse
