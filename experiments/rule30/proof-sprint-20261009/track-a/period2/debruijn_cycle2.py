import sys
from debruijn_cycle import explore
for W in map(int, sys.argv[1:]):
    starts = []
    for v in range(1 << (2 * W + 1)):
        w = [(v >> i) & 1 for i in range(2 * W + 1)]
        if w[W] == 0: starts.append(w)
    n, cyc = explore(W, starts)
    print(f"W={W}: arbitrary start windows (centre 0): {n} reachable states; "
          + (f"NONEMPTY, cycle of length {len(cyc) - 1}: " + ' -> '.join(''.join(map(str, s[0])) for s in cyc[:5]) + (" ..." if len(cyc) > 5 else "") if cyc else "EMPTY"))
