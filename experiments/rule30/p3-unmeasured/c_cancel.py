"""Part (c): ARM5 superposition cancellation under coordinate-defined groupings.

Identity (ARM5 §1-2): s_n(0) = rule150_center(n) XOR parity of
{ (t,x) : t<n, E(x,t)=1, T(n-1-t, |x|+n-1-t)=1 }, where E(x,t)=s_t(x)&s_t(x+1)
and T(d,k) = [z^k](1+z+z^2)^d mod 2.

For every grouping (key a function of (t,x) only) this counts groups whose
kernel-surviving cells carry odd E-parity, against a matched null in which E is
replaced by independent Bernoulli(p_t) draws, p_t the bulk density of row t.
The ordered left wall (x+t <= WALL_L) and the right edge (t-x <= WALL_R) are
excluded from the main count and reported separately.

Usage: python -B c_cancel.py N [N ...]   -> writes c_cancel_n{N}.json
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
WALL_L, WALL_R = 30, 8
NULL_SEEDS = 20


def simulate(n):
    """Rows t=0..n of Rule 30 from a lone seed; column index p = x + n + 1."""
    width = 2*n + 3
    rows = np.zeros((n+1, width), dtype=np.uint8)
    rows[0, n+1] = 1
    for t in range(n):
        s = rows[t]
        new = np.zeros_like(s)
        # s_{t+1}(x) = s_t(x-1) XOR (s_t(x) OR s_t(x+1))
        new[1:-1] = s[:-2] ^ (s[1:-1] | s[2:])
        rows[t+1] = new
    return rows


def random_init_E(n, seed):
    """E on the same (t, column) grid, from Rule 30 run on a uniformly random row.

    Width 4n+9 with the grid centred, so no boundary effect reaches the used
    columns within n steps. Preserves every local spacetime correlation of
    Rule 30 and removes only the lone-seed initial condition.
    """
    width, off = 4*n + 9, n + 3
    s = np.random.default_rng(10_000 + seed).integers(0, 2, width, dtype=np.uint8)
    out = np.zeros((n, 2*n + 3), dtype=np.uint8)
    for t in range(n):
        e = s[:-1] & s[1:]
        out[t, :] = e[off:off + 2*n + 3]
        new = np.zeros_like(s)
        new[1:-1] = s[:-2] ^ (s[1:-1] | s[2:])
        s = new
    return out


def kernel_matrix(n):
    """K[t, x+n+1] = T(n-1-t, |x|+n-1-t) for t<n, zero outside |x|<=min(t,d)."""
    width = 2*n + 3
    K = np.zeros((n, width), dtype=np.uint8)
    poly = np.ones(1, dtype=np.uint8)
    for d in range(n):
        t = n-1-d
        r = min(t, d)
        xs = np.arange(-r, r+1)
        K[t, xs + n + 1] = poly[np.abs(xs) + d]
        nxt = np.zeros(len(poly)+2, dtype=np.uint8)
        nxt[:-2] ^= poly
        nxt[1:-1] ^= poly
        nxt[2:] ^= poly
        poly = nxt
    return K


def trinom_mod2_ref(d, k):
    """Independent carry DP (ARM5 §0.1) for spot checks of the kernel."""
    if k < 0 or k > 2*d:
        return 0
    ways = {0: 1}  # carry -> number of partial assignments mod 2
    for m in range(max(d.bit_length(), k.bit_length()) + 2):
        bit_d, bit_k = (d >> m) & 1, (k >> m) & 1
        new = {}
        for carry, w in ways.items():
            if not w:
                continue
            for c in ((0, 1, 2) if bit_d else (0,)):
                tot = c + carry
                if tot & 1 == bit_k:
                    new[tot >> 1] = new.get(tot >> 1, 0) ^ 1
        ways = new
    return ways.get(0, 0)


def groupings(t, x, n):
    d = n-1-t
    k = np.abs(x) + d
    out = {'row_t': t}
    for j in range(1, 9):
        out[f'dp_low_j{j}'] = ((d & ((1 << j)-1)) << 16) | (k & ((1 << j)-1))
        out[f'dp_high_j{j}'] = ((d >> j) << 20) | (k >> j)
        out[f'xblock_j{j}'] = (x + n + 1) >> j
    out['x'] = x + n + 1
    out['abs_x'] = np.abs(x)
    return out


def odd_groups(keys, bits):
    _, inv = np.unique(keys, return_inverse=True)
    par = np.bincount(inv, weights=bits.astype(np.float64)).astype(np.int64) & 1
    return int(par.sum()), int(len(par))


def analyse(n):
    rows = simulate(n)
    E = (rows[:n, :-1] & rows[:n, 1:])  # E at column p uses p and p+1
    E = np.concatenate([E, np.zeros((n, 1), dtype=np.uint8)], axis=1)
    K = kernel_matrix(n)
    ts, ps = np.nonzero(K)
    xs = ps - (n+1)
    live = E[ts, ps].astype(np.uint8)
    # gates against ARM5 numbers and the identity itself
    n_eff = int(live.sum())
    row_par = np.bincount(ts, weights=live.astype(np.float64), minlength=n).astype(np.int64) & 1
    nonzero_rows = int(row_par.sum())
    r150 = int(kernel_centre(n))
    identity_ok = (r150 ^ (n_eff & 1)) == int(rows[n, n+1])
    rng = np.random.default_rng(12345)
    spot = [(int(tt), int(xx)) for tt, xx in zip(rng.integers(0, n, 300), rng.integers(-n, n, 300))]
    for tt, xx in spot:
        d = n-1-tt
        ref = trinom_mod2_ref(d, abs(xx)+d) if abs(xx) <= min(tt, d) else 0
        assert K[tt, xx+n+1] == ref, (tt, xx)
    # bulk selection
    left_depth, right_depth = xs + ts, ts - xs
    bulk = (left_depth > WALL_L) & (right_depth > WALL_R)
    # per-row bulk density of E over light-cone cells (all cells, not only kernel cells)
    xgrid = np.arange(E.shape[1]) - (n+1)
    p_row = np.zeros(n)
    for t in range(n):
        m = (xgrid + t > WALL_L) & (t - xgrid > WALL_R) & (np.abs(xgrid) <= t)
        p_row[t] = E[t, m].mean() if m.any() else np.nan
    bt, bx, blive = ts[bulk], xs[bulk], live[bulk]
    p = p_row[bt]
    assert not np.isnan(p).any()
    groups = groupings(bt, bx, n)
    null_draws = [(np.random.default_rng(seed).random(len(p)) < p).astype(np.uint8)
                  for seed in range(NULL_SEEDS)]
    r30_draws = [random_init_E(n, seed)[bt, bx + n + 1] for seed in range(NULL_SEEDS)]
    logf = np.log(np.abs(1 - 2*p))
    report = {}
    for name, keys in groups.items():
        obs, ngroups = odd_groups(keys, blive)
        _, inv = np.unique(keys, return_inverse=True)
        prod = np.exp(np.bincount(inv, weights=logf))
        # sign of prod: p<1/2 in the bulk, so 1-2p>0; assert it
        q = (1 - prod)/2
        mu, var = float(q.sum()), float((q*(1-q)).sum())
        emp = [odd_groups(keys, dr)[0] for dr in null_draws]
        r30 = [odd_groups(keys, dr)[0] for dr in r30_draws]
        r30_mu, r30_sd = float(np.mean(r30)), float(np.std(r30, ddof=1))
        report[name] = {'groups': ngroups, 'odd_observed': obs,
                        'odd_null_mean': mu, 'odd_null_sd': var**0.5,
                        'z': (obs - mu)/var**0.5 if var > 0 else None,
                        'ratio': obs/mu if mu > 0 else None,
                        'odd_fraction': obs/ngroups,
                        'empirical_null_mean': float(np.mean(emp)),
                        'empirical_null_sd': float(np.std(emp, ddof=1)),
                        'r30_random_null_mean': r30_mu, 'r30_random_null_sd': r30_sd,
                        'z_r30': (obs - r30_mu)/r30_sd if r30_sd > 0 else None}
    assert (p < 0.5).all()
    # walls reported separately (no null: deterministic diagonals)
    wall = ~bulk
    wall_groups = groupings(ts[wall], xs[wall], n)
    walls = {name: dict(zip(('odd_observed', 'groups'), odd_groups(keys, live[wall])))
             for name, keys in wall_groups.items() if name in ('row_t', 'x', 'abs_x', 'dp_low_j4', 'dp_high_j4')}
    return {'n': n, 'kernel_cells': int(len(ts)), 'bulk_kernel_cells': int(bulk.sum()),
            'N_eff': n_eff, 'nonzero_rows': nonzero_rows, 'identity_holds': bool(identity_ok),
            'kernel_spot_checks': len(spot), 'wall_left_depth': WALL_L, 'wall_right_depth': WALL_R,
            'null_seeds': NULL_SEEDS, 'bulk': report, 'walls_only': walls,
            'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}


def kernel_centre(n):
    """rule150_center(n) = T(n, n), by direct polynomial expansion."""
    poly = np.ones(1, dtype=np.uint8)
    for _ in range(n):
        nxt = np.zeros(len(poly)+2, dtype=np.uint8)
        nxt[:-2] ^= poly
        nxt[1:-1] ^= poly
        nxt[2:] ^= poly
        poly = nxt
    return poly[n]


def main():
    for arg in sys.argv[1:]:
        n = int(arg)
        res = analyse(n)
        assert res['identity_holds']
        (HERE / f'c_cancel_n{n}.json').write_text(json.dumps(res, indent=1, sort_keys=True)+'\n')
        brief = {k: (v['odd_observed'], round(v['r30_random_null_mean'], 1), round(v['z_r30'], 2) if v['z_r30'] is not None else None)
                 for k, v in res['bulk'].items()}
        print(json.dumps({'n': n, 'N_eff': res['N_eff'], 'nonzero_rows': res['nonzero_rows'],
                          'groups': brief}))


if __name__ == '__main__':
    main()
