"""Shorter-wall closure search for necklaces 1^a0^b (see SCOPE-SHORTER-WALLS.md).

Produces RUP certificates for every closing (a,b) and concrete witness rows for
every failure. Certificates are checked separately by verify_shorter_walls.py.
"""
import ctypes
import gzip
import json
import sys
from pathlib import Path
from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
CERT = HERE / 'certificates' / 'short'
TARGET = [1, 0, 1, 0, 1]


def rule30(l, c, r):
    return (30 >> (4 * l + 2 * c + r)) & 1


def cone(walls, width):
    """Complete shrinking cone: rows[t][i] is site i+1 at time t."""
    rows = [list(range(1, width + 1))]
    nxt = width + 1
    clauses = []
    for boundary in walls:
        old = rows[-1]
        new = list(range(nxt, nxt + len(old) - 1))
        nxt += len(new)
        for i, out in enumerate(new):
            inputs = [old[i], old[i + 1]] if i == 0 else [old[i - 1], old[i], old[i + 1]]
            for bits in range(1 << len(inputs)):
                vals = [(bits >> j) & 1 for j in range(len(inputs))]
                l, c, r = [boundary, *vals] if i == 0 else vals
                clause = [-v if b else v for v, b in zip(inputs, vals)]
                clauses.append(clause + [out if rule30(l, c, r) else -out])
        rows.append(new)
    return clauses, rows, nxt - 1


def simulate(row, walls):
    rows = [list(row)]
    for b in walls:
        x = rows[-1]
        rows.append([rule30(b if i == 0 else x[i - 1], x[i], x[i + 1]) for i in range(len(x) - 1)])
    return rows


def model_row(model, rows):
    s = set(l for l in model if l > 0)
    return [1 if v in s else 0 for v in rows[0]]


def solve(clauses, proof_path=None):
    """Return (sat, model_or_None). If UNSAT and proof_path, write gzipped RUP trace."""
    with Solver(name='cadical153', bootstrap_with=clauses, with_proof=proof_path is not None) as s:
        if s.solve():
            return True, s.get_model()
        if proof_path is not None:
            ctypes.CDLL(None).fflush(None)
            proof = s.get_proof()
            assert '0' in proof, 'incomplete proof export'
            proof_path.parent.mkdir(parents=True, exist_ok=True)
            with gzip.open(proof_path, 'wt') as f:
                f.write('\n'.join(proof) + '\n')
        return False, None


def entry_walls(a, zl, zr):
    return [0] * zl + [1] * a + [0] * zr


def determined_prefix(walls, cap=60):
    """Maximal determined output prefix of walls applied to every row.

    Returns (w, witness) with witness=(bit j, rowA, rowB) for the first
    undetermined bit j=len(w)+1 (two rows with different output bit j)."""
    H = len(walls)
    width = H + cap
    clauses, rows, _ = cone(walls, width)
    out = rows[-1]
    w = []
    with Solver(name='cadical153', bootstrap_with=clauses) as s:
        for j in range(cap):
            vals = []
            for bit in (0, 1):
                lit = out[j] if bit else -out[j]
                if s.solve(assumptions=[lit]):
                    vals.append((bit, model_row(s.get_model(), rows)))
            assert vals
            if len(vals) == 2:
                # truncate witnesses to the exact cone of bit j+1
                return w, (j + 1, vals[0][1][:H + j + 1], vals[1][1][:H + j + 1])
            w.append(vals[0][0])
    raise RuntimeError('cap reached')


def entry_query(walls, u, proof_path=None):
    H = len(walls)
    clauses, rows, _ = cone(walls, H + len(u))
    clauses.append([-v if b else v for v, b in zip(rows[-1], u)])
    sat, model = solve(clauses, proof_path)
    return (None if not sat else model_row(model, rows))


def return_query(a, b, u, proof_path=None):
    """(R)+(D): from [u], block 1^a0^b returns to [u] with a fixed trace."""
    walls = [1] * a + [0] * b
    H = len(walls)
    k = len(u)
    ref = simulate(list(u) + [0] * H, walls)
    trace = [ref[t][0] for t in range(H)]
    clauses, rows, _ = cone(walls, H + k)
    clauses += [[v if b_ else -v] for v, b_ in zip(rows[0], u)]
    diff = [-rows[t][0] if trace[t] else rows[t][0] for t in range(1, H)]
    diff += [-v if b_ else v for v, b_ in zip(rows[-1], u)]
    clauses.append(diff)
    sat, model = solve(clauses, proof_path)
    return trace, (None if not sat else model_row(model, rows))


