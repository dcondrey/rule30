"""Largest fibre of the one-time trace of column -1, over ALL targets, Rule 30 against Rule 210.

Left half-plane driven by periodic w; every left row with support in [-W, -1] (2^W rows). After the
first n one-times, rows are grouped by the values of column -1 at those times. Reports
log2(largest group) - (W - n): near-injectivity means this stays bounded for Rule 30. Rule 210 must
fail it (its pin holds forever from the empty seed under 10). Writes trace_fibres.json.
"""
import json, sys
from collections import Counter
import numpy as np

def census(rule, word, phase, W, nmax):
    p = len(word); T = 0; c = []
    while sum(c) < nmax + 1 or len(c) < 8 * W:
        c.append(int(word[(len(c) + phase) % p]))
    T = len(c)
    rows = np.arange(1 << W, dtype=np.int64)
    width = W + T + 4
    x = np.zeros((1 << W, width), dtype=np.uint8)      # column index: position -(width-1) .. 0  -> index 0..width-1 ; pos 0 = width-1
    for i in range(W):
        x[:, width - 1 - W + i] = (rows >> i) & 1       # pos -W+i
    keys = np.zeros(1 << W, dtype=np.int64); n = 0; out = {}
    for t in range(T):
        x[:, width - 1] = c[t]
        if c[t] == 1:
            keys = keys * 2 + x[:, width - 2].astype(np.int64); n += 1
            cnt = Counter(keys.tolist()); big = max(cnt.values())
            out[n] = float(np.log2(big) - (W - n))
            if n >= nmax: break
        a = np.zeros_like(x); a[:, 1:] = x[:, :-1]
        b = np.zeros_like(x); b[:, :-1] = x[:, 1:]
        if rule == 30: x = a ^ (x | b)
        else: x = a ^ ((1 - x) & b)
        x[:, width - 1] = 0
    return out

def main():
    W = int(sys.argv[1]) if len(sys.argv) > 1 else 14
    res = {}
    for word in ("01", "10", "001", "011", "0111", "0011", "0001", "01011"):
        for rule in (30, 210):
            o = census(rule, word, 0, W, W + 10)
            res[f"{rule}:{word}"] = o
            vals = [o[k] for k in sorted(o)]
            print(f"rule {rule} word {word} W={W}: log2(max fibre)-(W-n) at n=1..{len(vals)}:", [round(v, 1) for v in vals], flush=True)
    json.dump(res, open(f"trace_fibres_W{W}.json", "w"))

if __name__ == "__main__":
    main()
