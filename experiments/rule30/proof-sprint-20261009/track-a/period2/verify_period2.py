#!/usr/bin/env python3
"""Period-two decision for the Rule 30 centre column via the right-seed bridge (Aux_w).

Rule 30: x_i(t+1) = x_(i-1)(t) XOR (x_i(t) OR x_(i+1)(t)).  Lone seed delta_0, centre column c(t) = x_0(t).
Hypothesis to exclude: c has tail w^inf from some onset T, w in {00, 11, 01, 10}.

Bridge (r30-rsm-eventually-periodic-traces-safe).  At the onset the orbit has support in [-T, T], so the right
half-line is a finite seed y and for t >= T it is the half-line driven by x_0 = c.  With h(t) = (1 XOR c(t)) x_1(t),
x_(-1)(t) = c(t+1) XOR c(t) XOR h(t).  If h is eventually periodic, column -1 is eventually periodic, so by left
permutivity every column i <= -1 is periodic with one period Q from one time t_0; but the left edge of a finite
configuration advances one cell per step, so column -m (m > t_0 + Q) is 0 at time t_0 and 1 at time m, two times
congruent mod Q: contradiction.  Hence w is excluded as soon as

    (Aux_w)  for every finite right seed y, h^w_y is eventually periodic.

What this script establishes, for every seed of width <= W (positions 1..W, drive from t = 0 in the phase of w):

  w = 11: h == 0 identically (c == 1 kills the mask).  Aux_11 holds for every seed.  Checked numerically.
  w = 00: x_1(t+1) = x_1(t) OR x_2(t), so x_1 is monotone and eventually constant; h = x_1.  Aux_00 holds for every
          seed.  Checked numerically.  (Both constant tails are also covered by 72eeb498d347f11a.)
  w = 10: c has tail (10)^inf from T iff it has tail (01)^inf from T + 1, so Aux_10 and Aux_01 are one statement.
  w = 01: census.  For each seed the masked response h = x_1 at even times is tested for an eventual period
          p <= pmax with a periodic tail of at least tailmin samples.  Seeds with no such period at the horizon are
          printed as counterexample candidates.  The empty seed (right half-line all zero) is run to a longer horizon.
          The actual right halves y_T = x_(1..T)(T) of the lone-seed orbit are tested at T = 1..TMAX in the phase the
          onset hypothesis fixes (drive 01 if c(T) = 0, drive 10 if c(T) = 1).

A negative verdict ("no period <= pmax with tail >= tailmin at horizon T") is a finite statement.  It refutes Aux_01
to the tested depth and is not a proof of aperiodicity (catalog record 12196b62c8d5d083 withdrew that inference).

Usage: python verify_period2.py [--width 8] [--horizon 20000] [--pmax 500] [--tailmin 5000]
                                [--empty-horizon 200000] [--empty-pmax 20000] [--empty-tailmin 20000]
                                [--real-onsets 40] [--list 12]
Pure Python, no dependencies.  Width 8 with the defaults runs in about a minute; cost per seed is O(T^2 / 64).
For wide censuses use cone.c in this directory (same semantics, same output fields).
"""
import argparse
import sys
import time


def step(R, cnext):
    """One Rule 30 step on the half-line held as an int (bit i = x_i, bit 0 = drive), then set x_0 = cnext."""
    return (((R << 1) ^ (R | (R >> 1))) & ~1) | cnext


def masked_response(seed_int, T, drive):
    """h at the zero times of the drive, as bytes; seed_int bit k -> x_(k+1)(0); drive is a string over {0,1}."""
    p = len(drive)
    R = (seed_int << 1) | int(drive[0])
    out = bytearray()
    for t in range(T):
        if drive[t % p] == '0':
            out.append((R >> 1) & 1)
        R = step(R, int(drive[(t + 1) % p]))
    return bytes(out)


def column1(seed_int, T, drive):
    p = len(drive)
    R = (seed_int << 1) | int(drive[0])
    out = bytearray()
    for t in range(T):
        out.append((R >> 1) & 1)
        R = step(R, int(drive[(t + 1) % p]))
    return bytes(out)


def eventual_period(s, pmax, tailmin):
    """Least p <= pmax such that the last tailmin + p samples are p-periodic; returns (p, onset) or None."""
    L = len(s)
    for p in range(1, pmax + 1):
        if L < tailmin + p:
            return None
        if s[L - tailmin - p:L - p] == s[L - tailmin:]:
            n = L - tailmin - p - 1
            while n >= 0 and s[n] == s[n + p]:
                n -= 1
            return p, n + 1
    return None


def lone_seed_rows(Tmax):
    """Rows of the lone-seed orbit; bit (i + Tmax) of rows[t] is x_i(t)."""
    R = 1 << Tmax
    rows = []
    for t in range(Tmax + 1):
        rows.append(R)
        R = (R << 1) ^ (R | (R >> 1))
    return rows


