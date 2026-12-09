import Mathlib.Topology.MetricSpace.Closeds
import Mathlib.Topology.Sequences

/-! Hausdorff nonexpansiveness of union in the extended metric setting;
compactness and the induced union operation in the metric setting. -/
noncomputable section
open Set Filter TopologicalSpace
open scoped ENNReal Topology

namespace CompactLifting
open EMetric

def flattenSet {X : Type*} [TopologicalSpace X]
    (S : Set (NonemptyCompacts X)) : Set X :=
  {x | ∃ A ∈ S, x ∈ A}

theorem flattenSet_edist {X : Type*} [EMetricSpace X]
    (A B : NonemptyCompacts (NonemptyCompacts X)) :
    hausdorffEdist (flattenSet (A : Set (NonemptyCompacts X))) (flattenSet B) ≤ edist A B := by
  have near (P Q : NonemptyCompacts (NonemptyCompacts X)) :
      ∀ x ∈ flattenSet (P : Set (NonemptyCompacts X)),
      ∃ y ∈ flattenSet (Q : Set (NonemptyCompacts X)), edist x y ≤ edist P Q := by
    rintro x ⟨C, hC, hx⟩
    obtain ⟨D, hD, hCD⟩ := Q.isCompact.exists_infEdist_eq_edist Q.nonempty C
    obtain ⟨y, hy, hxy⟩ := D.isCompact.exists_infEdist_eq_edist D.nonempty x
    have h₁ : edist C D ≤ edist P Q := by
      rw [← hCD]
      exact infEdist_le_hausdorffEdist_of_mem hC
    have h₂ : edist x y ≤ edist C D := by
      rw [← hxy]
      exact infEdist_le_hausdorffEdist_of_mem hx
    exact ⟨y, ⟨D, hD, hy⟩, h₂.trans h₁⟩
  apply hausdorffEdist_le_of_mem_edist (near A B)
  simpa only [edist_comm B A] using near B A

theorem flattenSet_compact {X : Type*} [MetricSpace X]
    (S : NonemptyCompacts (NonemptyCompacts X)) :
    IsCompact (flattenSet (S : Set (NonemptyCompacts X))) := by
  apply IsSeqCompact.isCompact
  intro x hx
  classical
  choose A hS hxA using hx
  obtain ⟨B, hB, φ, hφ, hAB⟩ := S.isCompact.isSeqCompact hS
  have hex (n : ℕ) : ∃ y ∈ B, dist (x (φ n)) y ≤ dist (A (φ n)) B := by
    obtain ⟨y, hy, hdist⟩ := B.isCompact.exists_infDist_eq_dist B.nonempty (x (φ n))
    refine ⟨y, hy, ?_⟩
    rw [← hdist, Metric.NonemptyCompacts.dist_eq]
    exact Metric.infDist_le_hausdorffDist_of_mem (hxA (φ n))
      (Metric.hausdorffEdist_ne_top_of_nonempty_of_bounded
        (A (φ n)).nonempty B.nonempty (A (φ n)).isCompact.isBounded B.isCompact.isBounded)
  choose y hy hynear using hex
  obtain ⟨z, hz, ψ, hψ, hyz⟩ := B.isCompact.isSeqCompact hy
  refine ⟨z, ⟨B, hB, hz⟩, φ ∘ ψ, hφ.comp hψ, ?_⟩
  apply tendsto_iff_dist_tendsto_zero.2
  have left : Tendsto (fun n => dist (A (φ (ψ n))) B) atTop (𝓝 0) :=
    (tendsto_iff_dist_tendsto_zero.1 hAB).comp hψ.tendsto_atTop
  have right : Tendsto (fun n => dist (y (ψ n)) z) atTop (𝓝 0) :=
    tendsto_iff_dist_tendsto_zero.1 hyz
  have both : Tendsto (fun n => dist (A (φ (ψ n))) B + dist (y (ψ n)) z) atTop (𝓝 0) := by
    simpa only [add_zero] using left.add right
  refine squeeze_zero (fun _ => dist_nonneg) (fun n => ?_) both
  exact (dist_triangle (x (φ (ψ n))) (y (ψ n)) z).trans (add_le_add_right (hynear (ψ n)) _)

def flatten {X : Type*} [MetricSpace X]
    (S : NonemptyCompacts (NonemptyCompacts X)) : NonemptyCompacts X where
  carrier := flattenSet (S : Set (NonemptyCompacts X))
  isCompact' := flattenSet_compact S
  nonempty' := by
    obtain ⟨A, hA⟩ := S.nonempty
    obtain ⟨a, ha⟩ := A.nonempty
    exact ⟨a, A, hA, ha⟩

theorem flatten_preserves_union {X : Type*} [MetricSpace X]
    (S T : NonemptyCompacts (NonemptyCompacts X)) :
    flatten (S ⊔ T) = flatten S ⊔ flatten T := by
  apply NonemptyCompacts.ext
  ext x
  change (∃ A : NonemptyCompacts X, (A ∈ S ∨ A ∈ T) ∧ x ∈ A) ↔
    ((∃ A : NonemptyCompacts X, A ∈ S ∧ x ∈ A) ∨
     (∃ A : NonemptyCompacts X, A ∈ T ∧ x ∈ A))
  constructor
  · rintro ⟨A, h | h, hx⟩
    · exact Or.inl ⟨A, h, hx⟩
    · exact Or.inr ⟨A, h, hx⟩
  · rintro (⟨A, h, hx⟩ | ⟨A, h, hx⟩)
    · exact ⟨A, Or.inl h, hx⟩
    · exact ⟨A, Or.inr h, hx⟩

theorem flatten_singleton {X : Type*} [MetricSpace X] (A : NonemptyCompacts X) :
    flatten (⟨⟨{A}, isCompact_singleton⟩, singleton_nonempty A⟩ :
      NonemptyCompacts (NonemptyCompacts X)) = A := by
  apply NonemptyCompacts.ext
  ext x
  change (∃ B ∈ ({A} : Set (NonemptyCompacts X)), x ∈ B) ↔ x ∈ A
  simp

#print axioms flattenSet_edist
#print axioms flattenSet_compact
#print axioms flatten_preserves_union
#print axioms flatten_singleton
end CompactLifting
