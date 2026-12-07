"""Exact SAT census of proper irreducible positive-entropy F^p-invariant SFTs.

An (m+1)-block SFT is encoded by its essential word set E (bit e_w per word w of
length m+1, word bit 0 = leftmost site = most significant bit). See SCOPE.md.

Usage: uv run --no-project python census.py [--mmax M] [--ps 1,2,3,4] [--timeout S]
Writes census.json next to this file.
"""

import argparse
import json
import os
import sys
import time
from collections import defaultdict

from pysat.solvers import Solver

HERE = os.path.dirname(os.path.abspath(__file__))


def rule30_cell(a, b, c):
    return a ^ (b | c)


def rule_cell_from_number(rule):
    return lambda a, b, c: (rule >> (4 * a + 2 * b + c)) & 1


def step_word(u, n, cell):
    """One CA step on an n-bit word; returns the (n-2)-bit image."""
    out = 0
    for k in range(n - 2):  # k = LSB index of output bit
        a = (u >> (k + 2)) & 1
        b = (u >> (k + 1)) & 1
        c = (u >> k) & 1
        out |= cell(a, b, c) << k
    return out


def image_table(n, p, cell):
    """F^p image of every n-bit word (length n-2p), vectorised over all words."""
    import numpy as np

    u = np.arange(1 << n, dtype=np.int64)
    length = n
    table = np.array([cell((i >> 2) & 1, (i >> 1) & 1, i & 1) for i in range(8)], dtype=np.int64)
    for _ in range(p):
        out = np.zeros_like(u)
        for k in range(length - 2):
            out |= table[(u >> k) & 7] << k
        u = out
        length -= 2
    return u.tolist()


def invariance_clauses(m, p, cell):
    L = m + 1
    n = L + 2 * p
    M = (1 << L) - 1
    img = image_table(n, p, cell)
    clauses = set()
    for u in range(1 << n):
        wins = {(u >> (n - L - j)) & M for j in range(2 * p + 1)}
        y = img[u]
        if y in wins:
            continue  # tautology
        clauses.add(tuple(sorted(-(w + 1) for w in wins)) + (y + 1,))
    return [list(c) for c in clauses]


def essential_clauses(m):
    L = m + 1
    M = (1 << L) - 1
    cl = []
    for w in range(1 << L):
        succ = [((w << 1) & M) | b for b in (0, 1)]
        pred = [(w >> 1) | (b << m) for b in (0, 1)]
        cl.append([-(w + 1)] + [s + 1 for s in succ])
        cl.append([-(w + 1)] + [q + 1 for q in pred])
    return cl


def sccs(vertices, adj):
    """Iterative Tarjan. Returns list of vertex lists."""
    index = {}
    low = {}
    onstack = set()
    stack = []
    out = []
    counter = [0]
    for root in vertices:
        if root in index:
            continue
        work = [(root, iter(adj[root]))]
        index[root] = low[root] = counter[0]
        counter[0] += 1
        stack.append(root)
        onstack.add(root)
        while work:
            v, it = work[-1]
            advanced = False
            for w in it:
                if w not in index:
                    index[w] = low[w] = counter[0]
                    counter[0] += 1
                    stack.append(w)
                    onstack.add(w)
                    work.append((w, iter(adj[w])))
                    advanced = True
                    break
                elif w in onstack:
                    low[v] = min(low[v], index[w])
            if advanced:
                continue
            work.pop()
            if work:
                low[work[-1][0]] = min(low[work[-1][0]], low[v])
            if low[v] == index[v]:
                comp = []
                while True:
                    x = stack.pop()
                    onstack.discard(x)
                    comp.append(x)
                    if x == v:
                        break
                out.append(comp)
    return out


def graph_of(E, m):
    L = m + 1
    M = (1 << L) - 1
    Vm = (1 << m) - 1
    adj = defaultdict(list)
    verts = set()
    for w in E:
        s, t = w >> 1, w & Vm
        adj[s].append(t)
        verts.add(s)
        verts.add(t)
    return sorted(verts), adj


