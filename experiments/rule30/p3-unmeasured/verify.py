"""Independent verifier for p3-unmeasured.

Re-checks the claims of RESULTS.md from saved artifacts with code paths that
do not import the computation scripts:
  (a) residues K^(2^s)(0) mod 4^64 recomputed in Python (k_digits) for s<=18;
      alpha_s re-read from every saved residue; inequality (8); M(k) identity.
  (b) own pysat encoding: unit propagation refutes at level 0; dropping the
      apex cell's clauses leaves the formula satisfiable; apex clause width.
  (c) observed odd-group counts at n=1070 recomputed with big-int Rule 30 and
      the carry DP; ARM5 gates; the no-cancellation claim re-read from JSON.
Each part also runs a corrupted-input control that must fail.
Writes verification.json. Run with `python -B`.
"""
from __future__ import annotations

import copy
import hashlib
import json
import sys
from itertools import product
from pathlib import Path

from pysat.solvers import Minisat22

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from p3_itinerary_conjugacy import k_digits  # noqa: E402

A_LOG = HERE / 'a_kstep_D64_s37.jsonl'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ---------------------------------------------------------------- (a)
def decode(hexstr):
    out = []
    for i in range(0, len(hexstr), 2):
        b = int(hexstr[i:i+2], 16)
        out.extend((b >> (2*j)) & 3 for j in range(4))
    return out


def check_a(lines, recompute_to=18):
    first, powers = {}, {}
    for line in lines:
        rec = json.loads(line)
        if 'first_return' in rec:
            first[rec['first_return']] = rec['time']
        else:
            powers[rec['s']] = rec
    smax = max(powers)
    D = powers[smax]['digits']
    alpha = {}
    for s, rec in powers.items():
        digs = decode(rec['residue'])[:D]
        z = next((j for j, d in enumerate(digs) if d), D)
        if z != rec['alpha'] or z >= D:
            return False, f'alpha mismatch or censored at s={s}'
        alpha[s] = z
    cur, t = [0]*D, 0
    for s in range(min(recompute_to, smax)+1):
        while t < 2**s:
            cur, _ = k_digits(cur)
            t += 1
        if decode(powers[s]['residue'])[:D] != cur:
            return False, f'residue mismatch at s={s}'
    if [alpha[s] for s in range(9)] != [0, 1, 1, 2, 3, 4, 7, 7, 11]:
        return False, 'saved-table gate'
    for s in range(1, smax+1):
        if alpha[s] > 2*alpha[s-1] + 1:
            return False, f'inequality (8) fails at s={s}'
    for m, tm in first.items():
        if tm != 2**min(s for s in alpha if alpha[s] >= m):
            return False, f'first return of depth {m}'
    val = json.loads((HERE / 'a_valuations.json').read_text())
    if val['alpha'] != [alpha[s] for s in range(smax+1)]:
        return False, 'a_valuations.json alpha differs'
    for row in val['M']:
        k = row['k']
        sk = first[k].bit_length() - 1
        if row['M_k'] != alpha[sk] + 1:
            return False, f'M({k})'
    slack_min_s2 = min(2*alpha[s-1] + 1 - alpha[s] for s in range(2, smax+1))
    return True, {'s_max': smax, 'recomputed_residues_to_s': min(recompute_to, smax),
                  'min_slack_s_ge_2': slack_min_s2, 'alpha_s_max': alpha[smax]}


# ---------------------------------------------------------------- (b)
def cnf(rule, n):
    f = lambda l, c, r: (rule >> (4*l + 2*c + r)) & 1  # noqa: E731
    ess = [i for i in range(3) if any(
        f(*b) != f(*[v ^ (j == i) for j, v in enumerate(b)]) for b in product((0, 1), repeat=3))]
    cells = [(t, x) for t in range(n+1) for x in range(-min(t, n-t), min(t, n-t)+1)]
    v = {c: i+1 for i, c in enumerate(cells)}
    row = {0: 1}
    for t in range(1, n+1):
        row = {x: f(row.get(x-1, 0), row.get(x, 0), row.get(x+1, 0)) for x in range(-t, t+1)}
    centre = row[0]
    per_cell = {(0, 0): [[v[(0, 0)]]]}
    for (t, x) in cells[1:]:
        par = [(t-1, x-1), (t-1, x), (t-1, x+1)]
        live = [i for i in ess if par[i] in v]
        cls = []
        for vals in product((0, 1), repeat=len(live)):
            full = [0, 0, 0]
            for i, b in zip(live, vals):
                full[i] = b
            cls.append([(-v[par[i]] if b else v[par[i]]) for i, b in zip(live, vals)]
                       + [v[(t, x)] if f(*full) else -v[(t, x)]])
        per_cell[(t, x)] = cls
    wrong = [-v[(n, 0)]] if centre else [v[(n, 0)]]
    return per_cell, wrong, len(ess)


