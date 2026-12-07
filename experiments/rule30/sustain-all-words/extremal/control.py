import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "finite-row-sustain"))
from sustain_sat import simulate_centre
from enum_rows import case, words
bad = tot = 0
for word in words(4):
    p = len(word)
    for f in range(p):
        for W in range(0, 4):
            r = case((word, f, W)); T = r["T"]
            tgt = lambda T_: [int(word[(t + f) % p]) for t in range(T_ + 1)]
            ext = set(); over = 0
            for n in range(2 ** (2 * W + 1)):
                bits = "".join(str((n >> i) & 1) for i in range(2 * W + 1))
                c = simulate_centre(30, n, W, T + 1)
                if c[:T + 1] == tgt(T): ext.add(bits)
                if c == tgt(T + 1): over += 1
            tot += 1
            if ext != set(r["rows"]) or over: bad += 1; print("MISMATCH", word, f, W, T, len(ext), r["n"], over)
print("cases", tot, "mismatches", bad)
