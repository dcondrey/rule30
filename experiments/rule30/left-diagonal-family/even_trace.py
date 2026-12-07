"""Drive 01, pinned set A. For odd prefixes o (zero beyond), build the forced row to depth D and read the
even-time trace b_k = x_-1(2k) for k < D - 2 (exact by the light cone). Is b eventually periodic when the odd
cells are eventually zero? If always, a finite pinned row would have column -1 eventually periodic on both
phases, contradicting the left half-plane theorem. Writes even_trace.json."""
import json, sys
from itertools import product
from forced_even_fast import forced_e, step

def trace(o, D):
    e, u = forced_e(o, D); assert u == 1
    row = 0
    for i, b in enumerate(o, 1): row |= b << (2 * i - 2)
    for i, b in enumerate(e, 1): row |= b << (2 * i - 1)
    b = []; cur = row
    for k in range(D - 2):
        assert ((cur >> 1) & 1) ^ (cur & 1) == 1          # still pinned
        b.append(cur & 1); cur = step(step(cur, 0), 1)
    return b, e

def ev_period(seq, maxp=12, tail=30):
    t = seq[-tail:]
    for p in range(1, maxp + 1):
        if all(t[i] == t[i + p] for i in range(tail - p)): return p
    return None

D = int(sys.argv[1]) if len(sys.argv) > 1 else 90
out = {}; per = {}
for P in range(0, 9):
    for o in product((0, 1), repeat=P):
        if P and o[-1] == 0: continue
        b, e = trace(o, D); key = "".join(map(str, o)) or "-"
        out[key] = "".join(map(str, b)); per[key] = ev_period(b)
n = len(out); yes = sum(1 for v in per.values() if v)
print(f"odd prefixes {n}; even-time trace eventually periodic (period<=12 on the last 30 of {D-2}): {yes}")
from collections import Counter
print("periods:", Counter(per.values()))
for k in ("-", "1", "01", "11", "101", "0001", "10011"):
    print(f"  o={k:6s} b={out[k]}")
json.dump(dict(traces=out, period=per), open("even_trace.json", "w"))
