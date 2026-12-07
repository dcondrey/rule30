"""Independent check of labels_<word>_L<L>.npy with plain lists, cell by cell.

For every member u of every S_v and every 4-cell exterior: recompute the four driven updates on a
Python list, confirm x_1 at the zero phases equals v and that the next L-prefix carries label v.
Also confirms lift monotonicity lift(S_v^16) within S_v^20 within S_v^24 (a lifted closed set
that satisfies the pattern must sit inside the greatest one).
"""
import sys, json
import numpy as np
from common import WORDS, ZERO

def plain_block(u, z, L, drive):
    cells = [(u >> i) & 1 for i in range(L)] + [(z >> i) & 1 for i in range(4)]
    x1 = []
    for c in drive:
        x1.append(cells[0]); n = len(cells)
        cells = [(c if i == 0 else cells[i - 1]) ^ (cells[i] | (cells[i + 1] if i + 1 < n else 0)) for i in range(n - 1)]
    return sum(b << i for i, b in enumerate(cells[:L])), x1

if __name__ == "__main__":
    res = []
    for word in ("0011", "0001"):
        drive, zero = WORDS[word], ZERO[word]
        labs = {L: np.load(f"labels_{word}_L{L}.npy") for L in (16, 20, 24)}
        for L in [int(x) for x in sys.argv[1].split(",")]:
            lab = labs[L]; bad = 0; members = np.nonzero(lab >= 0)[0]
            for u in members.tolist():
                v = int(lab[u])
                for z in range(16):
                    w, x1 = plain_block(u, z, L, drive)
                    if sum(x1[ph] << i for i, ph in enumerate(zero)) != v or lab[w] != v: bad += 1
            res.append(dict(word=word, L=L, members=len(members), transitions=16 * len(members), failures=bad))
            print(res[-1], flush=True)
        for a, b in ((16, 20), (20, 24)):
            la, lb = labs[a], labs[b]
            hi = np.arange(1 << b, dtype=np.int64)
            ext = la[hi & ((1 << a) - 1)]
            viol = int(((ext >= 0) & (lb != ext)).sum())
            res.append(dict(word=word, lift=f"{a}->{b}", violations=viol)); print(res[-1], flush=True)
    json.dump(res, open("check_safe_sets.json", "w"), indent=1)
