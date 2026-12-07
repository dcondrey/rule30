"""Fixed-depth survival as a language of sources: Hankel rank of  H_d[u,t] = [alive(u t) >= d].

alive is computed as in alive_depth.py (hard-core sources, hard-core continuation, junction),
but only d cells of the forced word are evaluated. z_d = J(T(c^m))[:d] is checked stable in m.
If the rank stops growing with the length of u and t, survival to depth d is (empirically)
a regular language of sources with that many Nerode states.
"""
import sys, json, time
from itertools import product
import numpy as np
sys.path.insert(0, '.')
from alive_depth import J, terminal, words, secs_of, inverse_apply, prefix_sets
from endpoint_section_machine import block_section

def survive_matrix(us, ts, d, c, sets):
    free, two = sets
    zs = {m: J(terminal((c,)*m))[:d] for m in (d, d+3, d+7)}
    assert len(set(zs.values())) == 1, 'z prefix not stable in m'
    z = np.array(zs[d], dtype=np.int64)
    groups = {}
    for i, u in enumerate(us):
        for j, t in enumerate(ts):
            if u and t and u[-1] == 1 and False: pass
            w = u+t
            if '11' in ''.join(map(str, w)): continue
            groups.setdefault(len(w), []).append((i, j, w))
    H = np.zeros((len(us), len(ts)), dtype=np.int8)
    for n, items in groups.items():
        ws = [w for _, _, w in items]
        y = inverse_apply(secs_of(ws), np.tile(z, (len(ws), 1)))
        for (i, j, w), row in zip(items, y.tolist()):
            S = two if w[-1] == 1 else free
            if tuple(row[:d]) in S: H[i, j] = 1
    return H

if __name__ == '__main__':
    c = int(sys.argv[1]); Lmax = int(sys.argv[2]); dmax = int(sys.argv[3])
    sets_by_d = {d: prefix_sets(d) for d in range(1, dmax+1)}
    for d in range(1, dmax+1):
        out = []
        for L in range(2, Lmax+1):
            us = [w for k in range(1, L+1) for w in words('H', k)]
            t0 = time.time()
            H = survive_matrix(us, us, d, c, sets_by_d[d])
            out.append({'L': L, 'rows': len(us), 'ones': int(H.sum()), 'rank': int(np.linalg.matrix_rank(H.astype(float)))})
        print(json.dumps({'c': c, 'd': d, 'ranks': [(o['L'], o['rank']) for o in out]}), flush=True)
