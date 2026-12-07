"""Iterated forward image of the zero-cost macro, as a chain of exact DFAs.

The macro is a letter-to-letter sequential transducer with three bits of memory,
so the image of a regular set of states is regular and is computed WITHOUT
enumerating the domain.  Since one macro raises the state length by exactly one,
the length-(r0+R) words of the R-th image language are exactly the images of the
length-r0 seeds: one chain settles every seed length at once.

State encoding.  A state is the word s_0..s_(n-1) over Sigma = {0,1,2,3} with
s_k = 2*a_k + b_k, indices as in `panel/cert33.py:direct_step`.  Legal states
have a_0 = 1, i.e. s_0 in {2,3}.

Transducer.  Memory h = (u, v, alpha), start (0,0,0); on input (a,b)

    v' = v XOR (alpha OR b),   u' = u XOR (v' OR a)

emit (u', v'), memory becomes (u', v', a).  The macro survives iff u = v after
the last symbol, and then appends the symbol (1, 1 XOR v).  Output length is
input length + 1.

What this does NOT do: it says nothing about immortality.  A nonempty image
language at every R is exactly what mortality-per-length predicts, since longer
seeds survive longer.  Only the per-length counts hitting zero are certificates.
"""

from __future__ import annotations

SIGMA = 4


def trans_step(h: int, sym: int) -> tuple[int, int]:
    """(emitted symbol, next memory) for memory h = 4u+2v+alpha, sym = 2a+b."""
    u, v, al = (h >> 2) & 1, (h >> 1) & 1, h & 1
    a, b = (sym >> 1) & 1, sym & 1
    v2 = v ^ (al | b)
    u2 = u ^ (v2 | a)
    return 2 * u2 + v2, 4 * u2 + 2 * v2 + a


def final_symbol(h: int) -> int | None:
    """The appended symbol if the macro survives at memory h, else None."""
    u, v = (h >> 2) & 1, (h >> 1) & 1
    return None if u != v else 2 + (1 ^ v)


class DFA:
    """Complete DFA over Sigma.  `delta[q][sym]` total; `acc[q]` accepting."""

    __slots__ = ("delta", "acc", "start")

    def __init__(self, delta, acc, start=0):
        self.delta, self.acc, self.start = delta, acc, start

    def __len__(self) -> int:
        return len(self.delta)

    def count_by_length(self, nmax: int) -> list[int]:
        """counts[n] = number of accepted words of length n, n = 0..nmax."""
        vec = [0] * len(self.delta)
        vec[self.start] = 1
        out = [sum(v for q, v in enumerate(vec) if self.acc[q])]
        for _ in range(nmax):
            nxt = [0] * len(self.delta)
            for q, v in enumerate(vec):
                if v:
                    row = self.delta[q]
                    for sym in range(SIGMA):
                        nxt[row[sym]] += v
            vec = nxt
            out.append(sum(v for q, v in enumerate(vec) if self.acc[q]))
        return out

    def accepts(self, word) -> bool:
        q = self.start
        for sym in word:
            q = self.delta[q][sym]
        return self.acc[q]

    def words_of_length(self, n: int):
        """Enumerate accepted words of length n.  Debug aid; exponential."""
        stack: list[tuple[int, tuple[int, ...]]] = [(self.start, ())]
        while stack:
            q, w = stack.pop()
            if len(w) == n:
                if self.acc[q]:
                    yield w
                continue
            for sym in range(SIGMA):
                stack.append((self.delta[q][sym], w + (sym,)))


def legal_states() -> DFA:
    """M_0 = {2,3} Sigma^*: every state with a_0 = 1, every length >= 1."""
    return DFA([[2, 2, 1, 1], [1, 1, 1, 1], [2, 2, 2, 2]],
               [False, True, False], 0)


def image(dfa: DFA, cap: int = 400_000) -> DFA:
    """The macro image of `dfa`'s language, by subset construction on Q x 8.

    NFA states are (q, h) plus a sink ACC reached by the appended final symbol;
    a subset accepts iff it holds ACC.  Raises RuntimeError past `cap` subsets.
    """
    delta, acc = dfa.delta, dfa.acc
    ACC = (-1, -1)

    # move[(q,h)][out] = frozenset of successor NFA states
    move_cache: dict[tuple[int, int], list[set]] = {}

    def moves(node):
        got = move_cache.get(node)
        if got is None:
            q, h = node
            got = [set() for _ in range(SIGMA)]
            for sym in range(SIGMA):
                out, h2 = trans_step(h, sym)
                got[out].add((delta[q][sym], h2))
            fs = final_symbol(h)
            if fs is not None and acc[q]:
                got[fs].add(ACC)
            move_cache[node] = got
        return got

    start = frozenset({(dfa.start, 0)})
    index = {start: 0}
    order = [start]
    new_delta: list[list[int]] = []
    i = 0
    while i < len(order):
        subset = order[i]
        row = [0] * SIGMA
        for sym in range(SIGMA):
            tgt: set = set()
            for node in subset:
                if node is not ACC and node != ACC:
                    tgt |= moves(node)[sym]
            key = frozenset(tgt)
            j = index.get(key)
            if j is None:
                j = len(order)
                if j >= cap:
                    raise RuntimeError(f"subset cap {cap} exceeded")
                index[key] = j
                order.append(key)
            row[sym] = j
        new_delta.append(row)
        i += 1
    new_acc = [ACC in s for s in order]
    return minimize(trim(DFA(new_delta, new_acc, 0)))


