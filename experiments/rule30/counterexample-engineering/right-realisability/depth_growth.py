"""Least strip depth refuting each minimal forbidden word of the response language (phase 0) up to a length.
X^(d+1) is contained in X^(d), so refutation is monotone in d and a binary search is exact. A word refuted only
at depth d* lies in X^(d*-1) but not in the language: the hierarchy is strict below d*.
Usage: depth_growth.py maxlen dmax"""
import sys, os, json
from strip_depth import nexttab, realisable
P2 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'proof-sprint-20261009', 'track-a', 'period2'))
mf = json.load(open(os.path.join(P2, 'logs', 'response_language_sat_n64.json')))['minimal_forbidden']
L, DMAX = int(sys.argv[1]), int(sys.argv[2])
tabs = {}
def tab(d):
    if d not in tabs: tabs[d] = nexttab(d)
    return tabs[d]
best = {}
for n, hw in mf:
    if n > L: continue
    e = [1 - int(c) for c in hw]
    lo, hi = 1, DMAX
    if realisable(e, DMAX, tab(DMAX)):
        print(f'len={n:2d} e={"".join(map(str,e))} not refuted by depth {DMAX}', flush=True); best[n] = max(best.get(n, 0), DMAX + 1); continue
    while lo < hi:
        mid = (lo + hi) // 2
        if realisable(e, mid, tab(mid)): lo = mid + 1
        else: hi = mid
    best[n] = max(best.get(n, 0), lo)
    print(f'len={n:2d} e={"".join(map(str,e))} depth={lo}', flush=True)
print('max refuting depth by word length:', sorted(best.items()))
