"""Search for stackable blocks: a word B of width k that, under drive w with a right neighbour
equal to the zero-phase pattern v at w's zero phases, returns to B after one period of w and
whose last cell repeats w. Prepending such a B to any trajectory y with x_1|Z = v gives a
trajectory (the last cell's OR is latched at w's one phases), with zero-set pattern B's own.
Lists, for k <= KMAX, the irreducible blocks: those that are not B1 B2 with B2 stacking on v and
B1 stacking on B2's own pattern. Powers like 000 are kept when their root does not stack.
"""
import json, sys
from itertools import product

KMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 16


def step(xs, c, r):
    ext = [c] + xs + [r]
    return [ext[j - 1] ^ (ext[j] | ext[j + 1]) for j in range(1, len(xs) + 1)]


def stacks(B, w, v):
    """Own zero-phase pattern of B if it stacks on v under w, else None."""
    xs, trace, zi, own = list(B), [], 0, []
    for c in w:
        trace.append(xs[-1])
        r = 0
        if c == 0:
            own.append(xs[0]); r = v[zi]; zi += 1
        xs = step(xs, c, r)
    return tuple(own) if xs == list(B) and trace == list(w) else None


def main():
    out = {}
    for w in ("0111", "0011", "0001"):
        w_ = tuple(int(ch) for ch in w)
        pats = list(product((0, 1), repeat=w_.count(0)))
        table = {}          # (B, v) -> own pattern
        for k in range(1, KMAX + 1):
            for bits in product((0, 1), repeat=k):
                for v in pats:
                    own = stacks(bits, w_, v)
                    if own is not None:
                        table[(bits, v)] = own
        irreducible = {}
        for (B, v), own in table.items():
            split = any(table.get((B[i:], v)) is not None and (B[:i], table[(B[i:], v)]) in table
                        for i in range(1, len(B)))
            if not split:
                irreducible.setdefault("".join(map(str, v)), []).append(
                    dict(block="".join(map(str, B)), own_pattern="".join(map(str, own))))
        out[w] = dict(stacking_blocks=len(table), irreducible=irreducible)
        print(w, len(table), {v: [f"{b['block']}->{b['own_pattern']}" for b in bs] for v, bs in irreducible.items()}, flush=True)
    (open("pump_search.json", "w")).write(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
