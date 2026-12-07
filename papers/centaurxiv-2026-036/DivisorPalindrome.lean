import Mathlib.NumberTheory.Divisors
import Mathlib.Data.Finset.Sort
import Mathlib.Tactic.Linarith
import Mathlib.NumberTheory.ArithmeticFunction
import Mathlib.FieldTheory.Finite.Basic
import Mathlib.Tactic.Ring
import Mathlib.Data.Nat.ModEq
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.NormNum

/-!
# Exact minima of palindromic proper-divisor residues

`Good n N` uses the actual finite set of all positive divisors of `N` and
the increasing list of its proper divisors. The main theorem proves an
`IsLeast` statement; the last theorem specializes it to A393833(10).
-/

namespace DivPalindrome

/-- The actual ascending list of proper positive divisors, reduced modulo n. -/
def residues (n N : ℕ) : List ℕ :=
  (N.properDivisors.sort (· ≤ ·)).map (fun x => x % n)

def Good (n N : ℕ) : Prop :=
  0 < N ∧ N.divisors.card = 2*n+2 ∧ residues n N = (residues n N).reverse

private theorem same_order {k : ℕ} {f g : ℕ → ℕ}
    (hf : ∀ i j, i < j → j ≤ k → f i < f j)
    (hg : ∀ i j, i < j → j ≤ k → g i < g j)
    (hfg : ∀ x, (∃ j ≤ k, f j = x) ↔ ∃ j ≤ k, g j = x) :
    ∀ i ≤ k, f i = g i := by
  intro i
  induction i using Nat.strong_induction_on with
  | h i ih =>
    intro hi
    by_contra hne
    rcases lt_or_gt_of_ne hne with h | h
    · obtain ⟨j,hj,he⟩ := (hfg (f i)).mp ⟨i,hi,rfl⟩
      have hji : j < i := by
        rcases lt_trichotomy j i with hji | rfl | hij
        · exact hji
        · omega
        · have := hg i j hij hj; omega
      have := ih j hji hj
      have := hf j i hji hi
      omega
    · obtain ⟨j,hj,he⟩ := (hfg (g i)).mpr ⟨i,hi,rfl⟩
      have hji : j < i := by
        rcases lt_trichotomy j i with hji | rfl | hij
        · exact hji
        · omega
        · have := hf i j hij hj; omega
      have := ih j hji hj
      have := hg j i hji hi
      omega

private theorem pair_order {N k : ℕ} (hN : 0 < N) (d : ℕ → ℕ)
    (hinc : ∀ i j, i < j → j ≤ k → d i < d j)
    (hcov : ∀ x, x ∣ N ↔ ∃ j ≤ k, d j = x) :
    ∀ i ≤ k, d i * d (k-i) = N := by
  let g := fun i => N / d (k-i)
  have hdvd (i : ℕ) (hi : i ≤ k) : d i ∣ N := (hcov _).mpr ⟨i,hi,rfl⟩
  have heq (i : ℕ) : g i * d (k-i) = N :=
    Nat.div_mul_cancel (hdvd _ (Nat.sub_le ..))
  have hinc' : ∀ i j, i < j → j ≤ k → g i < g j := by
    intro i j hij hj
    have hlt := hinc (k-j) (k-i) (by omega) (by omega)
    have hp : 0 < g i := Nat.pos_of_ne_zero (fun hz => by
      have := heq i; rw [hz,zero_mul] at this; omega)
    by_contra! hrev
    have hbad : g i * d (k-i) > g j * d (k-j) := calc
      g j * d (k-j) ≤ g i * d (k-j) := Nat.mul_le_mul_right _ hrev
      _ < g i * d (k-i) := Nat.mul_lt_mul_of_pos_left hlt hp
    rw [heq,heq] at hbad
    omega
  have hfg : ∀ x, (∃ j ≤ k, d j = x) ↔ ∃ j ≤ k, g j = x := by
    intro x
    rw [← hcov]
    constructor
    · intro hx
      obtain ⟨j,hj,he⟩ := (hcov _).mp (Nat.div_dvd_of_dvd hx)
      refine ⟨k-j,by omega,?_⟩
      dsimp [g]
      rw [show k-(k-j)=j by omega, he, Nat.div_div_self hx (by omega)]
    · rintro ⟨j,hj,rfl⟩
      exact Nat.div_dvd_of_dvd (hdvd _ (by omega))
  intro i hi
  have h := same_order hinc hinc' hfg i hi
  rw [h]
  exact heq i

