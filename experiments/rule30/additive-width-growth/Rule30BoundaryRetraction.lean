import Std.Tactic

/-!
All-length boundary retraction for the interaction-width argument.
This file proves the Boolean back-solving identity and its integer
mixed-difference consequence. It does not formalize the complete
normal-form theorem for additive functionals.
-/

namespace Rule30BoundaryRetraction

def gate (a b c : Bool) : Bool := xor a (b || c)

def forward : List Bool → List Bool
  | a :: b :: c :: rest => gate a b c :: forward (b :: c :: rest)
  | _ => []

def back : List Bool → Bool × Bool × List Bool
  | [] => (false, false, [])
  | q :: rest =>
      let r := back rest
      (xor q (r.1 || r.2.1), r.1, r.2.1 :: r.2.2)

def unpack (r : Bool × Bool × List Bool) : List Bool :=
  r.1 :: r.2.1 :: r.2.2

theorem gate_cancel (q a b : Bool) : gate (xor q (a || b)) a b = q := by
  cases q <;> cases a <;> cases b <;> decide

theorem forward_back_right (v : List Bool) (right : Bool) :
    forward (unpack (back v) ++ [right]) = v ++ [right] := by
  induction v with
  | nil => simp [back, unpack, forward, gate]
  | cons q rest ih =>
      rcases h : back rest with ⟨a, b, tail⟩
      simp only [back, h, unpack, List.cons_append, forward, gate_cancel]
      simpa [h, unpack] using congrArg (List.cons q) ih

theorem forward_endpoints (v : List Bool) (left right : Bool) :
    forward (left :: (unpack (back v) ++ [right])) =
      xor left ((back v).1 || (back v).2.1) :: (v ++ [right]) := by
  rcases h : back v with ⟨a, b, tail⟩
  have base := forward_back_right v right
  simp only [h, unpack, List.cons_append, forward] at base ⊢
  exact congrArg (List.cons (gate left a b)) base

def mixed (h : List Bool → Int) (v : List Bool) : Int :=
  h (true :: (v ++ [true])) - h (true :: (v ++ [false])) -
  h (false :: (v ++ [true])) + h (false :: (v ++ [false]))

def pulledMixed (h : List Bool → Int) (v : List Bool) : Int :=
  h (forward (true :: (unpack (back v) ++ [true]))) -
  h (forward (true :: (unpack (back v) ++ [false]))) -
  h (forward (false :: (unpack (back v) ++ [true]))) +
  h (forward (false :: (unpack (back v) ++ [false])))

theorem mixed_retraction (h : List Bool → Int) (v : List Bool) :
    pulledMixed h v =
      if (back v).1 || (back v).2.1 then -(mixed h v) else mixed h v := by
  simp only [pulledMixed, forward_endpoints]
  cases hb : ((back v).1 || (back v).2.1) <;>
    simp [mixed] <;> omega

theorem nonzero_mixed_survives (h : List Bool → Int) (v : List Bool)
    (hn : mixed h v ≠ 0) : pulledMixed h v ≠ 0 := by
  rw [mixed_retraction]
  split <;> omega

#print axioms forward_endpoints
#print axioms mixed_retraction
#print axioms nonzero_mixed_survives

end Rule30BoundaryRetraction
