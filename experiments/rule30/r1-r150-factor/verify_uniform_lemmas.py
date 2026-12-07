"""Independent finite calibrations for the symbolic R150 factor lemmas."""
from __future__ import annotations
import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
CONTROL = HERE.parent / 'ladder-rung2/controls.py'
sys.path.insert(0, str(CONTROL.parent))
from controls import rule90_control


def local(rule, a, b, c):
    return (rule >> (4*a + 2*b + c)) & 1


def valuation(n):
    assert n > 0
    return (n & -n).bit_length() - 1


def main():
    rows = [{0: 1}]
    for t in range(255):
        row = rows[-1]
        rows.append({x: local(150, row.get(x-1, 0), row.get(x, 0), row.get(x+1, 0))
                     for x in range(-t-1, t+2)})
    checks = 0
    for t in range(128):
        for x in range(-128, 129):
            a, b = rows[t].get(x, 0), rows[t].get(x+1, 0)
            assert rows[2*t].get(2*x, 0) == a
            assert rows[2*t].get(2*x+1, 0) == 0
            assert rows[2*t+1].get(2*x, 0) == a
            assert rows[2*t+1].get(2*x+1, 0) == (a ^ b)
            checks += 4
    for t, row in enumerate(rows):
        assert row.get(0, 0) == 1
        assert row.get(1, 0) == valuation(t+1) % 2
    for n in range(64):
        assert rows[4*n+3].get(1, 0) == rows[n].get(1, 0)
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                assert local(30, a, b, c) ^ local(30, 1-a, b, c) == 1
                assert local(30, a, b, c) ^ local(30, a, b, 1-c) == 1-b

    survivors = {}
    for rule in (30, 90):
        accepted = []
        for other_parity in range(128):
            row = [0 if x % 2 == 0 else (other_parity >> (x//2)) & 1 for x in range(14)]
            after = [local(rule, row[(x-2) % 14], row[(x-1) % 14], row[x]) for x in range(14)]
            if all(after[x] == 0 for x in range(0, 14, 2)):
                accepted.append(other_parity)
        survivors[str(rule)] = accepted
    assert survivors['30'] == [0]
    assert survivors['90'] == list(range(128))
    orbit = sorted({(4*k) % 14 for k in range(14)})
    assert orbit == list(range(0, 14, 2))
    control = rule90_control(6)
    assert all(v['L90_bijective'] and v['torus_ok'] for v in control)
    result = dict(
        evidence='C calibrations; uniform statements use the accompanying symbolic proof',
        source_rule=150, direct_rows=256, source_dyadic_checks=checks,
        source_centre_and_neighbour_checks=256, phase3_self_copy_checks=64,
        source_neighbour_first32=''.join(str(row.get(1, 0)) for row in rows[:32]),
        spatial_orbit_4_mod14=orbit,
        zero_parity_preserving_rows={r: len(v) for r, v in survivors.items()},
        rule90_local_counterexample=dict(
            triples=['010', '011'],
            rule30=[local(30, 0, 1, c) for c in (0, 1)],
            rule90=[local(90, 0, 1, c) for c in (0, 1)]),
        unchanged_rule90_control=control,
        controls_sha256=hashlib.sha256(CONTROL.read_bytes()).hexdigest(),
    )
    (HERE / 'uniform-lemmas-verification.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
