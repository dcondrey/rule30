def A400892(n):
    N = 1 << 2*n - 1; M = (1 << N) - 1; r = []  # bit k of r[j] is cell j+1 of initial row k: all 2^(2n-1) rows at once
    for j in range(2*n - 1):
        p, L = ((1 << (1 << j)) - 1) << (1 << j), 2 << j
        while L < N: p |= p << L; L *= 2
        r.append(p)
    c = [M]  # classes of rows with equal words so far
    for t in range(2*n - 1):
        if t % 2 == 0: c = [d & e for d in c for e in (r[0], M ^ r[0]) if d & e]
        r = [(M * (t % 2) if i == 0 else r[i-1]) ^ (r[i] | r[i+1]) for i in range(len(r) - 1)]
    return len(c)
print([A400892(n) for n in range(1, 13)])
