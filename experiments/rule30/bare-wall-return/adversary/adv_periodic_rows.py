"""Do infinite (spatially periodic) rows keep the wall bad forever? For each word v of length p <= 10,
the row v^infinity is truncated at 1700 cells; x_1 at step t reads only cells <= t+1, so blocks
0..400 (steps < 1604) are exact for the infinite row. Reports words whose H visits persist into
blocks 300..400 and whose 20-prefix never enters S20 there. Writes adv_periodic_rows.json."""
import json
import time
from adv_returns import G, inH, certified

t0 = time.time()
LEN, K = 1700, 400
res, seen = [], set()
for p in range(1, 11):
    for v in range(1 << p):
        word = tuple((v >> i) & 1 for i in range(p))
        # canonical rotation not applied: the wall sees the phase, so rotations differ
        y = 0
        for j in range(LEN):
            y |= word[j % p] << j
        vis, cert = [], None
        for k in range(K + 1):
            if cert is None and certified(y):
                cert = k
            if inH(y):
                vis.append(k)
            y = G(y) & ((1 << (LEN + 4 * (K + 1))) - 1)
        late = [k for k in vis if k >= 300]
        if late and cert is None:
            res.append(dict(p=p, word="".join(map(str, word)), visits=len(vis), late_visits=len(late),
                            late_gaps=sorted({b - a for a, b in zip(late, late[1:])})))
out = dict(rows_len=LEN, blocks=K, persistent=res[:60], n_persistent=len(res), seconds=round(time.time() - t0, 1))
print(json.dumps(out)[:3000])
open("adv_periodic_rows.json", "w").write(json.dumps(out, indent=1) + "\n")