def necklace(a, b, emit=True):
    walls = entry_walls(a, b, b)
    w, undet = determined_prefix(walls)
    rec = {'a': a, 'b': b, 'determined_prefix': ''.join(map(str, w)),
           'undetermined_witness': {'bit': undet[0], 'rowA': ''.join(map(str, undet[1])),
                                    'rowB': ''.join(map(str, undet[2]))}}
    # target 10101 status
    esc = entry_query(walls, TARGET)
    rec['target_10101_entry'] = esc is None
    if esc is not None:
        rec['target_10101_escape_row'] = ''.join(map(str, esc))
    failures = []
    closing = None
    # prefer 10101 when it closes, else the shortest closing prefix of w
    cands = [w[:k] for k in range(1, len(w) + 1)]
    if w[:5] == TARGET:
        cands.remove(TARGET)
        cands.insert(0, TARGET)
    for u in cands:
        trace, wit = return_query(a, b, u)
        if wit is None:
            closing = (u, trace)
            break
        failures.append({'u': ''.join(map(str, u)), 'row': ''.join(map(str, wit))})
    if closing is None:
        rec['closes'] = False
        rec['return_witnesses'] = failures
        return rec
    u, trace = closing
    rec['closes'] = True
    rec['target'] = ''.join(map(str, u))
    rec['trace'] = ''.join(map(str, trace))
    if emit:
        pe = CERT / f'entry_a{a}_b{b}.rup.gz'
        pr = CERT / f'return_a{a}_b{b}.rup.gz'
        assert entry_query(walls, u, pe) is None
        assert return_query(a, b, u, pr)[1] is None
        rec['certificates'] = [str(pe.relative_to(HERE)), str(pr.relative_to(HERE))]
    return rec


def family(Z, Lmax=40):
    """Uniform family with target 10101 at zero-run bound Z."""
    E = {}
    for L in range(1, Lmax + 1):
        esc = entry_query(entry_walls(L, Z, Z), TARGET)
        E[L] = None if esc is None else ''.join(map(str, esc))
    F = {}
    for L0 in range(1, Lmax + 1):
        F[L0] = entry_query([1] * L0 + [0] * Z, TARGET) is None
    R = {}
    for L in range(1, Lmax + 1):
        R[L] = return_query(L, Z, TARGET)[1] is None
    closes_at = None
    for L0 in range(1, Lmax + 1):
        if F[L0] and all(E[L] is None and R[L] for L in range(1, L0)):
            closes_at = L0
            break
    return {'Z': Z, 'entry_escape': E, 'F_ok': F, 'return_ok': R, 'L0': closes_at}


def return_only(a, b, u):
    """(R) alone, without trace determinacy: witness row or None."""
    walls = [1] * a + [0] * b
    clauses, rows, _ = cone(walls, len(walls) + len(u))
    clauses += [[v if x else -v] for v, x in zip(rows[0], u)]
    clauses.append([-v if x else v for v, x in zip(rows[-1], u)])
    sat, model = solve(clauses)
    return None if not sat else model_row(model, rows)


def family_certificates(Z=21, L0=6):
    """Uniform family at Z with target 10101: F(L0) certificate; E,R for L<L0
    reuse the necklace certificates at b=Z."""
    p = CERT / f'family_F_Z{Z}_L{L0}.rup.gz'
    assert entry_query([1] * L0 + [0] * Z, TARGET, p) is None
    return {'Z': Z, 'L0': L0, 'F_certificate': str(p.relative_to(HERE)),
            'uses_necklace_certificates': [f'a{L}_b{Z}' for L in range(1, L0)]}


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    out = HERE / 'shorter_walls_results.json'
    data = json.loads(out.read_text()) if out.exists() else {}
    if which in ('all', 'necklaces'):
        recs = []
        for a in range(1, 9):
            for b in range(22, 0, -1):
                r = necklace(a, b)
                recs.append(r)
                print(a, b, r['closes'], r.get('target'), r['target_10101_entry'],
                      r['determined_prefix'], flush=True)
        data['necklaces'] = recs
    if which in ('all', 'family'):
        fam = []
        for Z in range(22, 0, -1):
            f = family(Z)
            fam.append(f)
            print('family Z', Z, 'L0', f['L0'], flush=True)
            if f['L0'] is None:
                break
        data['family_10101'] = fam
    if which in ('all', 'extras'):
        for r in data['necklaces']:
            if r['closes']:
                continue
            for w in r['return_witnesses']:
                u = list(map(int, w['u']))
                rw = return_only(r['a'], r['b'], u)
                w['return_alone_holds'] = rw is None
                if rw is not None:
                    w['return_alone_escape_row'] = ''.join(map(str, rw))
        data['family_certificate'] = family_certificates()
    out.write_text(json.dumps(data, indent=1) + '\n')


if __name__ == '__main__':
    main()
