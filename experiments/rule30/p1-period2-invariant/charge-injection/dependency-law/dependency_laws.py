"""(L-fresh), (L-nested), (L-order) of PREREGISTRATION-DEPENDENCY-LAW.md on the single-flip dependency sets
D_j(W) = {i < n : cut_j(W with W_i flipped) != c}, cut_j = Endpoint(W Q[:j]).peek(Q[j])[1][n], forced prefix fixed.
words(), endpoint(), cut(), deps(), max_matching() are copied verbatim from charge-injection/injection_probe.py
and greedy_rules.py (those scripts run their sweep at import, so they cannot be imported).

  all NMAX          every hard-core W, 1 <= n <= NMAX, both c
  word W            one word, both c, full D_j print
  n18 [only22]      every hard-core W of n = 18 (or only those with a 22 factor), both c, oldest-unused failures

(L-fresh):  every step j has a 2-position in D_j outside D_0 u .. u D_(j-1).
(L-nested): for j >= 1, D_j cap 2pos is not a subset of D_(j-1) cap 2pos.
(L-order):  a fixed order saturates whenever the maximum matching does.  Orders: steps forward / reverse /
            by |D_j cap 2pos| ascending, and within a step the oldest / newest unused 2-position.
KILL (pre-registered): (L-fresh) fails on a word whose maximum matching saturates (matching >= run)."""
import sys
P1 = "experiments/rule30/p1-period2-invariant"
sys.path.insert(0, P1)
import seam_history_inheritance as shi
from psi_kernel import Endpoint
def s(t): return "".join(map(str, t))
def words(n):
    out = []
    def rec(w):
        if len(w) == n: out.append(tuple(w)); return
        for x in (1, 2):
            if x == 1 and w and w[-1] == 1: continue
            rec(w + [x])
    rec([]); return out
def endpoint(seq):
    e = Endpoint()
    for x in seq: e.append(x)
    return e
def cut(Wp, Q, j, n):
    e = endpoint(tuple(Wp) + tuple(Q[:j]))
    return e.peek(Q[j])[1][n]
def deps(W, Q, r, n, c):
    return [[i for i in range(n) if cut(W[:i] + (3 - W[i],) + W[i + 1:], Q, j, n) != c] for j in range(r)]
def max_matching(adj, nsteps):
    match_pos = {}
    def try_step(j, seen):
        for i in adj[j]:
            if i in seen: continue
            seen.add(i)
            if i not in match_pos or try_step(match_pos[i], seen):
                match_pos[i] = j
                return True
        return False
    return sum(1 for j in range(nsteps) if try_step(j, set()))

ORDERS = [(so, pick) for so in ("forward", "reverse", "size") for pick in ("oldest", "newest")]
def greedy(adj, step_order, pick):
    r = len(adj)
    if step_order == "forward": order = list(range(r))
    elif step_order == "reverse": order = list(range(r - 1, -1, -1))
    else: order = sorted(range(r), key=lambda j: (len(adj[j]), j))
    used, size = set(), 0
    for j in order:
        cand = [i for i in adj[j] if i not in used]
        if cand:
            used.add(max(cand) if pick == "newest" else min(cand)); size += 1
    return size

def fresh_fail(D, adj):
    seen = set()
    for j in range(len(D)):
        if not any(i not in seen for i in adj[j]): return j
        seen |= set(D[j])
    return None
def nested_fail(adj):
    for j in range(1, len(adj)):
        if set(adj[j]) <= set(adj[j - 1]): return j
    return None

def analyse(W, c):
    n = len(W); e = endpoint(W)
    r, Q = shi.run(e, W, n, c, "wide", n + 4)
    if r == 0: return None
    D = deps(W, Q, r, n, c)
    adj = [[i for i in Dj if W[i] == 2] for Dj in D]
    m = max_matching(adj, r)
    return dict(W=W, c=c, r=r, Q=Q, D=D, adj=adj, m=m, fresh=fresh_fail(D, adj), nested=nested_fail(adj),
                greedy={o: greedy(adj, *o) for o in ORDERS})

