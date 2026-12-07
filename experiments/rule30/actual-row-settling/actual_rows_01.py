"""Do the lone seed's actual right halves settle under a hypothetical period-two centre?

For onset times t0 in a list, take the lone-seed row at time t0, keep cells
1..t0 (the actual right half, width t0), and drive that half-line with the
centre word 01 at both phases for K zero times (2K steps).  Classify the
zero-set response by the catalog's criterion (summarize01.py): least p <= 64
with rho_k = rho_(k+p) for all k in [K/2, K-p); undetermined if none.  Controls:
random rows of the same width and the same number of ones, same horizon.
Also records whether the response obeys the {3,5} gap law in the second half
(the A20 signature).

Run:  uv run --no-project python actual_rows_01.py [K] [t0 list...]
"""
import sys
import numpy as np

K = int(sys.argv[1]) if len(sys.argv) > 1 else 8192
T0S = [int(x) for x in sys.argv[2:]] or [64, 128, 256, 384, 512, 768, 1024, 1536, 2048, 3072]
rng = np.random.default_rng(23)


def lone_seed_rows(tmax):
    width = 2 * tmax + 3
    row = np.zeros(width, dtype=np.uint8)
    row[tmax + 1] = 1                      # cell 0 at index tmax+1
    rows = [row.copy()]
    for _ in range(tmax):
        left = np.concatenate([[0], row[:-1]])
        right = np.concatenate([row[1:], [0]])
        row = left ^ (row | right)
        rows.append(row.copy())
    return rows, tmax + 1


def response(seed, phase, K):
    T = 2 * K
    row = np.concatenate([seed.astype(np.uint8), np.zeros(T + 3, dtype=np.uint8)])
    out = np.zeros(K, dtype=np.uint8)
    k = 0
    for t in range(T):
        b = (t + phase) % 2
        if b == 0:
            out[k] = row[0]
            k += 1
        left = np.concatenate([[b], row[:-1]])
        right = np.concatenate([row[1:], [0]])
        row = left ^ (row | right)
    return out


def classify(rho):
    K = len(rho)
    for p in range(1, 65):
        seg = rho[K // 2:]
        if np.array_equal(seg[:-p], seg[p:]):
            word = "".join(map(str, rho[K // 2:K // 2 + p]))
            return f"period {p} ({word})"
    ones = np.flatnonzero(rho[K // 2:])
    gaps = set(np.diff(ones).tolist())
    return "undetermined" + (" (A20 gap law {3,5})" if gaps <= {3, 5} else f" (gaps {sorted(gaps)[:6]})")


if __name__ == "__main__":
    rows, c0 = lone_seed_rows(max(T0S))
    print(f"K={K} zero times ({2*K} steps); classes by the catalog criterion (least p<=64 on the second half)")
    for t0 in T0S:
        seed = rows[t0][c0 + 1:c0 + 1 + t0]
        actual_centre = int(rows[t0][c0])
        line = [f"t0={t0:5d} width {t0} ones {int(seed.sum()):5d} actual x0(t0)={actual_centre}"]
        for phase in (0, 1):
            cls = classify(response(seed, phase, K))
            line.append(f"phase {phase} (c_t0={phase % 2}): {cls}")
        ctrl = []
        for _ in range(2):
            r = np.zeros(t0, dtype=np.uint8)
            r[rng.choice(t0, size=int(seed.sum()), replace=False)] = 1
            ctrl.append(classify(response(r, 0, K)))
        line.append("random same width/ones: " + " | ".join(ctrl))
        print("\n   ".join(line), flush=True)
