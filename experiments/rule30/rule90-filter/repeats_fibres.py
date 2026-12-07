"""Suffix-fibre counts of r30-finite-ancestry-suffix-fibers and the repeat-blindness
identity (A1) of r30-ebb-fibre-repeat-blindness, replayed on the control rules.

For each rule p XOR g(q,r) with g(0,0)=0, g(0,1)=1 (Rule 30, 90, 150, 210), each
2 <= n <= NMAX, 0 <= h <= n and each r in {0, -1, 1, n//2} the set C(n,h,r) is
enumerated through its h-step ancestors: rows z with support endpoints [-m,m],
m = n-h, whose tail on [r-h, inf) equals x^m. Checks:

  (a) |C(n,h,r)| = 2^N, N = max(0, n+r-2h-1)             (theorem (4))
  (b) y -> ((F y)_r, ..., (F^N y)_r) is a bijection onto {0,1}^N   (theorem (5))
  (c) for r = 0: every prescribed centre word of length k <= N cuts out exactly
      2^(N-k) rows, all with one common column-1 word through time k+1   ((A1))
  (d) sharpness: for n >= 2 and h = floor(n/2)-1, some member of C(n,h,0)
      has no finite predecessor beyond its h displayed ones (the doc proves this
      for Rule 30 from the "11" left edge; here it is brute-forced)
  (e) the proof's premise that the support endpoints [-n,n] move outward by
      exactly one per step (F x^n has endpoints [-n-1, n+1])

Writes repeats_fibres.json.  uv run --no-project python repeats_fibres.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
NMAX = 12
OFF = 64
MASK = (1 << (2 * OFF)) - 1

RULES = {
    30: lambda x: (x << 1) ^ (x | (x >> 1)),
    90: lambda x: (x << 1) ^ (x >> 1),
    150: lambda x: (x << 1) ^ (x ^ (x >> 1)),
    210: lambda x: (x << 1) ^ ((x >> 1) & ~x & MASK),
}


def bit(x, i):
    return (x >> (OFF + i)) & 1


def endpoints(x):
    if x == 0:
        return None
    lo = (x & -x).bit_length() - 1 - OFF
    hi = x.bit_length() - 1 - OFF
    return lo, hi


def has_finite_predecessor(y, rule, n):
    """y has support endpoints [-n,n]; a finite predecessor must have endpoints
    [-n+1, n-1] (endpoint ones advance by one per step for these rules). Solve by
    left-permutivity from the right: z_(i-1) = y_i XOR g(z_i, z_(i+1))."""
    g = {30: lambda q, r: q | r, 90: lambda q, r: r, 150: lambda q, r: q ^ r, 210: lambda q, r: (1 ^ q) & r}[rule]
    z = {}
    # z_i = 0 for i >= n; y_n = z_(n-1) XOR g(0,0) => z_(n-1) = y_n
    for i in range(n, -n, -1):
        zi = z.get(i, 0)
        zi1 = z.get(i + 1, 0)
        z[i - 1] = bit(y, i) ^ g(zi, zi1)
    # consistency at the far left: y_(-n) must equal z_(-n-1) XOR g(z_(-n), z_(-n+1)) with z_(-n-1)=0, and z_(-n) must be 0
    if z.get(-n, 0) != 0:
        return False
    if bit(y, -n) != g(z.get(-n, 0), z.get(-n + 1, 0)):
        return False
    return True


def main():
    out = {"date": "2026-09-29", "NMAX": NMAX, "rules": {}}
    for rule, F in RULES.items():
        seed = [1 << OFF]
        for _ in range(NMAX + 2):
            seed.append(F(seed[-1]))
        ep_ok = all(endpoints(seed[t]) == (-t, t) for t in range(NMAX + 2))
        count_ok = bij_ok = blind_ok = True
        sharp_ok = True
        checked = 0
        blind_checked = 0
        fails = []
        for n in range(2, NMAX + 1):
            for h in range(0, n + 1):
                m = n - h
                xm = seed[m]
                for r in sorted({0, -1, 1, n // 2}):
                    if r < -n or r > n:
                        continue
                    N = max(0, n + r - 2 * h - 1)
                    if m == 0:
                        ancestors = [xm]
                    else:
                        free = [i for i in range(-m + 1, r - h) if i <= m - 1]
                        base = xm & ~sum(1 << (OFF + i) for i in free)
                        ancestors = []
                        for mask in range(1 << len(free)):
                            z = base
                            for j, i in enumerate(free):
                                if (mask >> j) & 1:
                                    z |= 1 << (OFF + i)
                            ancestors.append(z)
                    rows = []
                    for z in ancestors:
                        y = z
                        for _ in range(h):
                            y = F(y)
                        assert endpoints(y) == (-n, n), (rule, n, h, r)
                        assert (y >> (OFF + r)) == (seed[n] >> (OFF + r)), (rule, n, h, r)
                        rows.append(y)
                    if len(set(rows)) != len(rows) or len(rows) != (1 << N):
                        count_ok = False
                        fails.append(("count", n, h, r, len(set(rows)), 1 << N))
                    # bijection onto column-r futures
                    futs = []
                    traj = []
                    for y in rows:
                        w = y
                        col_r, col_r1 = [], [bit(y, r + 1)]
                        for _ in range(N + 1):
                            w = F(w)
                            col_r.append(bit(w, r))
                            col_r1.append(bit(w, r + 1))
                        futs.append(tuple(col_r[:N]))
                        traj.append((tuple(col_r), tuple(col_r1)))
                    if len(set(futs)) != (1 << N):
                        bij_ok = False
                        fails.append(("bijection", n, h, r, len(set(futs)), 1 << N))
                    checked += 1
                    if r == 0:
                        for k in range(0, N + 1):
                            cls = {}
                            for c0, c1 in traj:
                                cls.setdefault(c0[:k], []).append(c1[: k + 1])
                            if len(cls) != (1 << k):
                                blind_ok = False
                            for key, members in cls.items():
                                if len(members) != (1 << (N - k)) or len(set(members)) != 1:
                                    blind_ok = False
                                    fails.append(("blind", n, h, k, "".join(map(str, key)), len(members), len(set(members))))
                                blind_checked += 1
                if h == n // 2 - 1 and h >= 0:
                    # sharpness at r = 0: some member with exactly h finite predecessors
                    m = n - h
                    free = [i for i in range(-m + 1, -h)]
                    base = seed[m] & ~sum(1 << (OFF + i) for i in free)
                    found = False
                    for mask in range(1 << len(free)):
                        z = base
                        for j, i in enumerate(free):
                            if (mask >> j) & 1:
                                z |= 1 << (OFF + i)
                        if z != seed[m] and not has_finite_predecessor(z, rule, m):
                            found = True
                            break
                    if not found:
                        sharp_ok = False
                        fails.append(("sharpness", n, h))
        # control of the predecessor test: the actual seed rows have predecessors, the singleton has none
        pred_ctrl = all(has_finite_predecessor(seed[t], rule, t) for t in range(1, 8)) and not has_finite_predecessor(seed[0], rule, 0)
        out["rules"][rule] = {
            "endpoints_move_by_one": ep_ok, "count_ok": count_ok, "bijection_ok": bij_ok,
            "A1_blindness_ok": blind_ok, "sharpness_ok": sharp_ok, "predecessor_test_control": pred_ctrl,
            "fibres_checked": checked, "blind_classes_checked": blind_checked, "failures": fails[:10],
            "singleton_centre_prefix": "".join(str(bit(seed[t], 0)) for t in range(14)),
            "x1": "".join(str(bit(seed[1], i)) for i in range(-1, 2)),
        }
        print(rule, out["rules"][rule], flush=True)
    (HERE / "repeats_fibres.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
