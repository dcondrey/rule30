import Std.Tactic

/-!
An initial concrete P2 reduction kernel.

Coordinates: `caStep` updates a cellular-automaton configuration indexed by
the fixed spatial coordinate `Int`; `center` observes coordinate zero from
the singleton seed. No endpoint morphism named F is used in this file.

The ordered-energy recurrence below is quantified over finite integer words,
with an explicit correction for a final unpaired block. Its even-word
specialization applies to every nonfinal dyadic merge. The local Rule 30
pair formula supplies a separate, concrete CA correspondence.

This is not the shell-prefix comparison, a decay estimate, or a proof of P2.
All theorems use kernel reduction or ordinary proof terms: no `sorry`,
`native_decide`, imported certificate, or assumed missing conclusion.
-/

namespace Rule30Research

abbrev CAConfig := Int → Bool

def caRule (left center right : Bool) : Bool :=
  Bool.xor left (center || right)

def caStep (a : CAConfig) : CAConfig :=
  fun x => caRule (a (x - 1)) (a x) (a (x + 1))

def caEvolve : Nat → CAConfig → CAConfig
  | 0, a => a
  | t + 1, a => caStep (caEvolve t a)

def singleton : CAConfig := fun x => x == 0

def center (t : Nat) : Bool := caEvolve t singleton 0

def sign (bit : Bool) : Int := if bit then -1 else 1

def pairMean (left center right : Bool) : Int :=
  (if !center && (left == right) then 1 else 0) -
  (if center && !left then 1 else 0)

theorem ca_adjacent_sign_sum (left center right : Bool) :
    sign center + sign (caRule left center right) =
      2 * pairMean left center right := by
  cases left <;> cases center <;> cases right <;> decide

theorem center_adjacent_sign_sum (t : Nat) :
    sign (center t) + sign (center (t + 1)) =
      2 * pairMean (caEvolve t singleton (-1))
        (caEvolve t singleton 0) (caEvolve t singleton 1) := by
  exact ca_adjacent_sign_sum _ _ _

def energy : List Int → Int
  | [] => 0
  | x :: xs => x * x + energy xs

def merge : List Int → List Int
  | [] => []
  | [x] => [x]
  | x :: y :: xs => (x + y) :: merge xs

def contrast : List Int → Int
  | [] => 0
  | [_] => 0
  | x :: y :: xs => (x - y) * (x - y) + contrast xs

def terminalSquare : List Int → Int
  | [] => 0
  | [x] => x * x
  | _ :: _ :: xs => terminalSquare xs

theorem pair_energy_identity (u v : Int) :
    (u + v) * (u + v) + (u - v) * (u - v) =
      2 * (u * u + v * v) := by
  simp only [Int.add_mul, Int.mul_add, Int.sub_mul, Int.mul_sub]
  have hcomm : u * v = v * u := Int.mul_comm _ _
  omega

theorem ordered_energy_with_terminal (xs : List Int) :
    energy (merge xs) + contrast xs + terminalSquare xs =
      2 * energy xs := by
  induction xs using merge.induct with
  | case1 => rfl
  | case2 x => simp [energy, merge, contrast, terminalSquare]; omega
  | case3 x y xs ih =>
      simp only [energy, merge, contrast, terminalSquare]
      have hp := pair_energy_identity x y
      omega

theorem terminalSquare_zero_of_even (xs : List Int)
    (h : xs.length % 2 = 0) : terminalSquare xs = 0 := by
  induction xs using merge.induct with
  | case1 => rfl
  | case2 x => simp at h
  | case3 x y xs ih =>
      apply ih
      simp only [List.length_cons] at h
      omega

theorem ordered_energy_even (xs : List Int)
    (h : xs.length % 2 = 0) :
    energy (merge xs) = 2 * energy xs - contrast xs := by
  have ht := terminalSquare_zero_of_even xs h
  have he := ordered_energy_with_terminal xs
  omega

