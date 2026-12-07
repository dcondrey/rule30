"""Independent check of shorter_walls_results.json; no solver imports.

CNFs are rebuilt here from the numbered Rule 30 table with an explicit
closed-form variable index, certificates are replayed by the RUP checker of
verify_entry.py, and every failure witness is replayed by direct simulation.
"""
import gzip
import json
from hashlib import sha256
from pathlib import Path

from verify_entry import verify_trace

HERE = Path(__file__).resolve().parent
T5 = (1, 0, 1, 0, 1)


def f(rule, l, c, r):
    return (rule >> (4 * l + 2 * c + r)) & 1


def var(W, t, i):
    """Variable of site i+1 at time t in a cone of initial width W."""
    return 1 + sum(W - s for s in range(t)) + i


def cnf(walls, W, rule=30):
    clauses = []
    for t, wall in enumerate(walls):
        for i in range(W - t - 1):
            y = var(W, t + 1, i)
            for l in (0, 1):
                if i == 0 and l != wall:
                    continue
                for c in (0, 1):
                    for r in (0, 1):
                        ante = []
                        if i > 0:
                            ante.append(-var(W, t, i - 1) if l else var(W, t, i - 1))
                        ante += [-var(W, t, i) if c else var(W, t, i),
                                 -var(W, t, i + 1) if r else var(W, t, i + 1)]
                        clauses.append(ante + [y if f(rule, l, c, r) else -y])
    nvars = var(W, len(walls), W - len(walls) - 1)
    return clauses, nvars


def evolve(row, walls, rule=30):
    rows = [list(row)]
    for b in walls:
        x = rows[-1]
        rows.append([f(rule, b if i == 0 else x[i - 1], x[i], x[i + 1]) for i in range(len(x) - 1)])
    return rows


def bits(s):
    return [int(ch) for ch in s]


def entry_cnf(a, zl, zr, u, rule=30):
    walls = [0] * zl + [1] * a + [0] * zr
    W = len(walls) + len(u)
    cl, n = cnf(walls, W, rule)
    H = len(walls)
    cl.append([-var(W, H, i) if u[i] else var(W, H, i) for i in range(len(u))])
    return cl, n


def return_cnf(a, b, u, rule=30):
    walls = [1] * a + [0] * b
    H = len(walls)
    W = H + len(u)
    cl, n = cnf(walls, W, rule)
    cl += [[var(W, 0, i) if u[i] else -var(W, 0, i)] for i in range(len(u))]
    ref = evolve(list(u) + [0] * H, walls)  # always numbered Rule 30
    diff = [-var(W, t, 0) if ref[t][0] else var(W, t, 0) for t in range(1, H)]
    diff += [-var(W, H, i) if u[i] else var(W, H, i) for i in range(len(u))]
    cl.append(diff)
    return cl, n, [ref[t][0] for t in range(H)]


def read_cert(rel):
    with gzip.open(HERE / rel, 'rt') as fh:
        return fh.read().splitlines()


def must_reject(label, lines, cl, n):
    try:
        verify_trace(lines, cl, n)
    except (AssertionError, ValueError):
        return {'control': label, 'rejected': True}
    raise AssertionError(('invalid certificate accepted', label))


def escapes_block(a, b, u, row):
    """True iff row in [u] and block 1^a0^b changes the trace or leaves [u]."""
    walls = [1] * a + [0] * b
    H = len(walls)
    assert len(row) == H + len(u) and row[:len(u)] == list(u)
    sim = evolve(row, walls)
    ref = evolve(list(u) + [0] * H, walls)
    return (any(sim[t][0] != ref[t][0] for t in range(H))
            or sim[H][:len(u)] != list(u))


