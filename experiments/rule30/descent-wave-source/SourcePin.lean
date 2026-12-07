import Std.Tactic

/-!
The center pin in terms of the run-end source one site to its right.
The discrepancy budget retains a possible center-equation error.
-/

namespace SourcePin

def gate (l c r : Bool) : Bool := xor l (c || r)
def source (r s : Bool) : Bool := r && !s
def pin (c nextC b nextB err : Bool) : Bool :=
  xor (xor nextC (c || b || nextB)) err

theorem source_or : ∀ c r s u : Bool,
    (c || r) = (c || source r s || source (gate c r s) (gate r s u)) := by decide

theorem neighbor_identity : ∀ l c r s u : Bool,
    l = pin c (gate l c r) (source r s)
      (source (gate c r s) (gate r s u)) false := by decide

theorem masked_neighbor : ∀ c r s u : Bool,
    (!c && r) = (!c && (source r s || source (gate c r s) (gate r s u))) := by decide

theorem local_budget : ∀ c nextC b nextB shiftedB nextShiftedB err shiftedErr : Bool,
    (xor (pin c nextC b nextB err)
      (pin c nextC shiftedB nextShiftedB shiftedErr)).toNat
      ≤ (xor b shiftedB).toNat + (xor nextB nextShiftedB).toNat
        + err.toNat + shiftedErr.toNat := by decide

theorem pointwise_budget
    (l c b err : Nat → Bool) (P t : Nat)
    (hp : ∀ j, l j = pin (c j) (c (j+1)) (b j) (b (j+1)) (err j))
    (hc : ∀ j, c (j+P) = c j) :
    (xor (l t) (l (t+P))).toNat
      ≤ (xor (b t) (b (t+P))).toNat
        + (xor (b (t+1)) (b (t+1+P))).toNat
        + (err t).toNat + (err (t+P)).toNat := by
  have hn : c (t+P+1) = c (t+1) := by
    rw [show t+P+1 = (t+1)+P by omega]
    exact hc (t+1)
  rw [hp t, hp (t+P), hc t, hn]
  rw [show t+P+1 = t+1+P by omega]
  exact local_budget (c t) (c (t+1)) (b t) (b (t+1))
    (b (t+P)) (b (t+1+P)) (err t) (err (t+P))

def count (f : Nat → Bool) : Nat → Nat
  | 0 => 0
  | n+1 => count f n + (f n).toNat

theorem interval_budget
    (l c b err : Nat → Bool) (P T : Nat)
    (hp : ∀ j, l j = pin (c j) (c (j+1)) (b j) (b (j+1)) (err j))
    (hc : ∀ j, c (j+P) = c j) :
    count (fun t => xor (l t) (l (t+P))) T
      ≤ count (fun t => xor (b t) (b (t+P))) T
        + count (fun t => xor (b (t+1)) (b (t+1+P))) T
        + count err T + count (fun t => err (t+P)) T := by
  induction T with
  | zero => simp [count]
  | succ t ih =>
      have h := pointwise_budget l c b err P t hp hc
      simp only [count]
      omega

theorem periodic_source_forces_left
    (l c b : Nat → Bool) (P : Nat)
    (hp : ∀ j, l j = pin (c j) (c (j+1)) (b j) (b (j+1)) false)
    (hc : ∀ j, c (j+P) = c j)
    (hb : ∀ j, b (j+P) = b j) : ∀ t, l (t+P) = l t := by
  intro t
  have hn : t+P+1 = (t+1)+P := by omega
  rw [hp (t+P), hp t, hn, hc t, hc (t+1), hb t, hb (t+1)]

theorem source_disagreement_witness
    (l c b : Nat → Bool) (P t : Nat)
    (hp : ∀ j, l j = pin (c j) (c (j+1)) (b j) (b (j+1)) false)
    (hc : ∀ j, c (j+P) = c j)
    (hd : l (t+P) ≠ l t) :
    b (t+P) ≠ b t ∨ b (t+1+P) ≠ b (t+1) := by
  by_cases h0 : b (t+P) = b t
  · right
    intro h1
    apply hd
    rw [hp (t+P), hp t, show t+P+1 = (t+1)+P by omega,
      hc t, hc (t+1), h0, h1]
  · exact Or.inl h0

#print axioms source_or
#print axioms neighbor_identity
#print axioms masked_neighbor
#print axioms local_budget
#print axioms interval_budget
#print axioms periodic_source_forces_left
#print axioms source_disagreement_witness

end SourcePin
