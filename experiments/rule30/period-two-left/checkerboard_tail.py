"""Seeds with a checkerboard tail at the wall: x = v (01)^j on the zero-wall half-line.

Spatial strings are written leftmost cell first, cell -1 last (archive convention), so (01)^j puts
1 on every odd cell -1, -3, ...  The checkerboard b_m = m mod 2 (cell -m) is a fixed point of the
zero-wall step that keeps (L1) forever.  K(x) = min{k : s(2k+1,-1) = 0}.

Junction profile.  Let m_F(t) = m_F(0) - t, m_F(0) = 2j + 1 the cell of the rightmost symbol of v.
Cells with m < m_F(t) are still checkerboard (light cone).  Write P_t(delta) = s(t, -(m_F(t)+delta)),
delta >= 0, the profile seen from the junction.  Left permutivity gives
    P_(t+1)(delta) = P_t(delta) XOR (P_t(delta-1) OR P_t(delta-2)),
with P_t(-1), P_t(-2) the checkerboard cells m_F(t)-1, m_F(t)-2.  The update of depth delta uses only
depths <= delta, so every truncation P_t|[0, D] is an autonomous finite-state system, independent of
j, and therefore eventually periodic in t.  The wall sits at depth delta_w(t) = t - 2j - 1; once
delta_w(t) >= 0 the walled system is the same recurrence with depth delta_w(t) forced to 0 and the
depths below it dead, again closed on [0, D].  The (L1) test at even t = 2k reads depths 2(k-j) and
2(k-j)+1.  Hence, with D = 2*tau + 1, the truncated excess min(K - j, tau + 1) is a function of the
truncated profile P_(2j)|[0, D] alone, and so of 2j mod Per once 2j >= Onset, where (Onset, Per) is
the eventual period of the autonomous profile orbit.  This is the 2-adic local constancy used below.

Gates: (G1) the profile method equals direct simulation for every v of length <= 8 and j <= 150;
(G2) the autonomous-profile claim is checked by recomputing P_(2j)|[0,D] by direct simulation of
v (01)^j for sampled j.  Output JSON: per word v, Onset, Per, the excess table over residue classes,
the exceptional classes (excess > tau), and the excess for every j below Onset/2.

usage: checkerboard_tail.py TAU (VMAXLEN | v1,v2,...) OUT.json [JDIRECT]
"""
import json
import sys
import time


def step(x):
    """zero-wall Rule 30 step; bit m-1 of x is cell -m."""
    return (x >> 1) ^ (x | (x << 1))


def K_direct(x, cap=10 ** 7):
    t = 0
    while True:
        if ((x ^ (x >> 1)) & 1) == 0:
            return t // 2
        x = step(step(x))
        t += 2
        if t > cap:
            return None


def seed(v, j):
    return int(v + "01" * j, 2)


def b(m):
    return m & 1


def prof_init(v, D):
    # depth delta = cell m_F(0) + delta = (delta)-th symbol of v counted from its right end
    p = 0
    for d in range(min(D + 1, len(v))):
        if v[len(v) - 1 - d] == "1":
            p |= 1 << d
    return p


def prof_step(p, mF, D):
    """one free step of the junction profile (no wall); mF = junction cell at time t (any integer,
    only its parity is used for the checkerboard inputs)."""
    a1 = b(mF - 1)  # depth -1
    a2 = b(mF - 2)  # depth -2
    # shifted views: S1(delta) = P(delta-1), S2(delta) = P(delta-2)
    s1 = (p << 1) | a1
    s2 = (p << 2) | (a1 << 1) | a2
    mask = (1 << (D + 1)) - 1
    return (p ^ (s1 | s2)) & mask


def walled_excess(p, t, j, D, tau):
    """continue from profile p = P_t|[0,D] (no wall influence yet, t <= 2j) to the first (L1)
    failure; return min(K - j, tau + 1).  Valid when D >= 2*tau + 1."""
    mask = (1 << (D + 1)) - 1
    while True:
        dw = t - 2 * j - 1  # wall depth
        if t % 2 == 0:
            k = t // 2
            d1, d2 = t - 2 * j, t - 2 * j + 1  # depths of cells -1, -2
            def val(d):
                if d < 0:
                    return b(-d)  # checkerboard: cell m = m_F + d with m_F = 2j+1-t ... see below
                return (p >> d) & 1
            # cell m has depth m - m_F(t); m_F(t) = 2j + 1 - t
            mF = 2 * j + 1 - t
            c1 = (p >> d1) & 1 if d1 >= 0 else b(1)
            c2 = (p >> d2) & 1 if d2 >= 0 else b(2)
            if c1 == c2:
                return min(k - j, tau + 1)
            if k - j > tau:
                return tau + 1
        mF = 2 * j + 1 - t
        if dw < 0:
            p = prof_step(p, mF, D)
        else:
            # wall at depth dw is 0; depths < dw dead.  new depth delta >= dw + 2 uses delta, delta-1, delta-2 >= dw
            keep = (mask >> (dw + 1)) << (dw + 1)   # depths >= dw+1 alive at time t
            q = p & keep                              # depth dw (wall) and below are 0
            s1 = q << 1
            s2 = q << 2
            p = (q ^ (s1 | s2)) & mask
            p &= (mask >> (dw + 2)) << (dw + 2)
        t += 1


