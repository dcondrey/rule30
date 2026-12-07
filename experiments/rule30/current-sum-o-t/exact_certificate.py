"""Exact integer infeasibility certificates for the orbit additive-current system.

orbit_additive_current.py decides consistency by modular rank, which is computed
and not a certificate. This produces the certificate: an integer vector y, zero
off a small row set S, with y^T A = 0 and y^T b != 0 checked in exact Python
integer arithmetic. Such a y proves A rho = b has no rational solution, however
y was found.

Nesting reduces the whole table to two certificates. A window-m, phase-p
functional with p | 4 and m <= M equals the window-M, phase-4 functional
rho_M(phase, w) = rho_m(phase mod p, low m bits of w) over the same window
starts, with rho_M(0^M) = 0 preserved. So a certificate for (M, 4) on a support
proves every (m <= M, p | 4) system on that support infeasible. M = 6 is the
largest this pure-Python route reaches; m = 7, 8 stay computed.

Row selection is heuristic (modular); only the final integer check certifies.
"""
import json
import sys
import time
from fractions import Fraction
from math import gcd
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

from orbit_additive_current import orbit, current, counts8, design

PRIME = 2147483629


def inconsistent_rows(A, b):
    """Rows, in order, whose mod-p reduction first exposes b outside col(A)."""
    basis = []
    kept = []
    for i in range(A.shape[0]):
        row = np.concatenate([A[i] % PRIME, [b[i] % PRIME]]).astype(np.int64)
        for col, piv in basis:
            f = row[col]
            if f:
                row = (row - f * piv) % PRIME
        nz = np.nonzero(row[:-1])[0]
        if nz.size == 0:
            if row[-1]:
                return kept + [i]
            continue
        col = int(nz[0])
        row = (row * pow(int(row[col]), PRIME - 2, PRIME)) % PRIME
        basis.append((col, row))
        kept.append(i)
    return None


def left_null_vector(M):
    """Integer y != 0 with y^T M = 0 for integer M (s x U) of rank s-1, exactly."""
    s, U = len(M), len(M[0])
    # Solve M^T y = 0: rows are the U equations, columns the s unknowns.
    rows = [[Fraction(M[i][j]) for i in range(s)] for j in range(U)]
    pivcols, r = [], 0
    for c in range(s):
        p = next((k for k in range(r, U) if rows[k][c] != 0), None)
        if p is None:
            continue
        rows[r], rows[p] = rows[p], rows[r]
        inv = 1 / rows[r][c]
        rows[r] = [v * inv for v in rows[r]]
        for k in range(U):
            if k != r and rows[k][c] != 0:
                f = rows[k][c]
                rows[k] = [a - f * bb for a, bb in zip(rows[k], rows[r])]
        pivcols.append(c)
        r += 1
    free = [c for c in range(s) if c not in pivcols]
    if len(free) != 1:
        raise SystemExit(f'left nullspace has dimension {len(free)} over Q, expected 1')
    f = free[0]
    y = [Fraction(0)] * s
    y[f] = Fraction(1)
    for i, c in enumerate(pivcols):
        y[c] = -rows[i][f]
    den = 1
    for v in y:
        den = den * v.denominator // gcd(den, v.denominator)
    return [int(v * den) for v in y]


def certify(A, b):
    S = inconsistent_rows(A, b)
    if S is None:
        return None
    AS = [[int(v) for v in A[i]] for i in S]
    y = left_null_vector(AS)
    U = A.shape[1]
    lhs = [sum(y[k] * AS[k][j] for k in range(len(S))) for j in range(U)]
    rhs = sum(y[k] * int(b[S[k]]) for k in range(len(S)))
    return {'rows': S, 'y': [str(v) for v in y], 'yTA_all_zero': all(v == 0 for v in lhs),
            'yTb': str(rhs), 'certifies_infeasible': all(v == 0 for v in lhs) and rhs != 0,
            'max_y_digits': max(len(str(abs(v))) for v in y)}


def main(T, M):
    t0 = time.monotonic()
    rows, c = orbit(T)
    K = np.array([current(rows[t], c) for t in range(T + 1)], np.int64)
    b = (2 * K - 1)[:-1]
    out = {}
    for name, half in (('half_row', True), ('full_row', False)):
        A = design(counts8(rows, c, half), M, 4)
        cert = certify(A, b)
        if cert is None:
            raise SystemExit(f'{name}: no inconsistency found mod p; the modular verdict does not reproduce')
        out[name] = cert
        print(json.dumps({name: {k: v for k, v in cert.items() if k not in ('rows', 'y')},
                          'rows_used': len(cert['rows']), 'unknowns': A.shape[1],
                          'elapsed': round(time.monotonic() - t0, 1)}), flush=True)
    (HERE / f'exact-certificate-m{M}-p4.json').write_text(json.dumps(
        {'T': T, 'M': M, 'p': 4, 'certificates': out,
         'scope': ('Proves infeasible, over Q, every system with window m <= %d and phase period '
                   'p in {1,2,4} on the right half-row and on the full row, for the seed orbit '
                   't < %d, by nesting into (m=%d, p=4). m > %d is not certified here.' % (M, T, M, M))},
        indent=1) + '\n')
    print(json.dumps({'all_certified': all(v['certifies_infeasible'] for v in out.values()),
                      'seconds': round(time.monotonic() - t0, 1)}))


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2048, int(sys.argv[2]) if len(sys.argv) > 2 else 6)