def trim(dfa: DFA) -> DFA:
    """Drop states that cannot reach an accepting state, folding them into one
    dead state.  Keeps the DFA complete."""
    n = len(dfa.delta)
    back = [[] for _ in range(n)]
    for q, row in enumerate(dfa.delta):
        for t in row:
            back[t].append(q)
    live = [False] * n
    stack = [q for q in range(n) if dfa.acc[q]]
    for q in stack:
        live[q] = True
    while stack:
        q = stack.pop()
        for p in back[q]:
            if not live[p]:
                live[p] = True
                stack.append(p)
    if all(live):
        return dfa
    remap, delta, acc = {}, [], []
    for q in range(n):
        if live[q]:
            remap[q] = len(delta)
            delta.append(None)
            acc.append(dfa.acc[q])
    dead = len(delta)
    for q in range(n):
        if live[q]:
            delta[remap[q]] = [remap.get(t, dead) for t in dfa.delta[q]]
    delta.append([dead] * SIGMA)
    acc.append(False)
    return DFA(delta, acc, remap.get(dfa.start, dead))


def minimize(dfa: DFA) -> DFA:
    """Moore partition refinement.  Input must be complete."""
    n = len(dfa.delta)
    cls = [1 if dfa.acc[q] else 0 for q in range(n)]
    while True:
        sig = {}
        new = [0] * n
        for q in range(n):
            key = (cls[q], tuple(cls[t] for t in dfa.delta[q]))
            idx = sig.get(key)
            if idx is None:
                idx = len(sig)
                sig[key] = idx
            new[q] = idx
        if len(sig) == len(set(cls)):
            break
        cls = new
    k = len(set(cls))
    delta: list[list[int] | None] = [None] * k
    acc = [False] * k
    for q in range(n):
        c = cls[q]
        if delta[c] is None:
            delta[c] = [cls[t] for t in dfa.delta[q]]
            acc[c] = dfa.acc[q]
    return DFA(delta, acc, cls[dfa.start])


# ---------------------------------------------------------------------------
# Reference implementation: the macro on explicit states, for cross-checking.
# ---------------------------------------------------------------------------
def macro(word):
    """One macro on a state word over Sigma.  None if it does not survive."""
    u = v = prev_a = 0
    out = []
    for sym in word:
        a, b = (sym >> 1) & 1, sym & 1
        v ^= prev_a | b
        u ^= v | a
        out.append(2 * u + v)
        prev_a = a
    if u != v:
        return None
    return tuple(out) + (2 + (1 ^ v),)


def brute_image_counts(r0: int, layers: int):
    """|S_R| for seeds of length r0, by explicit enumeration.  The measurement
    the DFA chain has to reproduce."""
    cur = set()
    for aw in range(1 << (r0 - 1)):
        a = [1] + [(aw >> j) & 1 for j in range(r0 - 1)]
        for bw in range(1 << r0):
            cur.add(tuple(2 * a[j] + ((bw >> j) & 1) for j in range(r0)))
    sizes = [len(cur)]
    for _ in range(layers):
        nxt = set()
        for w in cur:
            m = macro(w)
            if m is not None:
                nxt.add(m)
        cur = nxt
        sizes.append(len(cur))
        if not cur:
            break
    return sizes


def chain(layers: int, nmax: int, cap: int = 400_000, verbose: bool = True):
    """Build M_0..M_layers, reporting minimal size and per-length counts.

    Returns the list of DFAs actually built.  `counts[R][n]` is the number of
    length-n states in the R-th image, so the seed length is n - R.
    """
    dfas = [legal_states()]
    if verbose:
        c = dfas[0].count_by_length(nmax)
        print(f"R=0  states={len(dfas[0]):>8}  counts={c[1:]}", flush=True)
    for R in range(1, layers + 1):
        try:
            nxt = image(dfas[-1], cap=cap)
        except RuntimeError as exc:
            print(f"R={R}  STOP {exc}", flush=True)
            break
        dfas.append(nxt)
        if verbose:
            c = nxt.count_by_length(nmax)
            print(f"R={R}  states={len(nxt):>8}  counts={c[1:]}", flush=True)
    return dfas


if __name__ == "__main__":
    import sys

    layers = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    nmax = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    chain(layers, nmax)
