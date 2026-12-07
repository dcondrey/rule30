import numpy as np, sys

T = int(sys.argv[1]) if len(sys.argv) > 1 else 4096
W = T + 8
s = np.zeros((T + 1, W + 2), dtype=np.uint8)
c = np.array([(t % 4 == 3) for t in range(T + 1)], dtype=np.uint8)
s[:, 0] = c
for t in range(T):
    row = s[t]
    s[t + 1, 1:W + 1] = row[0:W] ^ (row[1:W + 1] | row[2:W + 2])
    s[t + 1, 0] = c[t + 1]

def masked_cone(t0, x0):
    # cells (t,x), x>=1, that s(t0,x0) actually depends on, through the OR mask:
    # s(t+1,x) reads (t,x-1), (t,x) always, and (t,x+1) only when s(t,x)=0.
    front = {x0}
    maxw = x0
    size = 0
    widths = []
    for t in range(t0, 0, -1):
        nxt = set()
        for x in front:
            if x - 1 >= 1:
                nxt.add(x - 1)
            nxt.add(x)
            if s[t - 1, x] == 0:
                nxt.add(x + 1)
        front = nxt
        size += len(front)
        w = max(front)
        widths.append(w)
        maxw = max(maxw, w)
    return maxw, size, widths

print("masked backward cone of s(4k,2): k, t=4k, max width, cone size, width at t/2, width at t/4")
for k in (4, 8, 16, 32, 64, 128, 256, 512, 1000):
    t0 = 4 * k
    if t0 > T:
        break
    maxw, size, widths = masked_cone(t0, 2)
    print(f"k={k:5d} t={t0:5d} maxwidth={maxw:5d} size={size:8d} w(t/2)={widths[t0//2 - 1]:4d} w(t/4)={widths[(3*t0)//4 - 1]:4d}")

# same for the unmasked light cone would be width t0+2; report ratio
