"""Reader and independent re-check for census01 record files.

The re-check recomputes the trace rho_0..rho_(K-1) of each sampled seed with Python integers
(G2 = U_1 o U_0, no light-cone truncation) and redoes the period analysis from the definition.

usage: uv run --offline --no-project --with numpy python records01.py FILE K [nsample]
"""
import sys

import numpy as np

REC = np.dtype([("seed", "<u8"), ("word", "<u8"), ("period", "<u4"), ("preperiod", "<u4"),
                ("ones", "<u4"), ("slips5", "<u4"), ("last_slip5", "<u4"), ("pad", "<u4"),
                ("win", "<u4", (6,))])


def load(path):
    return np.fromfile(path, dtype=REC)


def U(y, b):
    return ((y << 1) | b) ^ (y | (y >> 1))


def trace(y, K):
    out = []
    for _ in range(K):
        out.append(y & 1)
        y = U(U(y, 0), 1)
    return out


def rows_at(y, ks):
    res, k = {}, 0
    for kk in range(max(ks) + 1):
        if kk in ks:
            res[kk] = y
        y = U(U(y, 0), 1)
    return res


def analyse(b, pmax=64):
    K = len(b)
    per = pre = word = 0
    for p in range(1, pmax + 1):
        if 10 * p > K // 2:
            break
        mism = [k for k in range(K - p) if b[k] != b[k + p]]
        last = mism[-1] if mism else -1
        if last < K // 2:
            per, pre = p, last + 1
            word = min(sum(b[pre + (s + i) % p] << i for i in range(p)) for s in range(p))
            break
    m5 = [k for k in range(K - 5) if b[k] != b[k + 5]]
    return per, pre, word, sum(b), len(m5), (m5[-1] + 1) if m5 else 0


def check(path, K, nsample=40, seed=1):
    r = load(path)
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(r), size=min(nsample, len(r)), replace=False)
    cps = [0, 32, 128, 512, K // 2, K - 32]
    for i in idx:
        x = r[i]
        y = int(x["seed"])
        got = (int(x["period"]), int(x["preperiod"]), int(x["word"]), int(x["ones"]), int(x["slips5"]),
               int(x["last_slip5"]))
        exp = analyse(trace(y, K))
        assert got == exp, (hex(y), got, exp)
        rows = rows_at(y, set(cps))
        for c, k in enumerate(cps):
            assert int(x["win"][c]) == rows[k] & 0xFFFFFFFF, (hex(y), k)
    return len(idx)


if __name__ == "__main__":
    n = check(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 40)
    print(f"{n} sampled records agree with the Python re-computation")
