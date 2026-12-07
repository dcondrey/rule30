"""Left-only sustain time to large widths by deterministic extension of the free seed bits.

Anti-diagonals a_k[t] = s(t, -(k - t)), t = 0..k, of the pinned left half-plane obey
    a_k[k] = c(k),  a_k[k-1] = l(k-1),  a_k[t] = a_k[t+1] XOR (a_{k-1}[t] OR a_{k-2}[t]),
so L(k) = a_k[0] = l(k-1) XOR (an expression in l(0..k-2)). Beyond the support (k > W) a
zero-time bit l(k-1) is therefore forced to make L(k) = 0, and at a one-time L(k) is fixed
and the seed dies unless it is 0. The only freedom is the zero-time bits l(t), t < W, so
T_L(W) = max over those 2^(#zero-times < W) seeds of the last k reached with L(W+1..k) = 0.

Pre-registered (2026-10-01, before the run): at 0111 a left-only overhang T_L(W) - W of
22 or more at some W >= 72 while the two-sided overhang stays <= 18 kills the claim that
the left half carries the constraint; one staying near 20 or below through W = 80 supports
it. Gate: identical maxima to left_only_sustain.py (full enumeration) for W <= 46.
"""
import json, os, sys
import numpy as np


def survive(word, phase, W, Kmax=400):
    p = len(word)
    c = [int(word[(t + phase) % p]) for t in range(Kmax + 2)]
    free_t = [t for t in range(W) if c[t] == 0]
    fidx = {t: i for i, t in enumerate(free_t)}
    seeds = np.arange(1 << len(free_t), dtype=np.int64)
    S = len(seeds)
    prev2 = np.zeros((S, 0), dtype=np.uint8)                   # a_{-1}
    prev1 = np.full((S, 1), c[0], dtype=np.uint8)              # a_0
    last = np.full(S, W, dtype=np.int64)
    capped = False
    for k in range(1, Kmax + 1):
        t1 = k - 1
        if k >= 2:
            h = prev1[:, :k - 1] | prev2[:, :k - 1]
            suf = np.bitwise_xor.accumulate(h[:, ::-1], axis=1)[:, ::-1]
            suffix0 = suf[:, 0]
        else:
            suffix0 = np.zeros(S, dtype=np.uint8)
        if c[t1] == 1:
            l = np.full(S, 1 ^ c[t1 + 1], dtype=np.uint8)
        elif t1 < W:
            l = ((seeds >> fidx[t1]) & 1).astype(np.uint8)
        else:
            l = suffix0.copy()                                   # forces L(k) = 0
        a_k = np.empty((S, k + 1), dtype=np.uint8)
        a_k[:, k] = c[k]
        a_k[:, k - 1] = l
        if k >= 2:
            a_k[:, :k - 1] = l[:, None] ^ suf
        if k > W:
            ok = a_k[:, 0] == 0
            last = np.where(ok, k, last)
            if not ok.all():
                if not ok.any():
                    break
                seeds, a_k, prev1, last = seeds[ok], a_k[ok], prev1[ok], last[ok]
                S = len(seeds)
        prev2, prev1 = prev1, a_k
        if k == Kmax:
            capped = True
    best = int(last.max())
    return dict(word=word, phase=phase, W=W, T=best, K=best - W, seeds=1 << len(free_t),
                capped=capped)


if __name__ == "__main__":
    word, Wlist = sys.argv[1], [int(x) for x in sys.argv[2].split(",")]
    out = []
    for W in Wlist:
        rs = [survive(word, f, W) for f in range(len(word))]
        out += rs
        print(word, "W", W, "T_L per phase", [r["T"] for r in rs], "max K_L", max(r["K"] for r in rs),
              "seeds", rs[0]["seeds"], flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"extend_{word}.json"), "w"), indent=1)
