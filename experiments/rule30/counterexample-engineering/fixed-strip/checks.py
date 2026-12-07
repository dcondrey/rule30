# Sideways completion over X^(4) words. For each depth m, is the time-0 cell y(-m) = a_m(0) constant on X^(4)?
# Columns: a_0(t) = t mod 2, a_1(2k) = e_k, a_1(2k+1) = 1, a_{m+1}(t) = a_m(t+1) XOR (a_m(t) OR a_{m-1}(t)).
import sys, itertools, numpy as np
def words(n, forbid):
    out = []
    for w in itertools.product((0, 1), repeat=n):
        s = ''.join(map(str, w))
        if not any(f in s for f in forbid): out.append(w)
    return np.array(out, dtype=np.uint8)
def columns(E, M):
    n = E.shape[1]; T = 2 * n
    a0 = np.tile(np.arange(T) % 2, (len(E), 1)).astype(np.uint8)
    a1 = np.ones((len(E), T), dtype=np.uint8); a1[:, 0::2] = E
    cols = [a0, a1]
    for m in range(1, M):
        p, q = cols[m], cols[m - 1]
        cols.append(p[:, 1:] ^ (p[:, :-1] | q[:, :p.shape[1] - 1]))
    return cols
if __name__ == '__main__':
    n = int(sys.argv[1]); M = 2 * n - 1
    E = words(n, ['00', '11111'])
    cols = columns(E, M)
    print(f"X^(4) words of length {n}: {len(E)}; time-0 cells a_m(0) for m <= {M}, each depending on e_0..e_floor(m/2)")
    for m in range(2, M + 1):
        v = cols[m][:, 0]
        if v.min() == v.max(): print(f"  m={m}: a_m(0) CONSTANT {v[0]} on X^(4)")
