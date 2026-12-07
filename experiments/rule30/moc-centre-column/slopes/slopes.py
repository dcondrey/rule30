import subprocess, math, sys
from fractions import Fraction
T = 1 << 18
W = 2 * T + 4
slopes = sorted({Fraction(a, b) for b in range(1, 9) for a in range(-b, b + 1)})
slopes = [s for s in slopes if abs(s) <= 1]
seq = {s: bytearray(T) for s in slopes}
row = 1 << T            # bit (x+T)
mask = (1 << W) - 1
for t in range(T):
    for s in slopes:
        x = math.floor(s * t)
        seq[s][t] = (row >> (x + T)) & 1
    row = ((row << 1) ^ (row | (row >> 1))) & mask
def eventual_period(b, maxp=1 << 12):
    n = len(b)
    tail = bytes(b[n // 2:])
    for p in range(1, maxp + 1):
        if tail[:-p] == tail[p:]:
            # preperiod: first i with b[i:] having period p
            i = n - p
            while i > 0 and b[i - 1] == b[i - 1 + p]: i -= 1
            return p, i
    return None
res = []
for s in slopes:
    b = seq[s]
    ep = eventual_period(b)
    dens = sum(b) / T
    open("/tmp/sl.bin", "wb").write(bytes(int("".join(map(str, b[i:i + 8])), 2) for i in range(0, T, 8)))
    m = subprocess.run(["./moc", "file", "/tmp/sl.bin", str(T)], capture_output=True, text=True).stdout.split()[-1]
    res.append((s, ep, dens, int(m)))
    print(f"{str(s):>6} period/pre={ep} density={dens:.4f} M={m} (random ~{2*math.log2(T):.0f})", flush=True)
