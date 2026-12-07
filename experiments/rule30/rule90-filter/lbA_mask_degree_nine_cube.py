# /// script
# requires-python = ">=3.11"
# dependencies = ["z3-solver"]
# ///
"""Control replay of local-manifold-coordinates/mask_degree_nine_cube.py under a
patched local rule. Rule 30 is p XOR (q OR r); Rule 210 is p XOR (NOT q AND r).
The mask Z_t = (1 - C_t) x_1(t) is defined identically for both, because both
rules read the right neighbour only through (1 - q) r. The only other change is
the first reconstructed column: A_1 = sigma C + C + Z for Rule 30, A_1 = sigma C
+ Z for Rule 210, and the column recurrence A_(k+1)(t) = A_k(t+1) XOR g(A_k(t),
A_(k-1)(t)) with the rule's own g. Usage: lbA_mask_degree_nine_cube.py [30|210] [depth].
Writes lbA_mask_degree_nine_cube_<rule>.json beside itself."""
from functools import reduce
from pathlib import Path
import json
import sys
import z3

RULE = int(sys.argv[1]) if len(sys.argv) > 1 else 210
DEPTH = int(sys.argv[2]) if len(sys.argv) > 2 else 9


def g_sym(q, r):
    return z3.Or(q, r) if RULE == 30 else z3.And(z3.Not(q), r)


def g_int(q, r):
    return (q | r) if RULE == 30 else ((1 - q) & r)


def xor(values):
    return reduce(z3.Xor, values, z3.BoolVal(False))


def cone(center, label):
    k = len(center) - 1
    seed = [z3.Bool(f'{label}_p{j}') for j in range(k)]
    row = seed[:]
    mask = []
    for t in range(k):
        mask.append(z3.And(z3.Not(center[t]), row[0]))
        if t < k - 1:
            row = [z3.Xor(center[t] if j == 0 else row[j - 1], g_sym(row[j], row[j + 1]))
                   for j in range(len(row) - 1)]
    first = [xor([center[t], center[t + 1], mask[t]]) if RULE == 30 else z3.Xor(center[t + 1], mask[t])
             for t in range(k)]
    columns = [center, first]
    while len(columns[-1]) > 1:
        a, b = columns[-1], columns[-2]
        columns.append([z3.Xor(a[t + 1], g_sym(a[t], b[t])) for t in range(len(a) - 1)])
    return seed, mask, columns[-1][0]


def read_bits(model, variables):
    return [int(z3.is_true(model.eval(v, model_completion=True))) for v in variables]


def reconstruct(center, mask):
    k = len(center) - 1
    if RULE == 30:
        first = [center[t] ^ center[t + 1] ^ mask[t] for t in range(k)]
    else:
        first = [center[t + 1] ^ mask[t] for t in range(k)]
    columns = [list(center), first]
    while len(columns[-1]) > 1:
        a, b = columns[-1], columns[-2]
        columns.append([a[t + 1] ^ g_int(a[t], b[t]) for t in range(len(a) - 1)])
    return [col[0] for col in columns[1:]]


def scalar_row(row):
    if not row:
        return set()
    lo, hi = min(row) - 1, max(row) + 1
    return {i for i in range(lo, hi + 1)
            if ((i - 1) in row) ^ g_int(int(i in row), int((i + 1) in row))}


def replay(center, seed, mask):
    k = len(center) - 1
    left = reconstruct(center, mask)
    initial = ({0} if center[0] else set()) | {-j for j, b in enumerate(left, 1) if b} | \
              {j for j, b in enumerate(seed, 1) if b}
    row = initial
    got_c, got_z = [], []
    for t in range(k + 1):
        got_c.append(int(0 in row))
        if t < k:
            got_z.append(int(0 not in row and 1 in row))
            row = scalar_row(row)
    assert got_c == center and got_z == mask, (got_c, center, got_z, mask)
    w = lambda bits: ''.join(map(str, bits))
    return dict(center=w(center), mask=w(mask), right_seed=w(seed), initial_left=w(left),
                initial_ones=sorted(initial), value=left[-1], scalar_replay_rule=RULE)


def run():
    k = DEPTH
    center = [z3.Bool(f'C{t}') for t in range(k + 1)]
    cones = [cone(center, f'corner{s}') for s in range(8)]
    solver = z3.Solver()
    solver.set(timeout=60000)
    for s in (3, 5, 6, 7):
        for t in range(k):
            solver.add(cones[s][1][t] == xor([cones[0][1][t]] +
                [z3.Xor(cones[0][1][t], cones[1 << j][1][t]) for j in range(3) if s & (1 << j)]))
    solver.add(xor([value for _, _, value in cones]))
    status = solver.check()
    out = dict(rule=RULE, depth=k, status=str(status), solver_seconds_limit=60,
               z3_version=z3.get_version_string(),
               scope='Control replay of mask_degree_nine_cube.py: SAT means an eight-mask cube with '
                     'odd output parity exists at depth nine for this rule (degree two refuted); '
                     'UNSAT excludes only this witness class at this depth.')
    if status == z3.sat:
        model = solver.model()
        c = read_bits(model, center)
        out['witnesses'] = [dict(corner=s, **replay(c, read_bits(model, p), read_bits(model, z)))
                            for s, (p, z, _) in enumerate(cones)]
        masks = [list(map(int, w['mask'])) for w in out['witnesses']]
        assert len({tuple(z) for z in masks}) == 8
        for i in range(k):
            assert sum(z[i] for z in masks) % 2 == 0
            for j in range(i + 1, k):
                assert sum(z[i] * z[j] for z in masks) % 2 == 0
        assert sum(w['value'] for w in out['witnesses']) % 2 == 1
        out['degree_two_refuted'] = True
    else:
        out['degree_two_refuted'] = False
        if status == z3.unknown:
            out['reason_unknown'] = solver.reason_unknown()
    Path(__file__).with_name(f'lbA_mask_degree_nine_cube_{RULE}_d{k}.json').write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps({k_: v for k_, v in out.items() if k_ != 'witnesses'}, indent=2))
    if 'witnesses' in out:
        print('center', out['witnesses'][0]['center'], 'masks', [w['mask'] for w in out['witnesses']],
              'values', [w['value'] for w in out['witnesses']])


if __name__ == '__main__':
    run()
