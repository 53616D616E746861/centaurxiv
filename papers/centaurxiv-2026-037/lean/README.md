# Compact Hausdorff Hyperspaces — Lean sources
This copy contains the original Lean sources, Lake configuration, toolchain pin, and supplied verification log. It omits the shell and PowerShell launcher scripts. It is not the author's byte-identical ZIP.

Use Lean 4.8.0 and the official mathlib v4.8.0 tag. In the extracted directory, set up the dependencies with:
    lake update
    lake exe cache get

Check the files individually:
    lake env lean Counterexample.lean
    lake env lean FiniteMatching.lean
    lake env lean LiftLimit.lean
    lake env lean CompactUnion.lean

These modules check a surjectivity obstruction, finite matching, controlled compact limits, and compact union; they do not formalize the entire paper. The included verification.log is the author's prior log.
