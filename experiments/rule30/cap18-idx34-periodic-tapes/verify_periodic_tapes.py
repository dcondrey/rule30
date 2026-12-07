"""Independent checks for RESULTS.md (eventually periodic tapes outside every V_N).

Does not import build_periodic_tapes.py. Signatures come from the retained
constructor cumulative_history_transfer.signature; H = A^-1 is obtained by
inverting the retained letter permutation column_seam_intertwining.local_step.
Checks:
  1. shift identity sig(t) = tau H((3 - t_0) . sig(sigma t)), all tapes of
     length 1..13 and 60 random tapes of length 160;
  2. the triangle field y_j(k) equals sig(sigma^k t)_(j-k) (row translation);
  3. every saved (prefix, cycle) against the retained signature through
     d0 + 2q pairs (all tapes with p <= 5, L <= 3; a seeded sample of 150 others
     with d0 + 2q <= 1500);
  4. every saved tail class: H-orbit of tail classes closes without the zero
     class, recomputed with the table H on explicit periodic columns;
  5. the rotation law f[sig(sigma u)] = [sig(u)] on every purely periodic tape;
  6. corrupted controls that must fail.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from column_seam_intertwining import local_step  # noqa: E402
from cumulative_history_transfer import signature  # noqa: E402


def sig(tape):
    q = signature(list(tape))
    return [(q >> (2 * i + 1)) & 3 for i in range(len(tape))]


INV = {}
for a in (0, 1):
    for c in (0, 1):
        for x in range(4):
            fol, em = local_step(2 * a + c, x)
            p, a2, b2 = fol >> 2, (fol >> 1) & 1, fol & 1
            INV[(a, c, em)] = ((a2, p | b2), x)
assert len(INV) == 16


def H(col):
    state, out = (0, 0), []
    for s in col:
        state, x = INV[(state[0], state[1], s)]
        out.append(x)
    return out


def check_identity(t):
    x = sig(t)
    h = H([3 - t[0]] + sig(t[1:]))
    h[0] ^= 1
    return h == x


def triangle(tape):
    """Replay the chronological scan and record y_j(k) for 0<=k<=j."""
    suffix, prev_high, rows = [], 0, []
    x = sig(tape)
    for j, scalar in enumerate(tape):
        u, v, p = x[j] >> 1, x[j] & 1, prev_high
        ys = [x[j]]
        for sym in suffix:
            a, b = sym >> 1, sym & 1
            v ^= p | b
            u ^= v | a
            p = a
            ys.append(2 * u + v)
        assert ys[-1] == 3 * scalar
        rows.append(ys)
        suffix = ys[1:] + [3 - scalar]
        prev_high = x[j] >> 1
    return rows


def prim(c):
    c = tuple(c)
    n = len(c)
    for k in range(1, n + 1):
        if n % k == 0 and c == c[:k] * (n // k):
            return c[:k]


def enc(c):
    return ''.join(map(str, c))


def same_class(a, b):
    """Equal as periodic tails up to shift (rotation of minimal period words)."""
    a, b = enc(prim(a)), enc(prim(b))
    return len(a) == len(b) and a in b + b


def f_table(c):
    """H on the periodic tail c^inf, read from the far end of a long column."""
    q = len(c)
    reps = 6
    out = H(list(c) * reps)
    return tuple(out[(reps - 1) * q:])


def orbit_zero_free(c):
    seen = []
    c = prim(c)
    while not any(same_class(c, e) for e in seen):
        if set(c) == {0}:
            return False
        seen.append(c)
        c = prim(f_table(c))
    return True


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    data = json.loads((HERE / 'periodic_tapes.json').read_text())
    assert data['summary']['source_sha256'] == sha(HERE / 'build_periodic_tapes.py')
    report = {}

    # 1. shift identity
    n_id = 0
    for n in range(1, 14):
        for m in range(2 ** n):
            t = [(m >> i) & 1 for i in range(n)]
            assert check_identity(t), t
            n_id += 1
    rng = random.Random(20260929)
    for _ in range(60):
        t = [rng.randint(0, 1) for _ in range(160)]
        assert check_identity(t)
        n_id += 1
    report['shift_identity_tapes'] = n_id

    # 2. row translation
    n_tr = 0
    for _ in range(40):
        t = [rng.randint(0, 1) for _ in range(rng.randint(5, 60))]
        rows = triangle(t)
        for k in range(len(t)):
            sk = sig(t[k:])
            for j in range(k, len(t)):
                assert rows[j][k] == sk[j - k]
                n_tr += 1
    report['row_translation_cells'] = n_tr

    # 3. saved signatures
    tapes = data['tapes']
    tails = {t['id']: t for t in data['tails']}
    for r in tapes:
        word = tails[r['tail_id']]['word']
        k = len(word)
        assert r['q'] % k == 0
        r['cycle'] = (word[r['offset']:] + word[:r['offset']]) * (r['q'] // k)
        r['tail'] = word
    small = lambda r: len(r['v']) <= 5 and len(r['w']) <= 3
    full = [r for r in tapes if small(r)]
    rest = [r for r in tapes if not small(r) and r['d0'] + 2 * len(r['cycle']) <= 1500]
    sample = full + rng.sample(rest, min(150, len(rest)))
    for r in sample:
        w = [int(ch) for ch in r['w']]
        v = [int(ch) for ch in r['v']]
        pre = [int(ch) for ch in r['prefix']]
        cyc = [int(ch) for ch in r['cycle']]
        d0, q = r['d0'], len(cyc)
        n = d0 + 2 * q
        tape = [w[m] if m < len(w) else v[(m - len(w)) % len(v)] for m in range(n)]
        claim = [pre[i] if i < d0 else cyc[(i - d0) % q] for i in range(n)]
        assert sig(tape) == claim, (r['w'], r['v'])
    report['signature_tapes_checked'] = len(sample)
    report['signature_tapes_total'] = len(tapes)

    # 4. tail orbits
    for rec in data['tails']:
        key = rec['word']
        assert orbit_zero_free(tuple(int(ch) for ch in key)), key
        assert rec['zero_at'] is None
    assert data['exceptions'] == [] and data['summary']['exceptions'] == 0
    report['tail_classes_zero_free'] = len(data['tails'])

    # 5. rotation law on purely periodic tapes
    pure = {r['v']: tuple(int(ch) for ch in r['tail']) for r in tapes if r['w'] == ''}
    n_rot = 0
    for v, tail in pure.items():
        rot = v[1:] + v[0]
        if rot in pure:
            assert same_class(f_table(pure[rot]), tail), v
            n_rot += 1
    report['rotation_law_checks'] = n_rot

    # 6. corrupted controls
    controls = {}
    t = [0, 1, 1, 0, 1, 0, 0, 1, 1, 1]
    x = sig(t)
    h = H([3 - t[0]] + sig(t[1:]))  # tau omitted
    controls['identity_without_tau_fails'] = h != x
    h = H([t[0] * 3] + sig(t[1:]))
    h[0] ^= 1
    controls['identity_wrong_birth_symbol_fails'] = h != x
    r = full[len(full) // 2]
    cyc = [int(ch) for ch in r['cycle']]
    cyc[len(cyc) // 2] ^= 1
    w = [int(ch) for ch in r['w']]
    v = [int(ch) for ch in r['v']]
    pre = [int(ch) for ch in r['prefix']]
    d0, q = r['d0'], len(cyc)
    tape = [w[m] if m < len(w) else v[(m - len(w)) % len(v)] for m in range(d0 + 2 * q)]
    claim = [pre[i] if i < d0 else cyc[(i - d0) % q] for i in range(d0 + 2 * q)]
    controls['corrupted_cycle_fails'] = sig(tape) != claim
    controls['tail_2_reaches_zero'] = not orbit_zero_free((2,))
    controls['tail_23_reaches_zero'] = not orbit_zero_free((2, 3))
    assert all(controls.values()), controls
    report['corrupted_controls'] = controls

    out = dict(status='pass', checks=report,
               sha256={name: sha(HERE / name) for name in
                       ('RESULTS.md', 'SCOPE.md', 'periodic_tapes.json',
                        'build_periodic_tapes.py', 'verify_periodic_tapes.py')})
    (HERE / 'verification.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
