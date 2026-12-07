"""Singleton centre columns of every radius-one rule of the form p XOR g(q,r) with a
speed-one left edge (g(0,1)=1) and a quiescent zero background (g(0,0)=0). Rule 30
is g = OR. Any argument that uses only left-permutivity, finite support and the
speed-one left edge holds for all four: Rule 90 (g = r), Rule 150 (g = q XOR r),
Rule 210 (g = NOT q AND r, nonlinear) and Rule 30. The four rules with g(0,0)=1 do not
preserve the zero background and are listed only to show they were considered."""
import json, sys

def rule_number(g):
    # neighbourhood (p,q,r) -> bit index 4p+2q+r
    return sum(((p ^ g[(q, r)]) << (4*p + 2*q + r)) for p in (0, 1) for q in (0, 1) for r in (0, 1))

def centre(g, T):
    row = {0: 1}; out = [1]
    for t in range(1, T + 1):
        row = {x: row.get(x-1, 0) ^ g[(row.get(x, 0), row.get(x+1, 0))] for x in range(-t, t+1)}
        out.append(row.get(0, 0))
    return out

def eventual_period(c, maxp=400):
    n = len(c)
    for p in range(1, maxp + 1):
        for T in range(0, n - 4*p):
            if all(c[t] == c[t+p] for t in range(T, n - p)):
                return dict(period=p, onset=T)
    return None

T = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
res = []
for g00 in (0, 1):
    for g10 in (0, 1):
        for g11 in (0, 1):
            g = {(0, 0): g00, (0, 1): 1, (1, 0): g10, (1, 1): g11}
            c = centre(g, T)
            res.append(dict(rule=rule_number(g), g=dict(g00=g00, g01=1, g10=g10, g11=g11), quiescent=(g00 == 0),
                            prefix="".join(map(str, c[:40])), eventual=eventual_period(c), ones=sum(c)))
for r in res: print(r["rule"], r["g"], r["prefix"], r["eventual"], r["ones"])
json.dump(dict(steps=T, rules=res), open(__file__.replace("control_family.py", "control_family.json"), "w"), indent=1)
