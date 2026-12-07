"""Independent search for an alternating-centre torus that beats ratio 7.

Panel 5 (astra-pro, round 1) supplied the refutation criterion, verified here by
hand: a space-periodic Rule 30 spacetime with an exactly alternating centre
column, spatial period `S`, and `w` ones per period in its row gives
`H(nw) >= nS` for every `n`, so the defect `H(K) - 7K` grows like `n(S - 7w)`.

    S > 7w  for any such torus  =>  H(K) <= 7K + c is FALSE.

The space-7/time-4 torus has `S = 7`, `w = 1`, ratio exactly 7, sitting on the
boundary.  This searches for anything strictly better, by a different method
from the panel's: build the full functional graph on the ring, peel to the
cycles, and inspect every column of every cycle.

A negative result is a finite search, not a theorem.
"""

from __future__ import annotations

import sys


def step_ring_int(state: int, S: int, mask: int) -> int:
    """One Rule 30 step on an S-cell ring, state as a bitmask (bit i = cell i).

    x'(i) = x(i-1) XOR (x(i) OR x(i+1)).
    """
    left = ((state << 1) | (state >> (S - 1))) & mask
    right = ((state >> 1) | (state << (S - 1))) & mask
    return (left ^ (state | right)) & mask


def cycle_states(S: int) -> list[int]:
    """Every state lying on a cycle, by peeling in-degree-zero nodes."""
    n = 1 << S
    mask = n - 1
    succ = [0] * n
    indeg = [0] * n
    for s in range(n):
        t = step_ring_int(s, S, mask)
        succ[s] = t
        indeg[t] += 1
    stack = [s for s in range(n) if indeg[s] == 0]
    while stack:
        s = stack.pop()
        t = succ[s]
        indeg[t] -= 1
        if indeg[t] == 0:
            stack.append(t)
    return [s for s in range(n) if indeg[s] > 0]


def alternating_columns(state: int, S: int, mask: int):
    """If `state` is on a cycle, return (period, [columns that alternate])."""
    orbit = [state]
    s = step_ring_int(state, S, mask)
    while s != state:
        orbit.append(s)
        s = step_ring_int(s, S, mask)
        if len(orbit) > (1 << S):
            return 0, []
    P = len(orbit)
    if P % 2:
        return P, []
    cols = []
    for j in range(S):
        bits = [(row >> j) & 1 for row in orbit]
        if all(bits[t] != bits[(t + 1) % P] for t in range(P)):
            cols.append(j)
    return P, cols


def search(max_S: int = 20, verbose: bool = True):
    best = (7, 1)          # the known torus: S = 7, w = 1
    refuters = []
    for S in range(1, max_S + 1):
        mask = (1 << S) - 1
        cyc = cycle_states(S)
        seen_best = None
        for s in cyc:
            P, cols = alternating_columns(s, S, mask)
            if not cols:
                continue
            w = bin(s).count("1")
            if w == 0:
                continue
            if seen_best is None or w < seen_best[0]:
                seen_best = (w, P, s)
            if S > 7 * w:
                refuters.append((S, w, P, s))
        if verbose:
            if seen_best is None:
                print(f"S={S:>3}  cycle states={len(cyc):>9}  "
                      f"no alternating column", flush=True)
            else:
                w, P, s = seen_best
                ratio = S / w
                print(f"S={S:>3}  cycle states={len(cyc):>9}  "
                      f"min ones={w}  P={P}  ratio={ratio:.3f}"
                      f"  row={s:0{S}b}", flush=True)
                if ratio > best[0] / best[1]:
                    best = (S, w)
    return best, refuters


def main() -> None:
    max_S = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    best, refuters = search(max_S)
    print(f"\nbest ratio S/w found: {best[0]}/{best[1]} = "
          f"{best[0] / best[1]:.3f}")
    if refuters:
        print("REFUTERS (S > 7w):")
        for S, w, P, s in refuters[:20]:
            print(f"  S={S} w={w} P={P} row={s:0{S}b}")
        print("VERDICT: BOUND_REFUTED_BY_TORUS", flush=True)
    else:
        print(f"VERDICT: NO_TORUS_BEATS_RATIO_7_THROUGH_S={max_S}", flush=True)


if __name__ == "__main__":
    main()
