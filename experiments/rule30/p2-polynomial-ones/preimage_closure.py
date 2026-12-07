"""Exact backward closure of periodic classes under a left-permutive ECA, with transients.

Rule f(a,b,c) = a XOR g(b,c). A word y on [a, e] has exactly four preimages on [a-1, e+1],
fixed by the two free cells p_{e+1}, p_e and then p_{i-1} = y_i XOR g(p_i, p_{i+1}) right to
left (a 4-state transducer). For a periodic class u (primitive word, bi-infinite u^Z), the
periodic preimage classes are the outputs of the cycles of the one-period state map.

For every class u in the closure, every phase of the block's right end, and every one of the
four free-cell states, the transducer output o_1 = p_{e+1}, o_2 = p_e, o_3 = p_{e-1}, ... is
eventually periodic; g(u, phase, state) is the least g with o_{g+1}, o_{g+2}, ... periodic.
Because the output is a prefix-stable function of the input read from the right, a block of
length k in class u has a preimage whose cells [a-1, e+1-g] form a segment of a periodic
class v in Pre(u), of length k + 2 - g, for EVERY k (no length threshold). G is the max of g.

Usage: preimage_closure.py RULE SEED_WORD [PCAP]
"""
import json
import sys

rule = int(sys.argv[1])
seed = sys.argv[2]
PCAP = int(sys.argv[3]) if len(sys.argv) > 3 else 256


def f(a, b, c):
    return (rule >> (4 * a + 2 * b + c)) & 1


for b in (0, 1):
    for c in (0, 1):
        assert f(0, b, c) != f(1, b, c), "rule is not left-permutive"


def gfun(b, c):
    return f(0, b, c)


def primitive(w):
    n = len(w)
    for d in range(1, n + 1):
        if n % d == 0 and w[:d] * (n // d) == w:
            return w[:d]
    return w


def canon(w):
    w = primitive(w)
    return min(w[i:] + w[:i] for i in range(len(w)))


def run_transducer(u, phase, state, ncells):
    """Read the bi-infinite u^Z right to left starting at index phase (cell y_e = u[phase]);
    return outputs o_1..o_ncells (o_1 = p_{e+1}, o_2 = p_e)."""
    p_hi, p_lo = state  # p_{e+1}, p_e
    out = [p_hi, p_lo]
    i = phase
    p1, p0 = p_hi, p_lo  # p_{i+1}, p_i
    while len(out) < ncells:
        y = int(u[i % len(u)])
        new = y ^ gfun(p0, p1)
        out.append(new)
        p1, p0 = p0, new
        i -= 1
    return out


def eventual(out):
    """Least g and period q such that out[g:] is q-periodic over the simulated range."""
    n = len(out)
    best = None
    for q in range(1, n // 3):
        # largest g with out[j] == out[j+q] for all j >= g
        g = n - q
        while g > 0 and out[g - 1] == out[g - 1 + q]:
            g -= 1
        if best is None or g < best[0]:
            best = (g, q)
        if g == 0:
            break
    return best


def preimage_classes(u):
    p = len(u)
    res = set()
    trans = []
    for phase in range(p):
        for state in ((0, 0), (0, 1), (1, 0), (1, 1)):
            ncells = 2 + p * 40 + 64
            out = run_transducer(u, phase, state, ncells)
            g, q = eventual(out)
            assert ncells - g >= 3 * q, "simulation too short to certify periodicity"
            seg = out[g:g + q]
            # output is written right to left; as a left-to-right word the class is reversed
            v = canon(''.join(map(str, reversed(seg))))
            res.add(v)
            trans.append(g)
    return res, max(trans)


start = canon(seed)
seen, frontier, Gmax, Pmax, overflow = {start: None}, [start], 0, len(start), False
while frontier:
    nxt = []
    for u in frontier:
        pre, G = preimage_classes(u)
        seen[u] = {"pre": sorted(pre), "G": G}
        Gmax = max(Gmax, G)
        for v in pre:
            if len(v) > PCAP:
                overflow = True
                continue
            if v not in seen:
                seen[v] = None
                nxt.append(v)
                Pmax = max(Pmax, len(v))
    frontier = nxt
    if len(seen) > 5000:
        overflow = True
        break
zero_in = any(set(v) == {"0"} for v in seen)
print(f"rule {rule} seed {seed}: closure size {len(seen)} closed={not overflow} "
      f"max period {Pmax} max transient G={Gmax} zero class in closure={zero_in}")
for u, d in sorted(seen.items(), key=lambda kv: (len(kv[0]), kv[0]))[:40]:
    if d:
        print(f"  class {u} (period {len(u)}): G={d['G']} preimage classes {d['pre']}")
json.dump({"rule": rule, "seed": seed, "closed": not overflow, "Pmax": Pmax, "G": Gmax,
           "classes": {u: d for u, d in seen.items() if d}},
          open(f"experiments/rule30/p2-polynomial-ones/closure_r{rule}_{seed}.json", "w"), indent=1)
