"""Rule 210 fields in the right-edge coordinate j = t - i (bit j of row t is u(t,j)).

Rule 210: u(t+1,j) = u_j ^ (~u_(j-1) & u_(j-2))  (= Rule 90 + u_(j-1) u_(j-2)).
Newton round 2 for Rule 210: linearise the gate g(L,C,R) = L + R + C R around the
Rule 90 reference a_t = (1+X^2)^t (dg/dL = 1, dg/dC = R, dg/dR = 1 + C):
  v'_j = v_j + a_(j-2) v_(j-1) + (1 + a_(j-1)) v_(j-2) + a_(j-1) a_(j-2).
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "p3-newton-summary"))
from fields import rows_rule90  # noqa: E402,F401


def rows_rule210(T: int, seed: int = 1) -> list[int]:
    r = [seed]
    for _ in range(T):
        x = r[-1]
        r.append(x ^ (~(x << 1) & (x << 2)))
    return r


def rows_newton2_210(T: int) -> list[int]:
    a = rows_rule90(T)
    v = [1]
    for t in range(T):
        x, ref = v[-1], a[t]
        mask = (1 << (2 * t + 4)) - 1
        nref = ~ref & mask
        nxt = x ^ ((ref << 2) & (x << 1)) ^ (((nref << 1) | 1) & (x << 2)) ^ ((ref << 1) & (ref << 2))
        v.append(nxt & mask)
    return v


def gate(rule: int, l: int, c: int, r: int) -> int:
    return (rule >> (4 * l + 2 * c + r)) & 1


def lookup_rows(rule: int, seed: int, T: int) -> list[bytes]:
    """List-based numbered-gate simulation, inputs (u_j, u_(j-1), u_(j-2))."""
    row = [(seed >> j) & 1 for j in range(max(seed.bit_length(), 1))]
    out = [bytes(row)]
    for _ in range(T):
        p = list(row) + [0, 0]
        row = [gate(rule, p[j], p[j - 1] if j >= 1 else 0, p[j - 2] if j >= 2 else 0) for j in range(len(p))]
        out.append(bytes(row))
    return out


def literal_newton2(rule: int, ref_rule: int, T: int) -> tuple[list[bytes], list[bytes]]:
    """Newton round 2 from numbered truth-table derivatives of `rule` around the
    singleton orbit of the linear `ref_rule`; returns (v rows, reference rows)."""
    a = lookup_rows(ref_rule, 1, T)
    v = [[1]]
    for t in range(T):
        ref = list(a[t]) + [0, 0, 0]
        cur = v[-1] + [0] * (len(ref) - len(v[-1]))
        nxt = []
        for j in range(2 * t + 3):
            rr = [ref[j - k] if j - k >= 0 else 0 for k in range(3)]
            cc = [cur[j - k] if j - k >= 0 else 0 for k in range(3)]
            val = gate(rule, *rr)
            for k in range(3):
                tg = rr[:]
                tg[k] ^= 1
                val ^= (gate(rule, *tg) ^ gate(rule, *rr)) & (cc[k] ^ rr[k])
            nxt.append(val)
        v.append(nxt)
    return [bytes(x) for x in v], a


if __name__ == "__main__":
    T = 200
    for seed in (1, 0x9F3A5C71D2E4B86B):
        fast, lit = rows_rule210(T, seed), lookup_rows(210, seed, T)
        assert all(sum(b << j for j, b in enumerate(lit[t])) == fast[t] for t in range(T + 1)), seed
    v, _ = literal_newton2(210, 90, T)
    nv = rows_newton2_210(T)
    assert all(sum(b << j for j, b in enumerate(v[t])) == nv[t] for t in range(T + 1))
    r = rows_rule210(4096)
    cen = [(r[t] >> t) & 1 for t in range(4097)]
    print("fields agree to t =", T, "; Rule 210 singleton centre ones at t <= 4096:",
          [t for t, c in enumerate(cen) if c])
