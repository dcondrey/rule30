"""Balance (discrepancy) test for h_0, the empty seed's response to the alternating drive.
A coding of an irrational rotation (Sturmian-type sequence) has bounded discrepancy: |#ones(N) - alpha N| = O(1)
(or O(log N) for interval exchanges); a random-like sequence has discrepancy ~ sqrt(N). Reports the density to
seven digits at checkpoints and the running maximum discrepancy against the final density and against 3/14.
Usage: response_balance.py N"""
import sys, math
from cone import step
N = int(sys.argv[1]); R = 0; ones = 0; counts = []
for t in range(2 * N):
    if t % 2 == 0:
        ones += (R >> 1) & 1; counts.append(ones)
    R = step(R, (t + 1) % 2)
alpha = ones / N
print(f"h_0: N = {N} samples, ones = {ones}, density = {alpha:.7f}  (3/14 = {3/14:.7f}, difference {alpha - 3/14:+.2e})")
for a_name, a in (("final density", alpha), ("3/14", 3 / 14)):
    maxd = 0; rec = []
    for n in range(1, N + 1):
        d = abs(counts[n - 1] - a * n)
        if d > maxd + 0.5: maxd = d; rec.append((n, round(d, 1)))
    print(f"  discrepancy vs {a_name}: running-max records (N, |ones - aN|): {rec[-12:]}; sqrt(N) = {math.sqrt(N):.0f}")
for X in (10**3, 10**4, 10**5, 5 * 10**5, 10**6, 2 * 10**6):
    if X <= N: print(f"  density over first {X}: {counts[X-1]/X:.7f}")
