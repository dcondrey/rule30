"""Export distinct level-L transitions of the Rule 210 fields in the format of
../p3-newton-summary/m2_export.py (same transitions() function, imported).

Run from 13-rule30: uv run python experiments/rule30/p3-newton-summary-rule210/export210.py T L...
"""

from __future__ import annotations

import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "p3-newton-summary"))
from fields import rows_rule90  # noqa: E402
from fields210 import rows_newton2_210, rows_rule210  # noqa: E402
from m2_export import transitions  # noqa: E402

RANDSEED = 0x9F3A5C71D2E4B86B  # same seed as the Rule 30 generic-orbit control


def main() -> None:
    T = int(sys.argv[1])
    levels = [int(a) for a in sys.argv[2:]]
    fields = {
        "rule210": (rows_rule210(T), None),
        "rule210_randseed": (rows_rule210(T, seed=RANDSEED), None),
        "newton2_210": (rows_newton2_210(T), rows_rule90(T)),
    }
    outdir = HERE / "m2_data"
    outdir.mkdir(exist_ok=True)
    for name, (rows, drv) in fields.items():
        for L in levels:
            tr, dg, loc = transitions(rows, L, drv)
            p = outdir / f"{name}_L{L}_T{T}.bin"
            with p.open("wb") as f:
                f.write(struct.pack("<4I", L, int(drv is not None), len(tr), len(dg)))
                for rec in tr:
                    f.write(struct.pack("<5I", *rec))
                for v in dg:
                    f.write(struct.pack("<I", v))
            with p.with_suffix(".loc").open("wb") as f:
                for n, J in loc:
                    f.write(struct.pack("<2I", n, J))
            print(name, L, len(tr), len(dg), p.name)


if __name__ == "__main__":
    main()
