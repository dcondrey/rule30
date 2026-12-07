"""Distinct rows over time among ALL width-W seeds (no pin), D(W, t), and the in-degree of the step restricted to
the reachable set (images of images). Drives 01@0 and 011@0. Writes trajectories.json."""
import json, sys
import numpy as np
from lhp import drive, step
from class_census import pack

def main():
    Wmax = int(sys.argv[1]) if len(sys.argv) > 1 else 18
    out = {}
    for word, f in (("01", 0), ("011", 0), ("0001", 0)):
        key = f"{word}@{f}"; out[key] = {}
        w = drive(word, f, 4 * Wmax)
        for W in range(6, Wmax + 1):
            n = 1 << (W - 1); idx = np.arange(n); rows = np.zeros((n, W), dtype=np.uint8)
            for i in range(W - 1): rows[:, i] = (idx >> i) & 1
            rows[:, W - 1] = 1
            D = []; indeg2 = []
            cur = rows
            for t in range(3 * W):
                u, inv = np.unique(pack(cur), return_inverse=True)
                D.append(int(len(u)))
                nxt = step(cur, int(w[t]))
                if t < 3 * W - 1:
                    # in-degree of the step restricted to the reachable set: distinct cur rows per distinct nxt row
                    distinct_cur = cur[np.unique(inv, return_index=True)[1]]
                    nx = step(distinct_cur, int(w[t]))
                    _, cnt = np.unique(pack(nx), return_counts=True)
                    indeg2.append(float((cnt == 2).mean()))
                cur = nxt
            out[key][W] = dict(D=D, indeg2=indeg2)
            print(f"{key} W={W:2d} D(t)={D[:W+4]} ... D(3W-1)={D[-1]} | frac in-degree 2 on reachable set {['%.2f' % x for x in indeg2[:W+2]]}", flush=True)
    json.dump(out, open("trajectories.json", "w"))

if __name__ == "__main__":
    main()