def component_edge_sets(E, m):
    Vm = (1 << m) - 1
    verts, adj = graph_of(E, m)
    comps = sccs(verts, adj)
    cid = {v: i for i, c in enumerate(comps) for v in c}
    inner = defaultdict(set)
    for w in E:
        s, t = w >> 1, w & Vm
        if cid[s] == cid[t]:
            inner[cid[s]].add(w)
    return comps, cid, inner


def exact_invariant(E, m, p, cell):
    """Direct check: all words of length m+1+2p in L(X_E) map into E (E essential)."""
    E = set(E)
    L = m + 1
    M = (1 << L) - 1
    n = L + 2 * p
    # enumerate paths by extension
    words = list(E)
    length = L
    while length < n:
        words = [(u << 1) | b for u in words for b in (0, 1) if (((u << 1) | b) & M) in E]
        length += 1
    for u in words:
        v = u
        ln = n
        for _ in range(p):
            v = step_word(v, ln, cell)
            ln -= 2
        if v not in E:
            return False
    return True


def is_essential(E, m):
    M = (1 << (m + 1)) - 1
    E = set(E)
    for w in E:
        if not any((((w << 1) & M) | b) in E for b in (0, 1)):
            return False
        if not any(((w >> 1) | (b << m)) in E for b in (0, 1)):
            return False
    return True


def branching(E, m):
    E = set(E)
    return any((2 * v in E and 2 * v + 1 in E) for v in range(1 << m))


def perron_entropy(E, m):
    import numpy as np

    Vm = (1 << m) - 1
    A = np.zeros((1 << m, 1 << m))
    for w in E:
        A[w >> 1, w & Vm] = 1
    ev = max(abs(np.linalg.eigvals(A)))
    return float(np.log2(ev)) if ev > 0 else float("-inf")


def solve(m, p, cell, exclude_constants=True, irreducible=True, branch=True,
          enumerate_all=True, max_models=100000, timeout=None, backend="cadical153"):
    L = m + 1
    NW = 1 << L
    M = NW - 1
    clauses = invariance_clauses(m, p, cell) + essential_clauses(m)
    top = NW
    if exclude_constants:
        clauses += [[-1], [-(M + 1)]]
    if branch:
        dvars = []
        for v in range(1 << m):
            top += 1
            d = top
            dvars.append(d)
            clauses += [[-d, 2 * v + 1], [-d, 2 * v + 2]]
        clauses.append(dvars)
    else:
        clauses.append(list(range(1, NW + 1)))  # nonempty
    t0 = time.time()
    found = []
    cuts = 0
    status = "complete"
    with Solver(name=backend, bootstrap_with=clauses) as s:
        while True:
            if timeout is not None and time.time() - t0 > timeout:
                status = "timeout"
                break
            if not s.solve():
                break
            model = s.get_model()
            E = frozenset(w for w in range(NW) if model[w] > 0)
            assert is_essential(E, m)
            assert exact_invariant(E, m, p, cell)
            if irreducible:
                comps, cid, inner = component_edge_sets(E, m)
                nontriv = [c for c in comps if inner[cid[c[0]]]]
                if len(nontriv) == 1 and len(inner[cid[nontriv[0][0]]]) == len(E):
                    found.append(E)
                    s.add_clause([-(w + 1) for w in E] + [w + 1 for w in range(NW) if w not in E])
                    if not enumerate_all or len(found) >= max_models:
                        status = "stopped" if len(found) >= max_models else status
                        break
                    continue
                # record irreducible components that are solutions in their own right
                for c in nontriv:
                    Ec = frozenset(inner[cid[c[0]]])
                    if (is_essential(Ec, m) and (not branch or branching(Ec, m))
                            and exact_invariant(Ec, m, p, cell)
                            and (not exclude_constants or (0 not in Ec and M not in Ec))
                            and Ec not in found):
                        found.append(Ec)
                        s.add_clause([-(w + 1) for w in Ec] + [w + 1 for w in range(NW) if w not in Ec])
                # cuts from source and sink SCCs of the condensation
                Vm = (1 << m) - 1
                verts = set(cid)
                for comp in nontriv:
                    S = set(comp)
                    k = cid[comp[0]]
                    e_in = next(iter(inner[k]))
                    has_in = any((w >> 1) not in S and (w & Vm) in S for w in E)
                    has_out = any((w >> 1) in S and (w & Vm) not in S for w in E)
                    e_other = next(w for w in E if (w >> 1) not in S)
                    if not has_in:
                        entering = [w + 1 for w in range(NW) if (w >> 1) not in S and (w & Vm) in S]
                        s.add_clause([-(e_in + 1), -(e_other + 1)] + entering)
                        cuts += 1
                    if not has_out:
                        e_other2 = next(w for w in E if (w & Vm) not in S)
                        leaving = [w + 1 for w in range(NW) if (w >> 1) in S and (w & Vm) not in S]
                        s.add_clause([-(e_in + 1), -(e_other2 + 1)] + leaving)
                        cuts += 1
            else:
                found.append(E)
                s.add_clause([-(w + 1) for w in E] + [w + 1 for w in range(NW) if w not in E])
                if len(found) >= max_models:
                    status = "stopped"
                    break
    return {
        "m": m, "p": p, "status": status, "solutions": len(found),
        "cuts": cuts, "seconds": round(time.time() - t0, 3),
        "models": [sorted(E) for E in found],
        "n_invariance_clauses": len(invariance_clauses(m, p, cell)) if m <= 4 else None,
    }