def check_b(claimed):
    for rule in (30, 90, 150, 128, 160):
        for n in range(2, 13):
            per_cell, wrong, arity = cnf(rule, n)
            with Minisat22(bootstrap_with=[c for cl in per_cell.values() for c in cl] + [wrong]) as s:
                ok, _ = s.propagate(assumptions=[])
                if ok:
                    return False, f'rule {rule} n={n}: not refuted by unit propagation'
            rest = [c for cell, cl in per_cell.items() if cell != (n, 0) for c in cl] + [wrong]
            with Minisat22(bootstrap_with=rest) as s:
                if not s.solve():
                    return False, f'rule {rule} n={n}: apex-dropped formula UNSAT'
            if {len(c) for c in per_cell[(n, 0)]} != {arity + 1}:
                return False, f'rule {rule} n={n}: apex width'
        if claimed['min_refutation_width'][str(rule)] != arity + 1 or \
           claimed['min_derived_width'][str(rule)] != arity:
            return False, f'rule {rule}: claimed width differs'
    return True, {'rules': [30, 90, 150, 128, 160], 'n_range': [2, 12],
                  'width': claimed['min_refutation_width']}


# ---------------------------------------------------------------- (c)
def trinom(d, k):
    if k < 0 or k > 2*d:
        return 0
    ways = {0: 1}
    for m in range(max(d.bit_length(), k.bit_length()) + 2):
        bd, bk = (d >> m) & 1, (k >> m) & 1
        new = {}
        for carry, w in ways.items():
            if w:
                for c in ((0, 1, 2) if bd else (0,)):
                    if (c + carry) & 1 == bk:
                        new[(c + carry) >> 1] = new.get((c + carry) >> 1, 0) ^ 1
        ways = new
    return ways.get(0, 0)


def check_c(data_by_n, n=1070):
    off = n + 2
    row = 1 << off
    counts = {'row_t': {}, 'x': {}, 'abs_x': {}, 'dp_low_j4': {}, 'dp_high_j2': {}}
    n_eff, rowpar = 0, 0
    for t in range(n):
        E = row & (row >> 1)
        d = n - 1 - t
        par = 0
        for x in range(-min(t, d), min(t, d) + 1):
            k = abs(x) + d
            if not trinom(d, k):
                continue
            e = (E >> (x + off)) & 1
            n_eff += e
            par ^= e
            if x + t > 30 and t - x > 8:
                keys = {'row_t': t, 'x': x, 'abs_x': abs(x),
                        'dp_low_j4': (d & 15, k & 15), 'dp_high_j2': (d >> 2, k >> 2)}
                for name, key in keys.items():
                    counts[name][key] = counts[name].get(key, 0) ^ e
        rowpar += par
        row = (row << 1) ^ (row | (row >> 1))
        row &= (1 << (2*off + 2)) - 1
    rec = data_by_n[n]
    if (n_eff, rowpar) != (19203, 523) or (rec['N_eff'], rec['nonzero_rows']) != (19203, 523):
        return False, 'ARM5 gate at n=1070'
    for name, c in counts.items():
        if sum(c.values()) != rec['bulk'][name]['odd_observed'] or len(c) != rec['bulk'][name]['groups']:
            return False, f'odd count mismatch {name}'
    gates = {200: (1088, 88), 2475: (79848, 1266), 4045: (None, 1998), 5725: (339919, 2889)}
    for m, (ne, nz) in gates.items():
        if (ne is not None and data_by_n[m]['N_eff'] != ne) or data_by_n[m]['nonzero_rows'] != nz:
            return False, f'ARM5 gate at n={m}'
    names = data_by_n[n]['bulk'].keys()
    cancel = [g for g in names if all(data_by_n[m]['bulk'][g]['z_r30'] is not None and
                                      data_by_n[m]['bulk'][g]['z_r30'] < -4 for m in data_by_n)]
    cancel_bern = [g for g in names if all(data_by_n[m]['bulk'][g]['z'] is not None and
                                           data_by_n[m]['bulk'][g]['z'] < -4 for m in data_by_n)]
    if cancel or cancel_bern:
        return False, f'a grouping meets the cancellation criterion: {cancel} {cancel_bern}'
    worst_bern = min((data_by_n[m]['bulk'][g]['z'], g, m) for g in names for m in data_by_n
                     if data_by_n[m]['bulk'][g]['z'] is not None)
    if worst_bern[0] > -2.4 or worst_bern[0] < -2.5:
        return False, f'most negative Bernoulli z differs from RESULTS.md: {worst_bern}'
    worst = min((data_by_n[m]['bulk'][g]['z_r30'], g, m) for g in names for m in data_by_n
                if data_by_n[m]['bulk'][g]['z_r30'] is not None)
    return True, {'recomputed_n': n, 'groupings_recomputed': list(counts),
                  'groupings_meeting_criterion': cancel + cancel_bern,
                  'most_negative_z_bernoulli_preregistered': worst_bern,
                  'most_negative_z_r30_posthoc': worst}


