"""Shim exposing ../proof/candidates.py's rank_* functions (all int-valued) to adv_attack.py."""
import importlib.util
import sys
from pathlib import Path

_P = Path(__file__).resolve().parent.parent / "proof"
sys.path.insert(0, str(_P))
_spec = importlib.util.spec_from_file_location("dev_candidates", _P / "candidates.py")
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)
CANDIDATES = {}
for _n, _f in _m.CANDIDATES.items():
    globals()[_n] = _f
    CANDIDATES[_n] = "int"
