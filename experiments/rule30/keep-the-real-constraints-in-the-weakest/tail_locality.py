"""Which part of W controls the alive depth? Lists top survivors and tests prefix absorption."""
import sys, json
sys.path.insert(0, '.')
import numpy as np
from alive_depth import prefix_sets, J, terminal, words, secs_of, inverse_apply

def alive_all(ws, n, c, sets, r=2):
    free, two = sets; m = n+r+2
    z = np.array(J(terminal((c,)*m)), dtype=np.int64)
    y = inverse_apply(secs_of(ws), np.tile(z, (len(ws), 1)))
    out = []
    for w, row in zip(ws, y.tolist()):
        S = two if w[-1] == 1 else free
        d = 0
        while d < m and tuple(row[:d+1]) in S: d += 1
        out.append(d)
    return out

if __name__ == '__main__':
    sets = prefix_sets(30)
    for n, c in ((13, 2), (16, 2), (18, 2), (21, 2), (16, 3), (21, 3)):
        ws = words('H', n); al = alive_all(ws, n, c, sets)
        best = max(al); top = [''.join(map(str, w)) for w, a in zip(ws, al) if a == best]
        # longest common suffix of the top set
        suf = top[0]
        for t in top[1:]:
            k = 0
            while k < len(suf) and k < len(t) and suf[-1-k] == t[-1-k]: k += 1
            suf = suf[len(suf)-k:]
        print(json.dumps({'n': n, 'c': c, 'max_alive': best, 'n_top': len(top), 'common_suffix': suf,
                          'suffix_len': len(suf), 'example': top[0]}))
        if n == 21 and c == 2:
            S = suf
            us = words('H', n-len(S))
            fam = [tuple(u)+tuple(int(ch) for ch in S) for u in us if not (u[-1] == 1 and S[0] == '1')]
            a2 = alive_all(fam, n, c, sets)
            print('  prefix sweep with fixed common suffix:', {v: a2.count(v) for v in sorted(set(a2))}, 'of', len(fam))
