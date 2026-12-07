from __future__ import annotations

import json
from pathlib import Path

from check_defect_budget import complete_history, left_update, macro, prefix
from verify_coverage import cells, full_step, integer, local


HERE = Path(__file__).resolve().parent


def counts(a, e):
    p = prefix(e, a.bit_length())
    n = (a ^ p).bit_count()
    return n, n - p.bit_count()


def balance(a, b, e, f):
    w = a.bit_length()
    assert b.bit_length() == w + 4
    aa, bb = cells(a, w + 4), cells(b, w + 4)
    p, pp = cells(prefix(e, w + 4), w + 4), cells(prefix(f, w + 4), w + 4)
    inside = sum((bb[j] - aa[j]) * (1 - 2 * p[j]) for j in range(w))
    exterior_n = sum(bb[j] ^ p[j] for j in range(w, w + 4))
    exterior_d = sum(bb[j] * (1 - 2 * p[j]) for j in range(w, w + 4))
    switch_n = sum((pp[j] - p[j]) * (1 - 2 * bb[j]) for j in range(w + 4))
    switch_d = -2 * sum(bb[j] * (pp[j] - p[j]) for j in range(w + 4))
    n, d = counts(a, e)
    nn, dd = counts(b, f)
    assert nn - n == inside + exterior_n + switch_n
    assert dd - d == inside + exterior_d + switch_d
    assert (nn - n) - (dd - d) == sum(p[w:]) + sum(y - x for x, y in zip(p, pp))
    return [inside, exterior_n, switch_n, exterior_d, switch_d, nn - n, dd - d]


def front_step(z):
    padded = [0, 0] + z
    return [local(*padded[j:j + 3]) for j in range(len(z))]


def singleton_front(width, q):
    z = [1] + [0] * (q - 1)
    for _ in range(width):
        z = front_step(z)
    return z


def top_component(width, q):
    return sum(bit << (width - 1 - d) for d, bit in enumerate(singleton_front(width, q)))


def check_front_history(history, q):
    for row in history['rows']:
        width = row['clock']
        assert row['left'].bit_length() == row['right'].bit_length() == width
        front = [(row['left'] >> (width - 1 - d)) & 1 for d in range(q)]
        assert front == singleton_front(width, q)


def verify():
    general = 0
    for a in range(1, 257):
        b = macro(a)
        for e in (0, 1):
            for f in (0, 1):
                balance(a, b, e, f)
                general += 1

    archived = complete_history(233408, 94, 20)['rows'][::4][:5]
    table = [balance(a['left'], b['left'], a['right'] & 1, b['right'] & 1)
             for a, b in zip(archived, archived[1:])]
    assert table == [[4, 2, -8, 1, -24, -2, -19], [3, 1, 0, -3, 0, 4, 0],
                     [4, 0, -2, -3, 20, 2, 21], [2, 2, 0, 1, 0, 4, 3]]

    row, z = 1, [1] + [0] * 16
    for t in range(81):
        assert cells(row, 17) == z
        assert row & 1 and row.bit_length() == 2 * t + 1
        if t >= 2:
            assert z[:3] == [1, 1, 0]
        row, z = full_step(row, t), front_step(z)

    births, quiet = [], []
    for q in (3, 9, 17):
        for gap in (41, 42, 43, 80):
            width = q + gap
            top = top_component(width, q)
            a, right = 4032 | top, 14 | (1 << (width - 1))
            history = complete_history(a, right, 12)
            check_front_history(history, q)
            assert [r['right'] & 1 for r in history['rows'][::4]][:3] == [0, 1, 1]
            b = history['rows'][4]['left']
            components = balance(a, b, 0, 1)
            assert a.bit_count() <= 6 + q and b.bit_count() <= 12 + q + 8
            baseline = prefix(1, width + 4).bit_count() - prefix(0, width).bit_count()
            assert abs(components[-2] - baseline) <= 26 + 2 * q
            births.append({'q': q, 'width': width, 'balance': components})

        for m in (1, 2, 3, 16):
            indices = [44 + 14 * i for i in range(m)]
            width = q + indices[-1] + 10
            top = top_component(width, q)
            patches = sum(1 << a for a in indices)
            a = 934521872 | patches | top
            right = 379746 | (1 << (width - 1))
            history = complete_history(a, right, 4)
            check_front_history(history, q)
            assert [r['right'] & 1 for r in history['rows'][::4]] == [0, 0]
            b = history['rows'][4]['left']
            evolved_top = top
            for _ in range(4):
                evolved_top = left_update(evolved_top, 0)
            evolved_patches = sum(401 << (a - 4) for a in indices)
            assert b == macro(934521872) + evolved_patches + evolved_top
            assert evolved_top.bit_count() <= q + 8
            components = balance(a, b, 0, 0)
            top_gain = counts(evolved_top, 0)[1] - counts(top, 0)[1]
            assert components[-1] == 3 + 3 * m + top_gain
            assert components[-1] >= 3 + 3 * m - (2 * q + 8)
            quiet.append({'q': q, 'patches': m, 'width': width,
                          'top_gain': top_gain, 'balance': components})

    for r in range(32):
        for b in (1, 2, 10):
            length = b + (r + 7) // 4 + 1
            assert 4 * length - (r + 4 * b) == (8, 11, 10, 9)[r % 4]
    return {'scope': 'Balance identities and fixed-strip insufficiency; no singleton finishing claim',
            'checks': {'general_balances': general, 'singleton_physical_rows': 81,
                       'archived_transitions': len(table), 'birth_controls': len(births),
                       'quiet_controls': len(quiet)},
            'archived_components': table, 'birth_controls': births, 'quiet_controls': quiet}


if __name__ == '__main__':
    result = verify()
    (HERE / 'origin_balance_checks.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result['checks'], sort_keys=True))
