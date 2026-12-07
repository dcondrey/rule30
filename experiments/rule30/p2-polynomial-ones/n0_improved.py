"""N_0 lower bound from the stripe-corollary 1-run bound L(s) <= floor((3s+14)/5).

Claim: N_0(T) >= floor(1 + log_{8/5}((3T+22)/28)) for T >= 2. Checked (i) against the sparsest
sequence the run bound admits, (ii) against the singleton centre column, both to 2^20,
and compared with Theorem A's floor(log2(T+6)) - 2.
"""
import math
import sys

N = 1 << 20
col = open(sys.argv[1], 'rb').read()[:N + 1]


def L1(s):
    return min(s + 2 if s % 2 == 0 else s + 1, (3 * s + 14) // 5)


def formula(T):
    v = 1 + math.log((3 * T + 22) / 28) / math.log(8 / 5)
    k = math.floor(v + 1e-12)
    # exact integer recheck of the floor near boundaries: k valid iff 28*8^(k-1) <= (3T+22)*5^(k-1)
    while k > 0 and 28 * 8 ** (k - 1) > (3 * T + 22) * 5 ** (k - 1):
        k -= 1
    while 28 * 8 ** k <= (3 * T + 22) * 5 ** k:
        k += 1
    return k


z, zs = 2, []
while z <= N:
    zs.append(z)
    z = z + 1 + L1(z + 1)
bad_sparse = bad_data = 0
j = n0 = 0
gain = []
for T in range(2, N + 1):
    while j < len(zs) and zs[j] <= T:
        j += 1
    f = formula(T)
    if j < f:
        bad_sparse += 1
    n0 = sum(1 for t in range(T + 1) if col[t] == 0) if T == 2 else n0 + (col[T] == 0)
    if n0 < f:
        bad_data += 1
    if T in (2 ** 10, 2 ** 15, 2 ** 20):
        gain.append((T, f, (T + 6).bit_length() - 1 - 2, n0))
print("sparsest zero times:", zs[:12])
print(f"violations vs sparsest admissible sequence: {bad_sparse}; vs singleton data: {bad_data}")
for T, f, a, d in gain:
    print(f"T={T}: new bound {f}, Theorem A bound {a}, actual N_0 {d}")
