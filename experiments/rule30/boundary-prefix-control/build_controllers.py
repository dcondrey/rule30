"""Construct boundary controllers from the two retained periodic cylinders."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / 'experiments/rule30/r1-isolated-column/torus_prefix_cuts.json'


def step(row: int, boundary: int) -> int:
    return ((row << 1) | boundary) ^ (row | (row >> 1))


def control(target: int, length: int) -> list[int]:
    """Peel one unknown boundary and finite predecessor at a time."""
    assert target >> length == 0
    reverse_boundary = []
    row = target
    for width in range(length, 0, -1):
        parent = [0] * (width + 2)
        for i in range(width, 0, -1):
            parent[i - 1] = ((row >> (i - 1)) & 1) ^ (parent[i] | parent[i + 1])
        reverse_boundary.append(parent[0])
        row = sum(parent[i] << (i - 1) for i in range(1, width))
    assert row == 0
    return reverse_boundary[::-1]


def pack(word: str) -> int:
    return sum(int(bit) << i for i, bit in enumerate(word))


def singleton_prefix(length: int) -> list[int]:
    row = 1
    out = []
    for t in range(length):
        out.append((row >> t) & 1)
        row = (row << 2) ^ ((row << 1) | row)
    return out


def main() -> None:
    source = json.loads(SOURCE.read_text())
    shields = [w['full_blocker'] for w in source['witnesses'] if w['full_blocker']]
    assert [(s['width'], s['block_time']) for s in shields] == [(124, 10), (104, 14)]
    cases = []
    for name, prefix in [('empty', []), ('actual_first_eight', singleton_prefix(8))]:
        width = 124 + len(prefix)
        baseline = 0
        for b in prefix + [0] * 124:
            baseline = step(baseline, b)
        targets = []
        for shield in shields:
            target = (baseline & ~((1 << 124) - 1)) | pack(shield['prefix_x1_to_xN'])
            controller = control(target, width)
            assert controller[:len(prefix)] == prefix
            targets.append({'shield_width': shield['width'], 'target_decimal': str(target),
                            'boundary_prefix': ''.join(map(str, controller))})
        cases.append({'name': name, 'common_initial_prefix': ''.join(map(str, prefix)),
                      'onset': width, 'targets': targets})
    artifact = {'scope': 'Two fixed constructive controls; all-length claim proved in RESULTS.md',
                'source': str(SOURCE.relative_to(ROOT)),
                'source_sha256': hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                'shields': [{k: s[k] for k in ('width', 'block_time', 'prefix_x1_to_xN', 'r_trace')}
                            for s in shields], 'cases': cases}
    (HERE / 'controllers.json').write_text(json.dumps(artifact, indent=2) + '\n')
    print(json.dumps({'cases': len(cases), 'onsets': [c['onset'] for c in cases]}))


if __name__ == '__main__':
    main()
