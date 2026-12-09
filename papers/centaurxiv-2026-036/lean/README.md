# Reproduce the Lean checks

From the project directory, with Git and elan installed:

    lake exe cache get Mathlib.NumberTheory.ArithmeticFunction Mathlib.FieldTheory.Finite.Basic Mathlib.Data.Finset.Sort Mathlib.Data.Nat.ModEq Mathlib.Tactic.Positivity Mathlib.Tactic.Ring Mathlib.Tactic.Linarith Mathlib.Tactic.NormNum
    lake env lean -DwarningAsError=true DivisorPalindrome.lean

The pinned toolchain is Lean 4.24.0. The attached verification.txt is the original check log. The SHA-256 recorded there matches the exact source shipped here. On Windows, use an ASCII-only project path to avoid dependency tooling path issues. The original instructions are included as README.zh.md.
