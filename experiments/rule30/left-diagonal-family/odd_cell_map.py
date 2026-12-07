"""(1) External scalar-conjugacy claims: C T30 C = T210 for every (a,b,z); mask solutions for the coupled
update. (2) Drive 01, pinned set A (x_-2 != x_-1 at every even time): parametrize by odd cells o_i = x_-(2i-1),
forced even cells e_i. Test whether two time steps act on the odd cells as the local map
g(o)_i = o_(i+1) XOR (NOT o_i AND o_(i-1)), o_0 = 0, and search for a local law for e. Writes odd_cell_map.json."""
import json, random
from itertools import product
from forced_even_fast import forced_e, step

out = {}
T30 = lambda a, b, z: a ^ b ^ ((1 - b) & z); T210 = lambda a, b, z: a ^ ((1 - b) & z)
out["scalar_conjugacy"] = all(1 ^ T30(a, b, 1 ^ z) == T210(a, b, z) for a, b, z in product((0, 1), repeat=3))
f30 = lambda a, b, z: a ^ (b | z); f210 = lambda a, b, z: a ^ ((1 - b) & z)
out["mask_solutions"] = [m for m in product((0, 1), repeat=4)
                         if all(f30(a ^ m[0], b ^ m[1], z ^ m[2]) ^ m[3] == f210(a, b, z) for a, b, z in product((0, 1), repeat=3))]

rng = random.Random(11); D = 40; P = 24
fail = 0; tested = 0; rows = []
for _ in range(300):
    o = tuple(rng.getrandbits(1) for _ in range(P))
    e, u = forced_e(o, D)
    assert u == 1
    row = 0
    for i, b in enumerate(o, 1): row |= b << (2 * i - 2)
    for i, b in enumerate(e, 1): row |= b << (2 * i - 1)
    r2 = step(step(row, 0), 1)
    o2 = [(r2 >> (2 * i - 2)) & 1 for i in range(1, P - 2)]
    oo = [0] + list(o)                      # oo[i] = o_i, o_0 = 0
    pred = [oo[i + 1] ^ ((1 - oo[i]) & oo[i - 1]) for i in range(1, P - 2)]
    tested += len(pred); fail += sum(1 for x, y in zip(o2, pred) if x != y)
    rows.append((o, e))
out["odd_map_tested"] = tested; out["odd_map_failures"] = fail
# local law for e_i in terms of (e_(i-1), o_(i-1), o_i, o_(i+1))? tabulate functional dependence
table = {}; conflict = 0
for o, e in rows:
    oo = [0] + list(o) + [0]; ee = [1] + list(e)      # try e_0 = 1 as boundary
    for i in range(1, P - 1):
        key = (ee[i - 1], oo[i - 1], oo[i], oo[i + 1])
        if table.setdefault(key, ee[i]) != ee[i]: conflict += 1
out["e_local_law_conflicts(e_prev,o_prev,o,o_next)"] = conflict
table2 = {}; conflict2 = 0
for o, e in rows:
    oo = [0] + list(o) + [0]; ee = [1, 1] + list(e)
    for i in range(1, P - 1):
        key = (ee[i], ee[i + 0], oo[i - 1], oo[i], oo[i + 1], ee[i - 1] if i >= 1 else 1)
        key = (ee[i], ee[i - 1], oo[i - 1], oo[i], oo[i + 1])   # (e_(i-1), e_(i-2), o_(i-1), o_i, o_(i+1)) with offset 1
        if table2.setdefault(key, ee[i + 1]) != ee[i + 1]: conflict2 += 1
out["e_local_law_conflicts(e_prev,e_prev2,o_prev,o,o_next)"] = conflict2
print(json.dumps(out, indent=1)); json.dump(out, open("odd_cell_map.json", "w"))
