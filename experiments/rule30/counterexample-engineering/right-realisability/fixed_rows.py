"""Fixed-row extension problem (item 3). For a finite left row L kept fixed, the right prefixes compatible
with alternation through time H form a nonempty set iff (a) the pin x^s(-1) = 1 holds at every odd s <= H and
(b) the left-generated word e(L)_0..e(L)_{floor(H/2)} lies in the response language P (Lemma A0 and compactness,
RESULTS-RELAXATIONS.md, Angle A). So the first empty level is min(pin failure, 2 * (first index leaving P)), and
its exact explanation is either the pin (a property of L) or the shortest suffix of e(L) outside P, a minimal
forbidden factor, refuted by the depth-d strip automaton for the d printed (strip_depth.py), so the certificate is
an exhaustive finite-automaton computation rather than a solver answer.
Rows: the left halves of the record two-sided witnesses in prefix_overhang_n48_f0_W12_94.log (phase 0).
Usage: fixed_rows.py [Wmax]"""
import sys, os, re, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'relaxations'))
from r30lib import left_only
from strip_depth import nexttab, realisable
P2 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'proof-sprint-20261009', 'track-a', 'period2'))
LANG = json.load(open(os.path.join(P2, 'logs', 'response_language_sat_n64.json')))
P = {int(k): set(v) for k, v in LANG['P'].items()}           # h-words, h = 1 - e
def inP(e): return len(e) == 0 or ''.join(str(1 - x) for x in e) in P[len(e)]
Wmax = int(sys.argv[1]) if len(sys.argv) > 1 else 60
tabs = {}
for line in open(os.path.join(P2, 'logs', 'prefix_overhang_n48_f0_W12_94.log')):
    m = re.match(r'W=\s*(\d+) f0: K\(W,0\) = (\d+).*row=(\d+)', line)
    if not m: continue
    W, K, row = int(m[1]), int(m[2]), m[3]
    if W > Wmax: break
    L = row[:W]; L = L[L.index('1'):] if '1' in L else L       # leftmost one fixes N
    N = len(L)
    l, pinfail = left_only(L, 200)
    e = [l[t] for t in range(0, len(l), 2)]                   # e_k = x^{2k}(-1) while the pin holds
    n = next((k for k in range(1, min(len(e), 64) + 1) if not inP(e[:k])), None)
    if n is None:
        print(f'W={W:3d} N={N:3d} K={K:2d}: e(L) stays in P to its computed length {len(e)}; pin fails at {pinfail}'); continue
    pref = e[:n]
    mff = next(pref[i:] for i in range(n - 1, -1, -1) if not inP(pref[i:]))
    d = None
    for dd in range(1, 17):
        if dd not in tabs: tabs[dd] = nexttab(dd)
        if not realisable(mff, dd, tabs[dd]): d = dd; break
    right_death = 2 * (n - 1)
    cause = 'pin' if pinfail is not None and pinfail <= right_death else 'right'
    print(f"W={W:3d} N={N:3d} two-sided record W+K={W+K:3d} | fixed L: pin fails t={pinfail}, e(L) leaves P at index {n-1} "
          f"(time {right_death}); first empty level by {cause}; forbidden factor e={''.join(map(str,mff))} at e-index {n-len(mff)}..{n-1}, strip depth {d}", flush=True)
