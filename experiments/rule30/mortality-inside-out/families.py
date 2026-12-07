"""Structured seed families against the counting law (lens F).

Counting law (r30-ldf-counting-law-bounded-deviation): a width-W seed passes at most W + C one-time checks, C ~ 6,
so its death time is at most about (W + C)/d CA steps, d = ones density of the drive. A family with death time
growing faster than W/d refutes it.
Families: FP1 = truncation of the pin-invariant fixed point ...0101 (x_(-1) = 1, x_(-j) = j mod 2), odd widths;
FP0 = truncation of ...1010 (x_(-1) = 0), even widths; completions of periodic free sequences h (the pinned
infinite rows of the drive, computed by the sideways completion), truncated at every width where the completed
row has a 1; and random completions as the control. Writes families.json.
"""
import json, sys
import numpy as np
from lhp import drive, step, pin_value, lifetimes

def completion(word, phase, h, depth):
    """Time-0 row L(1..depth) of the pinned left half-plane whose column -1 is pinned at one-times and equals h
    at successive zero-times. Built column by column by left permutivity (anti-diagonal recursion)."""
    T = depth + 2
    w = drive(word, phase, T + 2)
    l = np.zeros(T + 1, dtype=np.uint8); hi = 0
    for t in range(T + 1):
        if w[t] == 1: l[t] = pin_value(w, t)
        else: l[t] = h[hi % len(h)]; hi += 1
    cols = [w[:T + 1].copy(), l]          # cols[k][t] = x_(-k)(t); cols[0] = drive
    for k in range(1, depth):
        a, b = cols[k - 1], cols[k]       # x_(-k-1)(t) = x_(-k)(t+1) XOR (x_(-k)(t) OR x_(-k+1)(t))
        c = np.zeros(len(b) - 1, dtype=np.uint8)
        c[:] = b[1:] ^ (b[:-1] | a[:len(b) - 1])
        cols.append(c)
    return np.array([cols[k][0] for k in range(1, depth + 1)], dtype=np.uint8)   # L(1..depth)

def run_family(word, phase, name, rows_by_W, Tcap):
    res = {}
    for W, row in rows_by_W.items():
        d = lifetimes(row[None, :], word, phase, Tcap)[0]
        res[W] = int(d)
    return res

def main():
    Wmax = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    out = {}
    drives = [("01", 0), ("01", 1), ("011", 0), ("011", 1), ("011", 2), ("001", 0), ("001", 1), ("001", 2), ("0111", 0), ("0001", 0)]
    for word, f in drives:
        key = f"{word}@{f}"; dens = word.count("1") / len(word); out[key] = {}
        Tcap = int(3 * Wmax / dens) + 200
        fam = {}
        fp1 = {W: np.array([(i + 1) % 2 for i in range(W)], dtype=np.uint8) for W in range(3, Wmax + 1, 2)}   # col i = x_(-(i+1)); x_(-j)=1 for j odd
        fp0 = {W: np.array([i % 2 for i in range(W)], dtype=np.uint8) for W in range(2, Wmax + 1, 2)}
        fam["FP1"] = run_family(word, f, "FP1", fp1, Tcap)
        fam["FP0"] = run_family(word, f, "FP0", fp0, Tcap)
        rng = np.random.default_rng(7)
        hs = {"h=0": [0], "h=1": [1], "h=01": [0, 1], "h=001": [0, 0, 1], "h=011": [0, 1, 1], "h=0001": [0, 0, 0, 1],
              "h=0111": [0, 1, 1, 1], "h=00101": [0, 0, 1, 0, 1], "h=random": list(rng.integers(0, 2, size=4000))}
        for hname, h in hs.items():
            L = completion(word, f, h, Wmax + 2)
            rows = {}
            for W in range(2, Wmax + 1):
                if L[W - 1] == 1: rows[W] = L[:W].copy()
            fam[hname] = run_family(word, f, hname, rows, Tcap)
        out[key] = fam
        for fname, res in fam.items():
            Ws = sorted(res); if_alive = [W for W in Ws if res[W] < 0]
            slope = np.polyfit(Ws, [res[W] for W in Ws], 1)[0] if len(Ws) > 3 and not if_alive else float('nan')
            tail = [(W, res[W]) for W in Ws[-5:]]
            excess = max((res[W] - W / dens) for W in Ws if res[W] >= 0) if not if_alive else float('nan')
            print(f"{key} {fname:10s} n={len(Ws):3d} death/W slope {slope:.3f} (law allows <= {1/dens:.2f}) max(death - W/d) = {excess:.1f} tail {tail}", flush=True)
    json.dump({k: {fn: {int(W): v for W, v in r.items()} for fn, r in fam.items()} for k, fam in out.items()}, open("families.json", "w"))

if __name__ == "__main__":
    main()
