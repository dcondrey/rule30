"""Fresh angle on the separated-gap resonance (RESULTS-p1-clustered-ones-
rotation-sawtooth.md section 5): instrument the reachable-set SIZE after
every individual micro step within the zero_phase_schedule, not just at
the sampled zero-phase points probe_zero_run checks. Each schedule step
is either a bare '0' (between two consecutive zero-phases: cheap, no
information) or a run that crosses a '1' (the actual reducing event).
Comparing the trajectory for a tame word against a resonant one shows
whether resonance is about how fast the count regrows during the '0'
runs between kicks, not about the kicks themselves.
"""
from __future__ import annotations
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FAMILY_SEAM = HERE.parent / "family-seam"
sys.path.insert(0, str(FAMILY_SEAM))
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True

from strip_sets import micro  # noqa: E402
from strip_general_p import zero_phase_schedule  # noqa: E402


def trajectory(cw, width, periods, rule=30):
    schedules, zpos = zero_phase_schedule(cw)
    z = len(schedules)
    rows = np.arange(1 << width, dtype=np.uint32)
    log = []
    step = 0
    for period in range(periods):
        for i in range(z):
            sched = schedules[i % z]
            for b in sched:
                rows = micro(rows, b, width, rule)
                step += 1
                log.append(dict(step=step, period=period, zero_phase_index=i,
                                 bit=int(b), count=len(rows), event='micro'))
            rows = rows[(rows & 1) == 0]
            log.append(dict(step=step, period=period, zero_phase_index=i,
                             count=len(rows), event='filter'))
            if len(rows) == 0:
                return log
    return log


def main():
    width = 16
    cases = dict(
        tame_adjacent_p6=[0, 0, 0, 0, 1, 1],
        resonant_p7=[1, 0, 0, 1, 0, 0, 0],
    )
    for name, cw in cases.items():
        log = trajectory(cw, width, periods=4)
        print(f'--- {name} (word={cw}) ---')
        for row in log:
            marker = '<-- DIED' if row['count'] == 0 else ''
            print(f"  step={row['step']:3d} period={row['period']} "
                  f"zphase={row['zero_phase_index']} {row['event']:6s} "
                  f"count={row['count']:8d} {marker}", flush=True)
            if row['count'] == 0:
                break


if __name__ == '__main__':
    main()
