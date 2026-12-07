"""Is the quarter-wave current an exact additive time-difference on the seed orbit?

On the lone-seed orbit x^t, ask whether some phase-indexed additive local
functional

    Phi(x) = sum_i rho(i mod p, x_i .. x_(i+m-1)),   rho(., 0^m) = 0,

satisfies 2K(x^t) - 1 = Phi(x^(t+1)) - Phi(x^t) for every t < T. If it did, the
current's excess over 1/2 would telescope. It is one linear system in the
unknowns rho: row t is the difference of the phase-indexed window-count vectors
of x^(t+1) and x^t. Consistency is decided by comparing ranks of A and [A|b]
modulo two independent 31-bit primes.

The history-window kill (r30-p2-history-window-horizon-refuted-shape-independent)
closes every bounded window inside radius 18 and names "untruncated half-row
sums" as what survives; the seam-routes kill covers laws holding on every input,
which says nothing about identities holding only on the orbit. Summing over the
whole half-row or row is exactly that surviving shape, for windows m <= 8.

Controls, both required to pass before any verdict is printed:
- K(x^t) and P(x^t) computed here equal quarter_wave_current_audit.scalar_current
  and scalar_potential for every t < 128, and x_0 = P(Fx) - P(x) + K(x) holds at
  every t in range.
- POSITIVE: the target K - x_0 is exactly -(P(Fx) - P(x)) by that identity, and P
  is additive with a phase-4 weight on the right half-row, so the system for it
  MUST be consistent at p=4 on the half-row. A mis-specified half-row or phase
  convention fails here first. A planted random rho must also be recovered.

Inconsistency at horizon T is inherited by every larger horizon, since more rows
cannot restore consistency; consistency at T says nothing past T. A modular rank
test is computed, not a certificate: no integer dual vector is extracted.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
RULE30 = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RULE30))

from quarter_wave_current_audit import scalar_current, scalar_potential

PRIMES = (2147483629, 2147483587)
MMAX, PMAX = 8, 4


def orbit(T):
    """Rows x^0..x^T as uint8 arrays; index c + i holds cell i, c = T + MMAX + 2."""
    c = T + MMAX + 2
    width = 2 * c + 1
    rows = np.zeros((T + 1, width), np.uint8)
    rows[0, c] = 1
    for t in range(T):
        x = rows[t]
        left = np.roll(x, 1)
        right = np.roll(x, -1)
        rows[t + 1] = left ^ (x | right)
    return rows, c


def potential(x, c):
    idx = np.arange(x.size) - c
    w = np.where(idx % 4 == 1, 1, np.where(idx % 4 == 3, -1, 0))
    return int(np.sum(w[idx > 0] * x[idx > 0]))


def current(x, c):
    idx = np.arange(x.size) - c
    xi, x1, x2 = x.astype(np.int64), np.roll(x, -1).astype(np.int64), np.roll(x, -2).astype(np.int64)
    q = 2 * xi * (x1 | x2) + x1 * x2
    q2 = np.roll(q, -2)
    sel = (idx >= 0) & (idx % 4 == 0)
    return int(np.sum((q - q2)[sel]))


def counts8(rows, c, half):
    """counts[t, pat8, phase4] over window starts i >= 0 (half) or every start (full)."""
    T1, width = rows.shape
    shifts = [np.roll(rows, -j, axis=1).astype(np.int64) << j for j in range(MMAX)]
    pat = sum(shifts)
    idx = np.arange(width) - c
    start = (idx >= 0) if half else (idx >= -(width // 2) + MMAX)
    start &= idx <= width - c - MMAX - 1
    phase = idx % PMAX
    out = np.zeros((T1, 256, PMAX), np.int64)
    key = (pat * PMAX + phase[None, :])[:, start]
    for t in range(T1):
        out[t] = np.bincount(key[t], minlength=256 * PMAX).reshape(256, PMAX)
    return out


def design(cnt, m, p):
    """Phase-p, window-m count vectors from the pat8/phase4 table, pattern 0 dropped."""
    low = np.arange(256) & ((1 << m) - 1)
    ph = np.arange(PMAX) % p
    red = np.zeros((cnt.shape[0], 1 << m, p), np.int64)
    for a in range(256):
        for b in range(PMAX):
            red[:, low[a], ph[b]] += cnt[:, a, b]
    red = red[:, 1:, :].reshape(cnt.shape[0], -1)
    return red[1:] - red[:-1]


def consistent_mod(A, b, prime):
    M = np.concatenate([A % prime, (b % prime)[:, None]], axis=1).astype(np.int64)
    rows, cols = M.shape
    r = 0
    for col in range(cols):
        piv = np.nonzero(M[r:, col])[0]
        if piv.size == 0:
            continue
        k = r + piv[0]
        if k != r:
            M[[r, k]] = M[[k, r]]
        inv = pow(int(M[r, col]), prime - 2, prime)
        M[r] = (M[r] * inv) % prime
        others = np.nonzero(M[:, col])[0]
        others = others[others != r]
        if others.size:
            f = M[others, col][:, None]
            M[others] = (M[others] - f * M[r]) % prime
        if col == cols - 1:
            return False
        r += 1
        if r == rows:
            break
    return True


def verdict(A, b):
    got = [consistent_mod(A, b, q) for q in PRIMES]
    if got[0] != got[1]:
        raise SystemExit('the two primes disagree; rank test is unreliable here')
    return got[0]


def main(T):
    t0 = time.monotonic()
    rows, c = orbit(T)
    K = np.array([current(rows[t], c) for t in range(T + 1)], np.int64)
    P = np.array([potential(rows[t], c) for t in range(T + 1)], np.int64)
    x0 = rows[:, c].astype(np.int64)

    for t in range(min(128, T)):
        cells = {int(i) - c for i in np.nonzero(rows[t])[0]}
        assert K[t] == scalar_current(cells) and P[t] == scalar_potential(cells), t
    assert np.array_equal(x0[:-1], P[1:] - P[:-1] + K[:-1]), 'x_0 = dP + K fails'

    half, full = counts8(rows, c, True), counts8(rows, c, False)

    ctl_target = (K - x0)[:-1]
    pos = {p: verdict(design(half, 1, p), ctl_target) for p in (1, 2, 4)}
    if not pos[4]:
        raise SystemExit('POSITIVE CONTROL FAILED: -dP not recovered at p=4 on the half-row')

    rng = np.random.default_rng(30)
    A = design(half, 5, 2)
    planted = rng.integers(-3, 4, A.shape[1])
    if not verdict(A, A @ planted):
        raise SystemExit('POSITIVE CONTROL FAILED: planted rho not recovered')

    target = (2 * K - 1)[:-1]
    results = []
    for name, cnt in (('half_row', half), ('full_row', full)):
        for p in (1, 2, 4):
            for m in range(1, MMAX + 1):
                A = design(cnt, m, p)
                results.append({'support': name, 'p': p, 'm': m, 'unknowns': A.shape[1],
                                'consistent': verdict(A, target)})
    print(json.dumps({
        'horizon_T': T,
        'controls': {'K_P_match_audit_scalars_t_lt_128': True, 'x0_identity_all_t': True,
                     'minus_dP_recovered_by_phase': pos, 'planted_rho_recovered': True},
        'any_consistent': any(r['consistent'] for r in results),
        'results': results,
        'seconds': round(time.monotonic() - t0, 1),
        'scope': ('Seed orbit t < %d, windows m <= 8, phase periods p in {1,2,4}, right half-row '
                  'and full row. Modular rank over two primes: computed, not a certificate. '
                  'Inconsistency at this horizon holds at every larger one.' % T),
    }, indent=1))


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2048)
