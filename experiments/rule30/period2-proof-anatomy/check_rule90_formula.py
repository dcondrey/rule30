"""Check L(z) = sum_k y_k (P_(k-1) + P_(k+1)) + z C(z) (P_0 + P_2) mod 2, with P_d = rho^|d|, against direct
simulation of the Rule 90 driven left half-plane (cell -k is bit k-1; column 0 carries c)."""
import random
from math import comb
from rule90_kernel import column

N = 400
mul = lambda a, b: [sum(a[i] & b[n - i] for i in range(n + 1)) & 1 for n in range(N)]
rho = [0] * N
k = 1
while (1 << k) - 1 < N:
    rho[(1 << k) - 1] = 1
    k += 1
pw = [[1] + [0] * (N - 1)]
for d in range(1, 40):
    pw.append(mul(pw[-1], rho))
for d in range(8):
    free = [comb(t, (t + d) // 2) & 1 if (t + d) % 2 == 0 else 0 for t in range(N)]
    assert free == pw[d], d
rng = random.Random(7)
for trial in range(40):
    w = rng.randint(1, 30); f = rng.randint(0, 1)
    y = [rng.randint(0, 1) for _ in range(w - 1)] + [1]
    C = [(t + f) & 1 for t in range(N)]
    L = [0] * N
    for kk, b in enumerate(y, 1):
        if b:
            L = [x ^ p ^ q for x, p, q in zip(L, pw[kk - 1], pw[kk + 1])]
    inj = mul(C, [a ^ b for a, b in zip(pw[0], pw[2])])
    L = [x ^ (inj[t - 1] if t else 0) for t, x in enumerate(L)]
    assert L == column(90, y, f, N), (trial, y, f)
print("P_d = rho^d mod 2 for d < 8 and L(z) matches simulation on 40 random (y, f), N =", N)
