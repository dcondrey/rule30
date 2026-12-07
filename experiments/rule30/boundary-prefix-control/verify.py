"""Independent numbered-rule verifier; imports neither constructor nor old engines."""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def gate(left: int, center: int, right: int) -> int:
    return (30 >> (4 * left + 2 * center + right)) & 1


def scalar_step(row: list[int], boundary: int) -> list[int]:
    padded = [boundary] + row + [0, 0]
    return [gate(padded[i], padded[i + 1], padded[i + 2]) for i in range(len(row) + 1)]


def run_control(word: str) -> list[int]:
    row = []
    for b in word:
        row = scalar_step(row, int(b))
    return row


def truth_plane(left: int, center: int, right: int, full: int) -> int:
    result = 0
    for neighborhood in range(8):
        if (30 >> neighborhood) & 1:
            term = full
            for plane, shift in ((left, 2), (center, 1), (right, 0)):
                term &= plane if (neighborhood >> shift) & 1 else full ^ plane
            result |= term
    return result


def shield_check(prefix: str, period: int, trace: str) -> bool:
    """Every bit in a plane represents one entire initial exterior word."""
    count = 1 << period
    full = (1 << count) - 1
    row = [full if b == '1' else 0 for b in prefix]
    for j in range(period):
        plane = sum(((tail >> j) & 1) << tail for tail in range(count))
        row.append(plane)
    for t in range(period):
        if row[0] != (full if trace[t] == '1' else 0):
            return False
        values = [full if t % 2 else 0] + row
        row = [truth_plane(values[i], values[i + 1], values[i + 2], full)
               for i in range(len(row) - 1)]
    return row == [full if b == '1' else 0 for b in prefix]


def main() -> None:
    artifact_path = HERE / 'controllers.json'
    artifact = json.loads(artifact_path.read_text())
    source_path = ROOT / artifact['source']
    assert hashlib.sha256(source_path.read_bytes()).hexdigest() == artifact['source_sha256']
    old = [w['full_blocker'] for w in json.loads(source_path.read_text())['witnesses'] if w['full_blocker']]
    for shield, previous in zip(artifact['shields'], old, strict=True):
        assert all(shield[k] == previous[k] for k in shield)
    # Independent scalar check of the truth-plane implementation on all gates.
    for l, c, r in itertools.product(range(2), repeat=3):
        assert truth_plane(l, c, r, 1) == gate(l, c, r)
    # Complete small controlled cones; not the proof of the all-length theorem.
    triangular_pairs = 0
    for length in range(7):
        images = {}
        for bits in itertools.product('01', repeat=length):
            word = ''.join(bits)
            row = tuple(run_control(word))
            assert len(row) == length and row not in images.values()
            images[word] = row
        assert len(images) == 1 << length
        for a, b in itertools.combinations(images, 2):
            first = next(i for i in range(length) if a[i] != b[i])
            rightmost = max(i + 1 for i in range(length) if images[a][i] != images[b][i])
            assert rightmost == length - first
            triangular_pairs += 1
    counts = []
    for shield in artifact['shields']:
        p, period, trace = (shield[k] for k in ('prefix_x1_to_xN', 'block_time', 'r_trace'))
        assert len(p) == shield['width'] and len(trace) == period
        assert shield_check(p, period, trace)
        assert not shield_check(('0' if p[0] == '1' else '1') + p[1:], period, trace)
        assert not shield_check(p, period, ('0' if trace[0] == '1' else '1') + trace[1:])
        assert not any(all(trace[i] == trace[(i + q) % period] for i in range(period))
                       for q in range(1, period))
        counts.append({'width': len(p), 'period': period, 'complete_exterior_assignments': 1 << period})
    by_width = {s['width']: s for s in artifact['shields']}
    controller_checks = []
    for case in artifact['cases']:
        for target in case['targets']:
            controller = target['boundary_prefix']
            row = run_control(controller)
            value = sum(b << i for i, b in enumerate(row))
            assert len(controller) == case['onset']
            assert controller.startswith(case['common_initial_prefix'])
            assert value == int(target['target_decimal'])
            shield = by_width[target['shield_width']]
            assert ''.join(map(str, row[:shield['width']])) == shield['prefix_x1_to_xN']
            changed = ('0' if controller[0] == '1' else '1') + controller[1:]
            assert run_control(changed) != row
            controller_checks.append({'case': case['name'], 'width': shield['width'], 'onset': len(controller)})
    # The optional actual-prefix control is checked from a scalar full-row seed.
    actual = {0}
    prefix = []
    for _ in range(8):
        prefix.append(int(0 in actual))
        actual = {i for i in range(min(actual) - 1, max(actual) + 2)
                  if gate(int(i - 1 in actual), int(i in actual), int(i + 1 in actual))}
    assert artifact['cases'][1]['common_initial_prefix'] == ''.join(map(str, prefix))
    a, b = [s['r_trace'] for s in artifact['shields']]
    assert a[4] == '0' and b[4] == '1'
    assert all(a[(4 + 70*k) % 10] != b[(4 + 70*k) % 14] and (4 + 70*k) % 2 == 0
               for k in range(2))
    # Constant-drive response controls and a universal two-cell transition table.
    table_one = {}
    for x, y in itertools.product(range(2), repeat=2):
        table_one[f'{x}{y}'] = sorted({f'{gate(1,x,y)}{gate(x,y,z)}' for z in range(2)})
    assert table_one == {'00': ['10', '11'], '01': ['01'], '10': ['00', '01'], '11': ['00']}
    assert run_control('11')[:2] == [0, 1]
    assert all(gate(0,x,y) == (x | y) for x,y in itertools.product(range(2), repeat=2))
    receipt = {'status': 'passed', 'small_lengths': [0, 6], 'small_control_words': 127,
               'first_boundary_difference_pairs': triangular_pairs, 'cylinder_cones': counts,
               'controllers': controller_checks, 'constant_one_pair_table': table_one,
               'gated_discrepancy': {'residue': 4, 'modulus': 70, 'common_boundary': 0,
                                      'first_output': 0, 'second_output': 1},
               'negative_controls': ['changed controller', 'changed cylinder prefix', 'changed trace'],
               'proof_scope': 'Written all-length controller induction plus complete shield return cones; no eventual-periodicity claim for zero-origin 01.',
               'sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in (Path(__file__), artifact_path, source_path)}}
    (HERE / 'verification.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({k: v for k, v in receipt.items() if k != 'sha256'}))


if __name__ == '__main__':
    main()
