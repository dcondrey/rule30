"""Independent check of periodic rigidity: time-periodic (period n) infinite rows of the 0111-driven
half-line. Column j is a cyclic n-bit word c_j (bit t = x_j(t)); c_0 = drive. Rule 30 at cell j:
c_j(t+1) = c_(j-1)(t) XOR (c_j(t) OR c_(j+1)(t)) for all t. So with r = c_(j-1) XOR rot(c_j):
where c_j(t) = 0, c_(j+1)(t) = r(t); where c_j(t) = 1, r(t) must be 1 and c_(j+1)(t) is free.
A full infinite row exists for c_1 iff the pair graph reachable from (c_0, c_1) has an infinite
path, i.e. survives sink-pruning. One global graph over all starts per n, no state cap.
Reports, per n, every c_1 admitting an infinite row, and whether any has a bad sample c_1(4k)=1.
Writes adv_periodic_rigidity.json."""
import json
import time

out = {}
for n in (4, 8, 12, 16):
    t0 = time.time()
    full = (1 << n) - 1
    rot = lambda w: (w >> 1) | ((w & 1) << (n - 1))   # bit t of result = w(t+1)
    drive = sum(1 << t for t in range(n) if t % 4)

    def kids(a, b):
        r = a ^ rot(b)
        if b & ~r & full:
            return []
        forced = r & ~b & full
        free = [t for t in range(n) if (b >> t) & 1]
        res = []
        for msk in range(1 << len(free)):
            c = forced
            for i, t in enumerate(free):
                if (msk >> i) & 1:
                    c |= 1 << t
            res.append((b, c))
        return res

    succ, stack = {}, []
    starts = [(drive, c1) for c1 in range(1 << n)]
    for st in starts:
        if st not in succ:
            stack.append(st)
            while stack:
                u = stack.pop()
                if u in succ:
                    continue
                ks = kids(*u)
                succ[u] = ks
                stack.extend(k for k in ks if k not in succ)
    outdeg = {u: len(k) for u, k in succ.items()}
    pred = {}
    for u, ks in succ.items():
        for k in ks:
            pred.setdefault(k, []).append(u)
    dead = [u for u, d in outdeg.items() if d == 0]
    alive = set(succ)
    while dead:
        u = dead.pop(); alive.discard(u)
        for p in pred.get(u, []):
            outdeg[p] -= 1
            if outdeg[p] == 0:
                dead.append(p)
    words = sorted(c1 for c1 in range(1 << n) if (drive, c1) in alive)
    bits = lambda w: "".join(str((w >> t) & 1) for t in range(n))
    out[n] = dict(pair_states=len(succ), alive_states=len(alive), c1_words_with_infinite_row=[bits(w) for w in words],
                  any_bad=any(any((w >> t) & 1 for t in range(0, n, 4)) for w in words), seconds=round(time.time() - t0, 1))
    print(n, out[n], flush=True)
open("adv_periodic_rigidity.json", "w").write(json.dumps(out) + "\n")
