"""The ordered wedge of the lone-seed Rule 30 cone, and its glide symmetry.

Every measurement in `docs/rule30/RESULTS-ordered-wedge-glide.md` is produced
here.  Two independent code paths compute the same object:

  * `cone()`      the plain Rule 30 update in (t,x) coordinates;
  * `left_band()` the same dynamics rewritten in the left-moving frame
                  L_j[t] = s(t,-t+j) = L_{j-2}[t-1] XOR (L_{j-1}[t-1] OR L_j[t-1]),
                  which needs only a band of width jmax+1 and so reaches large j.

The right-moving frame R_j[t] = s(t,t-j) = R_j[t-1] XOR (R_{j-1}[t-1] OR
R_{j-2}[t-1]) is the E_j of `docs/rule30/RESULTS-diagonal-periodicity.md`, kept
here as the contrasting side.

Reported "period p" always means: p-periodic on a tail of length at least
max(8p, MINTAIL) of the computed window, least such p up to PCAP.  It is a
statement about the computed window, never about all time.

Run: uv run --with numpy python ordered_wedge.py [T]
"""

from __future__ import annotations

import sys

import numpy as np

PCAP = 4096
MINTAIL = 4000
GLIDE = 16


def cone(T: int, rule: int = 30) -> tuple[np.ndarray, int]:
    """Full cone of the lone seed; returns (grid, index of x = 0)."""
    g = np.zeros((T + 1, 2 * T + 3), dtype=np.uint8)
    z = T + 1
    g[0, z] = 1
    for t in range(1, T + 1):
        a, b, c = g[t - 1, :-2], g[t - 1, 1:-1], g[t - 1, 2:]
        g[t, 1:-1] = (a ^ (b | c)) if rule == 30 else (a ^ c)
    return g, z


def left_band(jmax: int, T: int, rule: int = 30, keep=None) -> np.ndarray:
    """Left-frame traces L_j[t] for j in `keep` (default: all j <= jmax)."""
    idx = np.arange(jmax + 1) if keep is None else np.asarray(keep)
    out = np.zeros((T + 1, idx.size), dtype=np.uint8)
    row = np.zeros(jmax + 1, dtype=np.uint8)
    row[0] = 1
    out[0] = row[idx]
    m1 = np.zeros_like(row)
    m2 = np.zeros_like(row)
    for t in range(1, T + 1):
        m1[1:] = row[:-1]
        m2[2:] = row[:-2]
        row = (m2 ^ (m1 | row)) if rule == 30 else (m2 ^ row)
        out[t] = row[idx]
    return out


def right_band(jmax: int, T: int, keep=None) -> np.ndarray:
    idx = np.arange(jmax + 1) if keep is None else np.asarray(keep)
    out = np.zeros((T + 1, idx.size), dtype=np.uint8)
    row = np.zeros(jmax + 1, dtype=np.uint8)
    row[0] = 1
    out[0] = row[idx]
    m1 = np.zeros_like(row)
    m2 = np.zeros_like(row)
    for t in range(1, T + 1):
        m1[1:] = row[:-1]
        m2[2:] = row[:-2]
        row = row ^ (m1 | m2)
        out[t] = row[idx]
    return out


def eventual_period(seq, pcap: int = PCAP, mintail: int = MINTAIL):
    """(p, d): least p with `seq` p-periodic on a tail of length >= max(8p, mintail).

    The tail must also be at least half the sequence.  Without that, a long
    constant run inside a long-period sequence reports as p = 1 — which is how
    the rule 90 control, whose left frame has period exactly j, would otherwise
    be misread as bounded-period.
    """
    n = len(seq)
    for p in range(1, pcap + 1):
        need = max(8 * p, mintail)
        if n < need:
            return None
        nz = np.nonzero(seq[p:] != seq[:-p])[0]
        d = 0 if nz.size == 0 else int(nz[-1]) + 1
        if n - d >= need and d <= n // 2:
            return (p, d)
    return None


NKS_LEFT_DEPTHS = {2: 3, 4: 8, 8: 29, 16: 400, 32: 87867}
"""First depth at which each left-edge period occurs, NKS p. 871 (notes to
p. 27).  `L_j` is exactly Wolfram's "diagonal j cells in from the left edge",
and reproducing this table is what pins that identification."""


def first_period_depths(periods=(2, 4, 8, 16), jmax=600):
    """First j at which the left frame's minimal period is exactly `p`.

    Small `jmax` only: this keeps the whole band history.  For the period-32
    depth, which is at j = 87867, use `first_glide_break` instead.
    """
    T = 3 * jmax + 4 * MINTAIL
    hist = left_band(jmax, T)
    seen: dict[int, int] = {}
    for j in range(jmax + 1):
        r = eventual_period(hist[j:, j], pcap=64, mintail=MINTAIL)
        if r is not None and r[0] not in seen:
            seen[r[0]] = j
    return {p: seen.get(p) for p in periods}


