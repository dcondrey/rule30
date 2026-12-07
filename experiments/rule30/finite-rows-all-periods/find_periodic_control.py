"""Find quiescent ECAs with a finite row whose centre trace is nonconstant and
purely periodic (planted positives for the engine's control 3)."""
import sys
sys.path.insert(0, "..")
from eventual_period_probe import direct_center_trace

N = 200
hits = []
for rule in range(0, 256, 2):
    for mask in range(1, 1 << 5):
        y = [i - 2 for i in range(5) if mask >> i & 1]
        c = direct_center_trace(rule, y, N)
        if len(set(c)) < 2:
            continue
        for p in range(2, 9):
            if all(c[t] == c[t + p] for t in range(N - p)):
                hits.append((rule, tuple(y), p, "".join(map(str, c[:2 * p]))))
                break
for h in hits[:40]:
    print(h)
print(len(hits), "hits")
