"""Finite proxies of H1 (reverse-kernel regularity) and H2 (full-support
spatial law) on singleton window counts from rows_windows.c, with a fair-iid
multinomial surrogate of identical sample size (seed 20261013).
usage: proxies.py COUNTS_DIR > proxies_output.txt"""
import sys, glob, re, numpy as np
K = 14
SITES = [0, -64, -256, -1024, -4096, -16384]
rng = np.random.default_rng(20261013)

def marg(c, k):            # counts of bits 0..k-1 (sites a..a+k-1)
    return c.reshape(-1, 1 << k).sum(0) if k < K else c

def stats(c):
    N = c.sum(); out = {}
    out["absent"] = {k: int((marg(c, k) == 0).sum()) for k in (4, 8, 10, 12)}
    out["minratio"] = {k: float(marg(c, k).min() * 2**k / N) for k in (4, 8, 10, 12)}
    Q, V = {}, {}
    for M in (0, 2, 4, 6, 8, 10, 12):
        m = marg(c, M + 1).reshape(1 << M, 2)          # [ctx, x_a]
        n = m.sum(1); ok = n > 0
        s = 1 - 2 * m[ok, 1] / n[ok]
        Q[M] = float((n[ok] / N * s**2).sum())
        if M + 2 <= 12:
            m2 = marg(c, M + 3).reshape(1 << (M + 2), 2); n2 = m2.sum(1)
            s1 = np.where(n > 0, 1 - 2 * m[:, 1] / np.maximum(n, 1), 0)
            ctxM = np.arange(1 << (M + 2)) & ((1 << M) - 1)
            good = n2 > 0
            s2 = 1 - 2 * m2[good, 1] / n2[good]
            V[M] = float(np.abs(s2 - s1[ctxM[good]]).max())
    out["Q"], out["V"], out["bias"] = Q, V, float(Q[0] ** 0.5)
    return out

def show(tag, st):
    print(tag, "absent", st["absent"], "minratio",
          {k: round(v, 3) for k, v in st["minratio"].items()})
    print("   Q_M", {k: f"{v:.2e}" for k, v in st["Q"].items()},
          "| V_M", {k: round(v, 3) for k, v in st["V"].items()})

d = sys.argv[1]
for f in sorted(glob.glob(f"{d}/r*_T*.bin"), key=lambda s: (s.split('/')[-1].split('_')[0], int(re.search(r'T(\d+)', s).group(1)))):
    rule, T = re.search(r"r(\d+)_T(\d+)", f).groups()
    if rule != "30" and T != "262144": continue
    C = np.fromfile(f, np.uint32).reshape(len(SITES), 1 << K).astype(np.int64)
    for a, c in zip(SITES, C):
        if rule != "30" and a not in (0, -1024): continue
        show(f"rule{rule} T={T} a={a} n/T={abs(a)/int(T):.4f}", stats(c))
    if rule == "30":
        null = rng.multinomial(int(T), np.full(1 << K, 2.0**-K))
        show(f"fair-iid surrogate N={T}", stats(null))
