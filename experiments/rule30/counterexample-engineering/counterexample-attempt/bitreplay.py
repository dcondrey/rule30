# Bit-by-bit replay of the greedy collapse at j = 7: prefix e_0..e_6 = 1011101, forced letter g_7 = 1.
# Part 1: the Lambda triangle a_m(t), m + t <= 16. Part 2: forward space-time grid of the width-15 row.
w = '10111011'          # e_0..e_7 with e_7 = g_7
T = 2 * len(w)          # a_1 known for t < 16
a = [[t % 2 for t in range(T)], [int(w[t // 2]) if t % 2 == 0 else 1 for t in range(T)]]
for m in range(1, 16):
    a.append([a[m][t+1] ^ (a[m][t] | a[m-1][t]) for t in range(T - m)])
print('Lambda triangle a_m(t) (rows m, columns t); a_0 = c, a_1 = l, y(-m) = a_m(0):')
print('      t=' + ''.join('%2d' % t for t in range(T)))
for m in range(17):
    print('m=%2d    ' % m + ''.join('%2d' % v for v in a[m]))
print(f'final step: y(-16) = a_16(0) = a_15(1) XOR (a_15(0) OR a_14(0)) = {a[15][1]} XOR ({a[15][0]} OR {a[14][0]}) = {a[16][0]}')
print(f'odd cell:   y(-15) = a_15(0) = a_14(1) XOR (a_14(0) OR a_13(0)) = {a[14][1]} XOR ({a[14][0]} OR {a[13][0]}) = {a[15][0]}')
# other letter e_7 = 0
w0 = w[:-1] + '0'
b = [[t % 2 for t in range(T)], [int(w0[t // 2]) if t % 2 == 0 else 1 for t in range(T)]]
for m in range(1, 16):
    b.append([b[m][t+1] ^ (b[m][t] | b[m-1][t]) for t in range(T - m)])
print(f'other letter e_7 = 0: y(-15) = {b[15][0]}, y(-16) = {b[16][0]}')
# Part 2: forward evolution of L = y(-15)..y(-1) (deeper cells 0) under x^t(0) = t mod 2.
L = [a[m][0] for m in range(15, 0, -1)]
W = 15 + 17
row = {i: 0 for i in range(-W - 2, 1)}
for k, v in enumerate(L): row[-15 + k] = v
print('\nforward grid, positions -31..0 left to right ("#" = 1), column -1 marked by |:')
col = []
for t in range(17):
    row[0] = t % 2
    col.append(row[-1])
    print('t=%2d ' % t + ''.join(('#' if row[i] else '.') + ('|' if i == -2 else '') for i in range(-31, 1)) + f'   x^t(-1)={row[-1]}')
    new = {i: row.get(i - 1, 0) ^ (row[i] | row.get(i + 1, 0)) for i in range(-W - 1, 0)}
    new[-W - 2] = 0
    row = new
l = [int(w[t // 2]) if t % 2 == 0 else 1 for t in range(16)]
print('column -1 forward :', ''.join(map(str, col[:16])))
print('l = (e0,1,e1,1,..):', ''.join(map(str, l)))
print('agree for t<=14:', col[:15] == l[:15], '| t=15: forward', col[15], 'vs pin', l[15])
