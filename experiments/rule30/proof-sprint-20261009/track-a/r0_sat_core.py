"""Unsat core (deletion-based MUS over constraint groups) for the abstract R0 cell at a fixed lower length q and
upper position R: which lower positions, which dynamics cells (level, time) and which failure positions the closure
consumes.  Encoding on Z/h (h = 2q): lower letters one-hot per t' in Z/q with T'0 -> T'1, rho' toggling on T' with the
twisted closure (odd toggles), gap letters per lap, track recurrence for levels 1..R (swap at T), failure at level R
at every t.  Groups: low[t'], clos, dyn[i][t], fail[t].  Usage: python r0_sat_core.py q R [solver]"""
import sys, itertools
from pysat.solvers import Solver
q = int(sys.argv[1]); R = int(sys.argv[2]); SNAME = sys.argv[3] if len(sys.argv) > 3 else 'cadical153'
h = 2 * q
cnt = [0]
def new():
    cnt[0] += 1; return cnt[0]
clauses = []  # (selector, clause)
groups = {}
def sel(name):
    if name not in groups: groups[name] = new()
    return groups[name]
def add(g, cl): clauses.append((sel(g), list(cl)))
def xor_eq(g, a, b, c):           # a = b xor c
    add(g, [-a, b, c]); add(g, [-a, -b, -c]); add(g, [a, -b, c]); add(g, [a, b, -c])
def or_eq(g, a, b, c):            # a = b or c
    add(g, [-a, b, c]); add(g, [a, -b]); add(g, [a, -c])
def and_eq(g, a, b, c):           # a = b and c
    add(g, [a, -b, -c]); add(g, [-a, b]); add(g, [-a, c])
def eq(g, a, b): add(g, [-a, b]); add(g, [a, -b])
TRUE = new(); add('axiom', [TRUE]); FALSE = -TRUE
# lower letters
dot = [new() for _ in range(q)]; z = [new() for _ in range(q)]; t0 = [new() for _ in range(q)]; tau = [new() for _ in range(q)]
rho = [new() for _ in range(q)]
for t in range(q):
    g = f'low[{t}]'
    add(g, [dot[t], z[t], t0[t]]); add(g, [-dot[t], -z[t]]); add(g, [-dot[t], -t0[t]]); add(g, [-z[t], -t0[t]])
    or_eq(g, tau[t], z[t], t0[t])
    add(g, [-t0[t], z[(t + 1) % q]])
    if t + 1 < q: xor_eq(g, rho[t + 1], rho[t], tau[t])
# twisted closure: rho[0] = rho[q-1] xor tau[q-1] xor 1
tmp = new(); xor_eq('clos', tmp, rho[q - 1], tau[q - 1]); add('clos', [tmp, rho[0]]); add('clos', [-tmp, -rho[0]])
# gap on Z/h
T1 = [None] * h; Tp = [None] * h
for t in range(h):
    tp = t % q
    if t < q: T1[t] = rho[tp]
    else:
        v = new(); eq('axiom', v, -rho[tp]); T1[t] = v
    v = new(); or_eq('axiom', v, T1[t], z[tp]); Tp[t] = v
# tracks: level 0: mu = FALSE, nu = TRUE; level -1: y = T1[t] on both
mu = {0: [FALSE] * h}; nu = {0: [TRUE] * h}
for i in range(1, R + 1):
    mu[i] = [new() for _ in range(h)]; nu[i] = [new() for _ in range(h)]
def orlow(g, track, i, t):
    """(level i-1 OR level i-2) on the track at time t"""
    a = track[i - 1][t]
    b = T1[t] if i == 1 else track[i - 2][t]
    v = new(); or_eq(g, v, a, b); return v
for i in range(1, R + 1):
    for t in range(h):
        g = f'dyn[{i}][{t}]'; t2 = (t + 1) % h
        om = orlow(g, mu, i, t); on = orlow(g, nu, i, t)
        am = new(); xor_eq(g, am, mu[i][t], om)      # advanced mu
        an = new(); xor_eq(g, an, nu[i][t], on)      # advanced nu
        # off T: mu' = am, nu' = an ; on T: mu' = an, nu' = am
        add(g, [Tp[t], -mu[i][t2], am]); add(g, [Tp[t], mu[i][t2], -am]); add(g, [Tp[t], -nu[i][t2], an]); add(g, [Tp[t], nu[i][t2], -an])
        add(g, [-Tp[t], -mu[i][t2], an]); add(g, [-Tp[t], mu[i][t2], -an]); add(g, [-Tp[t], -nu[i][t2], am]); add(g, [-Tp[t], nu[i][t2], -am])
# failure at level R at every t: frozen_mu == frozen_nu
for t in range(h):
    g = f'fail[{t}]'
    fm = new(); and_eq(g, fm, -mu[R][t], -mu[R - 1][t] if R >= 2 else TRUE)
    fn = new(); and_eq(g, fn, -nu[R][t], -nu[R - 1][t] if R >= 2 else TRUE)
    eq(g, fm, fn)
s = Solver(name=SNAME)
for (sl, cl) in clauses: s.add_clause(cl + [-sl])
allg = list(groups)
def sat(active): return s.solve(assumptions=[groups[g] for g in active])
print(f"q={q} R={R}: {len(groups)} groups, {len(clauses)} clauses; satisfiable with all groups: {sat(allg)}")
if sat(allg):
    m = s.get_model(); val = lambda v: m[abs(v) - 1] > 0 if v > 0 else not (m[abs(v) - 1] > 0)
    G = ''.join('.' if val(dot[t]) else ('1' if val(z[t]) else '0') for t in range(q))
    print("  FAILING WITNESS lower word", G); sys.exit()
core = [g for g in allg if g != 'axiom']
# shrink via solver core first
core = [g for g in core if groups[g] in set(abs(x) for x in s.get_core() or [])] or core
def mus(core):
    i = 0
    while i < len(core):
        trial = core[:i] + core[i + 1:]
        if not sat(['axiom'] + trial):
            c = s.get_core(); keep = set(abs(x) for x in c) if c else None
            core = [g for g in trial if keep is None or groups[g] in keep]
        else: i += 1
    return core
core = mus(core)
print(f"MUS with {len(core)} groups:")
low = sorted(int(g[4:-1]) for g in core if g.startswith('low')); fl = sorted(int(g[5:-1]) for g in core if g.startswith('fail'))
dyn = {}
for g in core:
    if g.startswith('dyn'):
        i, t = g[4:-1].split(']['); dyn.setdefault(int(i), []).append(int(t))
print("  lower positions:", low, " closure:", 'clos' in core)
print("  failure positions:", fl)
for i in sorted(dyn): print(f"  dyn level {i}: times {sorted(dyn[i])}")
