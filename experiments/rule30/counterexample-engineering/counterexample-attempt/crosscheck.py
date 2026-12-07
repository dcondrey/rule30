# Cross-check lam.c (incremental Lambda) against relaxations/r30lib.completion_tail on random e.
import random, subprocess, sys
sys.path.insert(0, '../relaxations')
from r30lib import completion_tail
random.seed(1)
bad = 0
for trial in range(20):
    n = 300
    e = [random.randint(0, 1) for _ in range(n)]
    open('rand.e', 'w').write(''.join(map(str, e)))
    out = subprocess.run(['./lam', 'fixed', 'rand.e'], capture_output=True, text=True, check=True).stdout.split('\n')
    yc = {}
    for line in out:
        if not line: continue
        j, ej, o, ev = map(int, line.split())
        yc[2*j+1] = o; yc[2*j+2] = ev
    D = 2*n - 4
    tau = completion_tail(e, D)
    bad += sum(1 for m in range(1, D+1) if tau[m] != yc[m])
print('mismatches over 20 random words, depth 596:', bad)
