"""The quarter-wave current as a signed count of local events, checked on random finite rows.

For Rule 30, q_j = 2 x_j (x_(j+1) OR x_(j+2)) + x_(j+1) x_(j+2) and with the events

    N_j = x_j x_(j+1)               (11 at j)
    H_j = x_j (1-x_(j+1)) x_(j+2)   (101 at j)
    Z_j = x_j (1-x_(j+1)) (1-x_(j+2))  (100 at j)

one has  q_j = 2 N_j + 2 H_j + N_(j+1)  =  2 x_j - 2 Z_j + N_(j+1),  so that

    K(x) = sum_m [2N_(4m) + 2H_(4m) + N_(4m+1) - 2N_(4m+2) - 2H_(4m+2) - N_(4m+3)]        (E1)
         = 2 P_even(x) - 2 sum_m (Z_(4m) - Z_(4m+2)) + sum_m (N_(4m+1) - N_(4m+3)),      (E2)

P_even(x) = sum_m (x_(4m) - x_(4m+2)).  Cutting the weight at L = 0 mod 4 (v_j = 0 for j > L):

    x_0 - x_L = P_L(Fx) - P_L(x) + K_L(x),   P_L = sum_(1<=j<=L) v_j x_j,  K_L = sum_(0<=j<L) v_(j+1) q_j.   (C)

For the family p XOR g(q,r) the same holds with q_j = 2 x_j g(x_(j+1),x_(j+2)) - c x_(j+1) x_(j+2)
(quarter wave, g10 = 1) and the cutoff term is x_L for every g10 = 1 rule; for g10 = 0 the sixth wave
v = 0,1,1,0,-1,-1 with cutoff L = 0 mod 6 gives x_0 - x_L = P6_L(Fx) - P6_L(x) + K6_L(x).
The script checks (E1), (E2), (C) exactly on random rows for all four rules and writes event_identity.json.
"""
import json
import random
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RULES = {30: (1, 1), 150: (1, 0), 90: (0, 1), 210: (0, 0)}


def g_of(rule, q, r):
    g10, g11 = RULES[rule]
    return (q & r) * g11 + (q & (1 - r)) * g10 + ((1 - q) & r)


def step(rule, x):
    p = np.roll(x, 1)
    r = np.roll(x, -1)
    return p ^ g_of(rule, x, r)


def events(rule, x):
    x1 = np.roll(x, -1)
    x2 = np.roll(x, -2)
    N = x * x1
    G = x * g_of(rule, x1, x2)
    H = x * (1 - x1) * x2
    Z = x * (1 - x1) * (1 - x2)
    g10, g11 = RULES[rule]
    c = g11 - g10 - 1
    q = 2 * G - c * x1 * x2
    return N, G, H, Z, q


def wave(kind, n):
    base = [0, 1, 0, -1] if kind == "quarter" else [0, 1, 1, 0, -1, -1]
    return np.array([base[j % len(base)] for j in range(n)], dtype=np.int64)


def check(rule, trials, seed, L_values, origin=8, width=96):
    rng = random.Random(seed)
    n = origin + width + 16
    kind = "quarter" if RULES[rule][0] == 1 else "sixth"
    v = wave(kind, n + 2)
    per = len(v) and (4 if kind == "quarter" else 6)
    fails = {"E1": 0, "E2": 0, "K_def": 0, "full": 0, **{f"C{L}": 0 for L in L_values}}
    for _ in range(trials):
        x = np.zeros(n, dtype=np.int64)
        x[origin:origin + width] = [rng.randint(0, 1) for _ in range(width)]
        x[:origin] = [rng.randint(0, 1) for _ in range(origin)]      # left of the origin is arbitrary
        x[:2] = 0                                                   # keeps np.roll from wrapping
        x[-4:] = 0                                                  # finite support on the right
        y = step(rule, x)
        N, G, H, Z, q = events(rule, x)
        js = np.arange(n) - origin                                  # site index
        pos = js >= 0
        vj = np.where(js >= 0, v[np.clip(js, 0, None)], 0)          # v_j, zero for j <= 0
        vj1 = np.where(js >= 0, v[np.clip(js + 1, 0, None)], 0)     # v_(j+1) for j >= 0
        K = int((vj1 * q)[pos].sum())
        P = int((vj * x).sum())
        Py = int((vj * y).sum())
        # full identity
        if x[origin] != Py - P + K:
            fails["full"] += 1
        if rule == 30:
            N1 = np.roll(N, -1)
            m = js % 4
            E1 = int((2 * N + 2 * H + N1)[pos & (m == 0)].sum() - (2 * N + 2 * H + N1)[pos & (m == 2)].sum())
            if E1 != K:
                fails["E1"] += 1
            Pe = int(x[pos & (m == 0)].sum() - x[pos & (m == 2)].sum())
            E2 = 2 * Pe - 2 * int(Z[pos & (m == 0)].sum() - Z[pos & (m == 2)].sum()) \
                + int(N[pos & (m == 1)].sum() - N[pos & (m == 3)].sum())
            if E2 != K:
                fails["E2"] += 1
            if not np.array_equal(q, 2 * x * ((np.roll(x, -1) | np.roll(x, -2))) + np.roll(x, -1) * np.roll(x, -2)):
                fails["K_def"] += 1
        for L in L_values:
            cut = js <= L
            KL = int((vj1 * q)[pos & (js < L)].sum())
            PL = int((vj * x)[cut].sum())
            PLy = int((vj * y)[cut].sum())
            if x[origin] - x[origin + L] != PLy - PL + KL:
                fails[f"C{L}"] += 1
    return fails


if __name__ == "__main__":
    out = {}
    for rule in (30, 150, 90, 210):
        per = 4 if RULES[rule][0] == 1 else 6
        Ls = [per, 2 * per, 4 * per, 16 * per]
        out[rule] = {"trials": 10000, "fails": check(rule, 10000, 20260929 + rule, Ls)}
        print(rule, out[rule])
    (HERE / "event_identity.json").write_text(json.dumps(out, indent=1))
