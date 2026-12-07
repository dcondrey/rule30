# A400892 with no dependencies: the words are extended one letter at a time, and each extension is decided
# by a backtracking search with constraint propagation over the light-cone triangle of Rule 30.
import itertools
def A400892_list(nmax):
    W = 2*nmax - 1
    vid = {}
    for t in range(2*nmax - 1):
        for i in range(1, W - t + 1): vid[t, i] = len(vid) + 2        # ids 0 and 1 are the constants 0 and 1
    nv = len(vid) + 2
    gates, occ = [], [[] for _ in range(nv)]
    for t in range(2*nmax - 2):
        for i in range(1, W - t):
            left = vid[t, i-1] if i > 1 else t % 2
            g = (left, vid[t, i], vid[t, i+1], vid[t+1, i])         # out = left ^ (centre | right)
            for v in set(g): occ[v].append(len(gates))
            gates.append(g)
    table = {}                                                       # propagation table for one gate
    for pat in itertools.product((-1, 0, 1), repeat=4):
        rows = [(l, c, r, l ^ (c | r)) for l in (0, 1) for c in (0, 1) for r in (0, 1)]
        rows = [x for x in rows if all(p < 0 or p == q for p, q in zip(pat, x))]
        table[pat] = None if not rows else [(k, rows[0][k]) for k in range(4)
                                            if pat[k] < 0 and all(x[k] == rows[0][k] for x in rows)]
    val = [-1] * nv
    val[0], val[1] = 0, 1
    trail = []
    def assign(queue, v, b):
        if val[v] >= 0: return val[v] == b
        val[v] = b; trail.append(v); queue.append(v); return True
    def propagate(queue):
        while queue:
            v = queue.pop()
            for gi in occ[v]:
                g = gates[gi]
                imp = table[tuple(val[x] for x in g)]
                if imp is None: return False
                for k, b in imp:
                    if not assign(queue, g[k], b): return False
        return True
    def undo(mark):
        while len(trail) > mark: val[trail.pop()] = -1
    top = [vid[0, i] for i in range(1, W + 1)]
    def search(pos):
        while pos < W and val[top[pos]] >= 0: pos += 1
        if pos == W: return True
        v, mark = top[pos], len(trail)
        for b in (0, 1):
            q = []
            if assign(q, v, b) and propagate(q) and search(pos + 1): return True
            undo(mark)
        return False
    def realizable(word):
        mark, q, ok = len(trail), [], True
        for k, d in enumerate(word): ok = ok and assign(q, vid[2*k, 1], int(d))
        ok = ok and propagate(q) and search(0)
        if ok: full = "".join(str(val[vid[2*k, 1]]) for k in range(nmax))   # every cell is now determined
        undo(mark)
        return full if ok else None
    words, out, seen, bad = [""], [], set(), set()
    for n in range(1, nmax + 1):
        nxt = []
        for u in words:
            for b in "01":
                c = u + b
                if c in seen: nxt.append(c)
                elif any(c[-j:] in bad for j in range(2, n + 1)): pass
                else:
                    full = realizable(c)
                    if full is None: bad.add(c)
                    else:
                        seen.update(full[:m] for m in range(n, nmax + 1)); nxt.append(c)
        words = nxt; out.append(len(words))
    return out
print(A400892_list(20))
