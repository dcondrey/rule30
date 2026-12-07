"""Pre-registered probe: do powers of the body2 transport g = s(0,1,1) o s(1,0,1) have a finite nucleus?

See PREREGISTRATION-body2-transport-contraction.md. Elements are finite Mealy
automorphisms of the 4-ary tree in canonical minimized form.
"""
import hashlib
import json
import sys
import time
from math import lcm
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from history_locality_certificate import column_step  # noqa: E402

CAP = 20000
MAX_POWER = 256
ORDER_LEVELS = 10
M2_SECONDS = 600
M3_SECONDS = 600
STATE_BUDGET = 1_000_000

# An element is (perms, succs): perms[i] is a 4-tuple, succs[i] a 4-tuple of state indices, root 0.


def letter_automaton():
    """The 8 letter machines s(p,a,b), state index 4p+2a+b."""
    perms, succs = [], []
    for idx in range(8):
        p, a, b = idx >> 2, (idx >> 1) & 1, idx & 1
        perm, succ = [], []
        for x in range(4):
            u, v = x >> 1, x & 1
            V = v ^ (p | b)
            U = u ^ (V | a)
            perm.append(2*U + V)
            succ.append(4*u + 2*U + V)
        perms.append(tuple(perm))
        succs.append(tuple(succ))
    return perms, succs


def canonical(perms, succs, root=0):
    """Minimize by partition refinement, then BFS-renumber from root."""
    reach, stack = {root}, [root]
    while stack:
        i = stack.pop()
        for j in succs[i]:
            if j not in reach:
                reach.add(j)
                stack.append(j)
    states = sorted(reach)
    block = {i: perms[i] for i in states}
    count = len(set(block.values()))
    while True:
        sig = {i: (block[i], tuple(block[j] for j in succs[i])) for i in states}
        ids = {s: k for k, s in enumerate(sorted(set(sig.values()), key=repr))}
        new = {i: ids[sig[i]] for i in states}
        if len(ids) == count:
            block = new
            break
        block, count = new, len(ids)
    rep = {}
    for i in states:
        rep.setdefault(block[i], i)
    order, index = [block[root]], {block[root]: 0}
    k = 0
    while k < len(order):
        c = order[k]
        for j in succs[rep[c]]:
            if block[j] not in index:
                index[block[j]] = len(order)
                order.append(block[j])
        k += 1
    out_p = tuple(perms[rep[c]] for c in order)
    out_s = tuple(tuple(index[block[j]] for j in succs[rep[c]]) for c in order)
    return out_p, out_s


def compose(after, before):
    """Apply `before` first, then `after`."""
    ap, as_ = after
    bp, bs = before
    index, perms, succs, queue = {(0, 0): 0}, [], [], [(0, 0)]
    k = 0
    while k < len(queue):
        i, j = queue[k]
        perm, succ = [], []
        for x in range(4):
            y = bp[j][x]
            perm.append(ap[i][y])
            nxt = (as_[i][y], bs[j][x])
            if nxt not in index:
                index[nxt] = len(queue)
                queue.append(nxt)
            succ.append(index[nxt])
        perms.append(tuple(perm))
        succs.append(tuple(succ))
        k += 1
    return canonical(perms, succs)


def inverse(elem):
    perms, succs = elem
    ip, is_ = [], []
    for i in range(len(perms)):
        inv = [0]*4
        for x in range(4):
            inv[perms[i][x]] = x
        ip.append(tuple(inv))
        is_.append(tuple(succs[i][inv[y]] for y in range(4)))
    return canonical(ip, is_)


def sub(elem, i):
    return canonical(elem[0], elem[1], i)


def cycle_states(succs):
    """States on a directed cycle (iterative Tarjan). In a minimized automaton distinct states are distinct elements."""
    n = len(succs)
    index, low, on_stack = [-1]*n, [0]*n, [False]*n
    stack, result, counter = [], [], 0
    for root in range(n):
        if index[root] >= 0:
            continue
        work = [(root, 0)]
        while work:
            v, i = work.pop()
            if i == 0:
                index[v] = low[v] = counter
                counter += 1
                stack.append(v)
                on_stack[v] = True
            if i < 4:
                work.append((v, i+1))
                w = succs[v][i]
                if index[w] < 0:
                    work.append((w, 0))
                elif on_stack[w]:
                    low[v] = min(low[v], index[w])
                continue
            for w in succs[v]:
                if on_stack[w] and index[w] > index[v]:
                    low[v] = min(low[v], low[w])
            if low[v] == index[v]:
                comp = []
                while True:
                    w = stack.pop()
                    on_stack[w] = False
                    comp.append(w)
                    if w == v:
                        break
                if len(comp) > 1 or v in succs[v]:
                    result.extend(comp)
    return result


