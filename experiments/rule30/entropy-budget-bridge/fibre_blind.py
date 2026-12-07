"""Repeat-blindness of the finite-ancestry suffix fibre (r' = 0), brute force.

For 2<=n<=NMAX, 0<=h<=n, enumerate C(n,h,0) through its h-step ancestors
(endpoints [-m,m], m=n-h, tail equal to x^m on [-h,inf)). Check:
  (a) |C| = 2^Nf, Nf = max(0, n-2h-1);
  (b) the next Nf centre bits are a bijection onto {0,1}^Nf;
  (c) for every k<=Nf and every prescribed centre word w of length k the
      class has exactly 2^(Nf-k) rows and ONE common column-1 word over
      times 1..k+1 (so any repeat statistic of that word is constant on the
      class and the class size does not depend on it);
  (d) for the alternating prescriptions, list the column-1 repeat count D1
      next to the class size, to exhibit independence.
Writes fibre_blind.json.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
NMAX = 16
OFF = 64


def F(x):
    return (x << 1) ^ (x | (x >> 1))


def bit(x, i):
    return (x >> (OFF + i)) & 1


def main():
    seed = [1 << OFF]
    for _ in range(NMAX + 1):
        seed.append(F(seed[-1]))
    checked = 0
    alt_rows = []
    for n in range(2, NMAX + 1):
        for h in range(0, n + 1):
            m = n - h
            Nf = max(0, n - 2 * h - 1)
            xm = seed[m]
            if m == 0:
                ancestors = [xm]
            else:
                free = list(range(-m + 1, -h))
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
                assert y >> (OFF) == seed[n] >> OFF  # suffix on [0,inf)
                rows.append(y)
            assert len(set(rows)) == len(rows) == (1 << Nf), (n, h)
            traj = []
            for y in rows:
                cen, col1 = [], [bit(y, 1)]
                w = y
                for _ in range(Nf + 1):
                    w = F(w)
                    cen.append(bit(w, 0))
                    col1.append(bit(w, 1))
                traj.append((tuple(cen), tuple(col1)))
            assert len({t[0][:Nf] for t in traj}) == (1 << Nf)
            for k in range(0, Nf + 1):
                cls = {}
                for cen, col1 in traj:
                    cls.setdefault(cen[:k], []).append(col1[: k + 1])
                assert len(cls) == (1 << k)
                for key, members in cls.items():
                    assert len(members) == (1 << (Nf - k))
                    assert len(set(members)) == 1, (n, h, k, key)
                    checked += 1
                if Nf >= 4 and k == Nf:
                    for w in (tuple((j + a) % 2 for j in range(k)) for a in (0, 1)):
                        c1 = cls[w][0]
                        D1 = sum(c1[i] == c1[i + 1] for i in range(len(c1) - 1))
                        alt_rows.append({"n": n, "h": h, "k": k, "centre": "".join(map(str, w)),
                                         "class_size": len(cls[w]), "col1": "".join(map(str, c1)), "D_col1": D1})
    out = {
        "date": "2026-09-29",
        "NMAX": NMAX,
        "class_checks": checked,
        "alternating_examples": alt_rows,
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    (HERE / "fibre_blind.json").write_text(json.dumps(out, indent=1) + "\n")
    print(checked, len(alt_rows))
    for r in alt_rows[:12]:
        print(r)


if __name__ == "__main__":
    main()
