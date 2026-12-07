"""Counting step of Theorem A checked independently of Rule 30.

Any 0/1 sequence with c_0 = 1 whose runs obey the run bounds has at least as many ones
(zeros) up to T as the sparsest admissible sequence, which places each next one (zero)
as late as the bounds allow. This script builds those extremal sequences and compares
their counts with the stated closed forms for every T <= 2^20.
"""
import math
import sys

N = 1 << 20


def B0(T):  # 0-run starting at T: length <= 2*ceil(T/2)+1
    return 2 * ((T + 1) // 2) + 1


def B1_stated(T):  # 1-run starting at T: length <= 2*ceil((T+1)/2)+2
    return 2 * ((T + 2) // 2) + 2


def B1_sharp(T):  # thm:onehorizon at w=T: length <= least even q > T
    return T + 2 if T % 2 == 0 else T + 1


def sparse_times(first, gap_bound):
    """Earliest-forced times of a symbol: next occurrence at t + 1 + gap_bound(t + 1)."""
    out, t = [], first
    while t <= N:
        out.append(t)
        t = t + 1 + gap_bound(t + 1)
    return out


def min_counts(times):
    cnt, j, res = 0, 0, [0] * (N + 1)
    for T in range(N + 1):
        while j < len(times) and times[j] <= T:
            j += 1
        res[T] = j
    return res


def flog2(v):
    return v.bit_length() - 1


ones = min_counts(sparse_times(0, B0))
# zeros: c_0 = 1 starts a 1-run at time 0, so the first zero is at most B1(0); worst case
# places it exactly there.
zs = min_counts(sparse_times(B1_stated(0), B1_stated))
zs_sharp = min_counts(sparse_times(B1_sharp(0), B1_sharp))

bad1 = [T for T in range(1, N + 1) if ones[T] < flog2(T + 4) - 1]
bad0 = [T for T in range(1, N + 1) if zs[T] < flog2(T + 6) - 2]
eq1 = sum(1 for T in range(1, N + 1) if ones[T] == flog2(T + 4) - 1)
eq0 = sum(1 for T in range(1, N + 1) if zs[T] == flog2(T + 6) - 2)
print(f"N={N}")
print(f"N1 formula floor(log2(T+4))-1: violations={len(bad1)} first={bad1[:5]} tight_at={eq1} T values")
print(f"N0 formula floor(log2(T+6))-2 (stated 1-run bound): violations={len(bad0)} first={bad0[:5]} tight_at={eq0}")
# closed form for the sharp 1-run bound: zero times z_{k+1} = z_k + 1 + B1_sharp(z_k+1)
st = sparse_times(B1_sharp(0), B1_sharp)
print("sparsest one times (0-run bound):", sparse_times(0, B0)[:8])
print("sparsest zero times (stated 1-run bound):", sparse_times(B1_stated(0), B1_stated)[:8])
print("sparsest zero times (sharp 1-run bound):", st[:8])
cand = [T for T in range(1, N + 1) if zs_sharp[T] < flog2(T + 4) - 1]
print(f"N0 >= floor(log2(T+4))-1 under sharp 1-run bound: violations={len(cand)} first={cand[:5]}")
cand2 = [T for T in range(2, N + 1) if zs_sharp[T] < flog2(T + 2)]
print(f"N0 >= floor(log2(T+2)) under sharp 1-run bound (T>=2): violations={len(cand2)} first={cand2[:5]}")

bad_st = [T for T in range(1, N + 1) if zs_sharp[T] < flog2(T + 6) - 2]
print(f"N0 formula floor(log2(T+6))-2 under sharp 1-run bound: violations={len(bad_st)} first={bad_st[:5]}")
# best floor(log2(T+a))-b valid for all 1<=T<=N under the sharp bound, smallest b then largest a
for b in range(0, 4):
    ok = [a for a in range(0, 40) if all(zs_sharp[T] >= flog2(T + a) - b for T in range(1, N + 1))]
    if ok:
        print(f"N0 >= floor(log2(T+{max(ok)}))-{b} holds for 1<=T<=N under the sharp 1-run bound")
        break

# Base c_2 = 0 (z_1 = 2) with the stated 1-run bound, and the sharp closed form check
zs_st2 = min_counts(sparse_times(2, B1_stated))
b = [T for T in range(1, N + 1) if zs_st2[T] < flog2(T + 6) - 2]
tight = sum(1 for T in range(1, N + 1) if zs_st2[T] == flog2(T + 6) - 2)
print(f"N0 formula under STATED 1-run bound with base z_1 = 2: violations={len(b)} first={b[:5]} tight_at={tight}")
col = open(sys.argv[1], 'rb').read()[:N + 1] if len(sys.argv) > 1 else None


def sharp_cf(T):  # floor(log2((T+4)/3)) computed exactly: largest k with 3*2^k <= T+4
    k = 0
    while 3 * 2 ** (k + 1) <= T + 4:
        k += 1
    return k if 3 <= T + 4 else -1


b2 = [T for T in range(1, N + 1) if zs_sharp[T] < sharp_cf(T)]
print(f"N0 >= floor(log2((T+4)/3)) under sharp bound: violations={len(b2)} first={b2[:5]}")
if col:
    n0, bd = 0, 0
    for T in range(N + 1):
        n0 += col[T] == 0
        if T >= 1 and n0 < sharp_cf(T):
            bd += 1
    print(f"N0 >= floor(log2((T+4)/3)) on singleton data: violations={bd}")
