# Suitable only for small n: this exhaustive program uses exponentially growing memory.
def A400892(n):
    N = 1 << 2*n - 1; M = (1 << N) - 1; c = [M]  # all 2^(2n-1) initial rows at once, one row per bit
    r = [0] + [int(('1'*2**j + '0'*2**j) * (N >> j+1), 2) for j in range(2*n - 1)]  # r[0]: boundary, r[j]: cell j
    for t in range(2*n - 1):
        r[0] = M * (t % 2)
        if t % 2 < 1: c = [d & e for d in c for e in (r[1], M ^ r[1]) if d & e]  # split rows by x(t,1)
        r = [r[0]] + [r[i-1] ^ (r[i] | r[i+1]) for i in range(1, len(r) - 1)]
    return len(c)
print([A400892(n) for n in range(1, 13)])
