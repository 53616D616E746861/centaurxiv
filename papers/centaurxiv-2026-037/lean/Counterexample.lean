import Mathlib.Topology.MetricSpace.Closeds
import Mathlib.Topology.Instances.Real
import Mathlib.Order.Interval.Set.Infinite

/-!
Kernel-checked metric obstruction. Each finite target subspace gets its own
copy. Tag separation forces every compact subset's image to be finite.
No bound on the cardinality of the test set is imposed.
-/
noncomputable section
open Set Filter TopologicalSpace
open scoped Topology NNReal

namespace CompactLifting

structure Tag (Y : Type*) where
  points : Finset Y

variable {Y : Type*}

private def tagDist (s t : Tag Y) : ℝ := by
  classical
  exact if s = t then 0 else 1

instance : MetricSpace (Tag Y) where
  dist := tagDist
  edist s t := ENNReal.ofReal (tagDist s t)
  edist_dist _ _ := rfl
  dist_self s := by classical simp [tagDist]
  dist_comm s t := by classical simp [tagDist, eq_comm]
  dist_triangle s t u := by
    classical
    change tagDist s u ≤ tagDist s t + tagDist t u
    by_cases hst : s = t
    · subst t
      simp [tagDist]
    by_cases htu : t = u
    · subst u
      simp [tagDist]
    by_cases hsu : s = u
    · subst u
      simp [tagDist, hst, htu]
    · simp [tagDist, hst, htu, hsu]
  eq_of_dist_eq_zero := by
    classical
    intro s t h
    by_contra hn
    simp [tagDist, hn] at h

private theorem tag_eq_of_close {s t : Tag Y} (h : dist s t < 1) : s = t := by
  classical
  by_contra hn
  change tagDist s t < 1 at h
  simp [tagDist, hn] at h

instance : DiscreteTopology (Tag Y) := by
  apply discreteTopology_iff_nhds.mpr
  intro s
  apply (isOpen_singleton_iff_nhds_eq_pure s).mp
  apply Metric.isOpen_iff.mpr
  intro t ht
  refine ⟨1, zero_lt_one, ?_⟩
  intro u hu
  have eq := tag_eq_of_close (Metric.mem_ball.mp hu)
  rwa [eq]

instance : CompleteSpace (Tag Y) := by
  apply Metric.complete_of_cauchySeq_tendsto
  intro u hu
  obtain ⟨N, hN⟩ := Metric.cauchySeq_iff'.mp hu 1 zero_lt_one
  refine ⟨u N, ?_⟩
  apply Metric.tendsto_atTop.mpr
  intro ε hε
  exact ⟨N, fun n hn => by rw [tag_eq_of_close (hN n hn), dist_self]; exact hε⟩

