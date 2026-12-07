# 2000-digit tables. Convention: C_N = sum_{m=1}^{4N} y(-m) 2^{m-1}; b_N = bits y(-(4N+1))..y(-(4N+4)), LSB first,
# so C_{N+1} = C_N + 2^{4N} b_N and b_N = d_{2N} + 4 d_{2N+1}, d_j = y(-(2j+1)) + 2 y(-(2j+2)).
import sys
def digits(fn, col):
    d = []
    for line in open(fn):
        p = line.split()
        d.append(int(p[col]) if col is not None else int(p[2]) | (int(p[3]) << 1))
    return d
for fn, col in (('fib.digits', None), ('tm.digits', None), ('greedy0.log', 2), ('kill.digits', 1)):
    d = digits(fn, col)
    n = len(d) // 2
    b = [d[2*N] + 4*d[2*N+1] for N in range(n)]
    hexs = ''.join('%x' % x for x in b)
    nz = [N for N, x in enumerate(b) if x]
    zr = []; r = 0
    for x in b:
        if x: zr.append(r); r = 0
        else: r += 1
    with open(fn.split('.')[0] + '.bN.txt', 'w') as f:
        for i in range(0, len(hexs), 80):
            f.write('%5d  %s\n' % (i, hexs[i:i+80]))
    print(f'{fn}: {n} digits b_N; nonzero {len(nz)}; last nonzero N={nz[-1]}; longest zero run of b_N {max(zr+[r])}')