def first_glide_break(jmax: int, T: int, glide: int = GLIDE, tail: int = MINTAIL):
    """Least j whose left-frame trace is NOT `glide`-periodic on a long tail.

    Streams the band and keeps only the last `glide` rows, so `jmax` can be
    ~10^5.  Returns (j, last_failure_time) or None if every j <= jmax is
    glide-periodic on a tail of at least `tail`.
    """
    ring = np.zeros((glide, jmax + 1), dtype=np.uint8)
    fail = np.full(jmax + 1, -1, dtype=np.int64)
    row = np.zeros(jmax + 1, dtype=np.uint8)
    row[0] = 1
    ring[0] = row
    m1 = np.zeros_like(row)
    m2 = np.zeros_like(row)
    for t in range(1, T + 1):
        m1[1:] = row[:-1]
        m2[2:] = row[:-2]
        row = m2 ^ (m1 | row)
        if t >= glide:
            np.copyto(fail, t, where=(row != ring[t % glide]))
        ring[t % glide] = row
    bad = np.nonzero(T - fail < tail)[0]
    return (int(bad[0]), int(fail[bad[0]])) if bad.size else None


def glide_wedge_edge(g, z, T, glide, t_lo=None):
    """(a, violations): the wedge edge -a = min x/t over glide violations."""
    t_lo = T // 3 if t_lo is None else t_lo
    best = None
    total = 0
    for t in range(t_lo, T - glide + 1):
        xs = np.arange(-t + glide, 0)
        if xs.size == 0:
            continue
        bad = np.nonzero(g[t + glide, z + xs - glide] != g[t, z + xs])[0]
        if bad.size:
            total += int(bad.size)
            r = xs[bad].min() / t
            if best is None or r < best:
                best = r
    return (None if best is None else -best), total


def _main(T: int) -> None:
    print(f"T = {T}, glide {GLIDE}, period cap {PCAP}, tail >= max(8p, {MINTAIL})")

    sel = [0, 16, 64, 256, 1024, 4096, 16384, 65536]
    TB = 3 * max(sel) + 4 * MINTAIL           # band horizon, independent of T
    print(f"\n[1] speed-1 frames at band horizon {TB}: diagonal j")
    print("      j |  left p | left d | d/j    |  right p")
    print("   -----+---------+--------+--------+---------")
    Lb = left_band(max(sel), TB, keep=sel)
    Rb = right_band(max(sel), TB, keep=sel)
    for k, j in enumerate(sel):
        rl = eventual_period(Lb[j:, k])
        rr = eventual_period(Rb[j:, k])
        sl = "> cap" if rl is None else f"{rl[0]}"
        sd = "" if rl is None else f"{rl[1]}"
        sj = "" if (rl is None or j == 0) else f"{rl[1] / j:.4f}"
        sr = "> cap" if rr is None else f"{rr[0]}"
        print(f"   {j:6d} | {sl:>7s} | {sd:>6s} | {sj:>6s} | {sr:>7s}")

    print("\n[2] rule 90 control, left frame")
    Lb90 = left_band(max(sel), TB, rule=90, keep=sel)
    for k, j in enumerate(sel):
        r = eventual_period(Lb90[j:, k])
        print(f"   j={j:6d}  period {'> cap' if r is None else r[0]}")

    g, z = cone(T)
    print("\n[3] wedge edge a(g) by glide length, direct (t,x) check")
    print("      g |   a(g)  | violations at x <= -0.30 t")
    print("   -----+---------+---------------------------")
    for gl in (8, 12, 15, 16, 17, 24, 32, 48, 64, 128, 256):
        a, _ = glide_wedge_edge(g, z, T, gl)
        deep = 0
        for t in range(T // 3, T - gl + 1):
            xs = np.arange(-t + gl, int(-0.30 * t) + 1)
            if xs.size:
                deep += int((g[t + gl, z + xs - gl] != g[t, z + xs]).sum())
        print(f"   {gl:5d} | {a:7.4f} | {deep}")

    print("\n[4] glide-16 violation density by x/t")
    edges = np.linspace(-1.0, 1.0, 21)
    num = np.zeros(20)
    den = np.zeros(20)
    for t in range(T // 2, T - GLIDE + 1):
        xs = np.arange(-t + GLIDE, t - GLIDE)
        v = (g[t + GLIDE, z + xs - GLIDE] != g[t, z + xs]).astype(np.int64)
        b = np.clip(np.digitize(xs / t, edges) - 1, 0, 19)
        np.add.at(num, b, v)
        np.add.at(den, b, 1)
    for i in range(20):
        if den[i]:
            print(f"   x/t [{edges[i]:+.2f},{edges[i + 1]:+.2f})  "
                  f"{num[i] / den[i]:.4f}")

    print("\n[6] NKS p.871 left-edge depths, reproduced")
    got = first_period_depths()
    for p in (2, 4, 8, 16):
        print(f"   first j with period {p:2d}: {got[p]}   "
              f"(NKS: {NKS_LEFT_DEPTHS[p]})")
    brk = first_glide_break(88200, 200000)
    print(f"   first j not 16-periodic: {brk[0] if brk else None}   "
          f"(NKS first period 32: {NKS_LEFT_DEPTHS[32]})")
    print("   => the period-16 plateau ENDS. Glide 16 is a bounded-depth")
    print("      identity, not a property of a positive-slope wedge.")

    print("\n[5] spatial period of the row-t tail inside the wedge")
    for t in (T // 2, T):
        xlo, xhi = -t + 64, int(-0.30 * t)
        seg = g[t, z + xlo: z + xhi + 1]
        q = next((q for q in range(1, seg.size // 4 + 1)
                  if np.array_equal(seg[q:], seg[:-q])), None)
        print(f"   t={t:6d}  band width {seg.size:6d}  "
              f"smallest spatial period: {q if q else 'none'}")


if __name__ == "__main__":
    _main(int(sys.argv[1]) if len(sys.argv) > 1 else 4000)
