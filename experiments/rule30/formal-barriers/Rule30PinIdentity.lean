import Std.Tactic

/-!
Kernel-checked local identities of Rule 30 at the pinned column.

Rule 30 is `f a b d = a XOR (b OR d)`. At a cell with centre `c`, next value
`c'`, left neighbour `l` and right neighbour `r`, the update is
`c' = xor l (c || r)`.

`pin_forward`: the update forces `l = !c'` when `c = true` (the pin), and
forces `r = xor c' l` when `c = false`.

`pin_converse`: whenever the pin holds (`c = true → l = !c'`), some right
value `r` realises the update; `r = xor c' l` is a witness in both cases.
So the pin is the only constraint the update places on `(c, c', l)`.

`inverse_rule`: Rule 30 is left permutive, `a = xor (f a b d) (b || d)`.

All three are checked by exhaustion over `Bool` with `decide`.
No `sorry`, `native_decide`, added axiom or imported certificate.
-/

namespace Rule30Pin

/-- Rule 30 local rule. -/
def f (a b d : Bool) : Bool := xor a (b || d)

theorem pin_forward : ∀ c c' l r : Bool, c' = xor l (c || r) →
    (c = true → l = !c') ∧ (c = false → r = xor c' l) := by
  decide

theorem pin_converse : ∀ c c' l : Bool, (c = true → l = !c') →
    ∃ r : Bool, c' = xor l (c || r) := by
  intro c c' l h
  refine ⟨xor c' l, ?_⟩
  revert h
  revert c c' l
  decide

theorem inverse_rule : ∀ a b d : Bool, a = xor (f a b d) (b || d) := by
  unfold f
  decide

end Rule30Pin
