import SignatureWall
import Init.Data.Nat.Bitwise.Lemmas

/-!
Constructive finite-signature entry for every prescribed boundary history.

The unchanged SignatureWall dependency identifies its `wall` exactly with
Rule 30 on the driven left half-line. This file proves the forward word
factorization, identifies a word's zero-input cascade with successive
interior-scan parities, and proves exact entry at every time at least the
canonical binary length of the initial natural number.

No mortality claim, periodic-drive hypothesis, or finite-prefix-to-infinite
inference is used. The final equalities are equalities of whole bit streams.
The integer is represented by Nat.testBit; the separate packed bitwise
formula for H_c is not re-formalized here.

Dependency compilation and the final kernel check are reproduced by
verify_finite_signature_entry.py, which uses a temporary import directory.
-/

namespace FiniteSignatureEntry
open SignatureWall
abbrev Stream := Nat → Bool
abbrev Word := List Symbol
def zero : Stream := fun _ => false
def tail (s : Stream) : Stream := fun n => s (n+1)
def drop (s : Stream) (t : Nat) : Stream := fun n => s (n+t)

def act : Word → Stream → Stream
  | [], s => s
  | a::w, s => act w (output s a)
def root : Word → Bool → Bool
  | [], b => b
  | a::w, b => root w (xor b (nonzero a))
def residual : Word → Bool → Word
  | [], _ => []
  | a::w, b => emit a b :: residual w (xor b (nonzero a))

theorem state_tail (s : Stream) (a : Symbol) (n : Nat) :
    state s a (n+1) = state (tail s) (emit a (s 0)) n := by
  induction n with
  | zero => rfl
  | succ n ih =>
      change emit (state s a (n+1)) (s (n+1)) =
        emit (state (tail s) (emit a (s 0)) n) ((tail s) n)
      rw [ih]
      rfl

theorem output_tail (s : Stream) (a : Symbol) :
    tail (output s a) = output (tail s) (emit a (s 0)) := by
  funext n
  simp only [tail, output, state_tail]

theorem act_root (w : Word) (s : Stream) :
    act w s 0 = root w (s 0) := by
  induction w generalizing s with
  | nil => rfl
  | cons a w ih => simp only [act, root, ih, output_zero]

theorem residual_length (w : Word) (b : Bool) :
    (residual w b).length = w.length := by
  induction w generalizing b with
  | nil => rfl
  | cons a w ih => simp only [residual, List.length_cons, ih]

theorem act_tail (w : Word) (s : Stream) :
    tail (act w s) = act (residual w (s 0)) (tail s) := by
  induction w generalizing s with
  | nil => rfl
  | cons a w ih =>
      simp only [act, ih, residual, output_zero, output_tail]

theorem act_append (u v : Word) (s : Stream) :
    act (u ++ v) s = act v (act u s) := by
  induction u generalizing s with
  | nil => rfl
  | cons a u ih => simp only [List.cons_append, act, ih]

theorem wall_act (w : Word) (s : Stream) (c : Bool) :
    wall (act w s) c =
      act (residual w (s 0) ++ [choose (root w (s 0)) c]) (tail s) := by
  rw [← signature_is_wall]
  change output (tail (act w s)) (choose (act w s 0) c) = _
  rw [act_tail, act_root, act_append]
  rfl

def orbit (s : Stream) (c : Nat → Bool) : Nat → Stream
  | 0 => s
  | t+1 => wall (orbit s c t) (c t)
def core (s : Stream) (c : Nat → Bool) : Nat → Word
  | 0 => []
  | t+1 => residual (core s c t) (s t) ++
      [choose (root (core s c t) (s t)) (c t)]

theorem core_length (s : Stream) (c : Nat → Bool) (t : Nat) :
    (core s c t).length = t := by
  induction t with
  | zero => rfl
  | succ t ih => simp only [core, List.length_append, residual_length,
      List.length_cons, List.length_nil, ih]

