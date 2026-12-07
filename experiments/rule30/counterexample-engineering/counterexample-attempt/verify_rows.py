# Replay check: the row C_n read from a digit table, evolved FORWARD under x^t(0) = t mod 2 with the original rule,
# must give x^{2k+1}(-1) = 1 and x^{2k}(-1) = e_k for every time 2k+1 <= 2n-1 (cells beyond -2n reach column -1 at 2n).
import sys
def forward_col(row, T):                      # row[j-1] = y(-j)
    x = {-j: b for j, b in enumerate(row, 1)}; col = []
    for t in range(T):
        col.append(x.get(-1, 0)); lo = min(x) if x else -1; new = {}
        for i in range(lo - 1, 0):
            new[i] = x.get(i - 1, 0) ^ (x.get(i, 0) | (t & 1 if i == -1 else x.get(i + 1, 0)))
        x = new
    return col
for f in sys.argv[1:]:
    rows = [list(map(int, l.split()[:5])) for l in open(f)]
    for n in (10, 60, 200):
        y = []
        for r in rows[:n]: y += [r[3], r[4]]
        col = forward_col(y, 2 * n)
        ok = all(col[2*k] == rows[k][1] and col[2*k+1] == 1 for k in range(n))
        print(f"{f} n={n}: forward replay of C_n reproduces e_0..e_{n-1} and the pin: {ok}")
