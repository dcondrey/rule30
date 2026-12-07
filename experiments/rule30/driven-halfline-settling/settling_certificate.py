"""A settling certificate from the free-exterior window automaton.

Window = cells 1..j of the right half-line; the cell at j+1 is chosen
adversarially at every step, so the true orbit of any infinite right row is one
path of the resulting nondeterministic automaton.  Group steps into one drive
period and label each macro-step with the x_1 bits at the zero times of the
drive, which is exactly the contribution to rho|Z(c) over that period.

Two facts make the certificate possible.

  (L)  The label is a function of the source window alone: the exterior cell
       needs j steps to reach column 1 and j >= p, so it cannot affect the label
       of the current period.  Checked exhaustively, not assumed.

  (S)  Every infinite path eventually stays inside one strongly connected
       component, because the SCC quotient is a DAG.

So if every SCC that contains a cycle has all of its windows carrying the same
label, then the Z-trace of EVERY infinite right row is eventually the periodic
repetition of one label word, with period dividing the number of zeros per drive
period.  That is a proof of settling, uniform in the right row, and with the
per-word exclusion it excludes the word as an eventual centre column.

A mixed-label cyclic SCC is not a counterexample: it only means this abstraction
at this j does not decide the word.
"""
from __future__ import annotations
import argparse, json, sys, time
from shield_certificate import transition


def cycle_set(ww, rule, j, maxsteps=4000):
    p = len(ww)
    succ = transition(j, rule)
    S = frozenset(range(1 << j))
    seen, hist = {}, []
    for t in range(maxsteps):
        key = (S, t % p)
        if key in seen:
            S0, ph = hist[seen[key]]
            return S0, ph, succ, seen[key]
        seen[key] = t
        hist.append((S, t % p))
        S = frozenset(n for b in S for n in succ[ww[t % p]][b])
    raise RuntimeError("reachable set did not cycle")


def macro(ww, succ, S0, ph):
    """b -> (set of successors in S0, set of labels)."""
    p = len(ww)
    adj, lab = {}, {}
    for b in S0:
        frontier = {(b, ())}
        for k in range(p):
            c = ww[(ph + k) % p]
            nxt = set()
            for cur, l in frontier:
                l2 = l + ((cur & 1,) if c == 0 else ())
                for n in succ[c][cur]:
                    nxt.add((n, l2))
            frontier = nxt
        adj[b] = {n for n, _ in frontier if n in S0}
        lab[b] = {l for _, l in frontier}
    return adj, lab


def sccs(adj):
    """Kosaraju, iterative.  Chosen over Tarjan because the iterative Tarjan
    written first merged components: it reported one cyclic component where a
    mutual-reachability grouping found five, and the counts are quoted."""
    order, seen = [], set()
    for root in adj:
        if root in seen:
            continue
        stack = [(root, iter(adj[root]))]
        seen.add(root)
        while stack:
            v, it = stack[-1]
            for u in it:
                if u not in seen:
                    seen.add(u)
                    stack.append((u, iter(adj[u])))
                    break
            else:
                stack.pop()
                order.append(v)
    rev = {b: set() for b in adj}
    for b, us in adj.items():
        for u in us:
            rev[u].add(b)
    comp, groups = {}, {}
    for v in reversed(order):
        if v in comp:
            continue
        cid = len(groups)
        g, stack = [], [v]
        comp[v] = cid
        while stack:
            x = stack.pop()
            g.append(x)
            for y in rev[x]:
                if y not in comp:
                    comp[y] = cid
                    stack.append(y)
        groups[cid] = g
    return groups


def certify(ww, rule, j):
    S0, ph, succ, onset = cycle_set(ww, rule, j)
    adj, lab = macro(ww, succ, S0, ph)
    bad = [b for b in S0 if len(lab[b]) != 1]
    if bad:
        return {"label_is_state_function": False, "bad_windows": bad[:4]}
    L = {b: next(iter(lab[b])) for b in S0}
    groups = sccs(adj)
    cyclic, mixed = [], []
    for g in groups.values():
        has_cycle = len(g) > 1 or (g[0] in adj[g[0]])
        if not has_cycle:
            continue
        labels = sorted({L[b] for b in g})
        cyclic.append((len(g), labels))
        if len(labels) > 1:
            mixed.append((len(g), ["".join(map(str, x)) for x in labels[:3]]))
    certified = not mixed
    return {
        "label_is_state_function": True,
        "onset": onset, "phase": ph, "windows": len(S0),
        "sccs": len(groups), "cyclic_sccs": len(cyclic),
        "cyclic_scc_sizes": sorted(n for n, _ in cyclic)[-6:],
        "mixed_label_cyclic_sccs": len(mixed),
        "mixed_examples": mixed[:3],
        "certified": certified,
        "labels": sorted({"".join(map(str, l)) for _, ls in cyclic for l in ls}),
        "zeros_per_period": sum(1 for c in ww if c == 0),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--words", default="0001,0011,0111")
    ap.add_argument("--js", default="10,12,14,16")
    ap.add_argument("--rules", default="30,210,90")
    ap.add_argument("--json", default="settling-certificate.json")
    a = ap.parse_args()
    rows = []
    t0 = time.time()
    for rule in [int(x) for x in a.rules.split(",")]:
        for w in a.words.split(","):
            ww = tuple(int(ch) for ch in w)
            for j in [int(x) for x in a.js.split(",")]:
                if j < len(ww):
                    continue
                r = certify(ww, rule, j)
                r.update(rule=rule, w=w, j=j, p=len(ww))
                rows.append(r)
                print(f"rule {rule:3d} w={w:9s} j={j:2d}: windows "
                      f"{r.get('windows','-'):6} cyclic SCCs {r.get('cyclic_sccs','-'):4} "
                      f"mixed {r.get('mixed_label_cyclic_sccs','-'):4}  "
                      f"CERTIFIED {r['certified'] if 'certified' in r else 'n/a'}  "
                      f"labels {r.get('labels')}  [{time.time()-t0:.0f}s]", flush=True)
    json.dump({"rows": rows}, open(a.json, "w"), indent=1)
    print("wrote", a.json)


if __name__ == "__main__":
    sys.exit(main())