def post_recurrent_states(succs):
    reach = set(cycle_states(succs))
    stack = list(reach)
    while stack:
        t = stack.pop()
        for j in succs[t]:
            if j not in reach:
                reach.add(j)
                stack.append(j)
    return reach


def post_recurrent(elem):
    """R*(x): states reachable from a state lying on a cycle, as canonical elements."""
    return {sub(elem, s) for s in post_recurrent_states(elem[1])}


def all_sections(elem):
    return {sub(elem, s) for s in range(len(elem[0]))}


IDENTITY = (((0, 1, 2, 3),), ((0, 0, 0, 0),))


def apply(elem, word):
    perms, succs = elem
    s, out = 0, []
    for x in word:
        out.append(perms[s][x])
        s = succs[s][x]
    return out


def level_action(elem, level):
    """Permutation of the 4^level words (earliest pair = most significant digit)."""
    perms, succs = np.array(elem[0], dtype=np.int64), np.array(elem[1], dtype=np.int64)
    words = np.arange(4**level, dtype=np.int64)
    state = np.zeros_like(words)
    image = np.zeros_like(words)
    for d in range(level):
        x = (words >> (2*(level-1-d))) & 3
        image = image*4 + perms[state, x]
        state = succs[state, x]
    return image


def perm_order(image):
    seen = np.zeros(len(image), dtype=bool)
    order = 1
    for s in range(len(image)):
        if seen[s]:
            continue
        length, t = 0, s
        while not seen[t]:
            seen[t] = True
            t = int(image[t])
            length += 1
        order = lcm(order, length)
    return order


def control_letters(auto):
    """Letter machines against column_step on every column up to temporal depth 4."""
    checked = 0
    for n in range(1, 5):
        for q in range(1 << (2*n+1)):
            p = q & 1
            pairs = [(q >> (2*j+1)) & 3 for j in range(n)]
            for symbol in range(4):
                elem = canonical(auto[0], auto[1], 4*p + symbol)
                out = apply(elem, pairs)
                expected = column_step(q, symbol, n)
                got = (symbol >> 1) | sum(o << (2*j+1) for j, o in enumerate(out))
                assert got == expected, (n, q, symbol)
                checked += 1
    return checked


def depth_into(elem, target):
    """Least L such that every section of elem at depth >= L lies in target (section-closed)."""
    perms, succs = elem
    in_target = [sub(elem, s) in target for s in range(len(perms))]
    level, depth, history = frozenset([0]), 0, set()
    while True:
        if all(in_target[s] for s in level):
            return depth
        if level in history:
            return None
        history.add(level)
        level = frozenset(succs[s][x] for s in level for x in range(4))
        depth += 1


def closure(A, left, deadline=None):
    """K <- K u R*(a*k) for a in left, k in K; incremental over new k."""
    K = set(A) | {IDENTITY}
    frontier = list(K)
    rounds = 0
    while frontier:
        rounds += 1
        new = set()
        for k in frontier:
            for a in left:
                for h in post_recurrent(compose(a, k)):
                    if h not in K and h not in new:
                        new.add(h)
            if len(K) + len(new) > CAP:
                return K | new, False, rounds, "cap"
            if deadline and time.monotonic() > deadline:
                return K | new, False, rounds, "time"
        K |= new
        frontier = list(new)
    return K, True, rounds, None


