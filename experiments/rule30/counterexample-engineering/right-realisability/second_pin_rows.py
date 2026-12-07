"""Direct forward check of x^{2k}(-4) for the fixed rows whose left-generated e leaves P by 00 at e-index (k, k+1).
Lemma 5 gives x^{2k}(-4) = (1-e_k)(1-e_{k+1}) only while the pin holds at 2k+1 and 2k+3; this evaluates the cell
in the forward evolution of L under the alternating boundary, whatever the pin does. Usage: second_pin_rows.py"""
import re, os
P2 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'proof-sprint-20261009', 'track-a', 'period2'))
rows = {}
for line in open(os.path.join(P2, 'logs', 'prefix_overhang_n48_f0_W12_94.log')):
    m = re.match(r'W=\s*(\d+) f0: .*row=(\d+)', line)
    if m:
        W = int(m[1]); L = m[2][:W]; rows.setdefault(L[L.index('1'):], W)
def evolve(L, T):
    row = {-(len(L) - i): int(ch) for i, ch in enumerate(L)}
    hist = []
    for t in range(T + 1):
        row[0] = t % 2
        hist.append(dict(row))
        lo = min(row) - 1
        row = {i: 1 for i in range(lo, 0) if row.get(i - 1, 0) ^ (row.get(i, 0) | row.get(i + 1, 0))}
    return hist
for L, W in rows.items():
    if len(L) not in (13, 30, 39, 41): continue
    h = evolve(L, 60)
    e = [h[t].get(-1, 0) for t in range(0, 61, 2)]
    pinfail = next(t for t in range(1, 61, 2) if h[t].get(-1, 0) == 0)
    k = next(j for j in range(len(e) - 1) if e[j] == 0 and e[j + 1] == 0 and 2 * j + 2 < pinfail)
    print(f'N={len(L)} (W={W}) e-index ({k},{k+1}) = 00, pin fails at {pinfail}; '
          f'pin at {2*k+3}: {h[2*k+3].get(-1,0)}; x^{2*k}(-4) = {h[2*k].get(-4,0)}')
