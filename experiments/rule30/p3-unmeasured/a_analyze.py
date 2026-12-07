"""Part (a): read the a_kstep log, apply the pre-registered gates, derive
alpha_s, P_m, M(k), the slack of inequality (8) and the plateaus.

Usage: python -B a_analyze.py a_kstep_D64_s37.jsonl  -> writes a_valuations.json
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SAVED_P = {1: 2, 2: 8, 3: 16, 4: 32, 5: 64, 6: 64, 7: 64, 8: 256, 9: 256, 10: 256, 11: 256}
SAVED_ALPHA = [0, 1, 1, 2, 3, 4, 7, 7, 11]


def decode(hexstr):
    out = []
    for i in range(0, len(hexstr), 2):
        b = int(hexstr[i:i+2], 16)
        out.extend((b >> (2*j)) & 3 for j in range(4))
    return out


def leading_zeros(digits):
    return next((j for j, d in enumerate(digits) if d), len(digits))


def analyse(path):
    first, powers = {}, {}
    for line in Path(path).read_text().splitlines():
        rec = json.loads(line)
        if 'first_return' in rec:
            first[rec['first_return']] = rec['time']
        else:
            powers[rec['s']] = rec
    smax = max(powers)
    digits = powers[smax]['digits']
    # alpha from the saved residue, independent of the C-side count
    alpha, censored = {}, {}
    for s, rec in powers.items():
        z = leading_zeros(decode(rec['residue'])[:digits])
        assert z == rec['alpha'], s
        alpha[s], censored[s] = z, z >= digits
    assert not any(censored.values()), 'precision exhausted; rerun with more digits'
    # Gate 1: saved table
    assert all(first[m] == p for m, p in SAVED_P.items())
    assert [alpha[s] for s in range(9)] == SAVED_ALPHA
    # Gate 3: first returns at powers of two, and P_m = min{2^s : alpha_s >= m}
    for m, t in first.items():
        assert t & (t-1) == 0, (m, t)
        assert t == 2**min(s for s in alpha if alpha[s] >= m), m
    assert sorted(first) == list(range(1, max(first)+1))
    assert max(first) == alpha[smax]
    # inequality (8)
    rows = []
    violations = []
    for s in range(1, smax+1):
        slack = 2*alpha[s-1] + 1 - alpha[s]
        rows.append({'s': s, 'alpha_s': alpha[s], 'alpha_prev': alpha[s-1], 'slack': slack,
                     'jump': alpha[s] - alpha[s-1]})
        if slack < 0:
            violations.append(s)
    # P_m and M(k), two ways (Gate 4)
    mmax = alpha[smax]
    P = {m: first[m] for m in range(1, mmax+1)}
    Mk = []
    for k in range(1, mmax+1):
        sk = P[k].bit_length()-1
        via_alpha = alpha[sk] + 1
        via_table = next((m for m in range(1, mmax+1) if P[m] >= 2*P[k]), None)
        if via_table is None:
            # every tabulated P_m < 2 P_k: M(k) = mmax+1 iff P_(mmax+1) >= 2P_k,
            # which holds since P_(mmax+1) > 2^smax >= P_k and it is a power of two
            via_table = mmax + 1
        assert via_alpha == via_table, k
        Mk.append({'k': k, 'P_k': P[k], 'M_k': via_alpha, 'M_over_k': via_alpha/k,
                   'causal_rate_ok': via_alpha <= 2*k, 'condition5_P2k_gt_Pk':
                   (P[2*k] > P[k]) if 2*k <= mmax else True,
                   'condition5_basis': 'exact periods' if 2*k <= mmax else
                   'P_(2k) > 2^s_max >= P_k (no return of depth 2k by the cap)'})
        assert Mk[-1]['causal_rate_ok'] == Mk[-1]['condition5_P2k_gt_Pk']
    # plateaus of P_m (runs of equal period)
    plateaus = []
    for s in range(smax+1):
        members = [m for m in P if P[m] == 2**s]
        if members:
            plateaus.append({'period_log2': s, 'depths': [min(members), max(members)],
                             'length': len(members)})
    return {'log': Path(path).name, 'log_sha256': hashlib.sha256(Path(path).read_bytes()).hexdigest(),
            'digits': digits, 'steps': 2**smax, 's_max': smax,
            'alpha': [alpha[s] for s in range(smax+1)],
            'periods_log2': {m: P[m].bit_length()-1 for m in P},
            'inequality8': rows, 'violations': violations,
            'min_slack': min(r['slack'] for r in rows),
            'max_jump': max(r['jump'] for r in rows),
            'M': Mk, 'max_M_over_k': max(r['M_over_k'] for r in Mk),
            'all_M_le_2k': all(r['causal_rate_ok'] for r in Mk),
            'plateaus': plateaus,
            'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}


def main():
    res = analyse(HERE / sys.argv[1])
    (HERE / 'a_valuations.json').write_text(json.dumps(res, indent=1)+'\n')
    print(json.dumps({k: res[k] for k in ('s_max', 'alpha', 'violations', 'min_slack',
                                          'max_M_over_k', 'all_M_le_2k')}))
    print([(r['k'], r['M_k']) for r in res['M']])


if __name__ == '__main__':
    main()
