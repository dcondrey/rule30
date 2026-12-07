# Is the 11111 indicator at e_s..e_{s+4} a single left cell on no-00 words? For each depth m <= M, each parity
# t in {0, 1}, and each offset s whose window lies in the Lemma D dependence set of a_m(t), compare a_m(t) with
# the indicator and its complement. Time-shift by 2 makes t in {0, 1} cover every cell.
import sys, numpy as np
from checks import words, columns
n = int(sys.argv[1]); M = int(sys.argv[2])
E = words(n, ['00']); cols = columns(E, M)
def dep(m, t):                      # Lemma D windows (k = 0), as index ranges of e
    j, odd = divmod(m, 2)
    if not odd: return (0, j - 1) if t == 0 else (1, j)
    return (0, j) if t == 0 else (1, j)
tested = hits = 0
for m in range(1, M + 1):
    for t in (0, 1):
        lo, hi = dep(m, t); v = cols[m][:, t]
        for s in range(lo, hi - 3):
            if s + 4 >= n: break
            ind = np.all(E[:, s:s + 5] == 1, axis=1).astype(np.uint8); tested += 1
            if np.array_equal(v, ind) or np.array_equal(v, 1 - ind):
                hits += 1; print(f"MATCH a_{m}({t}) vs 11111 at e_{s}..e_{s+4}")
print(f"no-00 words of length {n}: {len(E)}; cells m<={M}, t in {{0,1}}, offsets inside the dependence window: {tested} comparisons, {hits} matches")
