"""Phase 1.5: Rule 90 control. Same drive 0111, same toolkit with certification off (S20/C_m are
Rule 30 objects). Trigger derived in adv_verify.py: x_1 after one block = x_3 XOR x_5 (constant 0).
H90 = {y : x_3 XOR x_5 = 1}. Zero seed: the H90 chain within cutoff, gaps, and the closed form
x_1(4k) = floor(log2 k) mod 2 (k >= 1). Writes adv_rule90.json."""
import json
import time
from adv_returns import G90, chain, first_return, test_rank
import adv_generic_ranks as gr

inH90 = lambda y: ((y >> 2) ^ (y >> 4)) & 1 == 1
t0 = time.time()
K = 1 << 12
vis, st = chain(0, K, step=G90, inset=inH90, cert=None)
ks = [k for k, _ in vis]
# bad sample at k+1 iff H90 at k; compare with floor(log2 k) mod 2
y, bad = 0, []
for k in range(K + 2):
    bad.append(y & 1)
    y = G90(y)
closed = all(bad[k] == ((k.bit_length() - 1) & 1) for k in range(1, K + 2))
trig = all(bad[k + 1] == int(k in set(ks)) for k in range(K))
# every H90 state on the chain has a first return observed (none 'no return')
fr = [first_return(h, 3 * K, step=G90, inset=inH90, cert=None) for _, h in vis[:200]]
gaps = [b - a for a, b in zip(ks, ks[1:])]
out = dict(cutoff_blocks=K, status=st, H90_visits=len(vis), first_visits=ks[:20],
           gap_set=sorted(set(gaps)), max_gap=max(gaps), closed_form_floor_log2_k_mod_2=closed,
           trigger_consistent=trig, first_200_returns_all_observed=all(isinstance(r[0], int) for r in fr),
           visits_by_dyadic_block={"[2^%d,2^%d)" % (i, i + 1): sum(1 for k in ks if (1 << i) <= k + 1 < (1 << (i + 1))) for i in range(13)},
           seconds=round(time.time() - t0, 1))
print(json.dumps(out, indent=1))
open("adv_rule90.json", "w").write(json.dumps(out, indent=1) + "\n")
