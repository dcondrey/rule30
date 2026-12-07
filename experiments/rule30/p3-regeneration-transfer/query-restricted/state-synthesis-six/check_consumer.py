"""Original-source validation and charged dyadic counts of synthesized states."""
from __future__ import annotations

import json
from pathlib import Path

from consumer import SixStateConsumer
from synthesize import HERE, digest, step


def defect(rows: list[set[int]], a: int, m: int, j: int) -> int:
    return (int(j in rows[a + m]) ^ int(j - m in rows[a])
            ^ int(j in rows[a]) ^ int(j + m in rows[a]))


def main() -> None:
    rows = [{0}]
    for _ in range(129):
        rows.append(step(rows[-1], 30))
    engine = SixStateConsumer()
    record_cases = 0
    for a in range(17):
        for m in (1, 2, 4, 8):
            for j in range(-a - 2 * m - 1, a + 2 * m + 2):
                value = engine.record(a, m, j)
                label = engine.labels[value]
                e, u, v = [defect(rows, a, m, site) for site in (j, j - m, j + m)]
                assert (label['E'], label['Q'], label['R']) == (e, u * v, u ^ v), (a, m, j)
                record_cases += 1
    cell_cases = 0
    for time in range(33):
        for site in range(-time - 2, time + 3):
            assert engine.cell(time, site) == int(site in rows[time]), (time, site)
            cell_cases += 1
    centers = []
    for time in sorted(set(range(65)) | {127, 128, 129}):
        cold = SixStateConsumer()
        assert cold.cell(time) == int(0 in rows[time]), time
        if time >= 4 and time & (time - 1) == 0:
            mandatory = {('S', t, 1, 0) for t in range(time // 2, time)}
            assert mandatory <= cold.cache.keys()
            centers.append({'time': time, 'center': int(0 in rows[time]),
                            'mandatory_distinct_central_state_leaves': len(mandatory),
                            **cold.metrics()})
    huge = 1 << 80
    source = SixStateConsumer()
    assert source.cell(huge, huge) == 1
    assert source.cell(huge, huge + 1) == 0
    state = source.record(0, huge, 2 * huge + 1)
    assert source.labels[state]['E'] == source.labels[state]['Q'] == source.labels[state]['R'] == 0
    assert source.metrics()['descriptor_records'] == 3
    rejected = 0
    for method, args in ((engine.cell, (-1,)), (engine.cell, (True,)),
                         (engine.cell, (1, False)), (engine.record, (-1, 2)),
                         (engine.record, (0, 0)), (engine.record, (0, 3)),
                         (engine.record, (0, True)), (engine.record, (0, 1, 1.5))):
        try:
            method(*args)
        except ValueError:
            rejected += 1
        else:
            raise AssertionError('Invalid consumer coordinate accepted')
    report = {'status': 'PASS', 'record_cases': record_cases, 'cell_cases': cell_cases,
              'cold_center_cases': 68, 'maximum_clock': 129, 'dyadic_counts': centers,
              'huge_source_control': source.metrics(), 'invalid_inputs_rejected': rejected,
              'bound': 'For every dyadic n>=4 this eager six-state recursion initializes at least n/2 distinct central state leaves',
              'scope': 'Exact synthesized-summary consumer; no bound for every possible initializer or nonlocal algorithm',
              'sha256': {p.name: digest(p) for p in
                         (Path(__file__), HERE / 'consumer.py', HERE / 'summary_table.json')}}
    (HERE / 'consumer_verification.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ('status', 'record_cases', 'cell_cases', 'cold_center_cases')}, indent=2))
    print(json.dumps([{'n': c['time'], 'mandatory_leaves': c['mandatory_distinct_central_state_leaves'],
                       'all_records': c['descriptor_records']} for c in centers], indent=2))


if __name__ == '__main__':
    main()
