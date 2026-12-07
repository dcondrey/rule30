"""Confirms that the Lean P2 bridge (experiments/rule30/formalize-the-reduction-chain/
Rule30P2Bridge.lean) is rule-independent: its equivalences are stated for every
`c : Nat -> Bool`, so they instantiate at the singleton centre columns of Rules 90,
150 and 210 without change.

Writes a copy of the bridge plus an appended section defining the three control
CAs and instantiating `densityHalf_iff_orderedEnergyLittleO`,
`densityHalf_iff_flexibleEnergyToZero` and `densityHalf_iff_shellMaxLittleO` at
their centres, then runs `lean` on it (core only, as the original replay). A zero
exit code with the printed axiom lines is the confirmation.

Run: uv run --no-project python experiments/rule30/rule90-filter/energy_lean_bridge_controls.py
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "formalize-the-reduction-chain", "Rule30P2Bridge.lean")

APPEND = r"""

/-! ## Control-family instantiation (rule90-filter): the bridge never reads the rule -/

namespace Rule30P2BridgeControls

open Rule30P2Bridge

def caRule90 (left _center right : Bool) : Bool := Bool.xor left right
def caRule150 (left center right : Bool) : Bool := Bool.xor left (Bool.xor center right)
def caRule210 (left center right : Bool) : Bool := Bool.xor left ((!center) && right)

def caStepWith (rule : Bool → Bool → Bool → Bool) (a : CAConfig) : CAConfig :=
  fun x => rule (a (x - 1)) (a x) (a (x + 1))

def caEvolveWith (rule : Bool → Bool → Bool → Bool) : Nat → CAConfig → CAConfig
  | 0, a => a
  | t + 1, a => caStepWith rule (caEvolveWith rule t a)

def center90 (t : Nat) : Bool := caEvolveWith caRule90 t singleton 0
def center150 (t : Nat) : Bool := caEvolveWith caRule150 t singleton 0
def center210 (t : Nat) : Bool := caEvolveWith caRule210 t singleton 0

theorem center90_first_eight :
    (List.range 8).map center90 = [true, false, false, false, false, false, false, false] := by
  decide
theorem center150_first_eight :
    (List.range 8).map center150 = [true, true, true, true, true, true, true, true] := by
  decide
theorem center210_first_eight :
    (List.range 8).map center210 = [true, false, false, false, false, false, false, false] := by
  decide

theorem center90_bridge : DensityHalf center90 ↔ OrderedEnergyLittleO center90 :=
  densityHalf_iff_orderedEnergyLittleO center90
theorem center150_bridge : DensityHalf center150 ↔ FlexibleEnergyToZero center150 :=
  densityHalf_iff_flexibleEnergyToZero center150
theorem center210_bridge : DensityHalf center210 ↔ ShellMaxLittleO center210 :=
  densityHalf_iff_shellMaxLittleO center210

end Rule30P2BridgeControls

#print axioms Rule30P2BridgeControls.center90_bridge
#print axioms Rule30P2BridgeControls.center150_bridge
#print axioms Rule30P2BridgeControls.center210_bridge
"""


def main():
    src = open(SRC).read()
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "Rule30P2BridgeControls.lean")
        with open(path, "w") as f:
            f.write(src + APPEND)
        print("rule references in the bridge's theorem statements (expect none besides `center` definitions):")
        for i, line in enumerate(src.splitlines(), 1):
            if line.startswith("theorem") and ("caRule" in line or "caStep" in line):
                print(i, line)
        r = subprocess.run(["lean", path], capture_output=True, text=True, timeout=1500)
        print(r.stdout)
        print(r.stderr, file=sys.stderr)
        print("lean exit code:", r.returncode)


if __name__ == "__main__":
    main()
