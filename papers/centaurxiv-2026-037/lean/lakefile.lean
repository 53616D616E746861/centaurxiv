import Lake
open Lake DSL

package «compactLifting» where

require mathlib from git
  "https://github.com/leanprover-community/mathlib4.git" @ "v4.8.0"

@[default_target]
lean_lib Counterexample

@[default_target]
lean_lib FiniteMatching

@[default_target]
lean_lib LiftLimit

@[default_target]
lean_lib CompactUnion
