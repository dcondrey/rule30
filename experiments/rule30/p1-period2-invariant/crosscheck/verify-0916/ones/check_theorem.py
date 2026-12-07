"""Referee check of sections 2.5 to 2.7: the separating rule v(m, m', c) applied
to pairs the document did not test, verified with psi_kernel.Endpoint and the
in_L1 of crosscheck/source-residuals/oracle_1m.py only.

  T1  period 16 of every |v| <= 3 suffix on the Endpoint, m <= 16*RP
      (the table 2.5 is built from residues; this is what makes it valid for all m).
  T2  the covering sets C_2, C_3 of the document give 16 distinct signatures
      (recomputed from Endpoint memberships at m = 0..15).
  T3  exhaustive: all pairs 0 <= m < m' <= NEXH, both c, rule -> exactly one member.
  T4  random: NRAND pairs m < m' <= 3000 (m != m' mod 2^18 is automatic), both c.
  T5  targeted: (m, m + k 2^a) for a = 4..11, odd k in {1, 3, 5, 7}, random m.
Exit 0 iff every check passes.

usage: check_theorem.py [NEXH=256] [NRAND=400]
"""
from __future__ import annotations

import random
import sys
import time
from itertools import product

P1 = "experiments/rule30/p1-period2-invariant"
sys.path.insert(0, P1)
sys.path.insert(0, P1 + "/crosscheck/source-residuals")
from psi_kernel import Endpoint  # noqa: E402

_argv = sys.argv
sys.argv = ["oracle_1m", "1", "1"]
import oracle_1m  # noqa: E402

sys.argv = _argv
in_L1 = oracle_1m.in_L1

NEXH = int(sys.argv[1]) if len(sys.argv) > 1 else 256
NRAND = int(sys.argv[2]) if len(sys.argv) > 2 else 400
random.seed(2018)
fails = 0
T0 = time.time()

A = {
    4: "2112", 5: "21112", 6: "212112", 7: "2111112", 8: "21111112", 9: "211111112",
    10: "2211111112", 11: "21111121112", 12: "221111111112", 13: "2111112111112",
    14: "21211111111112", 15: "211121111111112", 16: "2111211111111112",
    17: "22111111211111112",
}
C = {2: ("21", "22", "121", "122", "211", "222"), 3: ("21", "22", "121", "122", "212", "222")}


def rep(ok, msg):
    global fails
    print(("PASS " if ok else "FAIL ") + msg, flush=True)
    fails += 0 if ok else 1


def v2(n):
    a = 0
    while n % 2 == 0:
        n //= 2
        a += 1
    return a


class Ones:
    """1^m prefixes built once, incrementally; membership of 1^m v by Endpoint + oracle in_L1."""

    def __init__(self):
        self.e = Endpoint()
        self.snap = {0: self.e.clone()}
        self.cache = {}

    def base(self, m):
        while self.e.length < m:
            self.e.append(1)
            self.snap[self.e.length] = self.e.clone()
        assert self.snap[m].length == m
        return self.snap[m]

    def member(self, m, v, c):
        key = (m, v, c)
        if key not in self.cache:
            ee = self.base(m).clone()
            for ch in v:
                ee.append(int(ch))
            for cc in (2, 3):
                self.cache[(m, v, cc)] = in_L1(ee, int(v[-1]), cc)
        return self.cache[key]


O = Ones()
short = ["".join(map(str, w)) for l in range(1, 4) for w in product((1, 2), repeat=l)]

# T1: period 16 on the Endpoint for every short suffix
RP = 16
bad = None
for v in short:
    for c in (2, 3):
        for m in range(0, 16 * RP):
            if O.member(m, v, c) != O.member(m % 16, v, c):
                bad = (v, c, m)
                break
        if bad:
            break
    if bad:
        break
rep(bad is None, f"T1: f_v(m) == f_v(m mod 16) on the Endpoint for all 14 suffixes |v|<=3, both c, m < {16 * RP}; first failure {bad}")

# T2: covering sets give 16 distinct signatures
sig = {}
for c in (2, 3):
    sig[c] = {r: tuple(O.member(r, v, c) for v in C[c]) for r in range(16)}
    rep(len(set(sig[c].values())) == 16, f"T2: C_{c} = {C[c]} gives {len(set(sig[c].values()))} distinct residue signatures")
    for r in range(16):
        print(f"      c={c} r={r:2d} {''.join(map(str, sig[c][r]))}")


def rule(m, m2, c):
    a = v2(m2 - m)
    if a <= 3:
        r, r2 = m % 16, m2 % 16
        for v in C[c]:
            if sig[c][r][C[c].index(v)] != sig[c][r2][C[c].index(v)]:
                return v
        raise AssertionError((m, m2, c))
    if a > 17:
        raise AssertionError("m == m' mod 2^18")
    return A[a]


def check_pair(m, m2, c):
    v = rule(m, m2, c)
    x, y = O.member(m, v, c), O.member(m2, v, c)
    return v, x, y, (x != y)


# T3 exhaustive
t = time.time()
bad = None
n = 0
usage = {}
for m in range(0, NEXH + 1):
    for m2 in range(m + 1, NEXH + 1):
        for c in (2, 3):
            v, x, y, ok = check_pair(m, m2, c)
            n += 1
            usage[v] = usage.get(v, 0) + 1
            if not ok:
                bad = (m, m2, c, v, x, y)
                break
        if bad:
            break
    if bad:
        break
rep(bad is None, f"T3: all {n} (m, m', c) with 0 <= m < m' <= {NEXH} separated by v(m, m', c); first failure {bad}; t={time.time() - t:.1f}s")
print("      usage: " + ", ".join(f"{v}:{k}" for v, k in sorted(usage.items(), key=lambda kv: (len(kv[0]), kv[0]))))

# T4 random pairs to 3000
t = time.time()
bad = None
levels = {}
pairs = []
for _ in range(NRAND):
    m2 = random.randint(2, 3000)
    m = random.randint(0, m2 - 1)
    pairs.append((m, m2))
for m, m2 in sorted(pairs):
    for c in (2, 3):
        v, x, y, ok = check_pair(m, m2, c)
        a = v2(m2 - m)
        levels[a] = levels.get(a, 0) + 1
        if not ok:
            bad = (m, m2, c, v, x, y)
            break
    if bad:
        break
rep(bad is None, f"T4: {NRAND} random pairs m < m' <= 3000, both c, separated by the rule; levels hit {dict(sorted(levels.items()))}; first failure {bad}; t={time.time() - t:.1f}s")

# T5 targeted odd multiples of 2^a
t = time.time()
bad = None
n = 0
for a in range(4, 12):
    for k in (1, 3, 5, 7):
        for _ in range(3):
            m = random.randint(0, max(0, 3000 - k * 2 ** a))
            m2 = m + k * 2 ** a
            if m2 > 3000:
                continue
            for c in (2, 3):
                v, x, y, ok = check_pair(m, m2, c)
                n += 1
                if v != A[a]:
                    bad = ("rule picked", m, m2, c, v)
                    break
                if not ok:
                    bad = (m, m2, c, v, x, y)
                    break
            if bad:
                break
        if bad:
            break
    if bad:
        break
rep(bad is None, f"T5: {n} targeted (m, m + k 2^a), a = 4..11, odd k <= 7, m' <= 3000, both c; first failure {bad}; t={time.time() - t:.1f}s")

print(f"check_theorem: {fails} failures, elapsed {time.time() - T0:.1f}s")
sys.exit(1 if fails else 0)
