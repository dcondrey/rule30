"""Finite-window abstraction of the two-sided problem. State = (window x_(-W..W), drive phase). Transition: choose the
two cells just outside the window adversarially, apply Rule 30, require the new centre to equal the next drive bit.
Question: does the graph contain a cycle (an infinite alternating-centre walk) reachable from a window whose left part
beyond the support is zero? Nonemptiness means the abstraction cannot refute the tail; a genuine sustaining row would
induce such a walk, but a walk does not induce a row (the adversarial boundary cells need not be realisable)."""
import sys
def succ(win, W, l, r):
    cells = [l] + win + [r]
    out = []
    for i in range(1, 2 * W + 2):
        out.append(cells[i - 1] ^ (cells[i] | cells[i + 1]))
    return out
def explore(W, start_windows):
    # phase 0: centre = 0 at even times
    seen = {}; stack = []
    for w in start_windows:
        if w[W] == 0: s = (tuple(w), 0); seen[s] = None; stack.append(s)
    adj = {}
    while stack:
        s = stack.pop(); win, ph = s
        nxt = []
        for l in (0, 1):
            for r in (0, 1):
                nw = succ(list(win), W, l, r)
                if nw[W] == (ph + 1) & 1:
                    t = (tuple(nw), (ph + 1) & 1); nxt.append(t)
                    if t not in seen: seen[t] = s; stack.append(t)
        adj[s] = nxt
    # cycle detection by DFS colours
    WHITE, GREY, BLACK = 0, 1, 2; col = {s: WHITE for s in adj}; cyc = None
    sys.setrecursionlimit(1 << 20)
    def dfs(u, path):
        nonlocal cyc
        col[u] = GREY; path.append(u)
        for v in adj[u]:
            if cyc: return
            if col[v] == WHITE: dfs(v, path)
            elif col[v] == GREY: cyc = path[path.index(v):] + [v]; return
        path.pop(); col[u] = BLACK
    for s in adj:
        if col[s] == WHITE and cyc is None: dfs(s, [])
    return len(adj), cyc
if __name__ == "__main__":
  for W in map(int, sys.argv[1:]):
      # starts: every window whose cells left of the centre are all zero (the onset row for T < W has that shape),
      # right part arbitrary -> and the lone-seed rows at times T <= W.
      starts = []
      for rv in range(1 << W):
          starts.append([0] * W + [0] + [(rv >> i) & 1 for i in range(W)])
      n, cyc = explore(W, starts)
      print(f"W={W}: {n} reachable (window, phase) states from zero-left windows; "
            + (f"NONEMPTY, cycle of length {len(cyc) - 1} found, e.g. first state centre-window {''.join(map(str, cyc[0][0]))}" if cyc else "EMPTY: no cycle"))
