import DelayMetric

namespace FiniteOrigin

-- x t j denotes the ordinary cell at spatial coordinate -j.
def Evolves (x : Nat → Nat → Bool) : Prop :=
  ∀ t j, x (t+1) (j+1) = xor (x t (j+2)) ((x t (j+1)) || (x t j))

def Seed (x : Nat → Nat → Bool) : Prop :=
  x 0 0 = true ∧ ∀ j, 0 < j → x 0 j = false

def PeriodicFrom (x : Nat → Nat → Bool) (T P : Nat) : Prop :=
  ∀ t, T ≤ t → x (t+P) 0 = x t 0

def defect (x : Nat → Nat → Bool) (P j t : Nat) : Bool :=
  xor (x (t+P) j) (x t j)

theorem inverse_gate : ∀ a b c : Bool,
    xor (xor a (b || c)) (b || c) = a := by decide

theorem inverse (x : Nat → Nat → Bool) (he : Evolves x) (t j : Nat) :
    x t (j+2) = xor (x (t+1) (j+1)) ((x t (j+1)) || (x t j)) := by
  rw [he t j, inverse_gate]

theorem advancing_edge (x : Nat → Nat → Bool) (he : Evolves x) (hs : Seed x) :
    ∀ t, x t t = true ∧ ∀ j, t < j → x t j = false := by
  intro t
  induction t with
  | zero => exact hs
  | succ t ih =>
      constructor
      · rw [he t t, ih.2 (t+2) (by omega), ih.2 (t+1) (by omega), ih.1]
        decide
      · intro j hj
        have hjpos : 0 < j := by omega
        obtain ⟨k, hk⟩ := Nat.exists_eq_succ_of_ne_zero (by omega : j ≠ 0)
        subst j
        rw [he t k, ih.2 (k+2) (by omega), ih.2 (k+1) (by omega),
          ih.2 k (by omega)]
        decide

theorem agreement_cone (x : Nat → Nat → Bool) (he : Evolves x)
    (T P J : Nat) (hc : PeriodicFrom x T P)
    (hl : ∀ t, T ≤ t → t < T+J → x (t+P) 1 = x t 1) :
    ∀ d, 0 < d → ∀ t, T ≤ t → t+d ≤ T+J → x (t+P) d = x t d := by
  intro d
  induction d using Nat.strongRecOn with
  | ind d ih =>
      intro hd t ht htd
      by_cases hd1 : d=1
      · subst d
        exact hl t ht (by omega)
      · have hd2 : 2 ≤ d := by omega
        have hdi : d=(d-2)+2 := by omega
        rw [hdi, inverse x he (t+P) (d-2), inverse x he t (d-2)]
        have hprev : d-2+1=d-1 := by omega
        rw [hprev]
        have htime : t+P+1=t+1+P := by omega
        rw [htime, ih (d-1) (by omega) (by omega) (t+1) (by omega) (by omega),
          ih (d-1) (by omega) (by omega) t ht (by omega)]
        by_cases hd0 : d-2=0
        · rw [hd0, hc t ht]
        · rw [ih (d-2) (by omega) (by omega) t ht (by omega)]

theorem mismatch_window (x : Nat → Nat → Bool) (he : Evolves x) (hs : Seed x)
    (T P : Nat) (hp : 0 < P) (hc : PeriodicFrom x T P) :
    ∃ t, T ≤ t ∧ t < 2*T+P ∧ x (t+P) 1 ≠ x t 1 := by
  apply Classical.byContradiction
  intro hn
  have hl : ∀ t, T ≤ t → t < T+(T+P) → x (t+P) 1 = x t 1 := by
    intro t ht hbound
    apply Classical.byContradiction
    intro hne
    exact hn ⟨t, ht, by omega, hne⟩
  have ha := agreement_cone x he T P (T+P) hc hl (T+P) (by omega) T
    (by omega) (by omega)
  have hedge := advancing_edge x he hs
  rw [(hedge (T+P)).1, (hedge T).2 (T+P) (by omega)] at ha
  contradiction

theorem xor_false_iff : ∀ a b : Bool, xor a b = false ↔ a=b := by decide
theorem xor_true_iff : ∀ a b : Bool, xor a b = true ↔ a≠b := by decide

