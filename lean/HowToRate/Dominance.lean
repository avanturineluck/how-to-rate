-- SPDX-License-Identifier: MIT-0
import Init

namespace HowToRate

variable {J X K : Type} (R : X → X → Prop)

def Weak (x y : J → X) : Prop := ∀ i, R (x i) (y i)

def Same (x y : J → X) : Prop := Weak R x y ∧ Weak R y x

def Strict (x y : J → X) : Prop := Weak R x y ∧ ¬ Weak R y x

def Guard (k l : K) (x y : J → X) : Prop := k = l ∧ Weak R x y

variable {R} {x y z : J → X} {k l m : K}

theorem weak_refl (r : ∀ a, R a a) : Weak R x x :=
  fun i => r (x i)

theorem weak_trans (h : ∀ a b c, R a b → R b c → R a c)
    (xy : Weak R x y) (yz : Weak R y z) : Weak R x z :=
  fun i => h (x i) (y i) (z i) (xy i) (yz i)

theorem same_refl (r : ∀ a, R a a) : Same R x x :=
  ⟨weak_refl r, weak_refl r⟩

theorem same_symm (xy : Same R x y) : Same R y x :=
  ⟨xy.2, xy.1⟩

theorem same_trans (h : ∀ a b c, R a b → R b c → R a c)
    (xy : Same R x y) (yz : Same R y z) : Same R x z :=
  ⟨weak_trans h xy.1 yz.1, weak_trans h yz.2 xy.2⟩

theorem strict_irrefl : ¬ Strict R x x :=
  fun xx => xx.2 xx.1

theorem strict_trans (h : ∀ a b c, R a b → R b c → R a c)
    (xy : Strict R x y) (yz : Strict R y z) : Strict R x z :=
  ⟨weak_trans h xy.1 yz.1, fun zx => xy.2 (weak_trans h yz.1 zx)⟩

theorem guard_refl (r : ∀ a, R a a) : Guard R k k x x :=
  ⟨rfl, weak_refl r⟩

theorem guard_trans (h : ∀ a b c, R a b → R b c → R a c)
    (xy : Guard R k l x y) (yz : Guard R l m y z) : Guard R k m x z :=
  ⟨xy.1.trans yz.1, weak_trans h xy.2 yz.2⟩

theorem guard_mismatch (hne : k ≠ l) : ¬ Guard R k l x y :=
  fun g => hne g.1

theorem append_iff {f : (J → X) → X}
    (hf : ∀ a b, Weak R a b → R (f a) (f b)) :
    (Weak R x y ∧ R (f x) (f y)) ↔ Weak R x y :=
  ⟨fun h => h.1, fun h => ⟨h, hf x y h⟩⟩

example : Same Nat.le (fun _ : Bool => 2) (fun _ => 2) :=
  same_refl Nat.le_refl

example : Strict Nat.le (fun _ : Bool => 1) (fun _ => 2) :=
  ⟨fun _ => Nat.le_succ 1, fun h => (by decide : ¬ (2 : Nat) ≤ 1) (h false)⟩

example : ¬ Guard Nat.le (1 : Nat) 2 (fun _ : Bool => 1) (fun _ => 2) :=
  guard_mismatch (by decide)

end HowToRate