def nucleus(gens, deadline):
    """Group nucleus iteration: N <- N u R*(x*y) for x, y in N."""
    N = set().union(*(post_recurrent(g) for g in gens)) | {IDENTITY}
    done_pairs = set()
    rounds = 0
    while True:
        rounds += 1
        cur = list(N)
        new = set()
        for x in cur:
            for y in cur:
                if (x, y) in done_pairs:
                    continue
                done_pairs.add((x, y))
                for h in post_recurrent(compose(x, y)):
                    if h not in N:
                        new.add(h)
                if len(N) + len(new) > CAP:
                    return N | new, False, rounds, "cap"
                if time.monotonic() > deadline:
                    return N | new, False, rounds, "time"
        if not new:
            return N, True, rounds, None
        N |= new


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    t0 = time.monotonic()
    auto = letter_automaton()
    invertible = all(sorted(p) == [0, 1, 2, 3] for p in auto[0])
    result = {"schema": "rule30.body2-transport-contraction.v1",
              "preregistration": "PREREGISTRATION-body2-transport-contraction.md",
              "letter_states": {"perms": auto[0], "succs": auto[1]},
              "P0_invertible": invertible}
    if not invertible:
        print(json.dumps(result))
        return
    result["control_cases"] = control_letters(auto)
    s101, s011 = canonical(*auto, 4*1 + 1), canonical(*auto, 4*0 + 3)
    g = compose(s011, s101)
    result["g_states"] = len(g[0])

    orders = [perm_order(level_action(g, lv)) for lv in range(1, ORDER_LEVELS+1)]
    result["P1_level_orders"] = orders
    finite_order = None
    if len(set(orders[-3:])) == 1:
        power, x = orders[-1], IDENTITY
        for _ in range(power):
            x = compose(g, x)
        if x == IDENTITY:
            finite_order = power
    result["P1_finite_order"] = finite_order
    print(f"g states={len(g[0])} level orders={orders} finite_order={finite_order}", flush=True)

    A = post_recurrent(g)
    K, closed, rounds, why = closure(A, list(A), deadline=time.monotonic() + M2_SECONDS)
    result["M2"] = {"A_size": len(A), "closed": closed, "K_size": len(K), "rounds": rounds, "stop": why}
    print(f"M2 |A|={len(A)} closed={closed} |K|={len(K)} rounds={rounds} stop={why}", flush=True)

    # Deviation from the pre-registration: g^n roughly triples in size per power, so M1
    # stops at STATE_BUDGET instead of n = 256, and reports per-power counts, not the union U_n.
    curve, x = [], IDENTITY
    for n in range(1, MAX_POWER+1):
        x = compose(g, x)
        cyc = cycle_states(x[1])
        row = {"n": n, "states": len(x[0]), "on_cycle": len(cyc), "R_star": len(post_recurrent_states(x[1]))}
        if closed:
            row["L"] = depth_into(x, K)
        curve.append(row)
        print(json.dumps(row), flush=True)
        if len(x[0]) > STATE_BUDGET:
            break
    result["M1"] = curve

    gens = [canonical(*auto, i) for i in range(8)]
    gens += [inverse(h) for h in gens]
    N, n_closed, n_rounds, n_why = nucleus(gens, time.monotonic() + M3_SECONDS)
    result["M3"] = {"closed": n_closed, "N_size": len(N), "rounds": n_rounds, "stop": n_why}
    print(f"M3 closed={n_closed} |N|={len(N)} rounds={n_rounds} stop={n_why}", flush=True)
    if n_closed:
        result["M3"]["N"] = sorted(([list(map(list, e[0])), list(map(list, e[1]))] for e in N), key=repr)

    if closed:
        result["M2"]["K"] = sorted(([list(map(list, e[0])), list(map(list, e[1]))] for e in K), key=repr)
    # Every element h with h|_v = h (v nonempty) lies in the nucleus of a contracting group,
    # so the largest on-cycle count is a proved lower bound on the size of any nucleus.
    lower = max(r["on_cycle"] for r in curve)
    counts = [r["on_cycle"] for r in curve]
    result["verdict"] = {
        "degenerate_finite_order": finite_order is not None,
        "S_success": closed and finite_order is None,
        "K_kill": (not closed) and all(b > a for a, b in zip(counts, counts[1:])),
        "nucleus_lower_bound": lower,
        "max_power": curve[-1]["n"],
    }
    result["source_sha256"] = {p.name: sha(p) for p in (Path(__file__), HERE / "history_locality_certificate.py")}
    result["seconds"] = round(time.monotonic() - t0, 1)
    (HERE / "body2-transport-contraction-probe.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
    print(json.dumps(result["verdict"]))


if __name__ == "__main__":
    main()
