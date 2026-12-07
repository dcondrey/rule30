"""Independent big-integer Rule 30 simulation; compares the centre column with the C output."""
import sys

n = int(sys.argv[2])
data = open(sys.argv[1], 'rb').read()
x, off = 1 << (n + 1), n + 1  # cell i at bit i + off
mask = (1 << (2 * n + 4)) - 1
bad = 0
for t in range(n + 1):
    if ((x >> off) & 1) != data[t]:
        bad += 1
    x = ((x << 1) ^ (x | (x >> 1))) & mask  # bit p: x[p-1] XOR (x[p] OR x[p+1])
print(f"centre column cross-check to t={n}: mismatches={bad}; first 20 = {''.join(str(b) for b in data[:20])}")