theorem orbit_factorization (s : Stream) (c : Nat → Bool) (t : Nat) :
    orbit s c t = act (core s c t) (drop s t) := by
  induction t with
  | zero => rfl
  | succ t ih =>
      rw [orbit, ih, wall_act]
      have hzero : drop s t 0 = s t := by simp only [drop, Nat.zero_add]
      rw [hzero]
      change act (residual (core s c t) (s t) ++
        [choose (root (core s c t) (s t)) (c t)]) (tail (drop s t)) = _
      have hd : tail (drop s t) = drop s (t+1) := by
        funext n
        simp only [tail, drop]
        congr 1
        omega
      rw [hd]
      rfl

-- The one-bit section at zero is precisely the interior carry scan E.
def interior (w : Word) : Word := residual w false
-- Its root output is the parity of the nonzero letters.
def parity : Word → Bool
  | [] => false
  | a::w => xor (nonzero a) (parity w)

theorem root_parity (w : Word) (b : Bool) :
    root w b = xor b (parity w) := by
  induction w generalizing b with
  | nil => cases b <;> rfl
  | cons a w ih =>
      simp only [root, parity, ih]
      cases b <;> cases nonzero a <;> cases parity w <;> rfl

def signature (w : Word) : Nat → Bool
  | 0 => parity w
  | n+1 => signature (interior w) n

theorem signature_is_cascade (w : Word) (n : Nat) :
    signature w n = act w zero n := by
  induction n generalizing w with
  | zero => simp only [signature, act_root, zero, root_parity, Bool.false_xor]
  | succ n ih =>
      change signature (interior w) n = tail (act w zero) n
      rw [act_tail]
      exact ih (interior w)

theorem finite_stream_entry (s : Stream) (c : Nat → Bool) (N t : Nat)
    (finite : ∀ n, N ≤ n → s n = false) (ht : N ≤ t) :
    (core s c t).length = t ∧ orbit s c t = signature (core s c t) := by
  constructor
  · exact core_length s c t
  · rw [orbit_factorization]
    have hd : drop s t = zero := by
      funext n
      exact finite (n+t) (by omega)
    rw [hd]
    funext n
    exact (signature_is_cascade (core s c t) n).symm

def bitLength (x : Nat) : Nat := if x = 0 then 0 else x.log2 + 1

theorem bitLength_bound (x : Nat) : x < 2 ^ bitLength x := by
  by_cases hx : x = 0
  · simp [bitLength, hx]
  · simp only [bitLength, hx, if_false]
    exact Nat.lt_log2_self

theorem finite_integer_entry (x : Nat) (c : Nat → Bool) (t : Nat)
    (ht : bitLength x ≤ t) :
    (core x.testBit c t).length = t ∧
      orbit x.testBit c t = signature (core x.testBit c t) := by
  apply finite_stream_entry x.testBit c (bitLength x) t
  · intro n hn
    apply Nat.testBit_lt_two_pow
    exact Nat.lt_of_lt_of_le (bitLength_bound x)
      (Nat.pow_le_pow_right (by omega) hn)
  · exact ht

-- These controls reject reversing the new word and erasing the initial
-- input before its bit-length threshold, respectively.
theorem wrong_word_order_control :
    orbit (Nat.testBit 3) (fun _ => false) 2 ≠ signature [0, 2] := by
  intro h
  have hc := congrFun h 1
  exact (by decide :
    orbit (Nat.testBit 3) (fun _ => false) 2 1 ≠ signature [0, 2] 1) hc

theorem too_early_entry_control :
    orbit (Nat.testBit 2) (fun _ => false) 1 ≠
      signature (core (Nat.testBit 2) (fun _ => false) 1) := by
  intro h
  have hc := congrFun h 0
  exact (by decide :
    orbit (Nat.testBit 2) (fun _ => false) 1 0 ≠
      signature (core (Nat.testBit 2) (fun _ => false) 1) 0) hc

#print axioms orbit_factorization
#print axioms signature_is_cascade
#print axioms finite_stream_entry
#print axioms finite_integer_entry
#print axioms wrong_word_order_control
#print axioms too_early_entry_control
end FiniteSignatureEntry
