"""Two-step capacity Q_2 and the capped-count automaton for Rule 30 and Rule 210 frontiers.

The construction of RESULTS-bounded-capacity-language.md section 2 (capped_edge / root / terminal
in experiments/rule30/bounded_capacity_language.py) is restated with the rule's g in place of OR:
memory (p,u,v) after the original, second-scan memory (U,V), one original symbol x = (a,b) gives

    v' = v XOR g(p,b),  u' = u XOR g(v',a),  V' = V XOR g(u,v'),  U' = U XOR g(V',u').

Acceptance applies the generic guard of cap18_frontier_control.py twice: the first guard on the
memory (u,v,alpha=p), then the second scan continues over the birth symbol and the second guard is
tested on (U,V) continued. Counts saturate at K+1. Legal origins are the two symbols
cap18_frontier_control.legal_origins gives: 2 and 3 for Rule 30, 2 and 1 for Rule 210.

At K = 17 and g = OR the reachable graph must have 62 states and 133 edges with capacities
{1,2,6,12} only (RESULTS-capacity17-mortality.md section 2); that is the validation of this
restatement. The same machine is then built for Rule 210.

A second, independent census enumerates every legal original of length r <= R, groups the ones
surviving two updates by (r, s_0, s_1, Z^2(w)) to get Q_2 directly, and records lifetime N and
repeats D per capacity, with the survival inequality r + N + 1 <= 2^(D+1)(r+2) tested on every
successful prefix.
"""
import argparse
import json
import sys
import time
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cap18_frontier_control import G, legal_origins, zstep, repeats  # noqa: E402

MEMORIES = tuple(product((0, 1), repeat=3))  # (p, u, v)
INDEX = {q: i for i, q in enumerate(MEMORIES)}


def guard(g, u, v, alpha):
    c1 = g[(1, 0)]
    b_new = v ^ g[(alpha, 1)]
    ok = (u ^ g[(b_new, 0)]) == c1
    return ok, (c1, b_new), 1 ^ b_new


def capped_edge(g, state, y, cap):
    U, V, weights = state
    UU, VV = y >> 1, y & 1
    following = [0] * 8
    for j, (p, u, v) in enumerate(MEMORIES):
        if not weights[j]:
            continue
        for a, b in product((0, 1), repeat=2):
            vv = v ^ g[(p, b)]
            uu = u ^ g[(vv, a)]
            if V ^ g[(u, vv)] != VV or U ^ g[(VV, uu)] != UU:
                continue
            i = INDEX[a, uu, vv]
            following[i] = min(cap + 1, following[i] + weights[j])
    return (UU, VV, tuple(following)) if any(following) else None


def roots(g):
    out = []
    for sym in legal_origins(g):
        a, b = sym >> 1, sym & 1
        v1 = g[(0, b)]
        u1 = g[(v1, a)]
        V1 = g[(0, v1)]
        U1 = g[(V1, u1)]
        weights = [0] * 8
        weights[INDEX[a, u1, v1]] = 1
        out.append((U1, V1, tuple(weights)))
    return out


def terminal(g, state, cap):
    U, V, weights = state
    counts = {}
    for j, (p, u, v) in enumerate(MEMORIES):
        if not weights[j]:
            continue
        ok1, (c1, b1), s0 = guard(g, u, v, p)
        if not ok1:
            continue
        V2 = V ^ g[(u, b1)]
        U2 = U ^ g[(V2, c1)]
        ok2, _, s1 = guard(g, U2, V2, c1)
        if not ok2:
            continue
        counts[(s0, s1)] = min(cap + 1, counts.get((s0, s1), 0) + weights[j])
    return tuple((s0, s1, n) for (s0, s1), n in sorted(counts.items()) if 0 < n <= cap)


def capacity_graph(g, cap):
    states = list(roots(g))
    ids = {s: i for i, s in enumerate(states)}
    edges = []
    for i, state in enumerate(states):
        for y in range(4):
            nxt = capped_edge(g, state, y, cap)
            if nxt is None:
                continue
            if nxt not in ids:
                ids[nxt] = len(states)
                states.append(nxt)
            edges.append((i, y, ids[nxt]))
    accept = {i: terminal(g, s, cap) for i, s in enumerate(states)}
    # co-accessible states and cycles among them
    rev = {}
    for i, y, j in edges:
        rev.setdefault(j, []).append(i)
    co = {i for i, t in accept.items() if t}
    stack = list(co)
    while stack:
        j = stack.pop()
        for i in rev.get(j, []):
            if i not in co:
                co.add(i)
                stack.append(i)
    adj = {}
    for i, y, j in edges:
        if i in co and j in co:
            adj.setdefault(i, []).append(j)
    # cycle detection in co-accessible subgraph
    color = {}
    cyclic = False

    def dfs(s):
        nonlocal cyclic
        stack2 = [(s, iter(adj.get(s, [])))]
        color[s] = 1
        while stack2:
            node, it = stack2[-1]
            for nb in it:
                if color.get(nb, 0) == 1:
                    cyclic = True
                elif color.get(nb, 0) == 0:
                    color[nb] = 1
                    stack2.append((nb, iter(adj.get(nb, []))))
                    break
            else:
                color[node] = 2
                stack2.pop()
    for s in co:
        if color.get(s, 0) == 0:
            dfs(s)
    caps = sorted({n for t in accept.values() for (_, _, n) in t})
    # accepted second-output words up to length 12 with labels (finite sample of the language)
    sample = []
    frontier = [(r, ()) for r in range(len(roots(g)))]
    for _ in range(12):
        nxt = []
        for i, word in frontier:
            for (i2, y, j) in edges:
                if i2 == i:
                    w2 = word + (y,)
                    if accept[j]:
                        sample.append(("".join(map(str, w2)), accept[j]))
                    nxt.append((j, w2))
        frontier = nxt
    return dict(states=len(states), edges=len(edges), accepting_states=sum(1 for t in accept.values() if t),
                co_accessible_states=len(co), accepted_language_infinite=cyclic, capacities=caps,
                accepted_words_len_le_12=len(sample), sample=sample[:40])