def main():
    data = json.loads((HERE / 'shorter_walls_results.json').read_text())
    certs = {}
    closed, failed = [], []
    added = 0
    left_escapes = 0
    for r in data['necklaces']:
        a, b = r['a'], r['b']
        w = bits(r['determined_prefix'])
        # undetermined-bit witnesses: both outputs start with w, differ next
        uw = r['undetermined_witness']
        j = uw['bit']
        assert j == len(w) + 1
        walls = [0] * b + [1] * a + [0] * b
        outA = evolve(bits(uw['rowA']), walls)[-1]
        outB = evolve(bits(uw['rowB']), walls)[-1]
        assert len(outA) == len(outB) == j
        assert outA[:j - 1] == w == outB[:j - 1] and outA[j - 1] != outB[j - 1]
        # target 10101 escape replay
        if not r['target_10101_entry']:
            out = evolve(bits(r['target_10101_escape_row']), walls)[-1]
            assert len(out) == 5 and tuple(out) != T5
        if r['closes']:
            u = bits(r['target'])
            assert u and w[:len(u)] == u
            ecl, en = entry_cnf(a, b, b, u)
            re_ = verify_trace(read_cert(r['certificates'][0]), ecl, en)
            rcl, rn, trace = return_cnf(a, b, u)
            assert ''.join(map(str, trace)) == r['trace']
            rr = verify_trace(read_cert(r['certificates'][1]), rcl, rn)
            added += re_['added_RUP_clauses'] + rr['added_RUP_clauses']
            for c in r['certificates']:
                certs[c] = sha256((HERE / c).read_bytes()).hexdigest()
            if r['target_10101_entry']:
                assert u == list(T5) or len(u) < 5  # 10101 preferred when it closes
            closed.append((a, b, r['target']))
        else:
            ws = r['return_witnesses']
            assert [x['u'] for x in ws] == [r['determined_prefix'][:k] for k in range(1, len(w) + 1)] \
                or sorted(x['u'] for x in ws) == sorted(r['determined_prefix'][:k] for k in range(1, len(w) + 1))
            for x in ws:
                assert escapes_block(a, b, bits(x['u']), bits(x['row']))
                if x.get('return_alone_holds') is False:
                    u = bits(x['u'])
                    row = bits(x['return_alone_escape_row'])
                    assert row[:len(u)] == u
                    assert evolve(row, [1] * a + [0] * b)[-1] != u
                    left_escapes += 1
            failed.append((a, b))
    assert len(closed) + len(failed) == 8 * 22
    # family certificate at Z=21, L0=6
    fam = data['family_certificate']
    Z, L0 = fam['Z'], fam['L0']
    fl = read_cert(fam['F_certificate'])
    fcl, fn = entry_cnf(L0, 0, Z, list(T5))
    verify_trace(fl, fcl, fn)
    certs[fam['F_certificate']] = sha256((HERE / fam['F_certificate']).read_bytes()).hexdigest()
    for L in range(1, L0):
        assert (L, Z, '10101') in closed
    # per-a thresholds and removed residual necklaces
    thresholds = {}
    for a in range(1, 9):
        ok = sorted(b for (aa, b, _) in closed if aa == a)
        lo = min(ok)
        assert ok == list(range(lo, 23)), ('closing set not an interval', a)
        thresholds[a] = lo
    removed = sorted((a, b) for (a, b, _) in closed if b <= 21)
    # family failure at Z=20: necklace (3,20) is certified non-closing
    assert (3, 20) in failed and (7, 20) in failed

    # negative controls
    r0 = next(r for r in data['necklaces'] if (r['a'], r['b']) == (1, 21))
    el = read_cert(r0['certificates'][0])
    rl = read_cert(r0['certificates'][1])
    u0 = bits(r0['target'])
    ecl, en = entry_cnf(1, 21, 21, u0)
    controls = [must_reject('premature empty clause', ['0'], ecl, en),
                must_reject('drop final empty clause', [x for x in el if x.strip() != '0'], ecl, en)]
    c90, n90 = entry_cnf(1, 21, 21, u0, rule=90)
    controls.append(must_reject('Rule90 entry CNF', el, c90, n90))
    r3 = next(r for r in data['necklaces'] if (r['a'], r['b']) == (3, 21))
    cz, nz = entry_cnf(3, 20, 20, bits(r3['target']))
    controls.append(must_reject('(3,21) entry certificate against false (3,20) entry',
                                read_cert(r3['certificates'][0]), cz, nz))
    rcl, rn, _ = return_cnf(1, 21, [1, 0, 1, 0, 0])
    controls.append(must_reject('return certificate with target 10100', rl, rcl, rn))
    try:
        fcl2, fn2 = entry_cnf(L0 - 1, 0, Z, list(T5))
        verify_trace(fl, fcl2, fn2)
        raise AssertionError('family F certificate accepted at L0-1')
    except AssertionError as e:
        if 'accepted' in str(e):
            raise
        controls.append({'control': 'family certificate replayed at L0=5', 'rejected': True})
    # sanity (not a corruption control): the reference row is not an escape,
    # so escapes_block does not accept every row
    rf = next(r for r in data['necklaces'] if (r['a'], r['b']) == (3, 20))
    x = rf['return_witnesses'][-1]
    u = bits(x['u'])
    assert not escapes_block(3, 20, u, u + [0] * (3 + 20))
    report = HERE / 'RESULTS-SHORTER-WALLS.md'
    result = {
        'status': 'pass',
        'closing_necklaces_certified': len(closed),
        'failing_necklaces_witnessed': len(failed),
        'verified_RUP_additions_necklaces': added,
        'return_escape_rows_replayed': left_escapes,
        'threshold_b_per_a': thresholds,
        'residual_necklaces_removed': [f'1^{a}0^{b}' for a, b in removed],
        'residual_removed_count': len(removed),
        'residual_remaining_count': 168 - len(removed),
        'family_10101': {'Z': Z, 'L0': L0, 'fails_at_Z20_by': ['1^3 0^20', '1^7 0^20']},
        'negative_controls': controls,
        'checker_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
        'rup_checker_sha256': sha256((HERE / 'verify_entry.py').read_bytes()).hexdigest(),
        'results_json_sha256': sha256((HERE / 'shorter_walls_results.json').read_bytes()).hexdigest(),
        'report_sha256': sha256(report.read_bytes()).hexdigest() if report.exists() else None,
        'certificate_sha256': certs,
    }
    (HERE / 'shorter_walls_verification.json').write_text(json.dumps(result, indent=1) + '\n')
    print(json.dumps({k: result[k] for k in ('status', 'closing_necklaces_certified',
                                             'failing_necklaces_witnessed', 'residual_removed_count',
                                             'threshold_b_per_a')}))


if __name__ == '__main__':
    main()
