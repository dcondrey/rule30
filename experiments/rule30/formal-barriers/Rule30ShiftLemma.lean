import Std.Tactic

/-!
Kernel-checked shift lemma for the driven right half-line of Rule 30.

Rule 30 is `f a b d = a XOR (b OR d)`. The driven right half-line takes a
drive `c : Nat → Bool` (column 0, `c t` its value at time `t`) and a right
row `R : Nat → Bool`, where index `i` is cell `i + 1`. `hl c R t i` is cell
`i + 1` at time `t`: row 0 is `R`, and row `t + 1` applies Rule 30 with the
left neighbour of index 0 read from the drive `c t`.

`hl_add` (semigroup): running `s + t` steps equals running `s` steps and then
`t` more from the reached row under the drive shifted by `s`.

`shift_lemma`: if the drive has period `p` and the value at index 0 after `T`
steps is the same `v` for every right row, then the value at index 0 after
`T + k * p` steps is `v` for every right row and every `k`. One exact cone
at one depth is therefore an all-time certificate along the progression
`T + k * p`.

No `sorry`, `native_decide`, added axiom or imported certificate.
-/

namespace Rule30Shift

/-- Rule 30 local rule. -/
def f (a b d : Bool) : Bool := xor a (b || d)

/-- Driven right half-line: `hl c R t i` is cell `i + 1` at time `t`. -/
def hl (c : Nat → Bool) (R : Nat → Bool) : Nat → Nat → Bool
  | 0, i => R i
  | t + 1, i => f (if i = 0 then c t else hl c R t (i - 1)) (hl c R t i) (hl c R t (i + 1))

theorem hl_zero (c R : Nat → Bool) : hl c R 0 = R := by
  funext i
  rfl

theorem hl_add (c R : Nat → Bool) (s t i : Nat) :
    hl c R (s + t) i = hl (fun u => c (s + u)) (hl c R s) t i := by
  induction t generalizing i with
  | zero => rfl
  | succ t ih =>
    show hl c R ((s + t) + 1) i = _
    simp only [hl, ih]

theorem shift_lemma (c : Nat → Bool) (p T : Nat) (v : Bool)
    (hper : ∀ u, c (u + p) = c u) (hforce : ∀ R, hl c R T 0 = v) :
    ∀ R k, hl c R (T + k * p) 0 = v := by
  have hc : (fun u => c (p + u)) = c := by
    funext u
    rw [Nat.add_comm]
    exact hper u
  intro R k
  induction k generalizing R with
  | zero => simpa using hforce R
  | succ k ih =>
    have h : T + (k + 1) * p = p + (T + k * p) := by
      rw [Nat.succ_mul]
      generalize k * p = m
      omega
    rw [h, hl_add, hc]
    exact ih _

end Rule30Shift
