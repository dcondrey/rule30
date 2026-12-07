import Std.Tactic

/-!
The carry-signature update is Rule 30 on a driven left half-line.
The argument holds at every bit position and for arbitrary bit streams.
-/

namespace SignatureWall

abbrev Symbol := Fin 3
def nonzero (s : Symbol) : Bool := s.val != 0
def isTwo (s : Symbol) : Bool := s.val == 2
def emit (s : Symbol) (x : Bool) : Symbol :=
  if x then 2 else if isTwo s then 1 else 0
def choose (parity center : Bool) : Symbol :=
  if parity then 2 else if center then 1 else 0
def gate (l c r : Bool) : Bool := xor l (c || r)

theorem one_memory : ∀ (s : Symbol) (x : Bool),
    nonzero (emit s x) = (x || isTwo s) := by decide
theorem two_memory : ∀ (s : Symbol) (x y : Bool),
    nonzero (emit (emit s x) y) = (y || x) := by decide
theorem chosen_nonzero : ∀ p c : Bool,
    nonzero (choose p c) = (p || c) := by decide
theorem chosen_two : ∀ p c : Bool,
    isTwo (choose p c) = p := by decide

def state (z : Nat → Bool) (initial : Symbol) : Nat → Symbol
  | 0 => initial
  | n+1 => emit (state z initial n) (z n)
def output (z : Nat → Bool) (initial : Symbol) (n : Nat) : Bool :=
  xor (z n) (nonzero (state z initial n))

theorem output_zero (z : Nat → Bool) (initial : Symbol) :
    output z initial 0 = xor (z 0) (nonzero initial) := rfl
theorem output_one (z : Nat → Bool) (initial : Symbol) :
    output z initial 1 = xor (z 1) (z 0 || isTwo initial) := by
  simp only [output, state, one_memory]
theorem output_later (z : Nat → Bool) (initial : Symbol) (n : Nat) :
    output z initial (n+2) = xor (z (n+2)) (z (n+1) || z n) := by
  simp only [output, state, two_memory]

def signatureStep (s : Nat → Bool) (center : Bool) (n : Nat) : Bool :=
  output (fun k => s (k+1)) (choose (s 0) center) n
def wall (s : Nat → Bool) (center : Bool) : Nat → Bool
  | 0 => gate (s 1) (s 0) center
  | n+1 => gate (s (n+2)) (s (n+1)) (s n)

theorem signature_is_wall (s : Nat → Bool) (center : Bool) :
    signatureStep s center = wall s center := by
  funext n
  cases n with
  | zero =>
      simp only [signatureStep, output_zero, chosen_nonzero, wall, gate]
  | succ n =>
      cases n with
      | zero =>
          change output (fun k => s (k+1)) (choose (s 0) center) 1 =
            gate (s 2) (s 1) (s 0)
          simp only [output_one, chosen_two, gate]
      | succ n =>
          simp only [signatureStep, output_later, wall, gate]

theorem highest_bit_advance (s : Nat → Bool) (center : Bool) (m : Nat)
    (htop : s m = true) (htail : ∀ k, m < k → s k = false) :
    wall s center (m+1) = true ∧
      ∀ k, m+1 < k → wall s center k = false := by
  constructor
  · simp only [wall, gate, htail (m+2) (by omega),
      htail (m+1) (by omega), htop]
    decide
  · intro k hk
    cases k with
    | zero => omega
    | succ n =>
        simp only [wall, gate, htail (n+2) (by omega),
          htail (n+1) (by omega), htail n (by omega)]
        decide

theorem signature_highest_bit_advance (s : Nat → Bool) (center : Bool) (m : Nat)
    (htop : s m = true) (htail : ∀ k, m < k → s k = false) :
    signatureStep s center (m+1) = true ∧
      ∀ k, m+1 < k → signatureStep s center k = false := by
  rw [signature_is_wall]
  exact highest_bit_advance s center m htop htail

theorem generator_highest_bit_advance
    (z : Nat → Bool) (initial : Symbol) (m : Nat)
    (htop : z m = true) (htail : ∀ k, m < k → z k = false) :
    output z initial (m+2) = true ∧
      ∀ k, m+2 < k → output z initial k = false := by
  constructor
  · simp only [output_later, htail (m+2) (by omega),
      htail (m+1) (by omega), htop]
    decide
  · intro k hk
    have heq : k = (k-2)+2 := by omega
    rw [heq, output_later]
    simp only [htail (k-2+2) (by omega), htail (k-2+1) (by omega),
      htail (k-2) (by omega)]
    decide

#print axioms two_memory
#print axioms signature_is_wall
#print axioms highest_bit_advance
#print axioms signature_highest_bit_advance
#print axioms generator_highest_bit_advance

end SignatureWall
