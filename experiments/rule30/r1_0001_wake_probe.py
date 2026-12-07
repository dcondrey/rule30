import numpy as np, sys

T = int(sys.argv[1]) if len(sys.argv) > 1 else 2048
W = T + 8
s = np.zeros((T + 1, W + 2), dtype=np.uint8)  # columns 0..W+1, column 0 is the drive
c = np.array([(t % 4 == 3) for t in range(T + 1)], dtype=np.uint8)
s[:, 0] = c
for t in range(T):
    row = s[t]
    left = row[0:W]
    mid = row[1:W + 1]
    right = row[2:W + 2]
    s[t + 1, 1:W + 1] = left ^ (mid | right)
    s[t + 1, 0] = c[t + 1]

r = s[:, 1]
bad = [t for t in range(8, T + 1) if r[t] != (1 if t % 4 in (2, 3) else 0)]
print("column1 (0,0,1,1) from t=8 violations:", bad[:10], "count", len(bad))

# eventual time-period of column x within [x+16, T]
def period(col, t0, tmax):
    seg = col[t0:tmax]
    for p in range(1, 65):
        if np.array_equal(seg[:-p], seg[p:]):
            return p
    return None

print("column periods (x: p) for x=1..48 on [x+16, T-x]:")
print({x: period(s[:, x], x + 16, T - x) for x in range(1, 49)})

# comoving front: cells at x = t - d
print("front comoving periods (d: p), sequence s(t, t-d) for t in [d+16, T]:")
fr = {}
for d in range(0, 24):
    seq = np.array([s[t, t - d] for t in range(d + 16, T + 1)], dtype=np.uint8)
    p = None
    for q in range(1, 65):
        if np.array_equal(seq[:-q], seq[q:]):
            p = q
            break
    fr[d] = p
print(fr)

# support edge and density
edge = [int(np.max(np.nonzero(s[t])[0])) for t in (64, 128, 256, 512, 1024, min(2047, T))]
print("rightmost one at t=64,128,256,512,1024,~2047:", edge)
dens = [float(s[t, 1:t + 1].mean()) for t in (256, 512, 1024, min(2047, T))]
print("density of ones on [1,t] at t=256,512,1024,~2047:", [round(d, 4) for d in dens])

# print a window of the pattern near the boundary
print("rows t=40..71, columns 1..64 (drive at left):")
for t in range(40, 72):
    print(f"{t:4d} {int(c[t])}|" + "".join("#" if v else "." for v in s[t, 1:65]))
