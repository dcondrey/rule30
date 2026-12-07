"""Fraction of sources whose forced continuation stays a hard-core binary word to depth d.
survivors(d) = #{W in language : alive(W) >= d}; rho(d) = survivors(d+1)/survivors(d)."""
import sys, json
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from alive_depth import prefix_sets, J, terminal, words, secs_of, inverse_apply

lang, n, c = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
free, two = prefix_sets(n+4)
m = n+4
z = np.array(J(terminal((c,)*m)), dtype=np.int64)
ws = words(lang, n)
y = inverse_apply(secs_of(ws), np.tile(z, (len(ws), 1)))
cnt = {}
for w, row in zip(ws, y.tolist()):
    S = two if w[-1] == 1 else free
    d = 0
    while d < m and tuple(row[:d+1]) in S: d += 1
    cnt[d] = cnt.get(d, 0)+1
surv = [sum(v for k, v in cnt.items() if k >= d) for d in range(0, max(cnt)+2)]
print(json.dumps({'lang': lang, 'n': n, 'c': c, 'sources': len(ws), 'survivors_by_depth': surv,
                  'rho': [round(surv[d+1]/surv[d], 3) for d in range(len(surv)-1) if surv[d] > 0 and surv[d+1] > 0]}))
