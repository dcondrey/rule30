"""Exact finite controls for the symbolic c=011 column-2 seam reduction.

This checks complete finite cones, not an asymptotic claim or right extension.
All right bits are ordered from site 1 toward increasing spatial coordinates.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE.parent / "ladder-rung2")]
from controls import rule90_control


def local(rule: int, left: int, centre: int, right: int) -> int:
    return (rule >> ((left << 2) | (centre << 1) | right)) & 1


def cone(rule: int, initial: tuple[int, ...]) -> list[tuple[int, ...]]:
    rows = [initial]
    for t in range(len(initial) - 1):
        row = rows[-1]
        rows.append(tuple(
            local(rule, (0, 1, 1)[t % 3] if j == 0 else row[j - 1],
                  row[j], row[j + 1])
            for j in range(len(row) - 1)
        ))
    return rows


def prefix_100(rule: int) -> dict:
    counts: dict[str, int] = {}
    witness = None
    for initial in itertools.product((0, 1), repeat=7):
        rows = cone(rule, initial)
        rho = ''.join(str(rows[t][0]) for t in (0, 3, 6))
        counts[rho] = counts.get(rho, 0) + 1
        if rho == '100' and witness is None:
            witness = ''.join(map(str, initial))
    if rule == 30:
        assert '100' not in counts and len(counts) == 7
    else:
        assert witness is not None
    return dict(initial_width=7, initial_rows=128, final_time=6,
                rho_counts=counts, forbidden_100_witness=witness)


def seam_check(rule: int) -> dict:
    eligible = 0
    failures = dict(r_block=0, c_block=0, seam_support=0, pulse_formula=0)
    observed: dict[str, dict[str, int]] = {}
    first_failure = None
    for initial in itertools.product((0, 1), repeat=10):
        rows = cone(rule, initial)
        rho = [rows[t][0] for t in (0, 3, 6, 9)]
        if any(rho[j] == rho[j + 1] == 0 for j in range(3)):
            continue
        eligible += 1
        a, b, c = rho[1:]
        r = tuple(rows[t][0] for t in (3, 4, 5))
        block = tuple(rows[t][1] for t in (3, 4, 5))
        key = f'{a}{b}'
        encoded = ''.join(map(str, block))
        observed.setdefault(key, {})[encoded] = observed.setdefault(key, {}).get(encoded, 0) + 1
        allowed = {'01': {(1, 1, 0)}, '10': {(1, 0, 1)},
                   '11': {(0, 0, 0), (0, 1, 0)}}[key]
        checks = {
            'r_block': r == (a, 1, 0),
            'c_block': block in allowed,
            'seam_support': block != (0, 0, 0) or (a, b, c) == (1, 1, 0),
        }
        q, q_next, q_after = 1 - a, 1 - b, 1 - c
        seam = int(block == (0, 0, 0))
        expected = (q ^ q_next, 1 ^ q_next ^ seam, q_next)
        checks['pulse_formula'] = (
            block == expected and seam <= (1 - q) * (1 - q_next) * q_after
        )
        for name, passed in checks.items():
            if not passed:
                failures[name] += 1
                if first_failure is None:
                    first_failure = dict(initial=''.join(map(str, initial)),
                                         rho=''.join(map(str, rho)),
                                         r_block=list(r), c_block=list(block),
                                         failed=name)
    if rule == 30:
        assert not any(failures.values())
    else:
        assert any(failures.values())
    return dict(initial_width=10, initial_rows=1024, final_time=9,
                eligible_no_00_windows=eligible, failures=failures,
                observed_c_blocks=observed, first_failure=first_failure)


def tori() -> dict:
    rows = ['010011111000', '111110000100', '100001001111']
    for t in range(3):
        for j in range(12):
            assert local(30, int(rows[t][(j - 1) % 12]), int(rows[t][j]),
                         int(rows[t][(j + 1) % 12])) == int(rows[(t + 1) % 3][j])
    witnesses = []
    for x, expected_rho in ((0, '1'), (9, '0')):
        c = ''.join(row[x] for row in rows)
        r = ''.join(row[(x + 1) % 12] for row in rows)
        assert c == '011' and r[0] == expected_rho
        witnesses.append(dict(centre_index=x, c=c, r=r, rho=expected_rho))
    return dict(rows=rows, spatial_period=12, time_period=3,
                checked_local_updates=36, witnesses=witnesses)


def extension_graph(left: str, centre: str, expected: str | None) -> dict:
    """All infinite paths include actual next-column traces, without periodicity.

    A vertex is (time phase, N_t, O_t).  The known columns are left and
    centre; N and O are the next two columns.  A transition enforces their
    updates, existentially allowing the bit immediately right of O.
    """
    period = len(left)
    assert len(centre) == period
    vertices = list(itertools.product(range(period), (0, 1), (0, 1)))
    edges = {v: [] for v in vertices}
    for phase, n, o in vertices:
        next_phase = (phase + 1) % period
        if local(30, int(left[phase]), int(centre[phase]), n) != int(centre[next_phase]):
            continue
        next_n = local(30, int(centre[phase]), n, o)
        for next_o in {local(30, n, o, bit) for bit in (0, 1)}:
            edges[phase, n, o].append((next_phase, next_n, next_o))

    cyclic = []
    for start in vertices:
        reached = set()
        stack = list(edges[start])
        while stack:
            v = stack.pop()
            if v in reached:
                continue
            reached.add(v)
            stack.extend(edges[v])
        if start in reached:
            cyclic.append(start)
    if expected is None:
        assert not cyclic
    else:
        assert len(expected) == period and cyclic
        assert all(n == int(expected[phase]) for phase, n, o in cyclic)
        assert {phase for phase, n, o in cyclic} == set(range(period))
    return dict(left=left, centre=centre, vertices=len(vertices),
                edges=sum(map(len, edges.values())), cyclic_vertices=cyclic,
                forced_eventual_next_column=expected)


def alternating_nonsufficiency() -> dict:
    # These four finite graphs prove the listed NECESSARY eventual traces.
    # The next-column traces are not assumed periodic in the graph definition.
    a, b = tuple(map(int, '011011')), tuple(map(int, '010110'))
    start = (a, b)
    columns, seen = [a], set()
    while (a, b) not in seen:
        seen.add((a, b))
        columns.append(b)
        a, b = b, tuple(b[(t + 1) % 6] ^ a[t] for t in range(6))
    assert (a, b) == start
    columns.pop()  # The appended final column repeats the first column.
    rows = [''.join(str(column[t]) for column in columns) for t in range(6)]
    for t in range(6):
        for j in range(len(columns)):
            assert local(90, int(rows[t][j - 1]), int(rows[t][j]),
                         int(rows[t][(j + 1) % len(columns)])) == int(rows[(t + 1) % 6][j])
    return dict(
        sample='01', seam='0',
        candidate_column_1='010110', candidate_column_2='110101',
        extension_graphs=[
            extension_graph('010110', '110101', '101100'),
            extension_graph('110101', '101100', '100100'),
            extension_graph('101100', '100100', '100001'),
            extension_graph('100100', '100001', None),
        ],
        rule90_torus=dict(rows=rows, spatial_period=len(columns), time_period=6,
                          checked_local_updates=6 * len(columns),
                          centre='011011', right='010110', sample='01'),
    )


def main() -> None:
    control_path = HERE.parent / 'ladder-rung2/controls.py'
    control = rule90_control(6)
    assert all(row['L90_bijective'] and row['torus_ok'] for row in control)
    result = dict(
        evidence='C: complete finite cones calibrating the stated symbolic U lemmas',
        prefix_100={str(r): prefix_100(r) for r in (30, 90)},
        seam={str(r): seam_check(r) for r in (30, 90)},
        tori=tori(),
        alternating_nonsufficiency=alternating_nonsufficiency(),
        unchanged_rule90_control=control,
        control_sha256=hashlib.sha256(control_path.read_bytes()).hexdigest(),
    )
    (HERE / 'verification.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
