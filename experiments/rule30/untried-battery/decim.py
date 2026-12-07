"""Maximum order complexity of decimations c(a t + b) of the centre column, first 2^21 terms; bit extraction with numpy."""
import numpy as np, subprocess, sys, os
P = sys.argv[1]; K = 21; N = 1 << K
raw = np.fromfile(P, dtype=np.uint8, count=(1 << 27) // 8 + 8)
bits = np.unpackbits(raw)[: 1 << 27]
os.makedirs("out/dec", exist_ok=True)
jobs = []
for a in (2, 3, 4, 5, 6, 7, 8, 12, 16, 32, 64):
    for b in range(min(a, 8)):
        seq = bits[b::a][:N]
        assert seq.size == N
        fn = f"out/dec/d_{a}_{b}.bin"
        np.packbits(seq).tofile(fn)
        jobs.append((a, b, fn))
open("out/dec/jobs.txt", "w").write("\n".join(f"{a} {b} {fn}" for a, b, fn in jobs))
print(len(jobs), "decimations written")
