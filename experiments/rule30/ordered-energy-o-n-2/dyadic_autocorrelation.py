# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy"]
# ///
"""Dyadic autocorrelation mass of the Rule 30 shells, at every k rather than even k only.

C_k(h) = sum_r z_k(r) z_k(r XOR h) for the shell-k signed centre word z_k. The
quantity of interest is the l1 mass sum_h |C_k(h)|, because record
0949665f0ff8cb31 gives

    H_k = (k+1) N + sum_(h=1..N-1) (k - floor(log2 h)) C_k(h),

so a bound on the l1 mass bounds the ordered energy H_k, and H_k = o(N^2) is
equivalent to P2. RESULTS-p2-time-index-walsh.md already tabulates the mass at
EVEN k = 8..20; this fills the odd shells and extends the range. Those seven
published values are asserted here as controls and the run aborts if any fails.

Method. C = WHT(WHT(z)^2)/N with the unnormalized Walsh-Hadamard transform.

IMPORTANT: the int64 arithmetic is exact, not lucky. WHT(z)^2 is entrywise
nonnegative, so every partial transform of it is bounded in absolute value by
its total sum, which is exactly N^2 (Parseval). N^2 <= 2^56 at k = 28, inside
int64. Do not replace the square by a signed array on the second transform.
"""
import argparse
import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
WDR = REPO / "experiments/attack-series/frontier_attack/a20_deep_simulation/ref/wdr_billion.bin"
WDR_OFFSET = 239
WDR_BITS = 10**9
WITNESS = "11011100110001011001001110101"
SEED = 20260920

# RESULTS-p2-time-index-walsh.md, the even-k table this run extends.
PUBLISHED = {8: (60, 4596), 10: (144, 35360), 12: (368, 300416),
             14: (720, 2367136), 16: (1568, 19151408), 18: (3176, 152232080),
             20: (6792, 1213086912)}


def wht(a):
    """Unnormalized Walsh-Hadamard transform, in place, exact in int64."""
    n = a.size
    h = 1
    while h < n:
        a = a.reshape(-1, 2, h)
        x = a[:, 0, :].copy()
        y = a[:, 1, :].copy()
        a[:, 0, :] = x + y
        a[:, 1, :] = x - y
        a = a.reshape(-1)
        h *= 2
    return a


def autocorr_mass(z):
    """(l1 mass, max |C(h)| over h != 0, C(0)) for a +-1 int64 word of length 2^k."""
    n = z.size
    spec = wht(z.copy())
    spec *= spec                      # nonnegative: see the overflow note above
    c = wht(spec)
    if (c % n).any():
        raise SystemExit("WHT(spec) is not divisible by N; the transform is wrong")
    c //= n
    return int(np.abs(c).sum()), int(np.abs(c[1:]).max()), int(c[0])


def packed():
    raw = np.memmap(WDR, dtype=np.uint8, mode="r")
    p = raw[WDR_OFFSET:WDR_OFFSET + WDR_BITS // 8]
    head = "".join(map(str, np.unpackbits(p[:4])[:29]))
    if head != WITNESS:
        raise SystemExit("WDR prefix does not match the witness; wrong offset")
    return p


def shell(p, k):
    a, b = 1 << k, 1 << (k + 1)
    return np.unpackbits(p[a // 8:b // 8]).astype(np.int64) * 2 - 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kmin", type=int, default=9)
    ap.add_argument("--kmax", type=int, default=24)
    ap.add_argument("--control-draws", type=int, default=3)
    ap.add_argument("--out", default=str(HERE / "dyadic-autocorrelation.json"))
    args = ap.parse_args()

    p = packed()
    rng = np.random.default_rng(SEED)
    rows = []
    for k in range(args.kmin, args.kmax + 1):
        n = 1 << k
        z = shell(p, k)
        l1, mx, c0 = autocorr_mass(z)
        if c0 != n:
            raise SystemExit(f"k={k}: C(0)={c0}, expected {n}")
        if k in PUBLISHED and (mx, l1) != PUBLISHED[k]:
            raise SystemExit(f"k={k}: ({mx}, {l1}) != published {PUBLISHED[k]}")
        iid = []
        for _ in range(args.control_draws):
            x = rng.integers(0, 2, n, dtype=np.int8).astype(np.int64) * 2 - 1
            iid.append(autocorr_mass(x)[0] / n ** 1.5)
        ones_l1 = autocorr_mass(np.ones(n, dtype=np.int64))[0]
        rows.append(dict(k=k, N=n, l1=l1, max_abs_C=mx, D=int(z.sum()),
                         c=l1 / n ** 1.5, log_N=math.log(l1) / math.log(n),
                         iid_c_mean=sum(iid) / len(iid),
                         iid_c_min=min(iid), iid_c_max=max(iid),
                         ones_c=ones_l1 / n ** 1.5,
                         published=k in PUBLISHED))
        r = rows[-1]
        print(f"  k={k:2d} l1={l1} c={r['c']:.4f} iid={r['iid_c_mean']:.4f}"
              f" [{r['iid_c_min']:.4f},{r['iid_c_max']:.4f}] ones={r['ones_c']:.1f}"
              f"{' (published control OK)' if r['published'] else ''}", flush=True)

    checked = sorted(k for k in PUBLISHED if args.kmin <= k <= args.kmax)
    out = pathlib.Path(args.out)
    out.write_text(json.dumps(dict(
        source=str(WDR.relative_to(REPO)), witness=WITNESS, seed=SEED,
        published_controls_reproduced=checked,
        limit_constant_2_over_sqrt_pi=2 / math.sqrt(math.pi),
        rows=rows), indent=1) + "\n")
    print(f"reproduced {len(checked)} published values {checked}; wrote {out}")


if __name__ == "__main__":
    main()
