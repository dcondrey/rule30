"""Check the exact Z/K time shear and its recurrence/support limitations.

These checks supplement the symbolic calculation in
docs/rule30/RESULTS-r1-z-k-recurrence-gap.md. They do not prove Z mortality.
"""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
LADDER = HERE.parent / "ladder" / "ladder.py"
assert hashlib.sha256(LADDER.read_bytes()).hexdigest() == "589ab8443e8e61a604561823335d1066eeac5d6b093800a70e8d4a1f943ff96e"
sys.path.insert(0, str(LADDER.parent))
from ladder import FWD


def bulk(a, b):
    """Autonomous fixed-prefix update, without the moving terminal test."""
    u, v = [], []
    previous_u = previous_v = previous_a = 0
    for old_a, old_b in zip(a, b):
        new_b = previous_v ^ (previous_a | old_b)
        new_a = previous_u ^ (new_b | old_a)
        u.append(new_a)
        v.append(new_b)
        previous_u, previous_v, previous_a = new_a, new_b, old_a
    return u, v


def sheared(history, tau, width):
    row = []
    for k in range(width):
        row.extend((history[tau-k][1][k], history[tau-k-1][0][k]))
    return row


def main():
    starts = cells = 0
    for width in range(1, 7):
        for bits in range(1 << (2*width-1)):
            a = [1] + [(bits >> k) & 1 for k in range(width-1)]
            b = [(bits >> (width-1+k)) & 1 for k in range(width)]
            history = [(a, b)]
            for _ in range(2*width+3):
                history.append(bulk(*history[-1]))
            for tau in range(width, 2*width+2):
                row = sheared(history, tau, width)
                following = sheared(history, tau+1, width)
                for i in range(2*width):
                    left = row[i-2] if i >= 2 else 0
                    centre = row[i-1] if i >= 1 else 0
                    assert following[i] == FWD[30](left, centre, row[i])
                    cells += 1
            starts += 1
    # A surviving length-one Z state, zero-padded, does not stay finitely
    # supported under the autonomous bulk extension.
    u, v = bulk([1]+[0]*15, [1]+[0]*15)
    assert u == [1]*16 and v == [1]+[0]*15
    # A finite K row has eventually periodic prefixes without recurrence.
    prefix = [1, 0]
    next_prefix = [FWD[30](0, 0, prefix[0]), FWD[30](0, prefix[0], prefix[1])]
    assert next_prefix == [1, 1]
    assert [FWD[30](0, 0, 1), FWD[30](0, 1, 1)] == next_prefix
    report = dict(
        evidence="U+C+R",
        scope="Exact local time-shear identity and obstruction to importing finite-K recurrence; no Z mortality or R1 claim",
        autonomous_Z_starts=starts, widths_checked=list(range(1, 7)),
        frozen_FWD_shear_cells=cells,
        smallest_surviving_Z_zero_extension=dict(a=[1], b=[1],
            bulk_a_prefix=u, bulk_b_prefix=v,
            symbolic_tail="a'_k=1 for every k>=0; b'_0=1 and b'_k=0 for k>=1"),
        smallest_eventual_prefix_without_recurrence=dict(initial=[1, 0], following=[1, 1], thereafter=[1, 1]),
        ladder_sha256=hashlib.sha256(LADDER.read_bytes()).hexdigest(),
    )
    (HERE / "z_k_shear_audit.json").write_text(json.dumps(report, indent=2)+"\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