def describe(a):
    W, r, m = a["W"], a["r"], a["m"]
    two = [i for i in range(len(W)) if W[i] == 2]
    lines = [f"W={s(W)} n={len(W)} c={a['c']} run={r} forced={s(a['Q'])} #2={len(two)} matching={m} "
             f"({'saturates' if m >= r else 'short by ' + str(r - m)}); (L-fresh) first failing step {a['fresh']}; "
             f"(L-nested) first failing step {a['nested']}; greedy - run: "
             + ", ".join(f"{so}/{pk} {v - r}" for (so, pk), v in a["greedy"].items())]
    seen = set()
    for j, Dj in enumerate(a["D"]):
        new2 = [i for i in a["adj"][j] if i not in seen]
        lines.append(f"    step {j}: D_j = {Dj}  2-positions {a['adj'][j]}  fresh {new2}")
        seen |= set(Dj)
    return "\n".join(lines)

def sweep(nlist, filt=None, header="", collect=None):
    print(header)
    first = {}; collected = []
    for n in nlist:
        stat = {c: dict(words=0, fresh=0, nested=0, sat=0, kill=0, minm=99, mg={o: 99 for o in ORDERS}, ofail={o: 0 for o in ORDERS},
                        below={o: 0 for o in ORDERS}) for c in (2, 3)}
        for W in words(n):
            if filt and not filt(W): continue
            for c in (2, 3):
                a = analyse(W, c)
                if a is None: continue
                st = stat[c]; st["words"] += 1
                sat = a["m"] >= a["r"]
                st["sat"] += sat; st["minm"] = min(st["minm"], a["m"] - a["r"])
                if not sat: first.setdefault(("short", c), a)
                if a["fresh"] is not None:
                    st["fresh"] += 1
                    first.setdefault(("fresh", c), a)
                    if sat:
                        st["kill"] += 1; first.setdefault(("kill", c), a)
                if a["nested"] is not None:
                    st["nested"] += 1; first.setdefault(("nested", c), a)
                for o, v in a["greedy"].items():
                    st["mg"][o] = min(st["mg"][o], v - a["r"])
                    if sat and v < a["r"]:
                        st["ofail"][o] += 1; first.setdefault(("order", o, c), a)
                    if v < a["m"]:
                        st["below"][o] += 1; first.setdefault(("below-max", o, c), a)
                if sat and a["fresh"] is None and a["r"] >= 2: first.setdefault(("fresh-ok", c), a)
                if collect and collect(a): collected.append(a)
        for c in (2, 3):
            st = stat[c]
            print(f"n={n} c={c}: words(run>=1) {st['words']}, matching saturates {st['sat']}, min(matching-run) {st['minm']}, "
                  f"(L-fresh) fails {st['fresh']}, KILL (fresh fails and matching saturates) {st['kill']}, "
                  f"(L-nested) fails {st['nested']}; min(greedy-run) "
                  + ", ".join(f"{so}/{pk} {v}" for (so, pk), v in st["mg"].items())
                  + "; order fails on saturating words "
                  + ", ".join(f"{so}/{pk} {v}" for (so, pk), v in st["ofail"].items())
                  + "; order below the maximum matching "
                  + ", ".join(f"{so}/{pk} {v}" for (so, pk), v in st["below"].items()))
    for key in sorted(first, key=str):
        print(f"FIRST WITNESS {key}:")
        print(describe(first[key]))
    return first, collected

mode = sys.argv[1] if len(sys.argv) > 1 else "all"
if mode == "all":
    NMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 14
    sweep(range(1, NMAX + 1), header=f"all hard-core W, n = 1..{NMAX}, both c")
elif mode == "word":
    W = tuple(int(x) for x in sys.argv[2])
    for c in (2, 3):
        a = analyse(W, c)
        print(describe(a) if a else f"W={s(W)} c={c}: run 0")
elif mode == "n18":
    only22 = len(sys.argv) > 2 and sys.argv[2] == "only22"
    filt = (lambda W: (2, 2) in zip(W, W[1:])) if only22 else None
    first, fails = sweep([18], filt=filt, header=f"hard-core W, n = 18{' restricted to words with a 22 factor' if only22 else ''}, both c",
                         collect=lambda a: a["greedy"][("forward", "oldest")] < a["r"])
    print(f"OLDEST-UNUSED (forward/oldest) FAILURES, all {len(fails)} of them:")
    for a in fails:
        print(describe(a))