-- This is the actual center equation, not an independently prescribed drive.
def Glued (x : Nat → Nat → Bool) (r : Nat → Bool) : Prop :=
  ∀ t, x (t+1) 0 = xor (x t 1) ((x t 0) || r t)

theorem pin_gate : ∀ a b : Bool, xor a (true || b) = !a := by decide
theorem not_injective : ∀ a b : Bool, (!a)=(!b) → a=b := by decide

theorem one_phase_agreement (x : Nat → Nat → Bool) (r : Nat → Bool)
    (hg : Glued x r) (T P : Nat) (hc : PeriodicFrom x T P)
    (t : Nat) (ht : T ≤ t) (h1 : x t 0 = true) :
    x (t+P) 1 = x t 1 := by
  have hnext := hc (t+1) (by omega)
  have hphase := hc t ht
  rw [show t+1+P=t+P+1 by omega, hg (t+P), hg t, hphase, h1,
    pin_gate, pin_gate] at hnext
  exact not_injective _ _ hnext

theorem derivative_gate : ∀ a b c d e : Bool,
    (e=true → a=b) →
    xor (xor c (a || e)) (xor d (b || e)) = xor (xor a b) (xor c d) := by
  decide

theorem left_derivative (x : Nat → Nat → Bool) (r : Nat → Bool)
    (he : Evolves x) (hg : Glued x r) (T P : Nat) (hc : PeriodicFrom x T P)
    (t : Nat) (ht : T ≤ t) :
    defect x P 2 t = xor (defect x P 1 t) (defect x P 1 (t+1)) := by
  unfold defect
  rw [inverse x he (t+P) 0, inverse x he t 0]
  simp only [Nat.zero_add]
  rw [hc t ht, show t+P+1=t+1+P by omega]
  exact derivative_gate _ _ _ _ _ (one_phase_agreement x r hg T P hc t ht)

theorem paired_window (x : Nat → Nat → Bool) (r : Nat → Bool)
    (he : Evolves x) (hs : Seed x) (hg : Glued x r)
    (T P U : Nat) (hp : 0 < P) (hc : PeriodicFrom x T P)
    (hU : 2*T+P ≤ U) (hstart : x T 0 = true) (hend : x U 0 = true) :
    2 ≤ DelayMetric.count (fun t => defect x P 2 (T+t)) (U-T) := by
  obtain ⟨t, ht, hbound, hne⟩ := mismatch_window x he hs T P hp hc
  have hd0 : defect x P 1 T = false :=
    (xor_false_iff _ _).2 (one_phase_agreement x r hg T P hc T (by omega) hstart)
  have hdU : defect x P 1 U = false :=
    (xor_false_iff _ _).2 (one_phase_agreement x r hg T P hc U (by omega) hend)
  have hdmid : defect x P 1 t = true := (xor_true_iff _ _).2 hne
  have htwo := DelayMetric.two_transitions (fun s => defect x P 1 (T+s))
    (U-T) (t-T) (by omega) (by simpa using hd0)
    (by simpa [show T+(U-T)=U by omega] using hdU)
    (by simpa [show T+(t-T)=t by omega] using hdmid)
  have hfun : (fun s => defect x P 2 (T+s)) =
      (fun s => xor (defect x P 1 (T+s)) (defect x P 1 (T+(s+1)))) := by
    funext s
    exact left_derivative x r he hg T P hc (T+s) (by omega)
  rw [hfun]
  exact htwo

theorem periodic_multiple (x : Nat → Nat → Bool) (T P : Nat)
    (hc : PeriodicFrom x T P) (k : Nat) : PeriodicFrom x T (k*P) := by
  intro t ht
  induction k with
  | zero => simp
  | succ k ih =>
      rw [Nat.add_mul, Nat.one_mul, ← Nat.add_assoc, hc (t+k*P) (by omega), ih]

def blocks : Nat → Nat
  | 0 => 0
  | n+1 => 2*blocks n+1

theorem blocks_formula (n : Nat) : blocks n = 2^n-1 := by
  induction n with
  | zero => rfl
  | succ n ih =>
      rw [blocks, ih, Nat.two_pow_succ]
      have hpos := Nat.two_pow_pos n
      omega

