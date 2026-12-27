-- SPDX-License-Identifier: MIT-0
import HowToRate.Dominance

namespace HowToRate

def RatLE (a b c d : Nat) : Prop := a * d ≤ c * b

def Mono (q : Nat → Nat) : Prop := ∀ i j, i ≤ j → q i ≤ q j

def Pair (a b : Nat) : Bool → Nat
  | false => a
  | true => b

variable {a b c d k u v : Nat} {q : Nat → Nat}

theorem rat_refl (_hb : 0 < b) : RatLE a b a b :=
  Nat.le_refl _

theorem rat_scale (_hb : 0 < b) (_hd : 0 < d) (hk : 0 < k) :
    RatLE (a * k) (b * k) c d ↔ RatLE a b c d := by
  unfold RatLE
  rw [Nat.mul_assoc a k d, Nat.mul_comm k d, ← Nat.mul_assoc a d k,
    ← Nat.mul_assoc c b k]
  constructor
  · intro h
    exact Nat.le_of_not_lt (fun hlt => Nat.not_lt_of_ge h (Nat.mul_lt_mul_of_pos_right hlt hk))
  · intro h
    exact Nat.mul_le_mul_right k h

theorem mono_pair (hq : Mono q) (h : Weak Nat.le (Pair a b) (Pair c d)) :
    Weak Nat.le (Pair (q a) (q b)) (Pair (q c) (q d)) := by
  intro i
  cases i
  · exact hq a c (h false)
  · exact hq b d (h true)

private theorem pair_weak (hac : a ≤ c) (hbd : b ≤ d) :
    Weak Nat.le (Pair a b) (Pair c d) := by
  intro i
  cases i
  · exact hac
  · exact hbd

theorem collision_tie (hab : a < b) (heq : q a = q b) :
    Strict Nat.le (Pair a u) (Pair b u) ∧ Same Nat.le (Pair (q a) u) (Pair (q b) u) := by
  rw [heq]
  exact ⟨⟨pair_weak (Nat.le_of_lt hab) (Nat.le_refl u),
    fun h => Nat.not_le_of_lt hab (h false)⟩, same_refl Nat.le_refl⟩

theorem tradeoff (hab : a < b) (huv : u < v) :
    ¬ Weak Nat.le (Pair a v) (Pair b u) ∧ ¬ Weak Nat.le (Pair b u) (Pair a v) :=
  ⟨fun h => Nat.not_le_of_lt huv (h true), fun h => Nat.not_le_of_lt hab (h false)⟩

theorem false_strict (_hab : a < b) (huv : u < v) (heq : q a = q b) :
    Strict Nat.le (Pair (q b) u) (Pair (q a) v) := by
  rw [heq]
  exact ⟨pair_weak (Nat.le_refl _) (Nat.le_of_lt huv), fun h => Nat.not_le_of_lt huv (h true)⟩

theorem reflect_lt (hq : ∀ i j, i < j → q i < q j) : q a ≤ q b ↔ a ≤ b := by
  constructor
  · intro h
    exact Nat.le_of_not_lt (fun hba => Nat.not_le_of_lt (hq b a hba) h)
  · intro h
    cases Nat.eq_or_lt_of_le h with
    | inl heq => exact Nat.le_of_eq (congrArg q heq)
    | inr hlt => exact Nat.le_of_lt (hq a b hlt)

theorem chebyshev_fit_iff {x t z : Nat} (ht : z < t) (hx : z ≤ x) :
    x - z ≤ t - z ↔ x ≤ t := by
  constructor
  · intro h
    have hh := Nat.add_le_add_right h z
    rw [Nat.sub_add_cancel hx, Nat.sub_add_cancel (Nat.le_of_lt ht)] at hh
    exact hh
  · intro h
    exact Nat.sub_le_sub_right h z

example : 5 - 2 ≤ 5 - 2 ↔ (5 : Nat) ≤ 5 :=
  chebyshev_fit_iff (x := 5) (t := 5) (z := 2) (by decide) (by decide)

private def collapse : Nat → Nat := fun _ => 0

example : Strict Nat.le (Pair 1 1) (Pair 2 1) ∧
    Same Nat.le (Pair (collapse 1) 1) (Pair (collapse 2) 1) :=
  collision_tie (q := collapse) (a := 1) (b := 2) (by decide) rfl

example : ¬ Weak Nat.le (Pair 1 2) (Pair 2 1) ∧ ¬ Weak Nat.le (Pair 2 1) (Pair 1 2) :=
  tradeoff (by decide) (by decide)

example : Strict Nat.le (Pair (collapse 2) 1) (Pair (collapse 1) 2) :=
  false_strict (q := collapse) (a := 1) (b := 2) (by decide) (by decide) rfl

end HowToRate
