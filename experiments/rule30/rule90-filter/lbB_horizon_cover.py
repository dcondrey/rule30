"""Periodic-prefix horizon table and the two-branch cylinder cover, on every control.

eba147decdb04478: H(p,w) = max t such that some nonzero row supported in [-w,w] has a centre
trace c_0..c_t that is p-periodic with a nonconstant first block (brute force, cap 40).
f2436cda65ef8bae: for drive words of length p<=2 and prefixes of length <=m, does a nonempty
cylinder [v] lie in H([u0]) intersect H([u1]) for disjoint cylinders [u0],[u1]? Images are
computed exactly on n-prefixes (an n-prefix of H(x) depends on the (n+p)-prefix of x).
"""
import itertools
from lbB_common import RULES, step_full, step_half

CAP = 40


def centre_trace(rule, support, T):
    row = {x: 1 for x in support}
    out = []
    for _ in range(T + 1):
        out.append(row.get(0, 0))
        row = step_full(rule, row)
    return out


for rule in RULES:
    print(f"=== Rule {rule}")
    table = {}
    for w in range(1, 6):
        sites = list(range(-w, w + 1))
        traces = []
        for bits in itertools.product((0, 1), repeat=len(sites)):
            if not any(bits):
                continue
            traces.append(centre_trace(rule, [s for s, b in zip(sites, bits) if b], CAP + 1))
        for p in range(2, 7):
            best = -1
            for c in traces:
                if len(set(c[:p])) == 1:
                    continue
                h = p - 1
                while h + 1 <= CAP and c[h + 1] == c[h + 1 - p]:
                    h += 1
                best = max(best, h)
            table[(p, w)] = best
    print("  H(p,w), rows p=2..6, cols w=1..5 (cap %d):" % CAP)
    for p in range(2, 7):
        print("   p=%d:" % p, [table[(p, w)] for w in range(1, 6)])
    # cylinder cover: [v] (length n) lies in H([u]) only if every extension of v by e more
    # bits is an (n+e)-prefix of some H(x), x in [u]. e=4 contains the Rule 30 reset word 1010.
    E = 4
    for drive in ((0,), (1,), (0, 1), (1, 0)):
        p = len(drive)
        found = None
        for m in range(1, 5):
            n = m
            prefixes = list(itertools.product((0, 1), repeat=m))
            image = {}
            for u in prefixes:
                imgs = set()
                for ext in itertools.product((0, 1), repeat=n + E + p - m):
                    row = list(u) + list(ext)
                    for k in range(p):
                        row = step_half(rule, row, drive[k])
                    row = row + [0] * (n + E)
                    imgs.add(tuple(row[:n + E]))
                image[u] = imgs
            for u0, u1 in itertools.combinations(prefixes, 2):
                for v in itertools.product((0, 1), repeat=n):
                    exts = {v + e for e in itertools.product((0, 1), repeat=E)}
                    if exts <= image[u0] and exts <= image[u1]:
                        found = (m, "".join(map(str, u0)), "".join(map(str, u1)), "".join(map(str, v)))
                        break
                if found:
                    break
            if found:
                break
        print(f"  drive {''.join(map(str,drive))}: disjoint m-cylinders u0,u1 and n-cylinder v with all {2**E} e-extensions of v in both images (m=n<=4):", found)
