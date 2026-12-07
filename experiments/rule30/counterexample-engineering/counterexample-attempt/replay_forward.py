# Replay of one collapse of the inverse construction. A zero-digit run from letter n0 means the left row is the finite
# row R = C_{n0} (cells -1..-2n0, zero beyond). Its forward evolution under x^t(0) = t mod 2 is then the only
# continuation: e_k for k >= n0 is forced. The step N where the digit turns nonzero is replayed here forward,
# cell by cell, and the two ways a digit can fail are identified:
#   odd bit 1  <=> the forced letter e_N = x^{2N}(-1) of R is illegal in X^(4) (00 or 11111);
#   even bit 1 <=> the pin fails: x^{2N+1}(-1) = 0 for R.
import sys
import numpy as np
def evolve(row, T):
    # x[j] = cell -(j+1); width grows by one per step (Lemma E). Returns the list of rows as dicts {-i: bit} of ones.
    W = len(row) + T + 2; x = np.zeros(W + 1, dtype=np.uint8); x[:len(row)] = row; hist = [x.copy()]
    for t in range(T):
        right = np.concatenate(([t & 1], x[:-1]))          # right neighbour of cell -(j+1) is cell -j
        left = np.concatenate((x[1:], [0]))
        x = left ^ (x | right); hist.append(x.copy())
    return [{-(j + 1): 1 for j in np.nonzero(h)[0]} for h in hist]
f, n0, N = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); diagram = len(sys.argv) > 4
rows = [list(map(int, l.split()[:5])) for l in open(f)]
R = []
for r in rows[:n0]: R += [r[3], r[4]]
assert all(rows[k][2] == 0 for k in range(n0, N)) and rows[N][2] != 0, "not a zero run ending at N"
H = evolve(R, 2 * N + 2)
col = [H[t].get(-1, 0) for t in range(2 * N + 2)]
print(f"R = C_{n0}, width {2*n0}, y(-1..-{2*n0}) = {''.join(map(str, R))}")
print("e_0..e_{n0-1} (chosen):", ''.join(str(r[1]) for r in rows[:n0]))
print(f"forward column -1 from t = {2*n0}: " + ' '.join(f"t{t}:{col[t]}" for t in range(2 * n0, 2 * N + 2)))
assert all(col[2*k+1] == 1 for k in range(N)), "pin failed before N"
forced = [col[2*k] for k in range(N + 1)]
assert forced[:N] == [r[1] for r in rows[:N]], "forward letters differ from the construction"
w = ''.join(map(str, forced))
print(f"forced e_0..e_N = {w}")
print(f"digit b_{N} = {rows[N][2]} (odd bit {rows[N][3]}, even bit {rows[N][4]})")
print(f"  forced letter e_{N} = {forced[N]}: word ends with {'00' if w.endswith('00') else '11111' if w.endswith('11111') else 'a legal letter'}")
print(f"  pin cell x^{2*N+1}(-1) = {col[2*N+1]}")
# permutivity: cell -(2N+2) of the time-0 row enters column -1 first at time 2N+1, by XOR
for j in (2 * N + 1, 2 * N + 2):
    R2 = R + [0] * (j - len(R)); R2[j - 1] ^= 1
    c2 = [evolve(R2, 2 * N + 2)[t].get(-1, 0) for t in range(2 * N + 2)]
    diff = [t for t in range(2 * N + 2) if c2[t] != col[t]]
    print(f"  flipping y(-{j}) changes column -1 first at t = {diff[0] if diff else None}")
if diagram:
    W = 2 * n0 + 2 * N + 3
    print("space-time diagram, columns -%d..-1 then | x(0); '#' = 1" % W)
    for t, x in enumerate(H):
        print(f"t={t:3d} " + ''.join('#' if x.get(-i, 0) else '.' for i in range(W, 0, -1)) + f" |{t & 1}")
