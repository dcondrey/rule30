"""Consolidated, reproducible survey: does the p=2 R1 zero-set machinery
(the pin, the five-zero theorem, the family-seam strip method) generalize
to periodic centre words of period p >= 3? Writes survey-results.json.

Uses strip_general_p.py (this directory), which reuses
experiments/rule30/family-seam/strip_sets.py's `micro` function READ-ONLY.
"""
from __future__ import annotations
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FAMILY_SEAM = HERE.parent / "family-seam"
sys.path.insert(0, str(FAMILY_SEAM))
sys.dont_write_bytecode = True

import strip_general_p as sg   # noqa: E402
import strip_sets as ss        # noqa: E402  (frozen, read-only import, for regression only)


def probe_zero_run(cw, width=20, rule=30, max_samples=90):
    """Drive the strip with the all-zero rho target, one sample at a time,
    from the full universe. Returns DIES (with the exact max achievable
    run) or SURVIVES (with the stabilized per-phase cycle of set sizes)."""
    schedules, zpos = sg.zero_phase_schedule(cw)
    z = len(schedules)
    rows = np.arange(1 << width, dtype=np.uint32)
    counts = [len(rows)]
    for i in range(max_samples):
        sched = schedules[i % z]
        for b in sched:
            rows = sg.micro(rows, b, width, rule)
        rows = rows[(rows & 1) == 0]
        counts.append(len(rows))
        if len(rows) == 0:
            return dict(verdict='DIES', max_zero_run=len(counts) - 2, z=z)
        tail = counts[-3 * z:] if len(counts) >= 4 * z else None
        if tail and all(tail[j] == tail[j % z] for j in range(len(tail))):
            return dict(verdict='SURVIVES', cycle=counts[-z:], z=z)
    return dict(verdict='UNRESOLVED', last=counts[-1], z=z, samples_tried=max_samples)


def regression_against_p2_strip(width=20):
    """The general-p machinery, specialized to p=2, must reproduce the
    frozen p=2 strip's own stable sets exactly (RESULTS-family-seam.md)."""
    cw = [0, 1]
    rows_old2, counts_old2 = ss.fixed_point(width, '001', 30)
    rows_new2, counts_new2 = sg.fixed_point_general(width, cw, [0, 0, 1], 30)
    rows_old4, counts_old4 = ss.fixed_point(width, '00001', 30)
    rows_new4, counts_new4 = sg.fixed_point_general(width, cw, [0, 0, 0, 0, 1], 30)
    ok2 = (counts_old2 == counts_new2 and
           list(map(int, np.sort(rows_old2))) == list(map(int, np.sort(rows_new2))))
    ok4 = (counts_old4 == counts_new4 and
           list(map(int, np.sort(rows_old4))) == list(map(int, np.sort(rows_new4))))
    return dict(gap2_match=ok2, gap2_size=int(len(rows_new2)),
                gap4_match=ok4, gap4_size=int(len(rows_new4)))


def single_isolated_one_family(periods=range(2, 11), width=20):
    out = {}
    for p in periods:
        cw = [0] * (p - 1) + [1]
        out[p] = probe_zero_run(cw, width)
    return out


def width_stability_check(cw, widths):
    return {w: probe_zero_run(cw, w) for w in widths}


def necklace_sweep(period, width=20):
    from itertools import product
    seen = set()
    out = {}
    for bits in product([0, 1], repeat=period):
        if all(b == 0 for b in bits) or all(b == 1 for b in bits):
            continue
        w = ''.join(map(str, bits))
        out[w] = probe_zero_run(list(bits), width)
    return out


def rule90_controls(words_and_periods, width=16):
    out = {}
    for w in words_and_periods:
        cw = [int(c) for c in w]
        out[w] = probe_zero_run(cw, width, rule=90, max_samples=20)
    return out


def main():
    t0 = time.time()
    results = {}

    print("=== regression: general-p machinery reproduces frozen p=2 strip ===")
    results['regression_p2'] = regression_against_p2_strip()
    print(results['regression_p2'])

    print("=== single-isolated-one family, p=2..10 ===")
    fam = single_isolated_one_family()
    results['single_isolated_one_family'] = fam
    for p, r in fam.items():
        print(p, r)

    print("=== width stability, p=5 (00001) and p=10 (0000000001) ===")
    results['width_stability_p5'] = width_stability_check([0, 0, 0, 0, 1], [12, 14, 16, 18, 20, 22, 24])
    results['width_stability_p10'] = width_stability_check([0]*9 + [1], [16, 18, 20, 22, 24])
    print(results['width_stability_p5'])
    print(results['width_stability_p10'])

    print("=== full necklace sweep, periods 3,4,5 ===")
    for p in (3, 4, 5):
        r = necklace_sweep(p)
        results[f'necklace_sweep_p{p}'] = r
        for w, v in r.items():
            print(p, w, v)

    print("=== Rule 90 controls ===")
    results['rule90_controls'] = rule90_controls(['01', '001', '0001', '00001'])
    print(results['rule90_controls'])

    results['seconds'] = time.time() - t0
    (HERE / 'survey-results.json').write_text(json.dumps(results, indent=2, default=str) + '\n')
    print('wrote', HERE / 'survey-results.json')


if __name__ == '__main__':
    main()
