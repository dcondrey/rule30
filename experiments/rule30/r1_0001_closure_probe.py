import numpy as np, sys, itertools

T = int(sys.argv[1]) if len(sys.argv) > 1 else 4096
W = T + 8
s = np.zeros((T + 1, W + 2), dtype=np.uint8)
c = np.array([(t % 4 == 3) for t in range(T + 1)], dtype=np.uint8)
s[:, 0] = c
for t in range(T):
    row = s[t]
    s[t + 1, 1:W + 1] = row[0:W] ^ (row[1:W + 1] | row[2:W + 2])
    s[t + 1, 0] = c[t + 1]

def step4(prefix, ext, phase0=0):
    # cells 1..L+4 as list; drive c_t for t = phase0.. ; returns cells 1..L after 4 steps
    row = list(prefix) + list(ext)
    L = len(prefix)
    for j in range(4):
        d = 1 if (phase0 + j) % 4 == 3 else 0
        n = len(row) - 1
        new = [0] * n
        for i in range(n):
            left = d if i == 0 else row[i - 1]
            new[i] = left ^ (row[i] | row[i + 1])
        row = new
    return tuple(row[:L])

def period(col, t0, tmax, pmax):
    seg = col[t0:tmax]
    for p in range(1, pmax + 1):
        if np.array_equal(seg[:-p], seg[p:]):
            return p
    return None

print("column periods x=1..24 on [x+64, T-x], pmax=1024:",
      {x: period(s[:, x], x + 64, T - x, 1024) for x in range(1, 25)})

exts = list(itertools.product((0, 1), repeat=4))
for L in range(4, 23):
    R = set(tuple(int(v) for v in s[t, 1:L + 1]) for t in range(8, T - 8, 4))
    fails = 0
    escapes = set()
    for p in R:
        for e in exts:
            q = step4(p, e, 0)
            if q not in R:
                fails += 1
                escapes.add(q)
    cell2_zero = all(p[1] == 0 for p in R)
    print(f"L={L:2d} |R|={len(R):6d} closure fails={fails:6d}/{len(R)*16:6d} distinct escapes={len(escapes):5d} all s(4k,2)=0: {cell2_zero}")
