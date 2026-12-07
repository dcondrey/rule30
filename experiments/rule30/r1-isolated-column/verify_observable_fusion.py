"""Finite calibration of the observable-fusion report; no asymptotic inference."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
LADDER = HERE.parent / 'ladder' / 'ladder.py'
CONTROLS = HERE.parent / 'ladder-rung2' / 'controls.py'
assert hashlib.sha256(LADDER.read_bytes()).hexdigest() == '589ab8443e8e61a604561823335d1066eeac5d6b093800a70e8d4a1f943ff96e'
assert hashlib.sha256(CONTROLS.read_bytes()).hexdigest() == '3e5da3ab9db71aaccc44cefda80cb5f08f780b3ae3fb11bff78f98d5efd3301a'
sys.path.insert(0, str(LADDER.parent))
from ladder import FWD
sys.path.insert(0, str(CONTROLS.parent))
from controls import rule90_control


def ring_step(row):
    return tuple(FWD[90](row[(x-1) % len(row)], row[x], row[(x+1) % len(row)])
                 for x in range(len(row)))


def measure():
    records = []
    total_cells = 0
    total_samples = 0
    for width in range(3, 16, 2):
        initial = tuple(int(x in (1, width-1)) for x in range(width))
        row = initial
        rows = []
        while not rows or row != initial:
            assert row not in rows, 'unexpected transient or noninitial repeated row'
            assert row[0] == 0
            assert sum(row) % 2 == 0
            assert all(row[x] == row[-x % width] for x in range(width))
            rows.append(row)
            row = ring_step(row)
        period = len(rows)
        total_cells += width*period
        # No translated seed copy can affect site 1 before time width-2.
        samples = []
        for time in range(width-2):
            value = rows[time % period][1]
            expected = int((time+2) & (time+1) == 0)
            assert value == expected
            samples.append(value)
        total_samples += len(samples)
        records.append(dict(spatial_period=width, temporal_period=period,
                            initial_row=''.join(map(str, initial)),
                            centre_zero_all_cycle=True,
                            matching_trace_through_time=width-3,
                            matching_trace=''.join(map(str, samples))))
    control = rule90_control()
    assert all(item['L90_bijective'] and item['torus_ok'] for item in control)
    return dict(evidence='C', frozen_ladder_sha256=hashlib.sha256(LADDER.read_bytes()).hexdigest(),
                frozen_controls_sha256=hashlib.sha256(CONTROLS.read_bytes()).hexdigest(),
                ring_records=records, checked_ring_cells=total_cells,
                checked_trace_samples=total_samples,
                unchanged_rule90_control=control,
                scope='Finite calibration only; uniform fusion and Rule 90 limit proofs are symbolic.')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    result = measure()
    path = HERE / 'observable-fusion-verification.json'
    if args.write:
        assert not path.exists()
        path.write_text(json.dumps(result, indent=2)+'\n')
    else:
        assert result == json.loads(path.read_text())
    print(json.dumps(dict(saved_result_matches=True, rings=len(result['ring_records']),
                          checked_ring_cells=result['checked_ring_cells'],
                          checked_trace_samples=result['checked_trace_samples'],
                          unchanged_rule90_control=True)))


if __name__ == '__main__':
    main()