theorem dyadic_count (x : Nat → Nat → Bool) (r : Nat → Bool)
    (he : Evolves x) (hs : Seed x) (hg : Glued x r)
    (T P span : Nat) (hp : 0 < P) (hc : PeriodicFrom x T P)
    (hspan : PeriodicFrom x T span) (hbig : T+P ≤ span) (h1 : x T 0 = true) :
    ∀ n, 2*n ≤ DelayMetric.count (fun t => defect x P 2 (T+t)) (blocks n*span) := by
  intro n
  induction n with
  | zero => simp [blocks, DelayMetric.count]
  | succ n ih =>
      let L := blocks n*span
      let L' := blocks (n+1)*span
      have hlen : L'=2*L+span := by
        simp only [L', L, blocks, Nat.add_mul, Nat.one_mul, Nat.mul_assoc]
      have hW : x (T+L) 0 = true := by
        rw [periodic_multiple x T span hspan (blocks n) T (by omega), h1]
      have hU : x (T+L') 0 = true := by
        rw [periodic_multiple x T span hspan (blocks (n+1)) T (by omega), h1]
      have hwindow := paired_window x r he hs hg (T+L) P (T+L') hp
        (fun t ht => hc t (by omega)) (by omega) hW hU
      have heq : L+(L'-L)=L' := by omega
      have hsplit := DelayMetric.count_split (fun t => defect x P 2 (T+t)) L (L'-L)
      rw [heq] at hsplit
      have hfun : (fun t => defect x P 2 (T+(L+t))) =
          (fun t => defect x P 2 (T+L+t)) := by
        funext t
        rw [Nat.add_assoc]
      rw [hfun] at hsplit
      have hlength : T+L'-(T+L)=L'-L := by omega
      rw [hlength] at hwindow
      change 2*n ≤ DelayMetric.count (fun t => defect x P 2 (T+t)) L at ih
      change 2*(n+1) ≤ DelayMetric.count (fun t => defect x P 2 (T+t)) L'
      omega

theorem count_mono (f : Nat → Bool) (a b : Nat) (hab : a ≤ b) :
    DelayMetric.count f a ≤ DelayMetric.count f b := by
  have he : a+(b-a)=b := by omega
  have hs := DelayMetric.count_split f a (b-a)
  rw [he] at hs
  omega

theorem finite_horizon_bound (x : Nat → Nat → Bool) (r : Nat → Bool)
    (he : Evolves x) (hs : Seed x) (hg : Glued x r)
    (T P span n N : Nat) (hp : 0 < P) (hc : PeriodicFrom x T P)
    (hspan : PeriodicFrom x T span) (hbig : T+P ≤ span) (h1 : x T 0 = true)
    (hhorizon : T+(2^n-1)*span ≤ N) :
    2*n ≤ DelayMetric.count (fun t => defect x P 2 (T+t)) (N-T) := by
  have hd := dyadic_count x r he hs hg T P span hp hc hspan hbig h1 n
  have hm := count_mono (fun t => defect x P 2 (T+t)) (blocks n*span) (N-T)
    (by rw [blocks_formula]; omega)
  omega

theorem period_multiple_bound (x : Nat → Nat → Bool) (r : Nat → Bool)
    (he : Evolves x) (hs : Seed x) (hg : Glued x r)
    (T p q k n N : Nat) (hp : 0 < p) (hq : 0 < q)
    (hc : PeriodicFrom x T p) (hbig : T+q*p ≤ k*p) (h1 : x T 0 = true)
    (hhorizon : T+(2^n-1)*(k*p) ≤ N) :
    2*n ≤ DelayMetric.count (fun t => defect x (q*p) 2 (T+t)) (N-T) := by
  exact finite_horizon_bound x r he hs hg T (q*p) (k*p) n N
    (Nat.mul_pos hq hp) (periodic_multiple x T p hc q)
    (periodic_multiple x T p hc k) hbig h1 hhorizon

#print axioms advancing_edge
#print axioms mismatch_window
#print axioms left_derivative
#print axioms paired_window
#print axioms dyadic_count
#print axioms finite_horizon_bound
#print axioms period_multiple_bound

end FiniteOrigin
