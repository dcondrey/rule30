"""Numerical check for Rule30DrivenLHPRate.lean, using its exact indexing.

lhp(t, 0) = c(t); lhp(0, j+1) = y(j+1); lhp(t+1, j+1) = f(lhp(t, j+2), lhp(t, j+1), lhp(t, j)).
Statement: P >= 1, c(t+P) = c(t) for all t, W >= 1, y(W) = 1, y(n) = 0 for n > W,
and lhp(t+P, 1) = lhp(t, 1) for every t with T <= t < T + L  ==>  L + 1 <= T + P + W.
For each random (y, c, P, T) the largest L satisfying the hypothesis is computed
directly and compared with the bound; slack = (T + P + W - 1) - Lmax.
"""
import random

f = lambda a, b, d: a ^ (b | d)

def column1(y, c, tmax):
    width = len(y) + tmax + 3
    row = [c(0)] + [y[j] if j < len(y) else 0 for j in range(1, width)]
    out = []
    for t in range(tmax + 1):
        out.append(row[1])
        row = [c(t + 1)] + [f(row[j + 1], row[j], row[j - 1]) for j in range(1, width - 1)] + [0]
    return out

rng = random.Random(20261002)
cases = violations = 0
slack_hist = {}
for trial in range(6000):
    W = rng.randint(1, 6)
    y = [rng.randint(0, 1) for _ in range(W)] + [1]   # y[W] = 1, y beyond W = 0
    P = rng.randint(1, 6)
    per = [rng.randint(0, 1) for _ in range(P)]
    c = lambda t, per=per, P=P: per[t % P]
    T = rng.randint(0, 12)
    bound = T + P + W - 1
    col = column1(y, c, T + bound + P + 4)
    L = 0
    while T + L + P < len(col) and col[T + L + P] == col[T + L]:
        L += 1
    cases += 1
    if L + 1 > T + P + W:
        violations += 1
    s = bound - L
    slack_hist[s] = slack_hist.get(s, 0) + 1
print("cases:", cases, "| violations of L+1 <= T+P+W:", violations)
print("min slack:", min(slack_hist), "| cases at slack 0:", slack_hist.get(0, 0))
print("slack histogram (first 8):", sorted(slack_hist.items())[:8])