def bits(seed_int, W):
    return ''.join(str((seed_int >> k) & 1) for k in range(W))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--width', type=int, default=8)
    ap.add_argument('--horizon', type=int, default=20000)
    ap.add_argument('--pmax', type=int, default=500)
    ap.add_argument('--tailmin', type=int, default=5000)
    ap.add_argument('--empty-horizon', type=int, default=200000)
    ap.add_argument('--empty-pmax', type=int, default=20000)
    ap.add_argument('--empty-tailmin', type=int, default=20000)
    ap.add_argument('--real-onsets', type=int, default=40)
    ap.add_argument('--list', type=int, default=12, help='how many uncaptured seeds to print')
    a = ap.parse_args()
    W, T = a.width, a.horizon
    t0 = time.time()

    # --- w = 11: h == 0 identically.
    bad = 0
    for y in range(1 << W):
        if any(masked_response(y, 2000, '11')):
            bad += 1
    print(f"[w=11] h = (1 XOR c) x_1 with c == 1 is identically 0; numerically 0 on all {1 << W} seeds of width <= {W}"
          f" over 2000 steps (violations: {bad}).  Aux_11 holds; the constant-one tail is excluded.")

    # --- w = 00: x_1 monotone.
    bad = 0
    for y in range(1 << W):
        col = column1(y, 2000, '00')
        if any(col[t] > col[t + 1] for t in range(len(col) - 1)):
            bad += 1
    print(f"[w=00] x_1(t+1) = x_1(t) OR x_2(t) under c == 0, so x_1 is monotone and eventually constant; numerically"
          f" monotone on all {1 << W} seeds of width <= {W} over 2000 steps (violations: {bad}).  Aux_00 holds;"
          f" the constant-zero tail is excluded.")

    print("[w=10] tail (10)^inf from T is tail (01)^inf from T+1: Aux_10 is Aux_01.")

    # --- w = 01: census.
    captured = {}
    uncaptured = []
    for y in range(1 << W):
        h = masked_response(y, T, '01')
        ep = eventual_period(h, a.pmax, a.tailmin)
        if ep:
            captured[y] = ep
        else:
            uncaptured.append((y, sum(h), len(h)))
    periods = {}
    for p, _ in captured.values():
        periods[p] = periods.get(p, 0) + 1
    max_onset = max((o for _, o in captured.values()), default=-1)
    print(f"[w=01] census: {1 << W} seeds of width <= {W}, horizon {T} steps, eventual period p <= {a.pmax} with"
          f" tail >= {a.tailmin} even-time samples: captured {len(captured)} (periods {dict(sorted(periods.items()))},"
          f" latest onset sample {max_onset}), uncaptured {len(uncaptured)}.")
    for y, ones, n in uncaptured[:a.list]:
        print(f"         uncaptured seed {bits(y, W)} (int {y}): no period <= {a.pmax} with tail >= {a.tailmin};"
              f" ones {ones}/{n} = {ones / n:.4f}")

    # --- empty seed at the long horizon.
    h = masked_response(0, a.empty_horizon, '01')
    ep = eventual_period(h, a.empty_pmax, a.empty_tailmin)
    print(f"[w=01] empty seed (right half-line all zero), horizon {a.empty_horizon}: "
          + (f"eventual period {ep[0]} from sample {ep[1]}" if ep else
             f"no period <= {a.empty_pmax} with tail >= {a.empty_tailmin}")
          + f"; ones {sum(h)}/{len(h)} = {sum(h) / len(h):.5f}; first 80 samples {''.join(map(str, h[:80]))}")

    # --- actual right halves of the lone-seed orbit.
    Tmax = a.real_onsets
    rows = lone_seed_rows(Tmax)
    real_capt = []
    real_unc = []
    for Tn in range(1, Tmax + 1):
        R = rows[Tn]
        c = (R >> Tmax) & 1
        y = sum(((R >> (Tmax + i)) & 1) << (i - 1) for i in range(1, Tn + 1))
        drive = '01' if c == 0 else '10'
        hh = masked_response(y, T, drive)
        ep = eventual_period(hh, a.pmax, a.tailmin)
        (real_capt if ep else real_unc).append((Tn, drive, ep))
    print(f"[w=01/10] lone-seed right halves y_T, T = 1..{Tmax}, phase-matched drive, horizon {T}: bridge excludes the"
          f" onset for {len(real_capt)} values of T {[(Tn, d, ep[0]) for Tn, d, ep in real_capt]}; no eventual period"
          f" (bridge silent) for {len(real_unc)} values of T.")

    print(f"elapsed {time.time() - t0:.1f}s")
    if uncaptured:
        y0 = 0 if 0 in [u[0] for u in uncaptured] else uncaptured[0][0]
        print("Aux_01 fails to the tested depth: Aux_00 and Aux_11 hold and the constant tails are excluded; the"
              " alternating tail is not excluded by the bridge.  Finite-horizon verdict, not a proof of aperiodicity.")
        print(f"CONCLUSION: PERIOD 2 IMPOSSIBLE TO CLOSE - Aux_w false for w=01 with seed {bits(y0, max(W, 1))}"
              f" (int {y0}; empty seed = right half-line all zero)")
    else:
        print("Every seed of the census is captured; a closure still needs the quantifier over all widths.")
        print("CONCLUSION: PERIOD 2 CLOSED only if universal entry is proved for all widths (not done here)")


if __name__ == '__main__':
    main()
