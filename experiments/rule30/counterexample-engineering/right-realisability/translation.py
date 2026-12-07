"""Translation lemma check. Under an alternating centre (pin x^{2k+1}(-1)=1 and e_k = x^{2k}(-1)), Lambda gives
  x^{2k}(-2) = 1-e_k,  x^{2k+1}(-2) = 1-e_{k+1},  x^t(-3) = e_{floor(t/2)+1},
  x^{2k}(-4) = (1-e_k)(1-e_{k+1}),  x^{2k+1}(-4) = 1-e_{k+2},
for every e (no language assumption). Checked here (1) symbolically-by-sampling from Lambda on 20000 random e and
(2) in the forward evolution of every left row of width <= 14 while its pin holds. Then, on the exact language
P_n (n=64, phase 0), the reduced time-0 forms y(-4)=0, y(-5)=1+e1+e2, y(-6)=1+e2, y(-7)=1+e2+e3."""
import os, sys, json, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'relaxations'))
from r30lib import left_only
def lam(e, M):
    T = 2 * len(e)
    c = [t % 2 for t in range(T)]
    l = [e[t // 2] if t % 2 == 0 else 1 for t in range(T)]
    cols = [c, l]
    for m in range(1, M):
        u, v = cols[m], cols[m - 1]
        cols.append([u[t + 1] ^ (u[t] | v[t]) for t in range(len(u) - 1)])
    return cols
def check(cols, e, tmax):
    for t in range(tmax):
        k = t // 2
        if t % 2 == 0:
            assert cols[2][t] == 1 - e[k] and cols[4][t] == (1 - e[k]) * (1 - e[k + 1])
        else:
            assert cols[1][t] == 1 and cols[2][t] == 1 - e[k + 1] and cols[4][t] == 1 - e[k + 2]
        assert cols[3][t] == e[k + 1]
random.seed(1)
for _ in range(20000):
    e = [random.randint(0, 1) for _ in range(12)]
    check(lam(e, 5), e, 12)
print('(1) identities hold on 20000 random e, t < 12')
# (2) forward: simulate full left half-plane columns -1..-4 for rows of width <= 14 while the pin holds
nrows = 0
for N in range(1, 15):
    for bits in range(1 << (N - 1)):
        L = '1' + format(bits, f'0{N-1}b') if N > 1 else '1'
        S = N + 80; x = [0] * S                               # x[i] = cell -(S - i)... use explicit dict
        row = {-(N - i): int(ch) for i, ch in enumerate(L)}
        cols = {m: [] for m in range(1, 5)}
        for t in range(40):
            row[0] = t % 2
            for m in range(1, 5): cols[m].append(row.get(-m, 0))
            if t % 2 == 1 and row.get(-1, 0) == 0: break
            lo = min(row) - 1
            new = {}
            for i in range(lo, 0):
                v = row.get(i - 1, 0) ^ (row.get(i, 0) | row.get(i + 1, 0))
                if v: new[i] = 1
            row = new
        tpin = len(cols[1]) - 1 if (len(cols[1]) - 1) % 2 == 1 and cols[1][-1] == 0 else len(cols[1])
        e = [cols[1][t] for t in range(0, tpin, 2)]
        tmax = 2 * (len(e) - 2)
        for t in range(max(0, min(tmax, tpin - 1))):
            k = t // 2
            if t % 2 == 0:
                assert cols[2][t] == 1 - e[k] and cols[4][t] == (1 - e[k]) * (1 - e[k + 1]), (L, t)
            else:
                assert cols[1][t] == 1 and cols[2][t] == 1 - e[k + 1] and cols[4][t] == 1 - e[k + 2], (L, t)
            assert cols[3][t] == e[k + 1], (L, t)
        nrows += 1
print(f'(2) identities hold in the forward evolution of all {nrows} rows of width <= 14 while the pin holds')
P2 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'proof-sprint-20261009', 'track-a', 'period2'))
P = json.load(open(os.path.join(P2, 'logs', 'response_language_sat_n64.json')))['P']['8']
for hw in P:
    e = [1 - int(c) for c in hw]
    y = [None] + [col[0] for col in lam(e, 8)[1:]]
    assert y[4] == 0 and y[5] == 1 ^ e[1] ^ e[2] and y[6] == 1 ^ e[2] and y[7] == 1 ^ e[2] ^ e[3], hw
print(f'(3) reduced forms hold on all {len(P)} words of P_8')
