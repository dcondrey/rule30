# Determinised strip monitor A_d on e-letters (e_k = 1 - x^{2k}(1)), every strip state initial.
# Prints the minimal DFA of X^(d) as a factorial language and its minimal forbidden words to a length.
import sys, itertools
sys.path.insert(0, '../right-realisability')
from strip_depth import nexttab
import numpy as np

def det(d):
    tabs = nexttab(d); N = 1 << d
    T0 = [tabs[(0, b)] for b in (0, 1)]; T1 = [tabs[(1, b)] for b in (0, 1)]
    def step(S, e):
        keep = [s for s in S if (s & 1) == 1 - e]
        if not keep: return None
        mid = {int(T[s]) for s in keep for T in T0}
        return frozenset(int(T[s]) for s in mid for T in T1)
    start = frozenset(range(N)); states = {start: 0}; order = [start]; delta = {}
    i = 0
    while i < len(order):
        S = order[i]; i += 1
        for e in (0, 1):
            R = step(S, e)
            if R is None: delta[(S, e)] = None; continue
            if R not in states: states[R] = len(order); order.append(R)
            delta[(S, e)] = R
    return start, order, delta

def minimise(start, order, delta):
    idx = {S: i for i, S in enumerate(order)}
    tr = [[(idx[delta[(S, e)]] if delta[(S, e)] is not None else -1) for e in (0, 1)] for S in order]
    part = [0] * len(order)
    while True:
        sig = [(part[i], tuple(part[j] if j >= 0 else -1 for j in tr[i])) for i in range(len(order))]
        m = {}; new = [m.setdefault(s, len(m)) for s in sig]
        if len(m) == len(set(part)): break
        part = new
    k = len(set(part)); mt = [[None, None] for _ in range(k)]
    for i in range(len(order)):
        for e in (0, 1):
            mt[part[i]][e] = part[tr[i][e]] if tr[i][e] >= 0 else -1
    return part[0], mt

def accepts(s0, mt, w):
    s = s0
    for ch in w:
        s = mt[s][ch]
        if s < 0: return False
    return True

if __name__ == '__main__':
    d = int(sys.argv[1]); L = int(sys.argv[2])
    s0, mt = minimise(*det(d))
    print(f"d={d} minimal DFA states={len(mt)} start={s0}")
    for i, r in enumerate(mt): print(f"  q{i}: e=0->{r[0]} e=1->{r[1]}")
    mfw = []
    for n in range(1, L + 1):
        for w in itertools.product((0, 1), repeat=n):
            if not accepts(s0, mt, w) and accepts(s0, mt, w[1:]) and accepts(s0, mt, w[:-1]):
                mfw.append(''.join(map(str, w)))
    print("minimal forbidden e-words to length", L, ":", mfw)
