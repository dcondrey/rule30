"""Cell-0 trace counts W(T) of G against Coven-family maps.

Mirrored to one-sided form, G is f(x) = x0 + (x1 OR x2) = x0 + 1 + [x1 x2 = 00],
i.e. global complement composed with Coven's g(x) = x0 + [x1 x2 = 00] (b = 11).
x0 + x1 x2 is complement-conjugate to g, so its counts must equal g's (control).
f must reproduce E1's W(T) (control).
"""
import numpy as np

E1 = [2, 4, 8, 16, 30, 54, 96, 170, 302, 536, 924]


def trace_count(T, const, word):
    n = 2 * T + 1
    idx = np.arange(1 << n, dtype=np.uint32)
    x = [((idx >> i) & 1).astype(np.uint8) for i in range(n)]
    tr = np.zeros(1 << n, dtype=np.uint64)
    for t in range(T):
        tr |= x[0].astype(np.uint64) << np.uint64(t)
        m = len(x) - 2
        x = [x[j] ^ np.uint8(const) ^ ((x[j + 1] == word[0]) & (x[j + 2] == word[1])).astype(np.uint8)
             for j in range(m)]
    return len(np.unique(tr))


maps = [("G: x0+(x1|x2)", 1, (0, 0)), ("g: x0+[x1x2=00]", 0, (0, 0)), ("x0+x1x2", 0, (1, 1))]
res = {}
for name, c, w in maps:
    res[name] = [trace_count(T, c, w) for T in range(1, 12)]
    print(name, res[name], "last ratio %.3f" % (res[name][-1] / res[name][-2]))
assert res[maps[0][0]] == E1, "G does not reproduce E1"
assert res[maps[1][0]] == res[maps[2][0]], "complement-conjugate maps disagree"
print("controls pass")
