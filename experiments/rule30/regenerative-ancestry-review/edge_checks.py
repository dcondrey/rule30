import sys
T = int(sys.argv[1]) if len(sys.argv) > 1 else 4096
N = T + 2
x = 1 << N  # position p -> bit p+N
rows = []
for t in range(T + 1):
    rows.append(x)
    x = ((x << 1) ^ (x | (x >> 1)))
def cell(t, p):
    return (rows[t] >> (p + N)) & 1
def A(t, j):  # left edge coords
    return cell(t, j - t) if j <= 2 * t else 0
def B(t, j):  # right edge coords
    return cell(t, t - j) if j <= 2 * t else 0
# 37.2 / 40.1: d(P) = delta(B_0, B_P); check delta(B_t,B_{t+P}) == d(P)
def delta(t1, t2, lim):
    for j in range(lim):
        if B(t1, j) != B(t2, j):
            return j
    return None
def d(P):
    return delta(0, P, 2 * P + 1)
bad37 = 0
for P in range(1, 65):
    dp = d(P)
    assert dp is not None and dp <= 2 * P
    for t in range(0, T - P, 7):
        if delta(t, t + P, 2 * P + 2) != dp:
            bad37 += 1
print('37.2 violations', bad37)
bad40 = 0
for P in range(1, T // 2):
    v = (P & -P)
    if d(P) != d(v):
        bad40 += 1
print('40.1 violations (P<T/2)', bad40)
k = 0
print('40.2 d_k, Delta_k:', [(kk, d(1 << kk), (2 << kk) - d(1 << kk)) for kk in range(0, T.bit_length()) if (1 << kk) <= T])
# 39.1: eventual minimal period of left prefix A_t(0..j), on window t in [T/2, T]
def min_period(seq):
    n = len(seq)
    for p in range(1, n // 3):
        if all(seq[i] == seq[i + p] for i in range(n - p)):
            return p
    return None
t0 = T // 2
J = 40
cols = [[A(t, j) for t in range(t0, T + 1)] for j in range(J + 2)]
pref_period = []
for j in range(J + 1):
    seqs = list(zip(*cols[:j + 1]))
    pref_period.append(min_period(seqs))
print('39.1 prefix periods', pref_period)
ok391 = all(pref_period[j + 1] in (pref_period[j], 2 * pref_period[j]) for j in range(J) if pref_period[j + 1] and pref_period[j])
print('39.1 holds on window:', ok391)
# 39.2: if p_j = 2 p_{j-1} then A_t(j+1) = 1 on the window
v392 = []
for j in range(1, J):
    if pref_period[j] and pref_period[j - 1] and pref_period[j] == 2 * pref_period[j - 1]:
        v392.append((j, all(c == 1 for c in cols[j + 1])))
print('39.2 doublings (j, A(j+1) const 1):', v392)
# 39.3: A_{2^k}(j) for k large
for kk in range(6, T.bit_length()):
    if (1 << kk) > T: break
    print('A_2^%d prefix' % kk, ''.join(str(A(1 << kk, j)) for j in range(64)))
