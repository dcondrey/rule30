"""Diagonal transients in the zero-wall system itself (not the pinned system).

Zero-wall evolution of a finite seed on i <= -1 with s(t,0) = 0 for T steps; diagonal
D_d(t) = s(t, -w_L - t + d) exists for t >= d - w_L + 1 (born at the wall) or t >= 0
(d < w_L). tau_d is the least T0 from which D_d is periodic with its tail period P_d
(tail = second half of the window, at least eight periods required). Reports the slope of
tau_d against d and the regular depth at fixed times, to check that the periodic regime
of the reset chain never reaches the wall in this system either.

usage: uv run --no-project --with numpy python edge-meets-wall_transients.py [T] [DMAX]
"""
import sys
import numpy as np

T = int(sys.argv[1]) if len(sys.argv) > 1 else 4096
DMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
rng = np.random.default_rng(20260916)


def evolve(seed):
    wL = len(seed)
    width = wL + T + 2
    row = np.zeros(width, dtype=np.uint8)  # index j <-> cell -(width - j); cell 0 is index width
    row[width - wL:] = seed  # seed[0] is the leftmost cell -w_L, seed[-1] is cell -1
    hist = np.zeros((T + 1, width + 1), dtype=np.uint8)
    hist[0, :width] = row
    for t in range(T):
        r = hist[t]
        left = np.concatenate(([0], r[:-1]))
        right = np.concatenate((r[1:], [0]))
        nxt = left ^ (r | right)
        nxt[width] = 0  # the wall, cell 0
        hist[t + 1] = nxt
    return hist, width, wL


def diagonal(hist, width, wL, d):
    ts = np.arange(max(0, d - wL + 1), T + 1)
    idx = width - (wL + ts - d)
    return ts, hist[ts, idx]


def tail_period_and_tau(vals):
    n = len(vals)
    tail = vals[n // 2:]
    for P in [1, 2, 4, 8, 16, 32, 64, 128, 256]:
        if 8 * P > len(tail):
            return None, None
        if np.array_equal(tail[:-P], tail[P:]):
            break
    else:
        return None, None
    ok = vals[:-P] == vals[P:]
    bad = np.nonzero(~ok)[0]
    tau = 0 if len(bad) == 0 else int(bad[-1]) + 1
    return P, tau


def run(name, seed):
    hist, width, wL = evolve(seed)
    ds, taus, ps = [], [], []
    for d in range(0, DMAX + 1):
        ts, vals = diagonal(hist, width, wL, d)
        P, tau = tail_period_and_tau(vals)
        if P is None:
            continue
        ds.append(d)
        taus.append(int(ts[0]) + tau)
        ps.append(P)
    ds, taus, ps = np.array(ds), np.array(taus), np.array(ps)
    sel = ds >= 50
    slope = float((ds[sel] * taus[sel]).sum() / (ds[sel] ** 2).sum())
    first = {P: int(ds[ps == P].min()) for P in sorted(set(ps.tolist()))}
    reg = {}
    for t in [512, 1024, 2048]:
        good = ds[taus <= t]
        reg[t] = int(good.max()) if len(good) else 0
    print(f"{name}: w_L={wL} resolved d<= {ds.max()}, tau_d/d slope (d>=50) = {slope:.3f}, first depth per period {first}, "
          f"regular depth at t=512,1024,2048: {reg[512]},{reg[1024]},{reg[2048]} (fraction {reg[2048] / 2048:.2f}); "
          f"depth of the wall diagonal at t=2048 is {wL + 2048 - 1}")


def main():
    print(f"T={T} DMAX={DMAX}")
    run("single cell", np.array([1], dtype=np.uint8))
    for i in range(3):
        s = rng.integers(0, 2, 20).astype(np.uint8)
        s[0] = 1
        run(f"random width-20 #{i} seed={''.join(map(str, s))}", s)


if __name__ == "__main__":
    main()
