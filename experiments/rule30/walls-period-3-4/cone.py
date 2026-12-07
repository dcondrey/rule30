"""Single-depth cone test: is x_1(kp + i) one value over every infinite right row?

Usage: uv run --offline --no-project --with numpy python cone.py WORD MAXCELLS
x_1(T) reads cells 1..T+1 at time 0, so it is a function on 2^(T+1) rows; all of them are enumerated, in chunks.
If x_1(T) is constant c over all rows, then x_1(T + jp) = c for every j >= 0 and every row (shift lemma: the row
after jp updates is again a row). Reports, for each zero phase i, the least k with T = kp + i + ... constant, for
T + 1 <= MAXCELLS, and the values seen otherwise.
"""
import sys, json
import numpy as np
U64 = np.uint64
word = sys.argv[1]; w = [int(c) for c in word]; p = len(w); maxc = int(sys.argv[2])
zero = [i for i, b in enumerate(w) if b == 0]
res = {}
for i in zero:
    found = None; vals = {}
    k = 0
    while k * p + i + 1 <= maxc:
        T = k * p + i; n = T + 1
        seen = set()
        CH = 1 << min(n, 24)
        for base in range(0, 1 << n, CH):
            y = np.arange(base, base + CH, dtype=U64)
            for t in range(T):
                y = ((y << U64(1)) | U64(w[t % p])) ^ (y | (y >> U64(1)))
            seen |= set(np.unique(y & U64(1)).tolist())
            if len(seen) == 2: break
        vals[T] = sorted(seen)
        if len(seen) == 1:
            found = dict(depth=T, k=k, value=seen.pop()); break
        k += 1
    res[f"phase{i}"] = found if found else dict(depth=None, checked_through_depth=max(vals))
    print(word, i, res[f"phase{i}"], flush=True)
json.dump(dict(word=word, maxcells=maxc, result=res), open(f"cone_{word}.json", "w"), indent=1)
