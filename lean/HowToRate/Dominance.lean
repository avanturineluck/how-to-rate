-- SPDX-License-Identifier: MIT-0
import Init

namespace HowToRate

variable {J X K : Type} (R : X → X → Prop)

def Weak (x y : J → X) : Prop := ∀ i, R (x i) (y i)

def Box (b x : J → X) : Prop := Weak R x b

def Same (x y : J → X) : Prop := Weak R x y ∧ Weak R y x

def Strict (x y : J → X) : Prop := Weak R x y ∧ ¬ Weak R y x

def Guard (k l : K) (x y : J → X) : Prop := k = l ∧ Weak R x y

variable {R} {x y z : J → X} {k l m : K}

theorem weak_refl (r : ∀ a, R a a) : Weak R x x :=
  fun i => r (x i)

theorem weak_trans (h : ∀ a b c, R a b → R b c → R a c)
    (xy : Weak R x y) (yz : Weak R y z) : Weak R x z :=
  fun i => h (x i) (y i) (z i) (xy i) (yz i)

theorem box_mono {b : J → X} (h : ∀ a b c, R a b → R b c → R a c)
    (xy : Weak R x y) (yb : Box R b y) : Box R b x :=
  weak_trans h xy yb

-- The tightest receiver for y uses y itself as its limit.
example (r : ∀ a, R a a) (h : ∀ a b c, R a b → R b c → R a c) :
    Guard R k l x y ↔ (k = l ∧ ∀ b, Box R b y → Box R b x) :=
  ⟨fun g => ⟨g.1, fun _ yb => box_mono h g.2 yb⟩,
   fun g => ⟨g.1, g.2 y (weak_refl r)⟩⟩

theorem corner_uneliminated {b c : J → X} (i j : J)
    (hi : ¬ R (x i) (c i)) (hj : ¬ R (c j) (b j)) :
    ¬ Weak R x c ∧ ¬ Box R b c :=
  ⟨fun w => hi (w i), fun w => hj (w j)⟩

theorem panel_extension_splits {u v : Option J → X}
    (_old : Weak R (fun j => u (some j)) (fun j => v (some j)))
    (bad : ¬ R (u none) (v none)) : ¬ Weak R u v :=
  fun w => bad (w none)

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

example : Box Nat.le (fun _ : Bool => 3) (fun _ => 1) :=
  box_mono (R := Nat.le) (x := fun _ : Bool => 1) (y := fun _ => 2) (b := fun _ => 3)
    (fun _ _ _ => Nat.le_trans)
    (fun _ => Nat.le_succ 1) (fun _ => Nat.le_succ 2)

example : ¬ Weak Nat.le (fun _ : Bool => 2) (fun _ => 1) ∧
    ¬ Box Nat.le (fun _ : Bool => 0) (fun _ => 1) :=
  corner_uneliminated (R := Nat.le) (x := fun _ => 2) (c := fun _ => 1) (b := fun _ => 0)
    false true (by decide : ¬ (2 : Nat) ≤ 1) (by decide : ¬ (1 : Nat) ≤ 0)

example : ¬ Weak Nat.le (fun _ : Option Bool => 2) (fun i => if i.isSome then 2 else 1) :=
  panel_extension_splits (R := Nat.le) (u := fun _ : Option Bool => 2)
    (v := fun i : Option Bool => if i.isSome then 2 else 1)
    (fun _ => Nat.le_refl 2) (by decide : ¬ (2 : Nat) ≤ 1)

end HowToRate