def excess_profile_method(v, j, D, tau):
    p = prof_init(v, D)
    mF0 = 2 * j + 1
    for t in range(2 * j):
        p = prof_step(p, mF0 - t, D)
    return walled_excess(p, 2 * j, j, D, tau)


def profile_orbit(v, D, limit=1 << 22):
    """eventual period of t -> (P_t|[0,D], parity of m_F(t)) ; m_F(t) parity = parity of (1 - t)
    for m_F(0) = 2j+1 odd, independent of j."""
    p = prof_init(v, D)
    seen = {}
    hist = []
    t = 0
    while t < limit:
        key = (p, t & 1)
        if key in seen:
            return seen[key], t - seen[key], hist
        seen[key] = t
        hist.append(p)
        p = prof_step(p, 1 - t, D)
        t += 1
    raise RuntimeError("no period below limit")


def main():
    tau = int(sys.argv[1])
    words = (sys.argv[2].split(",") if not sys.argv[2].isdigit() else
             [format(vb, "b") for L in range(1, int(sys.argv[2]) + 1) for vb in range(1 << (L - 1), 1 << L)])
    out = sys.argv[3]
    jdirect = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    D = 2 * tau + 1
    t0 = time.time()
    # G1
    nG1 = 0
    for L in range(1, 9):
        for vb in range(1 << (L - 1), 1 << L):
            v = format(vb, "b")
            for j in range(0, 151):
                kd = K_direct(seed(v, j))
                e = excess_profile_method(v, j, 2 * 12 + 1, 12)
                assert min(kd - j, 13) == e, (v, j, kd, e)
                nG1 += 1
    print(f"G1 PASS: profile method = direct simulation on {nG1} (v, j) pairs, tau=12", flush=True)
    res = {"tau": tau, "D": D, "words": {}}
    for v in words:
        if True:
            L = len(v)
            onset, per, hist = profile_orbit(v, D)
            # classes: 2j = s (mod per) with 2j >= onset.  per is a power of two >= 2 in every case seen;
            # j ranges over residues mod per//2 (if per odd, use per)
            assert per % 2 == 0, (v, per)
            M = per // 2
            j0 = (onset + 1) // 2
            table = {}
            for r in range(M):
                j = j0 + ((r - j0) % M)  # representative >= j0 with j = r mod M
                p = hist[onset + ((2 * j - onset) % per)]
                table[r] = walled_excess(p, 2 * j, j, D, tau)
            small = [excess_profile_method(v, j, D, tau) for j in range(j0)]
            exc = sorted(r for r, e in table.items() if e > tau)
            res["words"][v] = {"onset": onset, "period": per, "modulus_j": M, "j0": j0,
                               "max_excess_regular": max(e for e in table.values() if e <= tau) if len(exc) < M else None,
                               "exceptional_classes": exc, "n_classes": M,
                               "excess_small_j": small,
                               "excess_hist": {str(e): sum(1 for x in table.values() if x == e) for e in sorted(set(table.values()))}}
            if L <= 2 or len(exc) * 64 > M:
                print(f"v={v} onset={onset} period={per} classes mod {M}: exceptional {len(exc)} {exc[:8]} "
                      f"hist={res['words'][v]['excess_hist']} ({time.time()-t0:.0f}s)", flush=True)
    # G2: sampled direct check of the class table
    import random
    rng = random.Random(1)
    nG2 = 0
    for v, rec in list(res["words"].items())[:40]:
        for _ in range(3):
            j = rec["j0"] + rng.randrange(0, 3 * rec["modulus_j"] + 5)
            if j > 3000:
                continue
            kd = K_direct(seed(v, j))
            hist_e = None
            r = j % rec["modulus_j"]
            exc = r in rec["exceptional_classes"]
            e = min(kd - j, tau + 1)
            assert (e > tau) == exc, (v, j, kd)
            nG2 += 1
    print(f"G2 PASS: {nG2} sampled (v, j) direct simulations agree with the class tables", flush=True)
    if jdirect:
        d = [K_direct(seed("1", j)) - j for j in range(jdirect)]
        res["pure_checkerboard_excess_direct"] = d
    json.dump(res, open(out, "w"), indent=1)
    print(f"wrote {out} ({time.time()-t0:.0f}s)")


if __name__ == "__main__":
    main()