def main():
    a_lines = A_LOG.read_text().splitlines()
    b_claim = json.loads((HERE / 'b_width.json').read_text())
    c_ns = (200, 1070, 2475, 4045, 5725)
    c_data = {m: json.loads((HERE / f'c_cancel_n{m}.json').read_text()) for m in c_ns}
    results = {}
    results['a'] = check_a(a_lines)
    results['b'] = check_b(b_claim)
    results['c'] = check_c(c_data)
    # corrupted controls: each must FAIL
    bad_a = list(a_lines)
    i = next(j for j, ln in enumerate(bad_a) if '"s": 12,' in ln)
    rec = json.loads(bad_a[i])
    digs = decode(rec['residue'])
    z = rec['alpha']
    digs[z] = 0  # hide the first nonzero digit
    rec['residue'] = ''.join(f'{sum(digs[4*b + j] << (2*j) for j in range(4)):02x}'
                             for b in range(len(digs)//4))
    rec['alpha'] = next(j for j, d in enumerate(digs) if d)  # tamper consistently
    bad_a[i] = json.dumps(rec)
    bad_b = copy.deepcopy(b_claim)
    bad_b['min_refutation_width']['30'] = 3
    bad_c = copy.deepcopy(c_data)
    bad_c[1070]['bulk']['x']['odd_observed'] += 2
    controls = {'a_residue_digit_zeroed': check_a(bad_a, recompute_to=12),
                'b_width_claim_3': check_b(bad_b),
                'c_odd_count_plus_2': check_c(bad_c)}
    controls_fail = all(not ok for ok, _ in controls.values())
    status = 'PASS' if all(ok for ok, _ in results.values()) and controls_fail else 'FAIL'
    artifacts = ['SCOPE.md', 'a_kstep.c', 'a_crosscheck.py', 'a_crosscheck.json', 'a_analyze.py',
                 A_LOG.name, 'a_valuations.json', 'b_width.py', 'b_width.json', 'c_cancel.py',
                 *[f'c_cancel_n{m}.json' for m in c_ns], 'verify.py']
    out = {'status': status,
           'checks': {k: {'pass': ok, 'detail': det} for k, (ok, det) in results.items()},
           'corrupted_controls': {k: {'failed_as_required': not ok, 'reason': det}
                                  for k, (ok, det) in controls.items()},
           'sha256': {'RESULTS.md': sha(HERE / 'RESULTS.md'),
                      **{p: sha(HERE / p) for p in artifacts}}}
    (HERE / 'verification.json').write_text(json.dumps(out, indent=1)+'\n')
    print(json.dumps({'status': status, 'checks': out['checks'],
                      'controls': out['corrupted_controls']}, indent=1))
    return 0 if status == 'PASS' else 1


if __name__ == '__main__':
    sys.exit(main())
