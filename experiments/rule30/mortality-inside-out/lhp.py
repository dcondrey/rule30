"""Shared primitives for the driven left half-plane LHP(L, w).

Cells x_j(t), j <= -1; column 0 is the drive x_0(t) = w(t) (periodic word, phase f: w(t) = word[(t+f) % p]).
Rule 30: x_j(t+1) = x_(j-1)(t) XOR (x_j(t) OR x_(j+1)(t)).
Arrays: column index i <-> position -(i+1), so col 0 = x_(-1). A row of width N has cols 0..N-1 with col N-1 = 1.
Pin (one-time check): whenever w(t) = 1, x_(-1)(t) must equal 1 XOR w(t+1).
"""
import numpy as np

def drive(word, phase, T):
    p = len(word)
    return np.array([int(word[(t + phase) % p]) for t in range(T + 2)], dtype=np.uint8)

def step(rows, wt):
    """rows: (R, N) uint8 at time t, zeros beyond col N-1. Returns (R, N+1) at time t+1 (Lemma E: new col N = 1
    when col N-1 = 1 for every row; here rows may have leading zeros, so compute honestly)."""
    R, N = rows.shape
    x = np.zeros((R, N + 2), dtype=np.uint8)          # x[:, 1+i] = col i; x[:, 0] = drive; x[:, N+1] = 0
    x[:, 1:N + 1] = rows
    x[:, 0] = wt
    # new col i = x[i+1] ^ (x[i] | x[i-1])  with x[i] meaning col i -> array index i+1
    left = x[:, 2:N + 2]            # col i+1 for i = 0..N-1  (index i+2) ... need N+1 outputs
    new = np.empty((R, N + 1), dtype=np.uint8)
    xi = x[:, 1:N + 2]              # col i for i = 0..N
    xim1 = x[:, 0:N + 1]            # col i-1 for i = 0..N (col -1 = drive)
    xip1 = np.zeros((R, N + 1), dtype=np.uint8); xip1[:, :N] = x[:, 2:N + 2]  # col i+1, zero at i = N
    new[:] = xip1 ^ (xi | xim1)
    return new

def pin_value(w, t):
    return 1 ^ int(w[t + 1])

def lifetimes(seeds, word, phase, Tmax):
    """Time of the first failed one-time check for each seed row (or -1 if alive at Tmax)."""
    w = drive(word, phase, Tmax)
    rows = seeds.copy(); R = rows.shape[0]
    death = np.full(R, -1, dtype=np.int64); alive = np.ones(R, dtype=bool)
    for t in range(Tmax):
        if w[t] == 1:
            bad = alive & (rows[:, 0] != pin_value(w, t))
            death[bad] = t; alive &= ~bad
            if not alive.any(): break
        rows = step(rows, int(w[t]))
    return death
