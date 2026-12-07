#!/usr/bin/env python3
"""Exact branch-and-bound for M(n) (Python prototype, used for validation).

Right-front coordinates: E_j(t+1) = E_j(t) ^ (E_{j-1}(t) | E_{j-2}(t)).
Column j over times 0..n is an (n+1)-bit integer. E_j(t) = a_j ^ XOR_{s<t} g(s),
g = E_{j-1} | E_{j-2}. Even depths: a_j forced by the coherence target at time
n. Odd depths: a_j branches. Partial mass is a lower bound (depth j's initial
bit depends only on output depths <= j), so pruning at mass > k is exact.
"""
import sys, time

def solve(n, k, want_count=True):
    mask = (1 << (n + 1)) - 1
    top = n
    shifts = []
    s = 1
    while s <= n:
        shifts.append(s); s <<= 1
    count = 0; example = None; nodes = 0
    stack = [(0, 0, 0, 0, 0)]  # depth j, col_{j-1}, col_{j-2}, mass, bits
    while stack:
        j, c1, c2, m, bits = stack.pop()
        nodes += 1
        if j == n:
            count += 1
            if example is None: example = bits
            if not want_count: break
            continue
        h = ((c1 | c2) << 1) & mask
        for sh in shifts:
            h ^= (h << sh) & mask
        if j % 2 == 0:
            a = ((j % 4 == 0) ^ (h >> top)) & 1
            if m + a > k: continue
            stack.append((j + 1, h ^ mask if a else h, c1, m + a, bits | (a << j)))
        else:
            if m + 1 <= k:
                stack.append((j + 1, h ^ mask, c1, m + 1, bits | (1 << j)))
            stack.append((j + 1, h, c1, m, bits))
    return count, example, nodes

def forward_check(bits, n):
    ones = {-j for j in range(n) if (bits >> j) & 1}
    for _ in range(n):
        ones = {i for i in range(min(ones) - 1, max(ones) + 2)
                if (i - 1 in ones) ^ ((i in ones) or (i + 1 in ones))}
    return max(ones) == n and all((i in ones) == (i % 4 == 1) for i in range(1, n + 1, 2))

if __name__ == "__main__":
    for n in range(int(sys.argv[1]), int(sys.argv[2]) + 1, 4):
        t0 = time.time(); tot = 0; k = 1
        while True:
            c, ex, nodes = solve(n, k); tot += nodes
            if c: break
            k += 1
        assert forward_check(ex, n) and bin(ex).count('1') == k
        print(n, k, c, tot, f"{time.time()-t0:.2f}s", format(ex, f'0{n}b')[::-1], flush=True)