def reducible_scan(m, p, cell, timeout, max_models=200000):
    """Enumerate every essential constant-free F^p-invariant E with a branching
    vertex (reducible allowed) and report any positive-entropy component."""
    r = solve(m, p, cell, irreducible=False, timeout=timeout, max_models=max_models)
    pos = []
    for E in r["models"]:
        comps, cid, inner = component_edge_sets(E, m)
        for c in comps:
            Ec = inner[cid[c[0]]]
            if Ec and branching(Ec, m):
                pos.append(sorted(Ec))
    return {"m": m, "p": p, "status": r["status"], "reducible_solutions": r["solutions"],
            "positive_entropy_components": pos, "seconds": r["seconds"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mmax", type=int, default=6)
    ap.add_argument("--ps", default="1,2,3,4")
    ap.add_argument("--timeout", type=float, default=600)
    ap.add_argument("--out", default=None)
    ap.add_argument("--mode", choices=["irreducible", "reducible"], default="irreducible")
    ap.add_argument("--mmin", type=int, default=1)
    args = ap.parse_args()
    if args.out is None:
        args.out = os.path.join(HERE, "census.json" if args.mode == "irreducible" else "census_reducible.json")
    if args.mode == "reducible":
        res = json.load(open(args.out)) if os.path.exists(args.out) else {"rule": 30, "rows": []}
        for m in range(args.mmin, args.mmax + 1):
            for p in [int(x) for x in args.ps.split(",")]:
                if any(x["m"] == m and x["p"] == p and x["status"] == "complete" for x in res["rows"]):
                    continue
                r = reducible_scan(m, p, rule30_cell, args.timeout)
                res["rows"] = [x for x in res["rows"] if (x["m"], x["p"]) != (m, p)] + [r]
                print(json.dumps({k: r[k] for k in ("m", "p", "status", "reducible_solutions", "seconds")}),
                      "posent", len(r["positive_entropy_components"]), flush=True)
                json.dump(res, open(args.out, "w"), indent=1)
                if r["status"] != "complete":
                    print("wall reached", file=sys.stderr)
                    return
        return
    ps = [int(x) for x in args.ps.split(",")]
    res = {"rule": 30, "rows": []}
    if os.path.exists(args.out):
        res = json.load(open(args.out))
    done = {(r["m"], r["p"]) for r in res["rows"] if r["status"] == "complete"}
    for m in range(args.mmin, args.mmax + 1):
        for p in ps:
            if (m, p) in done:
                continue
            r = solve(m, p, rule30_cell, timeout=args.timeout)
            for E in r["models"]:
                r.setdefault("entropies", []).append(perron_entropy(E, m))
            res["rows"] = [x for x in res["rows"] if (x["m"], x["p"]) != (m, p)] + [r]
            print(json.dumps({k: r[k] for k in ("m", "p", "status", "solutions", "cuts", "seconds")}), flush=True)
            json.dump(res, open(args.out, "w"), indent=1)
            if r["status"] == "timeout":
                print("wall reached", file=sys.stderr)
                return


if __name__ == "__main__":
    main()
