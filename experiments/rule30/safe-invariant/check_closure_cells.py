"""Independent closure check of safe_L20.npy: every member, every 4-cell exterior, cell by cell."""
import numpy as np
S = np.load("safe_L20.npy"); L = 20; members = np.nonzero(S)[0]
DRIVE = (0, 1, 1, 1); bad = 0
for u in members.tolist():
    if u & 1: bad += 1; continue
    for z in range(16):
        cells = [(u >> i) & 1 for i in range(L)] + [(z >> i) & 1 for i in range(4)]
        for c in DRIVE:
            n = len(cells)
            cells = [(c if i == 0 else cells[i - 1]) ^ (cells[i] | (cells[i + 1] if i + 1 < n else 0)) for i in range(n - 1)]
        v = sum(b << i for i, b in enumerate(cells[:L]))
        if not S[v]: bad += 1
print(f"members={len(members)} transitions={len(members) * 16} failures={bad}")
