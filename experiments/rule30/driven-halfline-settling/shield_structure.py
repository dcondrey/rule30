"""Can the free-exterior shield abstraction prove settling at all?

Forcing (one eventual behaviour for every right row) is the wrong target: it is
false for Rule 30 at these words, since distinct finite seeds have distinct
eventual Z-periods.  The abstraction can still prove settling if every infinite
path of the macro-step automaton on the reachable cycle set has eventually
periodic Z-output.

For a finite labelled graph that holds iff no state carries two distinct cycles
with different Z-labels: two such cycles can be concatenated in an aperiodic
pattern.  A sufficient structural condition is that every state of the cycle set
has out-degree one inside it, so the set is a disjoint union of simple cycles.
This script measures the out-degree distribution and, when it exceeds one, looks
for an explicit pair of cycles through one state whose Z-labels differ, which is
a certificate that the free-exterior abstraction cannot prove settling at that j.
"""
from __future__ import annotations
import argparse, json, time
from shield_certificate import transition


def cycle_set(ww, rule, j, maxsteps=4000):
    p = len(ww)
    succ = transition(j, rule)
    S = frozenset(range(1 << j))
    seen, hist = {}, []
    for t in range(maxsteps):
        key = (S, t % p)
        if key in seen:
            return hist[seen[key]:], succ, seen[key]
        seen[key] = t
        hist.append((S, t % p))
        S = frozenset(n for b in S for n in succ[ww[t % p]][b])
    return None, succ, None


def macro(ww, succ, S0, ph):
    """One drive period from each window of S0, starting at drive phase ph:
    successors and the Z-label (the x_1 bits at the zero times of the drive)."""
    p = len(ww)
    out = {}
    for b in S0:
        frontier = {(b, ())}
        for k in range(p):
            c = ww[(ph + k) % p]
            nxt = set()
            for cur, lab in frontier:
                l2 = lab + ((cur & 1,) if c == 0 else ())
                for n in succ[c][cur]:
                    nxt.add((n, l2))
            frontier = nxt
        out[b] = frontier
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--words", default="0001,0011,0111")
    ap.add_argument("--js", default="10,12,14,16")
    ap.add_argument("--rules", default="30,210")
    ap.add_argument("--json", default="shield-structure.json")
    a = ap.parse_args()
    rows = []
    t0 = time.time()
    for rule in [int(x) for x in a.rules.split(",")]:
        for w in a.words.split(","):
            ww = tuple(int(ch) for ch in w)
            for j in [int(x) for x in a.js.split(",")]:
                cyc, succ, onset = cycle_set(ww, rule, j)
                S0, ph = cyc[0]
                m = macro(ww, succ, S0, ph)
                lab_of = {b: {lab for n, lab in m[b] if n in S0} for b in S0}
                deg = {}
                multilabel = []
                for b, fr in m.items():
                    tgt = {n for n, _ in fr if n in S0}
                    labs = {lab for n, lab in fr if n in S0}
                    deg[len(tgt)] = deg.get(len(tgt), 0) + 1
                    if len(labs) > 1 and len(multilabel) < 3:
                        multilabel.append({"window": b,
                                           "labels": sorted("".join(map(str, l))
                                                            for l in labs)})
                # terminal strongly connected components of the macro graph
                adj = {b: {n for n, _ in m[b] if n in S0} for b in S0}
                idx, low, st, on, comp, cid = {}, {}, [], set(), {}, [0]
                def strong(root):
                    stack = [(root, iter(adj[root]))]
                    idx[root] = low[root] = len(idx); st.append(root); on.add(root)
                    while stack:
                        v, it = stack[-1]
                        for u in it:
                            if u not in idx:
                                idx[u] = low[u] = len(idx)
                                st.append(u); on.add(u)
                                stack.append((u, iter(adj[u]))); break
                            if u in on:
                                low[v] = min(low[v], idx[u])
                        else:
                            stack.pop()
                            if stack:
                                low[stack[-1][0]] = min(low[stack[-1][0]], low[v])
                            if low[v] == idx[v]:
                                c = []
                                while True:
                                    x = st.pop(); on.discard(x); comp[x] = cid[0]
                                    c.append(x)
                                    if x == v: break
                                cid[0] += 1
                for b in S0:
                    if b not in idx: strong(b)
                groups = {}
                for b, c in comp.items(): groups.setdefault(c, []).append(b)
                terminal = [g for c, g in groups.items()
                            if all(comp[u] == c for b in g for u in adj[b])]
                tlabels = [sorted({"".join(map(str, l)) for b in g for l in lab_of[b]})
                           for g in terminal]
                rec = {"rule": rule, "w": w, "j": j, "onset": onset,
                       "sccs": len(groups), "terminal_sccs": len(terminal),
                       "terminal_sizes": sorted(len(g) for g in terminal)[:6],
                       "terminal_label_sets": tlabels[:6],
                       "terminal_with_mixed_labels": sum(1 for L in tlabels if len(L) > 1),
                       "cycle_states": len(S0),
                       "out_degree_hist": {str(k): v for k, v in sorted(deg.items())},
                       "disjoint_cycles": set(deg) == {1},
                       "states_with_two_labels": sum(
                           1 for b, fr in m.items()
                           if len({lab for n, lab in fr if n in S0}) > 1),
                       "label_examples": multilabel}
                rows.append(rec)
                print(f"rule {rule:3d} w={w} j={j}: states {len(S0):6d}  "
                      f"out-degree {rec['out_degree_hist']}  "
                      f"disjoint cycles {rec['disjoint_cycles']}  "
                      f"two-label states {rec['states_with_two_labels']}  "
                      f"terminal SCCs {rec['terminal_sccs']} sizes "
                      f"{rec['terminal_sizes']} mixed-label {rec['terminal_with_mixed_labels']}"
                      f"  [{time.time()-t0:.0f}s]", flush=True)
    json.dump({"rows": rows}, open(a.json, "w"), indent=1)
    print("wrote", a.json)


if __name__ == "__main__":
    main()
