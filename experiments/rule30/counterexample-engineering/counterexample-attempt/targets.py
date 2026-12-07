# Fixed aperiodic targets in X^(4) (no 00, no 11111), 4002 letters each.
def fib(n):
    w = 'A'
    while len(w.replace('A', '10').replace('B', '110')) < n:
        w = ''.join('AB' if c == 'A' else 'A' for c in w)
    return w.replace('A', '10').replace('B', '110')[:n]
def tm(n):
    t = [0]
    while len(t) < n:
        t = t + [1 - x for x in t]
    return ''.join('1110' if x == 0 else '10' for x in t)[:n]
for name, w in (('fib', fib(4002)), ('tm', tm(4002))):
    assert '00' not in w and '11111' not in w
    open(name + '.e', 'w').write(w)
    print(name, w[:60])
