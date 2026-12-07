# Find a kill-run collapse where the forced letter g_j gives d_j = 0 but is illegal (X^(4) kills it, not G).
from replay import ycells
ke = open('kill.e').read().strip()
for line in open('kill.log'):
    if 'illegal' not in line: continue
    p = line.split(); j = int(p[p.index('collapse_j')+1]); g = p[p.index('g_j')+1]
    w = ke[:j]
    y = ycells(w + g)
    if y[2*j+1] == 0 and y[2*j+2] == 0:
        y1 = ycells(w + str(1-int(g)))
        print(f'j={j}: e_{j-5}..e_{j-1}={w[-5:]}, g_j={g}: d_j=0 but {w[-5:]+g} contains', '00' if g=='0' else '11111',
              f'; other letter: y(-{2*j+1})={y1[2*j+1]} y(-{2*j+2})={y1[2*j+2]}')
        break
def period(s):
    for p in range(1, len(s)//2):
        if all(s[i] == s[i+p] for i in range(len(s)-p)): return p
    return None
print('kill.e last 2000 letters: smallest period', period(ke[-2000:]))
print('greedy.e last 2000 letters: smallest period', period(open('greedy.e').read()[-2000:]))
