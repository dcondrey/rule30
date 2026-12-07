"""Uniform one-time pin across words: survivor counts of left rows under the pin, step by step.

LHP(L, c): positions <= -1, x_0(t) = c(t), x_j(t+1) = x_(j-1)(t) XOR (x_j(t) OR x_(j+1)(t)).
One-time pin: whenever c(t) = 1, column -1 must equal 1 XOR c(t+1). For every left row L of
width exactly W (leftmost one at -W), impose the pin constraint by constraint and record the
number of survivors after each one-time. Reports, per word and W: the last surviving one-time
T_pin, the counting bound (first one-time index n with n >= W, i.e. #one-times = W), and whether
every constraint cut the survivors exactly in half while survivors > 1 (exact halving).
Bit-sliced: one uint64 lane per 64 rows. Writes pin_halving.json.
"""
import json, sys
import numpy as np
U = np.uint64; ALL = U(0xFFFFFFFFFFFFFFFF)

def necklaces(p):
    out = []
    for n in range(1, 1 << p):
        w = format(n, f"0{p}b")
        rots = {w[i:] + w[:i] for i in range(p)}
        if w == min(rots) and all(w != (w[:d] * (p // d)) for d in range(1, p) if p % d == 0):
            out.append(w)
    return out

def run(word, phase, W, T):
    p = len(word); c = [int(word[(t + phase) % p]) for t in range(T + 2)]
    n = 1 << (W - 1)                       # rows with leftmost one fixed at -W; remaining W-1 cells free
    lanes = max(1, n // 64)
    # cells: index 0 = position -W (always 1), index W-1 = position -1
    cells = []
    for i in range(W):
        if i == 0: cells.append(np.full(lanes, ALL, dtype=U)); continue
        b = i - 1                           # free bit b of the row index
        if b < 6:
            m = 0
            for r in range(64):
                if (r >> b) & 1 and r < n: m |= 1 << r
            cells.append(np.full(lanes, U(m), dtype=U))
        else:
            idx = np.arange(lanes, dtype=U)
            cells.append(np.where((idx >> U(b - 6)) & U(1), ALL, U(0)).astype(U))
    rows = W + T + 4
    cur = np.zeros((rows, lanes), dtype=U)     # cur[k] = cell at position -(W+T+4) + k ... use index = position + rows
    base = rows                                 # position j <= -1 maps to index base + j
    for i in range(W): cur[base - W + i] = cells[i]
    alive = np.full(lanes, ALL, dtype=U)
    if n < 64: alive = np.full(lanes, U((1 << n) - 1), dtype=U)
    hist = []
    total = n
    for t in range(T):
        if c[t] == 1:
            want = 1 ^ c[t + 1]
            col = cur[base - 1]
            ok = col if want == 1 else ~col
            alive &= ok
            cnt = int(sum(bin(int(v)).count("1") for v in alive))
            hist.append((t, cnt))
            if cnt == 0: break
        drive = ALL if c[t] else U(0)
        left = np.empty_like(cur); left[0] = U(0); left[1:] = cur[:-1]
        right = np.empty_like(cur); right[-1] = drive; right[:-1] = cur[1:]
        cur = left ^ (cur | right)
    return hist

def main():
    W_max = int(sys.argv[1]) if len(sys.argv) > 1 else 14
    out = {}
    for p in range(2, 7):
        for w in necklaces(p):
            ones = w.count("1")
            for ph in range(p):
                key = f"{w}@{ph}"
                res = {}
                for W in range(4, W_max + 1):
                    T = 8 * W + 40
                    hist = run(w, ph, W, T)
                    counts = [cnt for _, cnt in hist]
                    n0 = 1 << (W - 1)
                    exact = all(counts[i] * 2 == (counts[i - 1] if i else n0) for i in range(len(counts)) if (counts[i - 1] if i else n0) > 1)
                    # first index where survivors stop halving exactly
                    first_bad = next((i for i in range(len(counts)) if (counts[i - 1] if i else n0) > 1 and counts[i] * 2 != (counts[i - 1] if i else n0)), None)
                    Tpin = hist[-1][0] if counts and counts[-1] == 0 else None
                    res[W] = dict(T_pin=Tpin, constraints_to_kill=len(counts), free_bits=W - 1, exact_halving=exact,
                                  first_nonhalving_constraint=first_bad, counts=counts[: W + 6])
                out[key] = res
                tp = [res[W]["T_pin"] for W in res]; nk = [res[W]["constraints_to_kill"] for W in res]
                print(key, "T_pin by W:", tp, "| constraints to kill:", nk, "| exact halving all W:", all(res[W]["exact_halving"] for W in res), flush=True)
    json.dump(out, open("pin_halving.json", "w"))

if __name__ == "__main__":
    main()
