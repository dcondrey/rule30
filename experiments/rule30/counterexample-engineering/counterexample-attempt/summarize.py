import sys, collections
def load(fn, greedy=False):
    d = []
    for line in open(fn):
        p = line.split()
        if greedy: d.append(int(p[2]))
        else: d.append(int(p[2]) | (int(p[3]) << 1))
    return d
for fn, g in (('fib.digits', 0), ('tm.digits', 0), ('greedy0.log', 1), ('greedy1.log', 1)):
    d = load(fn, g)
    nz = [j for j, x in enumerate(d) if x]
    runs = []; r = 0
    for x in d:
        if x: runs.append(r); r = 0
        else: r += 1
    print(fn, 'letters', len(d), 'nonzero d_j', len(nz), 'last nonzero j', nz[-1],
          'max zero run', max(runs + [r]), 'run hist', sorted(collections.Counter(runs).items())[:12],
          'digit hist', sorted(collections.Counter(d).items()))
