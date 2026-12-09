import Mathlib.Topology.MetricSpace.HausdorffDistance

/-!
Formalizes the finite-matching step of the positive theorem. In the main text
this lemma is iterated over increasingly fine nets and then completed.
-/
noncomputable section

namespace CompactLifting

open Set

variable {X Y : Type*} [MetricSpace X] [MetricSpace Y]

/-- Both directions of Hausdorff proximity at a prescribed scale. -/
def Near (A B : Finset X) (r : ℝ) : Prop :=
  (∀ a ∈ A, ∃ b ∈ B, dist a b ≤ r) ∧ (∀ b ∈ B, ∃ a ∈ A, dist a b ≤ r)

/-- A finite lift hits every prescribed target point exactly and stays near
the previous finite lift. The distance budget is uniform over all matches. -/
theorem lift_finite [DecidableEq Y] (f : X → Y) (A : Finset X) (B : Finset Y) (r R : ℝ)
    (hmatch : (∀ a ∈ A, ∃ b ∈ B, dist (f a) b ≤ r) ∧
              (∀ b ∈ B, ∃ a ∈ A, dist (f a) b ≤ r))
    (hlift : ∀ a b, dist (f a) b ≤ r → ∃ x : X, f x = b ∧ dist a x ≤ R) :
    ∃ C : Finset X, C.image f = B ∧ Near A C R := by
  classical
  have Hleft (a : {x : X // x ∈ A}) :
      ∃ x : X, f x ∈ B ∧ dist a.val x ≤ R := by
    obtain ⟨b, hb, hd⟩ := hmatch.1 a.val a.property
    obtain ⟨x, heq, hx⟩ := hlift a.val b hd
    exact ⟨x, heq.symm ▸ hb, hx⟩
  have Hright (b : {y : Y // y ∈ B}) :
      ∃ x : X, f x = b.val ∧ ∃ a ∈ A, dist a x ≤ R := by
    obtain ⟨a, ha, hd⟩ := hmatch.2 b.val b.property
    obtain ⟨x, heq, hx⟩ := hlift a b.val hd
    exact ⟨x, heq, a, ha, hx⟩
  choose l hl using Hleft
  choose q hq using Hright
  let C := A.attach.image l ∪ B.attach.image q
  refine ⟨C, ?_, ?_, ?_⟩
  · ext b
    constructor
    · intro hb
      obtain ⟨x, hx, hxb⟩ := Finset.mem_image.mp hb
      rw [← hxb]
      rcases Finset.mem_union.mp hx with h | h
      · obtain ⟨a, _, rfl⟩ := Finset.mem_image.mp h
        exact (hl a).1
      · obtain ⟨b, _, rfl⟩ := Finset.mem_image.mp h
        rw [(hq b).1]
        exact b.property
    · intro hb
      let b' : {y : Y // y ∈ B} := ⟨b, hb⟩
      exact Finset.mem_image.mpr
        ⟨q b', Finset.mem_union.mpr (Or.inr (Finset.mem_image.mpr
        ⟨b', Finset.mem_attach _ _, rfl⟩)), (hq b').1⟩
  · intro a ha
    let a' : {x : X // x ∈ A} := ⟨a, ha⟩
    exact ⟨l a', Finset.mem_union.mpr (Or.inl (Finset.mem_image.mpr
      ⟨a', Finset.mem_attach _ _, rfl⟩)), (hl a').2⟩
  · intro x hx
    rcases Finset.mem_union.mp hx with h | h
    · obtain ⟨a, _, rfl⟩ := Finset.mem_image.mp h
      exact ⟨a.val, a.property, (hl a).2⟩
    · obtain ⟨b, _, rfl⟩ := Finset.mem_image.mp h
      exact (hq b).2

#print axioms lift_finite

end CompactLifting