theorem square_nonnegative (x : Int) : 0 ≤ x * x := by
  by_cases hx : 0 ≤ x
  · exact Int.mul_nonneg hx hx
  · have hx' : x ≤ 0 := by omega
    exact Int.mul_nonneg_of_nonpos_of_nonpos hx' hx'

theorem energy_nonnegative (xs : List Int) : 0 ≤ energy xs := by
  induction xs with
  | nil => decide
  | cons x xs ih =>
      simp only [energy]
      have hx := square_nonnegative x
      omega

theorem contrast_nonnegative (xs : List Int) : 0 ≤ contrast xs := by
  induction xs using merge.induct with
  | case1 => decide
  | case2 x => exact Int.le_refl 0
  | case3 x y xs ih =>
      simp only [contrast]
      have hx := square_nonnegative (x - y)
      omega

theorem terminalSquare_nonnegative (xs : List Int) : 0 ≤ terminalSquare xs := by
  induction xs using merge.induct with
  | case1 => decide
  | case2 x => exact square_nonnegative x
  | case3 x y xs ih => exact ih

theorem contrast_le_double_energy (xs : List Int) :
    contrast xs ≤ 2 * energy xs := by
  have he := ordered_energy_with_terminal xs
  have hm := energy_nonnegative (merge xs)
  have ht := terminalSquare_nonnegative xs
  omega

theorem zero_energy_merge (xs : List Int) (h : energy xs = 0) :
    energy (merge xs) = 0 := by
  have he := ordered_energy_with_terminal xs
  have hm := energy_nonnegative (merge xs)
  have ht := terminalSquare_nonnegative xs
  have hc := contrast_nonnegative xs
  omega

def mergedLevels : Nat → List Int → List Int
  | 0, xs => xs
  | j + 1, xs => merge (mergedLevels j xs)

theorem zero_energy_persists (xs : List Int) (h : energy xs = 0)
    (j : Nat) : energy (mergedLevels j xs) = 0 := by
  induction j with
  | zero => exact h
  | succ j ih => exact zero_energy_merge (mergedLevels j xs) ih

/- The exact actual-seed instance in RESULTS-p2-ordered-energy-audit.md §5.
The shell is ordered in increasing time on [2^k, 2^(k+1)); no spatial
averaging, random-seed interpretation, or empirical input is used. -/
def seedShell (k : Nat) : List Int :=
  (List.range (2 ^ k)).map (fun r => sign (center (2 ^ k + r)))

theorem seed_shell_two : seedShell 2 = [-1, -1, 1, 1] := by
  decide

theorem seed_shell_two_energy : energy (seedShell 2) = 4 := by
  rw [seed_shell_two]
  decide

theorem seed_shell_two_contrast : contrast (seedShell 2) = 0 := by
  rw [seed_shell_two]
  decide

theorem seed_shell_two_merged_energy : energy (merge (seedShell 2)) = 8 := by
  rw [seed_shell_two]
  decide

/- This is a refutation of one precise universal candidate, not a statement
about eventual contraction, accumulated contraction, or density. -/
theorem not_strict_contraction_every_shell :
    ¬ (∀ k : Nat, 1 ≤ k → 0 < energy (seedShell k) →
      0 < contrast (seedShell k)) := by
  intro h
  have he : 0 < energy (seedShell 2) := by
    rw [seed_shell_two_energy]
    decide
  have hc := h 2 (by decide) he
  rw [seed_shell_two_contrast] at hc
  omega

end Rule30Research

#print axioms Rule30Research.center_adjacent_sign_sum
#print axioms Rule30Research.pair_energy_identity
#print axioms Rule30Research.ordered_energy_with_terminal
#print axioms Rule30Research.ordered_energy_even
#print axioms Rule30Research.contrast_le_double_energy
#print axioms Rule30Research.zero_energy_persists
#print axioms Rule30Research.seed_shell_two
#print axioms Rule30Research.not_strict_contraction_every_shell