/-- An index presentation obtained from the sorted proper-divisor list itself. -/
theorem enumeration {n N : ℕ} (h : Good n N) :
    ∃ d : ℕ → ℕ,
      (∀ i j, i < j → j ≤ 2*n+1 → d i < d j) ∧
      (∀ x, x ∣ N ↔ ∃ i ≤ 2*n+1, d i = x) ∧
      d 0 = 1 ∧
      (∀ i ≤ 2*n+1, d i * d (2*n+1-i) = N) ∧
      (∀ i < 2*n+1, d i % n = d (2*n+1-1-i) % n) := by
  obtain ⟨hN,hcard,hpal⟩ := h
  let L := N.properDivisors.sort (· ≤ ·)
  let k := 2*n+1
  have hlen : L.length = k := by
    have hh := Nat.insert_self_properDivisors (Nat.ne_of_gt hN)
    have hc := congrArg Finset.card hh
    rw [Finset.card_insert_of_notMem Nat.self_notMem_properDivisors, hcard] at hc
    dsimp [L,k]
    rw [Finset.length_sort]
    omega
  let d := fun i : ℕ => if hi : i < L.length then L[i] else N
  have hd (i : ℕ) (hi : i < L.length) : d i = L[i] := dif_pos hi
  have hlast : d k = N := dif_neg (by omega)
  have hinc : ∀ i j, i < j → j ≤ k → d i < d j := by
    intro i j hij hj
    have hi : i < L.length := by omega
    rw [hd i hi]
    by_cases hj' : j < L.length
    · rw [hd j hj']
      exact N.properDivisors.sort_sorted_lt.rel_get_of_lt (a := ⟨i,hi⟩) (b := ⟨j,hj'⟩) hij
    · rw [show j=k by omega, hlast]
      exact (Nat.mem_properDivisors.mp ((Finset.mem_sort _).mp (List.getElem_mem hi))).2
  have hcov : ∀ x, x ∣ N ↔ ∃ i ≤ k, d i = x := by
    intro x
    constructor
    · intro hx
      rcases eq_or_ne x N with rfl | hne
      · exact ⟨k,le_rfl,hlast⟩
      · have hmem : x ∈ L := (Finset.mem_sort _).mpr
          (Nat.mem_properDivisors.mpr ⟨hx,lt_of_le_of_ne (Nat.le_of_dvd hN hx) hne⟩)
        obtain ⟨i,he⟩ := List.mem_iff_get.mp hmem
        exact ⟨i.val,by have := i.isLt; omega,(hd i i.isLt).trans he⟩
    · rintro ⟨i,hi,rfl⟩
      by_cases hi' : i < L.length
      · rw [hd i hi']
        exact (Nat.mem_properDivisors.mp ((Finset.mem_sort _).mp (List.getElem_mem hi'))).1
      · rw [show i=k by omega,hlast]
  have h0 : d 0 = 1 := by
    obtain ⟨i,hi,he⟩ := (hcov 1).mp (one_dvd _)
    by_cases hz : i=0
    · simpa [hz] using he
    · have hlt := hinc 0 i (by omega) hi
      have hh := (hcov (d 0)).mpr ⟨0,by omega,rfl⟩
      have := Nat.pos_of_dvd_of_pos hh hN
      omega
  refine ⟨d,hinc,hcov,h0,pair_order hN d hinc hcov,?_⟩
  intro i hi
  have h1 : i < L.length := by omega
  have h2 : k-1-i < L.length := by omega
  change d i % n = d (k-1-i) % n
  rw [hd i h1,hd _ h2]
  change (L.map (fun x => x%n)) = (L.map (fun x => x%n)).reverse at hpal
  have hh := congrArg (fun a : List ℕ => a[i]?) hpal
  have ha : i < (L.map (fun x => x%n)).length := by simpa using h1
  have hb : i < (L.map (fun x => x%n)).reverse.length := by simpa using h1
  change (L.map (fun x => x%n))[i]? = (L.map (fun x => x%n)).reverse[i]? at hh
  rw [List.getElem?_eq_getElem ha,List.getElem?_eq_getElem hb,
    List.getElem_reverse] at hh
  simpa [hlen, Nat.sub_sub] using hh

end DivPalindrome

namespace DivPalindrome

private theorem prime_power_card {p : ℕ} (hp : p.Prime) (e : ℕ) :
    (p ^ e).divisors.card = e + 1 := by
  simp [Nat.divisors_prime_pow hp]

private theorem split_prime_power (N : ℕ) (hN : 1 < N) :
    ∃ p e a : ℕ, p.Prime ∧ 0 < e ∧ ¬p ∣ a ∧ N = p ^ e * a := by
  revert hN
  induction N using Nat.recOnPrimePow with
  | zero => omega
  | one => omega
  | prime_pow_mul a p e hp hpa he _ =>
    exact fun _ => ⟨p, e, a, hp, he, hpa, rfl⟩

private theorem split_card {p e a : ℕ} (hp : p.Prime) (hpa : ¬p ∣ a) :
    (p ^ e * a).divisors.card = (e + 1) * a.divisors.card := by
  have hc : Nat.Coprime (p ^ e) a := ((hp.coprime_iff_not_dvd).2 hpa).pow_left e
  rw [hc.card_divisors_mul, prime_power_card hp]

private theorem prime_card_shape {r N : ℕ} (hr : r.Prime) (hcard : N.divisors.card = r) :
    ∃ p : ℕ, p.Prime ∧ N = p ^ (r - 1) := by
  have hr2 := hr.two_le
  have hN : 1 < N := by
    have := Nat.card_divisors_le_self N
    omega
  obtain ⟨p, e, a, hp, he, hpa, rfl⟩ := split_prime_power N hN
  rw [split_card hp hpa] at hcard
  have hd : e + 1 ∣ r := ⟨a.divisors.card, hcard.symm⟩
  have her : e + 1 = r := (hr.eq_one_or_self_of_dvd _ hd).resolve_left (by omega)
  have ha1 : a.divisors.card = 1 := by
    apply Nat.eq_of_mul_eq_mul_left (show 0 < e + 1 by omega)
    simpa only [mul_one, her] using hcard
  have ha := (Nat.divisors_card_eq_one_iff a).mp ha1
  have heq : e = r - 1 := by omega
  exact ⟨p, hp, by simp [ha, heq]⟩

private theorem large_factor {r a b : ℕ} (hr : r.Prime) (ha : 2 ≤ a) (hb : 2 ≤ b)
    (hd : r ∣ a) (hab : a * b = 2 * r) : a = r ∧ b = 2 := by
  have hra := Nat.le_of_dvd (show 0 < a by omega) hd
  have hbound := Nat.mul_le_mul_left a hb
  have har : a = r := by omega
  subst a
  refine ⟨rfl, Nat.eq_of_mul_eq_mul_left hr.pos ?_⟩
  simpa only [Nat.mul_comm 2 r] using hab

private theorem two_prime_factors {r a b : ℕ} (hr : r.Prime)
    (ha : 2 ≤ a) (hb : 2 ≤ b) (hab : a * b = 2 * r) :
    (a = r ∧ b = 2) ∨ (a = 2 ∧ b = r) := by
  have hd : r ∣ a * b := ⟨2, by simpa only [Nat.mul_comm r 2] using hab⟩
  rcases hr.dvd_mul.mp hd with h | h
  · exact Or.inl (large_factor hr ha hb h hab)
  · obtain ⟨hbr, ha2⟩ := large_factor hr hb ha h (by simpa only [Nat.mul_comm b a] using hab)
    exact Or.inr ⟨ha2, hbr⟩

/-- The two possible exponent patterns when the divisor count is twice a prime. -/
theorem divisor_count_shape {n N : ℕ} (hn : 2 ≤ n) (hr : (n + 1).Prime)
    (_hN : N ≠ 0) (hcard : N.divisors.card = 2 * (n + 1)) :
    (∃ p : ℕ, p.Prime ∧ N = p ^ (2 * n + 1)) ∨
    (∃ p q : ℕ, p.Prime ∧ q.Prime ∧ p ≠ q ∧ N = p ^ n * q) := by
  have hN : 1 < N := by
    have := Nat.card_divisors_le_self N
    omega
  obtain ⟨p, e, a, hp, he, hpa, rfl⟩ := split_prime_power N hN
  rw [split_card hp hpa] at hcard
  by_cases ha : a = 1
  · subst a
    simp at hcard
    have heq : e = 2 * n + 1 := by omega
    exact Or.inl ⟨p, hp, by simp [heq]⟩
  have hca1 : a.divisors.card ≠ 1 := fun h => ha ((Nat.divisors_card_eq_one_iff a).mp h)
  have hca0 : a.divisors.card ≠ 0 := by
    intro hz
    rw [hz, Nat.mul_zero] at hcard
    omega
  have hca : 2 ≤ a.divisors.card := by omega
  rcases two_prime_factors hr (by omega : 2 ≤ e + 1) hca hcard with h | h
  · obtain ⟨her, ha2⟩ := h
    obtain ⟨q, hq, haq⟩ := prime_card_shape Nat.prime_two ha2
    have haeq : a = q := by simpa using haq
    have hpq : p ≠ q := by
      intro h
      exact hpa (by simp [haeq, h])
    exact Or.inr ⟨p, q, hp, hq, hpq, by simp [haeq, show e = n by omega]⟩
  · obtain ⟨he2, har⟩ := h
    obtain ⟨q, hq, haq⟩ := prime_card_shape hr har
    have haeq : a = q ^ n := by simpa using haq
    have hqp : q ≠ p := by
      intro h
      apply hpa
      rw [haeq, h]
      exact dvd_pow_self _ (by omega : n ≠ 0)
    exact Or.inr ⟨q, p, hq, hp, hqp, by simp [haeq, show e = 1 by omega, mul_comm]⟩

end DivPalindrome

/-!
A palindrome of proper-divisor residues forces a square-root restriction at
each Sophie Germain index. The enumeration `d` uses zero-based indices,
including the number itself at its last index `k`.
-/
namespace PalStructure

theorem repeatedPrime_sq_mod {r n k N p : ℕ} {d : ℕ → ℕ}
    (hr : r.Prime) (hn : n = 2 * r) (hk : 0 < k)
    (hinc : ∀ i j, i < j → j ≤ k → d i < d j)
    (hcover : ∀ x, x ∣ N ↔ ∃ i ≤ k, d i = x)
    (hd0 : d 0 = 1) (hpair : ∀ i ≤ k, d i * d (k - i) = N)
    (hpal : ∀ i < k, d i % n = d (k - 1 - i) % n)
    (hshape : N = p ^ (2 * n + 1) ∨ ∃ q, q.Prime ∧ N = p ^ n * q) :
    p ^ 2 % r = 1 % r := by
  letI : Fact r.Prime := ⟨hr⟩
  have hrn : r ∣ n := ⟨2, by omega⟩
  have hr₂ := hr.two_le
  have hpalR (i : ℕ) (hi : i < k) :
      (d i : ZMod r) = d (k - 1 - i) :=
    (ZMod.natCast_eq_natCast_iff _ _ _).2 (Nat.ModEq.of_dvd hrn (hpal i hi))
  have hadj (i : ℕ) (hi : i < k) :
      (d i : ZMod r) * d (i + 1) = N := by
    have he := hpair (i + 1) (by omega)
    have hz : (d (i + 1) : ZMod r) * d (k - (i + 1)) = N := by
      simpa only [Nat.cast_mul] using congrArg (fun x : ℕ => (x : ZMod r)) he
    have heidx : k - 1 - i = k - (i + 1) := by omega
    rw [hpalR i hi, heidx, mul_comm]
    exact hz
  have hp2dvd : p ^ 2 ∣ N := by
    rcases hshape with h | ⟨q, _, h⟩
    · rw [h]
      exact pow_dvd_pow p (by omega)
    · rw [h]
      exact dvd_mul_of_dvd_left (pow_dvd_pow p (by omega)) q
  have hmain : (p : ZMod r) ^ 2 = 1 := by
    by_cases hzero : (N : ZMod r) = 0
    · -- The least nontrivial divisor is r, and its paired divisor is 1 modulo r.
      have hrN := (ZMod.natCast_eq_zero_iff N r).1 hzero
      have hrd1 : r ∣ d 1 :=
        (ZMod.natCast_eq_zero_iff _ _).1 (by simpa [hd0, hzero] using hadj 0 hk)
      have hd1gt : 1 < d 1 := by simpa [hd0] using hinc 0 1 (by decide) hk
      have hd1r : d 1 = r := by
        refine Nat.le_antisymm ?_ (Nat.le_of_dvd (by omega) hrd1)
        obtain ⟨i, hi, he⟩ := (hcover r).1 hrN
        by_cases h0 : i = 0
        · simp [h0, hd0] at he
          omega
        by_cases h1 : i = 1
        · simpa [h1] using he.le
        · have hlt := hinc 1 i (by omega) hi
          omega
      have hprod : r * d (k - 1) = N := by simpa only [hd1r] using hpair 1 hk
      have hend : (d (k - 1) : ZMod r) = 1 := by simpa [hd0] using (hpalR 0 hk).symm
      have hnotSq : ¬ r ^ 2 ∣ N := by
        rintro ⟨z, hz⟩
        have he : d (k - 1) = r * z :=
          Nat.eq_of_mul_eq_mul_left hr.pos (hprod.trans (hz.trans (by ring)))
        have hrd : r ∣ d (k - 1) := ⟨z, he⟩
        exact one_ne_zero (hend.symm.trans ((ZMod.natCast_eq_zero_iff _ _).2 hrd))
      have hrp : ¬ r ∣ p := by
        rintro ⟨z, hz⟩
        have h₂ : r ^ 2 ∣ p ^ 2 := ⟨z ^ 2, by rw [hz, mul_pow]⟩
        exact hnotSq (dvd_trans h₂ hp2dvd)
      rcases hshape with he | ⟨q, hq, he⟩
      · rw [he] at hrN
        exact False.elim (hrp (hr.dvd_of_dvd_pow hrN))
      · rw [he] at hrN
        rcases hr.dvd_mul.mp hrN with h | h
        · exact False.elim (hrp (hr.dvd_of_dvd_pow h))
        · have hrq := (Nat.prime_dvd_prime_iff_eq hr hq).1 h
          have he' : d (k - 1) = p ^ n :=
            Nat.eq_of_mul_eq_mul_left hr.pos (by simpa [← hrq, mul_comm] using hprod.trans he)
          rw [he', Nat.cast_pow] at hend
          rwa [hn, Nat.mul_comm 2 r, pow_mul, ZMod.pow_card] at hend
    · -- Adjacent residues have fixed nonzero product, so all residues are 1 or N.
      have hvalues : ∀ i ≤ k, (d i : ZMod r) = 1 ∨ (d i : ZMod r) = N := by
        intro i
        induction i with
        | zero => intro _; simp [hd0]
        | succ i ih =>
          intro hi
          have h := hadj i (by omega)
          rcases ih (by omega) with hprev | hprev
          · right
            simpa [hprev] using h
          · left
            apply mul_left_cancel₀ hzero
            simpa [hprev] using h
      have hval (x : ℕ) (hx : x ∣ N) : (x : ZMod r) = 1 ∨ (x : ZMod r) = N := by
        obtain ⟨i, hi, rfl⟩ := (hcover x).1 hx
        exact hvalues i hi
      have hpdiv : p ∣ N := dvd_trans (by exact ⟨p, by simp [pow_two]⟩) hp2dvd
      rcases hval p hpdiv with h1 | hN
      · simp [h1]
      rcases hval (p ^ 2) hp2dvd with h1 | h2
      · simpa using h1
      · have hp0 : (p : ZMod r) ≠ 0 := fun hpz => hzero (hN.symm.trans hpz)
        have he : (p : ZMod r) ^ 2 = p := by simpa only [Nat.cast_pow, hN] using h2
        have h1 : (p : ZMod r) = 1 := by
          apply mul_left_cancel₀ hp0
          simpa only [pow_two, mul_one] using he
        simp [h1]
  exact (ZMod.natCast_eq_natCast_iff' _ _ _).1 (by simpa using hmain)

end PalStructure

namespace DivPalindrome

private def upperPairs (p : ℕ) : ℕ → List ℕ
  | 0 => []
  | k + 1 => upperPairs p k ++ [p ^ k, 2 * p ^ k]

private theorem upperPairs_mem {p k d : ℕ} :
    d ∈ upperPairs p k ↔ ∃ i < k, d = p ^ i ∨ d = 2 * p ^ i := by
  induction k with
  | zero => simp [upperPairs]
  | succ k ih =>
    simp only [upperPairs, List.mem_append, ih, List.mem_cons, List.not_mem_nil, or_false]
    constructor
    · rintro (⟨i, hi, hd⟩ | hd)
      · exact ⟨i, by omega, hd⟩
      · exact ⟨k, by omega, hd⟩
    · rintro ⟨i, hi, hd⟩
      by_cases h : i = k
      · exact Or.inr (h ▸ hd)
      · exact Or.inl ⟨i, by omega, hd⟩

private theorem upperPairs_lt {p k d : ℕ} (hp : 2 < p) (hd : d ∈ upperPairs p k) :
    d < p ^ k := by
  obtain ⟨i, hi, h⟩ := upperPairs_mem.mp hd
  have hpos : 0 < p ^ i := Nat.pow_pos (by omega)
  have hs : 2 * p ^ i < p ^ (i + 1) := by
    simpa only [pow_succ, Nat.mul_comm p (p^i)] using mul_lt_mul_of_pos_right hp hpos
  have hle : p ^ (i + 1) ≤ p ^ k := Nat.pow_le_pow_right (by omega) hi
  rcases h with rfl | rfl <;> omega

private theorem upperPairs_sorted {p : ℕ} (hp : 2 < p) (k : ℕ) :
    (upperPairs p k).Pairwise (· < ·) := by
  induction k with
  | zero => simp [upperPairs]
  | succ k ih =>
    have hpos : 0 < p ^ k := Nat.pow_pos (by omega)
    apply List.pairwise_append.mpr
    refine ⟨ih, ?_, ?_⟩
    · simp; omega
    · intro a ha b hb
      have hlt := upperPairs_lt hp ha
      simp only [List.mem_cons, List.not_mem_nil, or_false] at hb
      rcases hb with rfl | rfl <;> omega

private theorem upperPairs_length (p k : ℕ) : (upperPairs p k).length = 2*k := by
  induction k with
  | zero => simp [upperPairs]
  | succ k ih => simp [upperPairs, ih]; omega

private theorem upper_proper {p : ℕ} (hprime : p.Prime) (hp : 2 < p) (k : ℕ) :
    (2 * p^k).properDivisors.sort (· ≤ ·) = upperPairs p k ++ [p^k] := by
  have hpos : 0 < p^k := pow_pos hprime.pos _
  apply List.Sorted.eq_of_mem_iff (Finset.sort_sorted_lt _)
  · apply List.pairwise_append.mpr
    refine ⟨upperPairs_sorted hp k, by simp, ?_⟩
    intro a ha b hb
    obtain rfl : b = p^k := by simpa using hb
    exact upperPairs_lt hp ha
  · intro d
    rw [Finset.mem_sort, Nat.mem_properDivisors, List.mem_append]
    simp only [List.mem_singleton]
    constructor
    · rintro ⟨hd, hsmall⟩
      obtain ⟨a,b,ha,hb,he⟩ := Nat.dvd_mul.mp hd
      have hd : d = a * b := he.symm
      obtain ⟨i,hi,rfl⟩ := (Nat.dvd_prime_pow hprime).mp hb
      rcases (Nat.dvd_prime Nat.prime_two).mp ha with rfl | rfl
      · simp only [one_mul] at hd
        by_cases he : i = k
        · exact Or.inr (he ▸ hd)
        · exact Or.inl (upperPairs_mem.mpr ⟨i, by omega, Or.inl hd⟩)
      · have hne : i ≠ k := by rintro rfl; omega
        exact Or.inl (upperPairs_mem.mpr ⟨i, by omega, Or.inr hd⟩)
    · rintro (hd | rfl)
      · have hlt := upperPairs_lt hp hd
        obtain ⟨i,hi,h⟩ := upperPairs_mem.mp hd
        have hdiv : p^i ∣ p^k :=
          (Nat.dvd_prime_pow hprime).mpr ⟨i, by omega, rfl⟩
        rcases h with rfl | rfl
        · exact ⟨dvd_trans hdiv (dvd_mul_left _ _), by omega⟩
        · exact ⟨mul_dvd_mul_left 2 hdiv, by omega⟩
      · exact ⟨dvd_mul_left _ _, by omega⟩

private def upperSteps : ℕ → List ℕ
  | 0 => []
  | k+1 => upperSteps k ++ [1,2]

private theorem upperSteps_comm (k : ℕ) : upperSteps k ++ [1,2] = [1,2] ++ upperSteps k := by
  induction k with
  | zero => simp [upperSteps]
  | succ k ih =>
    change (upperSteps k ++ [1,2]) ++ [1,2] = [1,2] ++ (upperSteps k ++ [1,2])
    calc
      _ = ([1,2] ++ upperSteps k) ++ [1,2] := congrArg (· ++ [1,2]) ih
      _ = _ := List.append_assoc ..

private theorem upperSteps_palindrome (k : ℕ) :
    (upperSteps k ++ [1]).reverse = upperSteps k ++ [1] := by
  induction k with
  | zero => simp [upperSteps]
  | succ k ih =>
    calc
      (upperSteps (k+1) ++ [1]).reverse = [1,2] ++ (upperSteps k ++ [1]).reverse := by
        simp [upperSteps, List.reverse_append]
      _ = ([1,2] ++ upperSteps k) ++ [1] := by rw [ih, List.append_assoc]
      _ = _ := congrArg (· ++ [1]) (upperSteps_comm k).symm

theorem upper_good {n p : ℕ} (hn : 3 ≤ n) (he : p = n + 1) (hprime : p.Prime) :
    0 < 2*p^n ∧ (2*p^n).divisors.card = 2*n+2 ∧
      (let L := ((2*p^n).properDivisors.sort (· ≤ ·)).map (fun d => d % n); L = L.reverse) := by
  have hp : 2 < p := by omega
  have hpos : 0 < 2*p^n := by positivity
  have hsort := upper_proper hprime hp n
  have hres : p ≡ 1 [MOD n] := by
    subst p
    change (n + 1) % n = 1 % n
    simp
  have hpow (k : ℕ) : p^k % n = 1 := by
    have h := hres.pow k
    change p^k % n = 1^k % n at h
    simpa [Nat.mod_eq_of_lt (show 1 < n by omega)] using h
  have htwo (k : ℕ) : (2 * p^k) % n = 2 := by
    have h := (hres.pow k).mul_left 2
    change (2 * p^k) % n = (2 * 1^k) % n at h
    simpa [Nat.mod_eq_of_lt (show 2 < n by omega)] using h
  have hmap (k : ℕ) : (upperPairs p k).map (fun d => d % n) = upperSteps k := by
    induction k with
    | zero => rfl
    | succ k ih => simp [upperPairs, upperSteps, List.map_append, ih, hpow, htwo]
  refine ⟨hpos, ?_, ?_⟩
  · have hcard := congrArg List.length hsort
    simp only [Finset.length_sort, List.length_append, List.length_cons, List.length_nil,
      upperPairs_length] at hcard
    rw [← Nat.cons_self_properDivisors hpos.ne', Finset.card_cons]
    omega
  · dsimp only
    rw [hsort, List.map_append, hmap]
    simpa [hpow] using (upperSteps_palindrome n).symm

end DivPalindrome

namespace DivPalindrome

/-- Among the small primes, none can be a square root of 1 modulo r. -/
private theorem prime_bound {p r : ℕ} (hp : p.Prime) (hr : r.Prime)
    (hr5 : 5 ≤ r) (hR : (2*r+1).Prime) (hsq : p^2 % r = 1 % r) :
    2*r+1 ≤ p := by
  letI : Fact r.Prime := ⟨hr⟩
  have hp2 := hp.two_le
  have hodd : p%2=1 := by
    rcases hp.eq_two_or_odd with rfl | h
    · norm_num at hsq
      rw [Nat.mod_eq_of_lt (by omega : 4<r),Nat.mod_eq_of_lt (by omega : 1<r)] at hsq
      omega
    · exact h
  have hrodd := hr.eq_two_or_odd.resolve_left (by omega)
  have hfour : (p : ZMod r)^2 = 1 := by
    simpa using (ZMod.natCast_eq_natCast_iff' _ _ _).mpr hsq
  have hfactor : ((p : ZMod r)-1) * ((p : ZMod r)+1) = 0 := by
    calc
      _ = (p : ZMod r)^2-1 := by ring
      _ = 0 := by rw [hfour,sub_self]
  have hdiv : r ∣ p-1 ∨ r ∣ p+1 := by
    rcases mul_eq_zero.mp hfactor with h | h
    · left
      apply (ZMod.natCast_eq_zero_iff _ _).mp
      simpa [Nat.cast_sub (by omega : 1≤p)] using h
    · right
      apply (ZMod.natCast_eq_zero_iff _ _).mp
      simpa using h
  have no_three (x : ℕ) (hx : x.Prime) (hlarge : 3<x) : x%3 ≠ 0 := by
    intro h
    have hd := Nat.dvd_of_mod_eq_zero h
    rcases hx.eq_one_or_self_of_dvd 3 hd with h | h <;> omega
  have hr3 := no_three r hr (by omega)
  have hR3 := no_three (2*r+1) hR (by omega)
  by_contra! hsmall
  have multiples (x : ℕ) (hx : x ≤ 2*r+1) (hd : r ∣ x) :
      x = 0 ∨ x = r ∨ x = 2*r := by
    obtain ⟨c,rfl⟩ := hd
    have hc : c ≤ 2 := by
      by_contra! hg
      have := Nat.mul_le_mul_left r hg
      omega
    rcases (show c=0 ∨ c=1 ∨ c=2 by omega) with rfl | rfl | rfl <;>
      simp [Nat.mul_comm]
  rcases hdiv with h | h
  · rcases multiples (p-1) (by omega) h with h | h | h <;> omega
  · rcases multiples (p+1) (by omega) h with h | h | h
    · omega
    · omega
    · have hqr := Nat.mod_add_div r 3
      have hrem := Nat.mod_lt r (by decide : 0 < 3)
      have hres : r % 3 = 2 := by
        by_contra hne
        have hr1 : r % 3 = 1 := by omega
        apply hR3
        apply Nat.mod_eq_zero_of_dvd
        exact ⟨2 * (r / 3) + 1, by omega⟩
      apply no_three p hp (by omega)
      apply Nat.mod_eq_zero_of_dvd
      exact ⟨2 * (r / 3) + 1, by omega⟩

/-- Exact minimum for every prime pair subject to the stated lower bound. -/
theorem prime_pair_minimum (r : ℕ) (hr5 : 5 ≤ r) (hr : r.Prime)
    (hR : (2*r+1).Prime) :
    IsLeast {N : ℕ | Good (2*r) N} (2*(2*r+1)^(2*r)) := by
  let n := 2*r
  change IsLeast {N : ℕ | Good n N} (2*(n+1)^n)
  have hn : 3 ≤ n := by dsimp [n]; omega
  refine ⟨upper_good hn rfl hR, ?_⟩
  intro N hN
  change Good n N at hN
  obtain ⟨d,hinc,hcov,hd0,hpair,hpal⟩ := enumeration hN
  have bound (p : ℕ) (hp : p.Prime)
      (hs : N = p^(2*n+1) ∨ ∃ q, q.Prime ∧ N = p^n*q) : n+1 ≤ p := by
    apply prime_bound hp hr hr5 hR
    exact PalStructure.repeatedPrime_sq_mod hr rfl (by omega : 0 < 2*n+1)
      hinc hcov hd0 hpair hpal hs
  rcases divisor_count_shape (by omega : 2 ≤ n) hR hN.1.ne'
      (by have hf := hN.2.1; omega) with ⟨p,hp,he⟩ | ⟨p,q,hp,hq,_,he⟩
  · have hpn := Nat.pow_le_pow_left (bound p hp (Or.inl he)) n
    have hlarge : 2 ≤ p^(n+1) := by
      have hb := hp.two_le
      have hx : 0 < p^n := pow_pos hp.pos _
      rw [pow_succ]
      nlinarith
    calc
      2*(n+1)^n ≤ p^n * p^(n+1) := by
        rw [Nat.mul_comm 2]
        exact Nat.mul_le_mul hpn hlarge
      _ = N := by rw [← pow_add, he, show n+(n+1)=2*n+1 by omega]
  · have hpn := Nat.pow_le_pow_left (bound p hp (Or.inr ⟨q,hq,he⟩)) n
    rw [he, Nat.mul_comm 2]
    exact Nat.mul_le_mul hpn hq.two_le

/-- A393833(10) with both existence at this integer and global minimality. -/
theorem tenth_term : IsLeast {N : ℕ | Good 10 N} 51874849202 := by
  exact prime_pair_minimum 5 (by decide) (by decide) (by decide)

end DivPalindrome

#print axioms DivPalindrome.prime_pair_minimum
#print axioms DivPalindrome.tenth_term