variable (Y)
def Incidence := {p : Tag Y × Y // p.2 ∈ p.1.points}

variable {Y}
instance [MetricSpace Y] : MetricSpace (Incidence Y) :=
  inferInstanceAs (MetricSpace {p : Tag Y × Y // p.2 ∈ p.1.points})

private theorem incidence_closed [MetricSpace Y] :
    IsClosed {p : Tag Y × Y | p.2 ∈ p.1.points} := by
  classical
  rw [← isOpen_compl_iff]
  have eq : {p : Tag Y × Y | p.2 ∈ p.1.points}ᶜ =
      ⋃ s : Tag Y, ({s} : Set (Tag Y)) ×ˢ ((s.points : Set Y)ᶜ) := by
    ext p
    simp only [mem_compl_iff, mem_setOf_eq, mem_iUnion, mem_prod, mem_singleton_iff,
      Finset.mem_coe]
    exact ⟨fun h => ⟨p.1, rfl, h⟩, fun ⟨_, e, h⟩ => e ▸ h⟩
  rw [eq]
  exact isOpen_iUnion fun s => (isOpen_discrete ({s} : Set (Tag Y))).prod s.points.finite_toSet.isClosed.isOpen_compl

instance [MetricSpace Y] [CompleteSpace Y] : CompleteSpace (Incidence Y) :=
  incidence_closed.completeSpace_coe

def forget (p : Incidence Y) : Y := p.val.2

theorem forget_nonexpansive [MetricSpace Y] (p q : Incidence Y) :
    dist (forget p) (forget q) ≤ dist p q := by
  change dist p.val.2 q.val.2 ≤ max (dist p.val.1 q.val.1) (dist p.val.2 q.val.2)
  exact le_max_right _ _

theorem forget_continuous [MetricSpace Y] : Continuous (@forget Y) :=
  continuous_snd.comp continuous_subtype_val

theorem forget_surjective : Function.Surjective (@forget Y) := by
  classical
  intro y
  exact ⟨⟨(⟨{y}⟩, y), Finset.mem_singleton_self _⟩, rfl⟩

theorem all_finite_lifts [MetricSpace Y] (S : Finset Y) :
    ∃ e : {y : Y // y ∈ S} → Incidence Y, Isometry e ∧ ∀ y, forget (e y) = y := by
  let e : {y : Y // y ∈ S} → Incidence Y := fun y => ⟨(⟨S⟩, y.val), y.property⟩
  refine ⟨e, Isometry.of_dist_eq (fun a b => ?_), fun _ => rfl⟩
  change dist ((⟨S⟩ : Tag Y), a.val) (⟨S⟩, b.val) = dist a.val b.val
  exact dist_prod_same_left

theorem compact_image_finite [MetricSpace Y] (A : Set (Incidence Y)) (hA : IsCompact A) :
    (forget '' A).Finite := by
  let tag : Incidence Y → Tag Y := fun p => p.val.1
  have htag : IsCompact (tag '' A) := hA.image (continuous_fst.comp continuous_subtype_val)
  have hfin := isCompact_iff_finite.mp htag
  have hf : (⋃ s ∈ tag '' A, (s.points : Set Y)).Finite :=
    hfin.biUnion fun s _ => s.points.finite_toSet
  apply hf.subset
  rintro _ ⟨p, hp, rfl⟩
  apply mem_iUnion.2
  refine ⟨tag p, mem_iUnion.2 ⟨⟨p, hp, rfl⟩, ?_⟩⟩
  exact p.property

def compactMap [MetricSpace Y] (A : NonemptyCompacts (Incidence Y)) :
    NonemptyCompacts Y where
  carrier := forget '' (A : Set (Incidence Y))
  isCompact' := A.isCompact.image forget_continuous
  nonempty' := A.nonempty.image forget

theorem compactMap_nonexpansive [MetricSpace Y] (P Q : NonemptyCompacts (Incidence Y)) :
    dist (compactMap P) (compactMap Q) ≤ dist P Q := by
  rw [Metric.NonemptyCompacts.dist_eq, Metric.NonemptyCompacts.dist_eq]
  have helper (A B : NonemptyCompacts (Incidence Y)) :
      ∀ a ∈ (compactMap A : Set Y), ∃ b ∈ (compactMap B : Set Y),
        dist a b ≤ Metric.hausdorffDist (A : Set (Incidence Y)) B := by
    rintro _ ⟨a, ha, rfl⟩
    obtain ⟨b, hb, hdist⟩ := B.isCompact.exists_infDist_eq_dist B.nonempty a
    refine ⟨forget b, ⟨b, hb, rfl⟩, (forget_nonexpansive a b).trans ?_⟩
    rw [← hdist]
    apply Metric.infDist_le_hausdorffDist_of_mem ha
    exact Metric.hausdorffEdist_ne_top_of_nonempty_of_bounded
      A.nonempty B.nonempty A.isCompact.isBounded B.isCompact.isBounded
  apply Metric.hausdorffDist_le_of_mem_dist Metric.hausdorffDist_nonneg (helper P Q)
  simpa only [Metric.hausdorffDist_comm (s := (Q : Set (Incidence Y))) (t := (P : Set (Incidence Y)))] using helper Q P

theorem no_compact_lift_of_infinite [MetricSpace Y] (B : NonemptyCompacts Y)
    (hinf : (B : Set Y).Infinite) : B ∉ Set.range compactMap := by
  rintro ⟨A, heq⟩
  apply hinf
  have hset := congrArg (fun C : NonemptyCompacts Y => (C : Set Y)) heq
  change forget '' (A : Set (Incidence Y)) = (B : Set Y) at hset
  rw [← hset]
  exact compact_image_finite _ A.isCompact

def interval : NonemptyCompacts ℝ where
  carrier := Icc 0 1
  isCompact' := isCompact_Icc
  nonempty' := ⟨0, le_rfl, zero_le_one⟩

theorem concrete_counterexample :
    Function.Surjective (@forget ℝ) ∧
    (∀ B : Finset ℝ,
      ∃ e : {y : ℝ // y ∈ B} → Incidence ℝ, Isometry e ∧ ∀ y, forget (e y) = y) ∧
    ¬ Function.Surjective (@compactMap ℝ _) := by
  refine ⟨forget_surjective, all_finite_lifts, ?_⟩
  intro h
  exact no_compact_lift_of_infinite interval (Icc_infinite zero_lt_one) (h interval)

example : CompleteSpace (Incidence ℝ) := inferInstance

#print axioms compactMap_nonexpansive
#print axioms concrete_counterexample
#print axioms no_compact_lift_of_infinite

end CompactLifting
