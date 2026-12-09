import Mathlib.Topology.MetricSpace.Closeds

/-! The controlled-limit step of the open-ball theorem, independently
of the method that generates the coherent finite lifts. -/
open Filter TopologicalSpace
open scoped Topology ENNReal

namespace CompactLifting

theorem limit_of_controlled_lifts
    {X Y : Type*} [MetricSpace X] [CompleteSpace X] [MetricSpace Y]
    (F : NonemptyCompacts X → NonemptyCompacts Y) (hF : Continuous F)
    (U : ℕ → NonemptyCompacts X) (B : NonemptyCompacts Y)
    (C : ℝ≥0∞) (hC : C ≠ ⊤)
    (hstep : ∀ n, edist (U n) (U (n + 1)) ≤ C / 2 ^ n)
    (himage : Tendsto (fun n => F (U n)) atTop (𝓝 B)) :
    ∃ D, F D = B ∧ edist (U 0) D ≤ 2 * C := by
  have hcu : CauchySeq U := cauchySeq_of_edist_le_geometric_two C hC hstep
  obtain ⟨D, hD⟩ := cauchySeq_tendsto_of_complete hcu
  refine ⟨D, tendsto_nhds_unique (hF.continuousAt.tendsto.comp hD) himage, ?_⟩
  exact edist_le_of_edist_le_geometric_two_of_tendsto₀ C hstep hD

#print axioms limit_of_controlled_lifts

end CompactLifting
