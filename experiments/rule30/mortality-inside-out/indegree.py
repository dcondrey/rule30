"""In-degree of the one-step forward map of the driven LHP on finite rows.

For each drive word, phase f (time of the source rows) and width N, map every width-(N-1) row z (col N-2 = 1)
to y = F_w(z) (width N) and count how many z share each y. Two variants: all rows; and pin-consistent sources,
i.e. z must pass the pin at time f if w(f) = 1. Reports the in-degree distribution over the IMAGE rows and the
fraction of all 2^(N-1) width-N rows that are images. Writes indegree.json.
"""
import json, sys
import numpy as np
from lhp import drive, step, pin_value

def all_rows(N):
    n = 1 << (N - 1); idx = np.arange(n); rows = np.zeros((n, N), dtype=np.uint8)
    for i in range(N - 1): rows[:, i] = (idx >> i) & 1
    rows[:, N - 1] = 1
    return rows

def pack(rows):
    return np.packbits(rows, axis=1).view([('', 'u1')] * ((rows.shape[1] + 7) // 8)).ravel() if False else \
        np.ascontiguousarray(np.packbits(rows, axis=1)).view(np.dtype((np.void, (rows.shape[1] + 7) // 8))).ravel()

def main():
    Nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    out = {}
    for word in ("01", "011", "0111", "001"):
        p = len(word)
        for f in range(p):
            w = drive(word, f, 4); key = f"{word}@{f}"; out[key] = {}
            for N in range(6, Nmax + 1):
                z = all_rows(N - 1)
                for variant in ("all", "pinpast"):
                    src = z
                    if variant == "pinpast" and w[0] == 1:
                        src = z[z[:, 0] == pin_value(w, 0)]
                    y = step(src, int(w[0]))
                    _, cnt = np.unique(pack(y), return_counts=True)
                    d = {int(k): int(v) for k, v in zip(*np.unique(cnt, return_counts=True))}
                    out[key].setdefault(variant, {})[N] = dict(sources=int(len(src)), images=int(len(cnt)), indeg=d,
                                                               image_fraction=len(cnt) / (1 << (N - 1)))
                a = out[key]["all"][N]; b = out[key]["pinpast"][N]
                print(f"{key} N={N:2d} all: src {a['sources']} img {a['images']} ({a['image_fraction']:.3f}) indeg {a['indeg']} | "
                      f"pinpast: src {b['sources']} img {b['images']} ({b['image_fraction']:.3f}) indeg {b['indeg']}", flush=True)
    json.dump(out, open("indegree.json", "w"))

if __name__ == "__main__":
    main()