def census(g, max_r, cap):
    """Brute-force Q_2 over every legal original of length <= max_r."""
    by_cap = {}
    survival_violations = []
    immortal = []
    for r in range(1, max_r + 1):
        groups = {}
        data = {}
        for rest in product(range(4), repeat=r - 1):
            for o in legal_origins(g):
                w = (o,) + rest
                z1 = zstep(w, g)
                if z1 is None:
                    continue
                z2 = zstep(z1[0], g)
                if z2 is None:
                    continue
                key = (r, z1[1], z2[1], z2[0])
                groups.setdefault(key, []).append(w)
                # lifetime
                cur = w
                tape = []
                alive = True
                while len(tape) < cap:
                    z = zstep(cur, g)
                    if z is None:
                        alive = False
                        break
                    cur, s = z
                    tape.append(s)
                    N = len(tape)
                    D = repeats(tape)
                    if r + N + 1 > 2 ** (D + 1) * (r + 2) and len(survival_violations) < 5:
                        survival_violations.append(dict(word="".join(map(str, w)), r=r, N=N, D=D,
                                                        tape="".join(map(str, tape))))
                data[w] = (len(tape), repeats(tape), alive)
        for key, members in groups.items():
            q = len(members)
            for w in members:
                N, D, alive = data[w]
                e = by_cap.setdefault(q, dict(originals=0, max_N=0, max_D=0, immortal_at_cap=0, min_r=r))
                e['originals'] += 1
                e['max_N'] = max(e['max_N'], N)
                e['max_D'] = max(e['max_D'], D)
                if alive:
                    e['immortal_at_cap'] += 1
                    if len(immortal) < 5:
                        immortal.append(dict(word="".join(map(str, w)), r=r, Q2=q))
    return dict(by_capacity={str(k): v for k, v in sorted(by_cap.items())},
                capacities_le_17=sorted(k for k in by_cap if k <= 17),
                max_N_over_Q2_le_17=max((v['max_N'] for k, v in by_cap.items() if k <= 17), default=0),
                max_D_over_Q2_le_17=max((v['max_D'] for k, v in by_cap.items() if k <= 17), default=0),
                immortal_examples=immortal, survival_inequality_violations=survival_violations)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cap', type=int, default=17)
    ap.add_argument('--max-r', type=int, default=8)
    ap.add_argument('--lifetime-cap', type=int, default=60)
    ap.add_argument('--output', type=Path, default=HERE / 'cap18_capacity_control.json')
    args = ap.parse_args()
    t0 = time.monotonic()
    res = {'date': '2026-09-29', 'K': args.cap, 'census_max_r': args.max_r, 'lifetime_cap': args.lifetime_cap}
    for rule in (30, 210):
        g = G[rule]
        res[str(rule)] = dict(legal_origins=legal_origins(g), automaton=capacity_graph(g, args.cap),
                              census=census(g, args.max_r, args.lifetime_cap))
        a = res[str(rule)]['automaton']
        c = res[str(rule)]['census']
        print(rule, 'automaton', {k: v for k, v in a.items() if k != 'sample'})
        print(rule, 'census', c['capacities_le_17'], c['max_N_over_Q2_le_17'], c['max_D_over_Q2_le_17'],
              c['immortal_examples'], c['survival_inequality_violations'][:2])
    a30 = res['30']['automaton']
    res['rule30_validation'] = dict(states_62=a30['states'] == 62, edges_133=a30['edges'] == 133,
                                    capacities_1_2_6_12=a30['capacities'] == [1, 2, 6, 12])
    res['seconds'] = round(time.monotonic() - t0, 1)
    args.output.write_text(json.dumps(res, indent=1))
    print(res['rule30_validation'], 'seconds', res['seconds'])


if __name__ == '__main__':
    main()
