-- SPDX-License-Identifier: MIT-0
import Init

namespace HowToRate

def D (a b : Int) : Int := a - b

variable {a b c d e t : Int}

theorem delta_self : D a a = 0 :=
  Int.sub_self a

theorem delta_reverse : D a b = -(D b a) := by
  unfold D
  omega

theorem delta_chain : D a b + D b c = D a c := by
  unfold D
  omega

theorem telescope_four : D a b + D b c + D c d + D d e = D a e := by
  rw [delta_chain, delta_chain, delta_chain]

theorem shift_invariant : D (a + t) (b + t) = D a b := by
  unfold D
  omega

theorem off_target_zero {J : Type} {x y : J → Int} {p i : J}
    (fixed : ∀ j, j ≠ p → x j = y j) (hi : i ≠ p) : D (x i) (y i) = 0 := by
  rw [fixed i hi, delta_self]

example : D 5 7 = -2 := by decide

example : D 10 9 = 1 ∧ D 9 7 = 2 ∧ D 7 6 = 1 ∧ D 6 5 = 1 ∧ D 10 5 = 5 := by decide

example : D 20 19 = 1 ∧ D 19 15 = 4 ∧ D 15 15 = 0 ∧ D 15 13 = 2 ∧ D 20 13 = 7 := by decide

end HowToRate
