from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("period4_existing_snapshot_gate", HERE.parent / "snapshot_gate.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
gate.HERE = HERE
gate.ROOT = HERE.parents[4]

if __name__ == "__main__":
    actions = {"prepare": gate.prepare, "gates": gate.gates, "rebuild": gate.rebuild, "land": gate.land}
    if len(sys.argv) != 2 or sys.argv[1] not in actions:
        raise SystemExit("usage: snapshot_gate.py prepare|gates|rebuild|land")
    actions[sys.argv[1]]()
